"""Render the four evidence attachments the Shopify dispute form asks for.

The form offers four slots: customer communication, shipping documentation,
proof of service, and any other evidence. This builds a document for each slot
that has something real behind it, and refuses to build one for a slot that
does not. An empty slot is a weaker response; a slot filled with a document
that implies something untrue is a false filing, which is worse.

On personal data: these documents go back to Shopify and on to the issuing
bank, both of which already hold the order. So unlike the free-text fields --
which stay free of personal data because Shopify prefills the cardholder's
details itself -- these attachments quote Shopify's own order timeline
verbatim, names and addresses included, because that record is the evidence.
"""
import os
import textwrap

from .model import fmt_day, fmt_utc
from .narrative import is_transit_event

try:
    from PIL import Image, ImageDraw, ImageFont
    HAVE_PIL = True
except ImportError:  # pragma: no cover
    HAVE_PIL = False

WIDTH = 1240
MARGIN = 60
BG = (255, 255, 255)
INK = (28, 28, 30)
MUTED = (110, 110, 118)
RULE = (221, 221, 226)

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\segoeui.ttf",
    r"C:\Windows\Fonts\arial.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]
BOLD_CANDIDATES = [
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


class PackError(RuntimeError):
    pass


def _font(size, bold=False):
    for path in (BOLD_CANDIDATES if bold else FONT_CANDIDATES):
        if os.path.isfile(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def render_document(title, subtitle, sections, out_path):
    """sections: list of (heading, [lines]). Returns out_path."""
    if not HAVE_PIL:
        raise PackError("Pillow is required to render evidence documents.")

    title_font = _font(34, bold=True)
    sub_font = _font(19)
    head_font = _font(22, bold=True)
    body_font = _font(19)

    # Measure first so the page is exactly as tall as the content.
    line_h, head_h, gap = 30, 44, 26
    height = MARGIN + 52 + 30 + gap
    wrapped = []
    for heading, lines in sections:
        block = []
        for line in lines:
            for piece in (textwrap.wrap(line, width=96) or [""]):
                block.append(piece)
        wrapped.append((heading, block))
        height += head_h + len(block) * line_h + gap
    height += MARGIN

    image = Image.new("RGB", (WIDTH, int(height)), BG)
    draw = ImageDraw.Draw(image)

    y = MARGIN
    draw.text((MARGIN, y), title, font=title_font, fill=INK)
    y += 46
    draw.text((MARGIN, y), subtitle, font=sub_font, fill=MUTED)
    y += 34
    draw.line([(MARGIN, y), (WIDTH - MARGIN, y)], fill=RULE, width=2)
    y += gap

    for heading, block in wrapped:
        draw.text((MARGIN, y), heading, font=head_font, fill=INK)
        y += head_h
        for line in block:
            draw.text((MARGIN, y), line, font=body_font, fill=INK)
            y += line_h
        y += gap - 10
        draw.line([(MARGIN, y - 8), (WIDTH - MARGIN, y - 8)], fill=RULE, width=1)
        y += 10

    image.save(out_path, "PNG", optimize=True)
    return out_path


def _order_header(dispute):
    order = dispute.order
    return "Order %s  -  dispute %s  -  %.2f %s  -  prepared %s" % (
        order.name or dispute.order_name,
        dispute.legacy_id,
        dispute.amount,
        dispute.currency,
        fmt_day(__import__("datetime").datetime.now(__import__("datetime").timezone.utc)),
    )


def _sent_to_customer(order):
    """Order-timeline entries that record a message sent to the cardholder."""
    out = []
    for event in order.events or []:
        text = (event.get("message") or "").lower()
        if "email was sent" in text or "sms" in text or "notification" in text:
            out.append(event)
    return out


def build_pack(dispute, policies, out_dir, mailbox_searched=None, inbound_found=0):
    """Return [{slot, path, title, why}] plus [(slot, reason)] for empty slots.

    mailbox_searched / inbound_found describe a support-inbox search that was
    actually run. If no search was run, no claim is made about inbound contact.
    """
    order = dispute.order
    shop = (policies.get("_shop") or {}).get("name") or "the store"
    os.makedirs(out_dir, exist_ok=True)
    built, skipped = [], []
    stem = "dispute-%s" % dispute.legacy_id

    # ---- 1. Customer communication ------------------------------------
    sent = _sent_to_customer(order)
    comms = []
    if sent:
        comms.append(
            ("Messages the store sent to the cardholder", [
                "%s  %s" % (fmt_utc(e["at"]), e["message"]) for e in sent
            ])
        )
    if mailbox_searched is not None:
        comms.append(
            ("Search of the store's support mailbox", [
                "Mailbox searched: %s" % mailbox_searched,
                "Searched for: the cardholder's email address, surname, the order",
                "number, the order confirmation number and the tracking number.",
                "Messages found from the cardholder: %d." % inbound_found,
                "",
                "This records the result of that search and nothing more. It is not",
                "offered as proof that the cardholder did not attempt contact by",
                "another route.",
            ])
        )
    if comms:
        path = os.path.join(out_dir, "%s-customer-communication.png" % stem)
        render_document(
            "Customer communication",
            _order_header(dispute),
            comms,
            path,
        )
        built.append({
            "slot": "Customer communication",
            "path": path,
            "title": "Customer communication",
            "why": "store-to-cardholder notifications from the order timeline"
                   + (", plus the support-mailbox search" if mailbox_searched else ""),
        })
    else:
        skipped.append((
            "Customer communication",
            "No message to or from the cardholder is recorded. Nothing can be "
            "attached here without implying a conversation that did not happen.",
        ))

    # ---- 2. Shipping documentation ------------------------------------
    shipments = [s for s in order.shipments if s.has_tracking or s.is_delivered]
    if shipments:
        lines = []
        for shipment in shipments:
            lines.append("Tracking number: %s" % (shipment.tracking or "(none recorded)"))
            lines.append("Carrier: %s" % (shipment.carrier or "not named by the fulfilment partner"))
            if shipment.source == "supplier":
                lines.append("Record held by: %s" % (shipment.supplier_reference or "fulfilment partner"))
            if shipment.shipped_at:
                lines.append("Shipped: %s" % fmt_utc(shipment.shipped_at))
            if shipment.delivered_at:
                lines.append("Delivered: %s" % fmt_utc(shipment.delivered_at))
            if shipment.tracking_url:
                lines.append("Tracking can be checked at: %s" % shipment.tracking_url)
            lines.append("")
        path = os.path.join(out_dir, "%s-shipping-documentation.png" % stem)
        render_document("Shipping documentation", _order_header(dispute),
                        [("Shipments on this order", lines)], path)
        built.append({
            "slot": "Shipping documentation",
            "path": path,
            "title": "Shipping documentation",
            "why": "tracking and carrier detail for every shipment on the order",
        })
        for shipment in shipments:
            for extra in shipment.evidence_files or []:
                if os.path.isfile(extra):
                    built.append({
                        "slot": "Shipping documentation",
                        "path": extra,
                        "title": os.path.basename(extra),
                        "why": "fulfilment partner's own delivery record",
                    })
    else:
        skipped.append((
            "Shipping documentation",
            "No tracking or delivery record exists for this order.",
        ))

    # ---- 3. Proof of service ------------------------------------------
    delivered = [s for s in order.shipments if s.is_delivered]
    if delivered:
        # Scope: purchase, payment, and the parcel's movement. Internal
        # fulfilment workflow notes are a different subject and are left to the
        # full packet, where a human reads them. The section is titled for what
        # it actually contains so nothing is implied by omission.
        anchors = []
        for event in order.events or []:
            text = (event.get("message") or "").lower()
            if "placed this order" in text or "was captured" in text:
                anchors.append("%s  %s" % (fmt_utc(event["at"]), event["message"]))

        lines = list(anchors)
        if lines:
            lines.append("")
        for shipment in delivered:
            lines.append("Tracking %s%s:" % (
                shipment.tracking or "(none)",
                " via %s" % shipment.carrier if shipment.carrier else "",
            ))
            for event in shipment.events:
                if not (event.get("at") and event.get("message")):
                    continue
                if shipment.source == "supplier" and not is_transit_event(event["message"]):
                    continue  # partner bookkeeping, not the parcel moving
                lines.append("    %s  %s%s" % (
                    fmt_utc(event["at"]),
                    event["message"],
                    "  (%s)" % event["location"] if event.get("location") else "",
                ))
            lines.append("")
        path = os.path.join(out_dir, "%s-proof-of-service.png" % stem)
        render_document(
            "Proof of service",
            _order_header(dispute),
            [("Purchase, payment and delivery of this order (%s)" % shop, lines)],
            path,
        )
        built.append({
            "slot": "Proof of service",
            "path": path,
            "title": "Proof of service",
            "why": "the order timeline and the carrier or partner delivery scans",
        })
    else:
        skipped.append((
            "Proof of service",
            "Nothing on this order is recorded as delivered, so there is no "
            "service to evidence.",
        ))

    # ---- 4. Any other evidence ----------------------------------------
    other = []
    item_lines = []
    for item in order.line_items:
        item_lines.append("%d x %s%s  -  %.2f %s" % (
            item["quantity"], item["title"],
            " (%s)" % item["variant"] if item["variant"] else "",
            item.get("line_total") or 0.0, order.currency,
        ))
    if item_lines:
        other.append(("What was ordered", item_lines))
    summary = [
        "Order placed: %s" % fmt_utc(order.created_at),
        "Order confirmation number: %s" % (order.confirmation_number or "-"),
        "Order total: %.2f %s" % (order.total, order.currency),
        "Amount refunded to date: %.2f %s" % (order.refunded, order.currency),
        "Payment attempts: %d" % order.payment_attempts,
        "Platform fraud assessment: %s (%s risk)" % (
            order.risk_recommendation or "not recorded",
            (order.risk_level or "unknown").lower()),
    ]
    other.append(("Order record", summary))
    refund = policies.get("REFUND_POLICY") or {}
    if refund.get("text") and not refund.get("placeholders"):
        other.append(("Published refund policy", [refund["text"][:1200]]))
    if other:
        path = os.path.join(out_dir, "%s-other-evidence.png" % stem)
        render_document("Supporting evidence", _order_header(dispute), other, path)
        built.append({
            "slot": "Any other evidence",
            "path": path,
            "title": "Supporting evidence",
            "why": "order record, items, and the published refund policy",
        })

    return built, skipped
