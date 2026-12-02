"""Assemble and verify the evidence packet for one dispute.

The verifier is the safety net on the whole pipeline: before anything is
written to Shopify it re-reads the generated prose and checks that every
tracking number, date and money figure in it also exists in the collected
facts. A number in the text that is not in the facts means the generator
invented something, and the packet is refused rather than filed.
"""
import re
from dataclasses import dataclass, field

from . import narrative
from .classify import ACCEPT, CONTEST, REVIEW, SKIP
from .model import fmt_utc

MONEY_RE = re.compile(r"\b\d+\.\d{2}\b")
TRACKING_RE = re.compile(r"\b[A-Z0-9]{8,}\b")
DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")

# Words that look like tracking numbers but are ours, not the carrier's.
TRACKING_ALLOWLIST = {"UTC", "USPS", "DELIVERED", "SHOPIFY", "PRODUCT", "CHARGEBACK"}


@dataclass
class Packet:
    dispute: object = None
    decision: object = None
    fields: dict = field(default_factory=dict)
    attachments: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    errors: list = field(default_factory=list)

    @property
    def ok(self):
        return not self.errors

    @property
    def will_write(self):
        return self.ok and bool(self.fields) and self.decision.action in (CONTEST, REVIEW)


def _fact_corpus(dispute):
    """Every value the prose is allowed to contain, as strings."""
    order = dispute.order
    corpus = set()
    corpus.add("%.2f" % dispute.amount)
    if order:
        corpus.add("%.2f" % order.total)
        corpus.add("%.2f" % order.refunded)
        if order.created_at:
            corpus.add(fmt_utc(order.created_at)[:10])
        if order.cancelled_at:
            corpus.add(fmt_utc(order.cancelled_at)[:10])
        if order.confirmation_number:
            corpus.add(order.confirmation_number.upper())
        for item in order.line_items:
            corpus.add(str(item.get("quantity")))
        for shipment in order.shipments:
            if shipment.tracking:
                corpus.add(shipment.tracking.upper())
            for stamp in (shipment.shipped_at, shipment.delivered_at):
                if stamp:
                    corpus.add(fmt_utc(stamp)[:10])
            for event in shipment.events:
                if event.get("at"):
                    corpus.add(fmt_utc(event["at"])[:10])
        if order.ip_distance_miles is not None:
            corpus.add("%.0f" % order.ip_distance_miles)
    for stamp in (dispute.initiated_at, dispute.evidence_due_by):
        if stamp:
            corpus.add(fmt_utc(stamp)[:10])
    return corpus


def verify(packet):
    """Check the generated prose against the facts. Appends to packet.errors."""
    dispute = packet.dispute
    corpus = _fact_corpus(dispute)
    policy_fields = {"refundPolicyDisclosure", "cancellationPolicyDisclosure"}

    for name, text in packet.fields.items():
        if name in policy_fields:
            continue  # quoted verbatim from the store's own published policy
        for money in MONEY_RE.findall(text):
            if money not in corpus:
                packet.errors.append(
                    "%s contains the amount %s, which is not in the order or dispute "
                    "records." % (name, money)
                )
        for date in DATE_RE.findall(text):
            if date not in corpus:
                packet.errors.append(
                    "%s contains the date %s, which is not in the order or dispute "
                    "records." % (name, date)
                )
        for token in TRACKING_RE.findall(text):
            if token in TRACKING_ALLOWLIST or token.isdigit() and len(token) < 10:
                continue
            if not any(char.isdigit() for char in token):
                continue
            if token.upper() not in corpus:
                packet.errors.append(
                    "%s contains %s, which does not match any tracking number on the "
                    "order." % (name, token)
                )
        try:
            narrative.assert_no_pii(text, name)
        except narrative.PIILeak as exc:
            packet.errors.append(str(exc))
    return packet


def build(dispute, decision, policies, include_attachments=True):
    """Build the packet for one dispute."""
    packet = Packet(dispute=dispute, decision=decision)

    if decision.action == SKIP:
        packet.warnings.append(decision.headline)
        return packet
    if decision.action == ACCEPT:
        packet.warnings.append(
            "No evidence will be written: %s" % decision.headline
        )
        return packet

    evidence = dispute.evidence
    if evidence is None or not evidence.readable:
        packet.errors.append(
            (evidence.read_error if evidence else "evidence record was not fetched")
            + " Evidence cannot be written until that is fixed."
        )
        return packet
    if evidence.submitted:
        packet.warnings.append("Evidence already submitted; leaving it untouched.")
        return packet

    fields, warnings = narrative.build_all(dispute, decision, policies)
    packet.fields = fields
    packet.warnings.extend(warnings)

    # Do not silently overwrite prose a human already wrote.
    for name, existing in (evidence.existing_text or {}).items():
        if existing.strip() and name in packet.fields:
            if existing.strip() != packet.fields[name].strip():
                packet.warnings.append(
                    "%s already contains text written by someone else; it will be "
                    "replaced. Re-run with --keep-existing to leave it alone." % name
                )

    if include_attachments:
        for shipment in dispute.order.shipments if dispute.order else []:
            for path in shipment.evidence_files or []:
                packet.attachments.append(
                    {
                        "path": path,
                        "slot": "shippingDocumentationFile",
                        "why": "delivery record for tracking %s"
                        % (shipment.tracking or "(none)"),
                    }
                )

    return verify(packet)


def apply_keep_existing(packet):
    """Drop any field the evidence record already has text in."""
    evidence = packet.dispute.evidence
    if not evidence:
        return packet
    kept = []
    for name in list(packet.fields):
        if (evidence.existing_text or {}).get(name, "").strip():
            packet.fields.pop(name)
            kept.append(name)
    if kept:
        packet.warnings.append("Kept existing text in: %s." % ", ".join(sorted(kept)))
    return packet
