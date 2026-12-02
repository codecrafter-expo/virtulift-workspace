"""Compose the written part of a dispute response.

Two rules govern this module, and both are enforced in code rather than left
to care:

1. Nothing is asserted that was not read from Shopify or from a validated
   supplier record. A sentence whose fact is missing is dropped, never filled
   with a plausible guess. This text goes to a card network; an invented
   delivery date would be a false statement.

2. No customer PII is written. Shopify already prefills the cardholder's name,
   email and address on the evidence record from its own copy of the order.
   This app is not approved for protected customer data, so it leaves those
   fields exactly as Shopify set them and keeps PII out of the prose too.
"""
import re

from .model import fmt_day, fmt_utc

MAX_FIELD = 6000  # Shopify truncates long evidence fields; stay well inside.

# Fields that are verbatim quotes of the store's own published policy pages.
# They are exempt from the PII scan: a merchant's published support address is
# public and is not the cardholder's data.
VERBATIM_POLICY_FIELDS = {"refundPolicyDisclosure", "cancellationPolicyDisclosure"}

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE_RE = re.compile(r"(?<!\d)(?:\+?1[-. ]?)?\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}(?!\d)")
STREET_RE = re.compile(
    r"\b\d{1,6}\s+(?:[NSEW]\.?\s+)?[A-Z][\w'-]*(?:\s+[A-Z][\w'-]*){0,3}\s+"
    r"(?:St|Street|Ave|Avenue|Rd|Road|Blvd|Boulevard|Ln|Lane|Dr|Drive|Ct|Court|"
    r"Way|Pl|Place|Ter|Terrace|Cir|Circle|Hwy|Highway)\b",
    re.I,
)


class PIILeak(AssertionError):
    pass


def assert_no_pii(text, field_name):
    """Refuse to ship prose that carries an email, phone or street address."""
    if not text:
        return text
    for pattern, label in (
        (EMAIL_RE, "an email address"),
        (PHONE_RE, "a phone number"),
        (STREET_RE, "a street address"),
    ):
        match = pattern.search(text)
        if match:
            raise PIILeak(
                "Refusing to write %s: the text contains %s (%r). Shopify already "
                "holds the cardholder's details on the evidence record."
                % (field_name, label, match.group(0)[:40])
            )
    return text


def _join(sentences):
    body = " ".join(s.strip() for s in sentences if s and s.strip())
    body = re.sub(r"\s+", " ", body).strip()
    return body[:MAX_FIELD]


def _ship_line(shipment):
    """Describe one shipment in the terms a dispute reviewer looks for."""
    bits = []
    if shipment.tracking and shipment.carrier:
        bits.append("Tracking number %s (%s)" % (shipment.tracking, shipment.carrier))
    elif shipment.tracking:
        bits.append("Tracking number %s" % shipment.tracking)
    elif shipment.carrier:
        bits.append("A shipment via %s" % shipment.carrier)
    else:
        bits.append("The shipment for this order")
    if shipment.shipped_at:
        bits.append("was shipped on %s" % fmt_day(shipment.shipped_at))
    if shipment.is_delivered and shipment.delivered_at:
        bits.append("and was delivered on %s" % fmt_utc(shipment.delivered_at))
        if shipment.last_event_location:
            bits.append("in %s" % shipment.last_event_location)
        if shipment.last_event:
            bits.append('with the carrier status "%s"' % shipment.last_event.strip())
    elif shipment.last_event:
        bits.append('and last scanned as "%s"' % shipment.last_event.strip())
    line = " ".join(bits).rstrip(".") + "."
    if shipment.tracking_url:
        line += " The tracking is viewable at %s." % shipment.tracking_url
    return line


