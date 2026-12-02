"""Human-readable output: the console table and the per-dispute packet file."""
import os

from . import config
from .classify import ACCEPT, CONTEST, REVIEW, SKIP
from .model import fmt_day, fmt_utc

MARK = {CONTEST: "[CONTEST]", ACCEPT: "[ACCEPT ]", REVIEW: "[REVIEW ]", SKIP: "[SKIP   ]"}


def ascii_safe(text):
    """The Windows console here is not UTF-8; keep output printable."""
    return (text or "").encode("ascii", "replace").decode("ascii")


def status_table(disputes):
    rows = []
    header = "%-12s %-7s %-15s %-22s %9s %5s  %s" % (
        "DISPUTE", "ORDER", "STATUS", "REASON", "AMOUNT", "DAYS", "DEADLINE"
    )
    rows.append(header)
    rows.append("-" * len(header))
    for dispute in disputes:
        days = dispute.days_left
        if dispute.status != "NEEDS_RESPONSE":
            days_text = "-"
        elif days is None:
            days_text = "?"
        else:
            days_text = str(days)
        rows.append(
            "%-12s %-7s %-15s %-22s %9.2f %5s  %s"
            % (
                dispute.legacy_id,
                dispute.order_name or "-",
                dispute.status,
                dispute.reason or "-",
                dispute.amount,
                days_text,
                fmt_day(dispute.evidence_due_by) or "-",
            )
        )
    return "\n".join(rows)


def decision_summary(dispute, packet):
    decision = packet.decision
    lines = []
    lines.append(
        "%s %s  order %s  %s  %.2f %s"
        % (
            MARK.get(decision.action, "[?]"),
            dispute.legacy_id,
            dispute.order_name or "-",
            dispute.reason,
            dispute.amount,
            dispute.currency,
        )
    )
    lines.append("    %s" % decision.headline)
    if decision.action in (CONTEST, REVIEW):
        lines.append("    score %d (%s confidence)" % (decision.score, decision.confidence))
    for signal in decision.positives:
        lines.append("      +%-3d %s" % (signal.points, signal.detail))
    for signal in decision.negatives:
        lines.append("      %-4d %s" % (signal.points, signal.detail))
    for warning in packet.warnings:
        lines.append("    ! %s" % warning)
    for error in packet.errors:
        lines.append("    X %s" % error)
    if packet.fields:
        lines.append(
            "    fields ready: %s"
            % ", ".join("%s (%d chars)" % (k, len(v)) for k, v in sorted(packet.fields.items()))
        )
    for attachment in packet.attachments:
        exists = os.path.isfile(attachment["path"])
        lines.append(
            "    attach: %s%s - %s"
            % (
                os.path.basename(attachment["path"]),
                "" if exists else " (MISSING)",
                attachment["why"],
            )
        )
    return "\n".join(lines)


def packet_markdown(dispute, packet):
    """The full written response, for a human to read before it is filed."""
    decision = packet.decision
    order = dispute.order
    out = []
    out.append("# Chargeback response packet - dispute %s" % dispute.legacy_id)
    out.append("")
    out.append("| | |")
    out.append("|---|---|")
    out.append("| Order | %s |" % (dispute.order_name or "-"))
    out.append("| Amount | %.2f %s |" % (dispute.amount, dispute.currency))
    out.append("| Reason | %s %s |" % (dispute.reason, dispute.network_reason_code or ""))
    out.append("| Filed | %s |" % fmt_utc(dispute.initiated_at))
    out.append(
        "| Evidence due | %s (%s days) |"
        % (fmt_day(dispute.evidence_due_by), dispute.days_left)
    )
    out.append("| Decision | **%s** (score %d, %s confidence) |"
               % (decision.action, decision.score, decision.confidence))
    out.append("| Dispute in admin | %s |" % dispute.admin_url)
    if order and order.admin_url:
        out.append("| Order in admin | %s |" % order.admin_url)
    out.append("")
    out.append("**%s**" % decision.headline)
    out.append("")

    out.append("## Why")
    out.append("")
    for signal in decision.signals:
        out.append("- `%+d` %s" % (signal.points, signal.detail))
    out.append("")

    if order and order.shipments:
        out.append("## Shipments")
        out.append("")
        for shipment in order.shipments:
            out.append(
                "- **%s** via %s - %s%s (source: %s)"
                % (
                    shipment.tracking or "no tracking",
                    shipment.carrier or "unknown carrier",
                    shipment.status or "unknown status",
                    ", delivered %s" % fmt_utc(shipment.delivered_at)
                    if shipment.delivered_at
                    else "",
                    shipment.source,
                )
            )
            for event in shipment.events[:12]:
                out.append(
                    "    - %s %s" % (fmt_utc(event.get("at")), event.get("message", ""))
                )
        out.append("")

    if packet.errors:
        out.append("## Blocking problems")
        out.append("")
        for error in packet.errors:
            out.append("- %s" % error)
        out.append("")
    if packet.warnings:
        out.append("## Warnings")
        out.append("")
        for warning in packet.warnings:
            out.append("- %s" % warning)
        out.append("")

    if packet.fields:
        out.append("## Evidence that would be written")
        out.append("")
        for name in sorted(packet.fields):
            out.append("### %s" % name)
            out.append("")
            out.append("```")
            out.append(packet.fields[name])
            out.append("```")
            out.append("")
    if packet.attachments:
        out.append("## Attachments")
        out.append("")
        for attachment in packet.attachments:
            out.append(
                "- `%s` -> %s (%s)"
                % (attachment["path"], attachment["slot"], attachment["why"])
            )
        out.append("")

    out.append("---")
    out.append("")
    out.append(
        "Saved evidence is sent to the issuing bank when the deadline passes. "
        "Nothing here is filed until this packet is written with `--yes`."
    )
    return "\n".join(out)


def write_packet_file(dispute, packet):
    os.makedirs(config.OUT_DIR, exist_ok=True)
    path = os.path.join(
        config.OUT_DIR,
        "dispute-%s-%s.md" % (dispute.legacy_id, (dispute.order_name or "order").lstrip("#")),
    )
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(packet_markdown(dispute, packet))
    return path