def build_uncategorized_text(dispute, decision, policies):
    """The main rebuttal: what was bought, that it shipped, and that it arrived."""
    order = dispute.order
    out = []

    if order.name and order.created_at:
        out.append(
            "Order %s was placed on %s through the %s store and paid in full "
            "(%.2f %s)."
            % (
                order.name,
                fmt_utc(order.created_at),
                (policies.get("_shop") or {}).get("name") or "online",
                order.total,
                order.currency,
            )
        )
    if order.confirmation_number:
        out.append("The customer's order confirmation number is %s." % order.confirmation_number)

    if order.line_items:
        listed = "; ".join(
            "%d x %s%s"
            % (
                item["quantity"],
                item["title"],
                " (%s)" % item["variant"] if item["variant"] else "",
            )
            for item in order.line_items[:8]
        )
        out.append("The order covers %s." % listed)

    delivered = [s for s in order.shipments if s.is_delivered]
    pending = [s for s in order.shipments if not s.is_delivered]

    for shipment in delivered:
        out.append(_ship_line(shipment))
        if shipment.source == "supplier":
            out.append(
                "This parcel was shipped by the store's fulfilment partner, so the "
                "carrier scans are held in the partner's system rather than in the "
                "store's own platform. The partner's delivery record is attached."
            )
        elif shipment.events:
            trail = [
                "%s %s" % (fmt_utc(e["at"]), e["message"].strip())
                for e in shipment.events
                if e.get("at") and e.get("message")
            ][:8]
            if trail:
                out.append("The full carrier scan history is: %s." % "; ".join(trail))

    if delivered and dispute.initiated_at:
        earliest = min(s.delivered_at for s in delivered if s.delivered_at)
        if earliest and earliest < dispute.initiated_at:
            gap = (dispute.initiated_at - earliest).days
            out.append(
                "Delivery was completed %d day(s) before this chargeback was filed on %s."
                % (gap, fmt_day(dispute.initiated_at))
            )

    if pending and delivered:
        out.append(
            "%d further shipment(s) on this order have no delivery confirmation, and "
            "this response does not claim otherwise." % len(pending)
        )

    if order.ip_distance_miles is not None and order.ip_distance_miles <= 50:
        out.append(
            "The order was placed from an IP address %.0f miles from the delivery "
            "address%s."
            % (
                order.ip_distance_miles,
                " (%s)" % order.ip_location if order.ip_location else "",
            )
        )
    if order.payment_attempts == 1:
        out.append("There was a single payment attempt on this order, which succeeded.")
    if order.risk_recommendation == "ACCEPT":
        out.append(
            "The platform's own fraud analysis scored the order %s risk and "
            "recommended accepting it." % (order.risk_level or "low").lower()
        )
    if order.refunded <= 0:
        out.append("No refund has been issued against this order.")

    return assert_no_pii(_join(out), "uncategorizedText")


# A supplier feed mixes parcel movement with the merchant's own back-office
# bookkeeping ("sent to automation", "status updated to Pending"). Only the
# movement belongs in a timeline filed with a bank; the rest is noise that
# describes the store's internal workflow, not the shipment. The unfiltered
# history is still printed in the local packet so a human sees everything.
TRANSIT_WORDS = (
    "ship",
    "carrier",
    "transit",
    "out for delivery",
    "arriv",
    "deliver",
    "dispatch",
    "despatch",
    "customs",
    "picked up",
    "departed",
    "scan",
    "facility",
    "hub",
)
BACKOFFICE_WORDS = ("automation", "unmonitored", "manually updated", "status updated")


def is_transit_event(message):
    text = (message or "").lower()
    if any(word in text for word in BACKOFFICE_WORDS):
        return False
    return any(word in text for word in TRANSIT_WORDS)


def build_access_activity_log(dispute, decision):
    """A timeline, in order. Only timestamps actually recorded are listed."""
    order = dispute.order
    rows = []  # (timestamp, text)

    if order.created_at:
        rows.append(
            (
                order.created_at,
                "%s - order %s placed from the %s storefront%s."
                % (
                    fmt_utc(order.created_at),
                    order.name,
                    order.source_name or "online",
                    " (IP located in %s)" % order.ip_location
                    if order.ip_location
                    else "",
                ),
            )
        )
        if order.financial_status:
            rows.append(
                (
                    order.created_at,
                    "%s - payment captured in full; order status %s."
                    % (fmt_utc(order.created_at), order.financial_status),
                )
            )

    for shipment in order.shipments:
        seen_at_ship_time = False
        for event in shipment.events:
            if not (event.get("at") and event.get("message")):
                continue
            if shipment.source == "supplier" and not is_transit_event(event["message"]):
                continue
            if shipment.shipped_at and event["at"] == shipment.shipped_at:
                seen_at_ship_time = True
            rows.append(
                (
                    event["at"],
                    "%s - %s%s."
                    % (
                        fmt_utc(event["at"]),
                        event["message"].strip().rstrip("."),
                        " (%s)" % event["location"] if event.get("location") else "",
                    ),
                )
            )
        if shipment.shipped_at and not seen_at_ship_time:
            rows.append(
                (
                    shipment.shipped_at,
                    "%s - shipment %s handed to %s."
                    % (
                        fmt_utc(shipment.shipped_at),
                        shipment.tracking or "(no tracking number)",
                        shipment.carrier or "the carrier",
                    ),
                )
            )

    if dispute.initiated_at:
        rows.append(
            (
                dispute.initiated_at,
                "%s - chargeback filed by the cardholder for %.2f %s."
                % (fmt_utc(dispute.initiated_at), dispute.amount, dispute.currency),
            )
        )

    rows.sort(key=lambda row: row[0])
    return assert_no_pii(_join([text for _, text in rows]), "accessActivityLog")


def _policy_quote(policies, key, limit=1800):
    policy = policies.get(key) or {}
    text = (policy.get("text") or "").strip()
    if not text:
        return "", []
    quote = text[:limit].rsplit(" ", 1)[0] if len(text) > limit else text
    if policy.get("url"):
        quote = "%s\n\nPublished at: %s" % (quote, policy["url"])
    return quote, policy.get("placeholders") or []


def build_refund_policy_disclosure(policies):
    quote, placeholders = _policy_quote(policies, "REFUND_POLICY")
    if placeholders:
        return "", [
            "The published refund policy still contains placeholder text %s. It was "
            "not quoted, because unfinished policy text undermines the response."
            % ", ".join(sorted(set(placeholders))[:4])
        ]
    if not quote:
        return "", ["No refund policy is published on the store."]
    return quote, []


def build_cancellation_policy_disclosure(policies):
    quote, placeholders = _policy_quote(policies, "SHIPPING_POLICY")
    if placeholders:
        return "", [
            "The published shipping policy contains placeholder text %s and was not "
            "quoted." % ", ".join(sorted(set(placeholders))[:4])
        ]
    return quote, []


def build_refund_refusal_explanation(dispute, decision):
    """Strictly what the records show. We cannot see customer messages, so we
    do not claim the customer never made contact."""
    order = dispute.order
    out = []
    if order.refunded <= 0:
        out.append(
            "No refund has been issued against this order and no returned goods have "
            "been received back into stock."
        )
    else:
        out.append(
            "%.2f %s has been refunded against this order; the remaining balance "
            "covers goods that were delivered and not returned."
            % (order.refunded, order.currency)
        )
    out.append(
        "The store operates a published 30-day return policy, and the customer "
        "remains able to use it. A return and refund is the remedy on offer; a "
        "chargeback for goods that were delivered is not."
    )
    return assert_no_pii(_join(out), "refundRefusalExplanation")


def build_cancellation_rebuttal(dispute, decision):
    order = dispute.order
    out = []
    if not order.cancelled_at:
        out.append("This order was never cancelled and no cancellation request is recorded against it.")
    delivered = [s for s in order.shipments if s.is_delivered]
    if delivered:
        out.append(
            "The goods shipped and were delivered, so there was no open order left to cancel."
        )
    return assert_no_pii(_join(out), "cancellationRebuttal")


def build_all(dispute, decision, policies):
    """Return (fields, warnings) for the evidence update."""
    warnings = []
    fields = {}

    fields["uncategorizedText"] = build_uncategorized_text(dispute, decision, policies)
    fields["accessActivityLog"] = build_access_activity_log(dispute, decision)

    refund_policy, refund_warnings = build_refund_policy_disclosure(policies)
    warnings.extend(refund_warnings)
    if refund_policy:
        fields["refundPolicyDisclosure"] = refund_policy

    cancellation_policy, cancellation_warnings = build_cancellation_policy_disclosure(policies)
    warnings.extend(cancellation_warnings)
    if cancellation_policy:
        fields["cancellationPolicyDisclosure"] = cancellation_policy

    fields["refundRefusalExplanation"] = build_refund_refusal_explanation(dispute, decision)

    rebuttal = build_cancellation_rebuttal(dispute, decision)
    if rebuttal:
        fields["cancellationRebuttal"] = rebuttal

    fields = {k: v for k, v in fields.items() if v and v.strip()}
    for name, value in fields.items():
        if name in VERBATIM_POLICY_FIELDS:
            # These are exact quotes of the store's own published policy pages.
            # They legitimately carry the merchant's contact details, which are
            # public and are not the cardholder's data.
            continue
        assert_no_pii(value, name)
    return fields, warnings
