"""Read disputes, orders and policies from Shopify.

Design note: this app is not approved for protected customer data, so no
customer PII is requested from the Order. Shopify prefills the customer name,
email and addresses on the dispute evidence record itself, and those prefilled
values are left exactly as Shopify set them.
"""
import re

from .model import Dispute, EvidenceState, OrderFacts, Shipment, parse_ts
from .shopify import ProtectedDataBlocked, ScopeMissing

DISPUTES_QUERY = """
query Disputes($first: Int!, $after: String) {
  shopifyPaymentsAccount {
    disputes(first: $first, after: $after, reverse: true) {
      pageInfo { hasNextPage endCursor }
      edges { node {
        id legacyResourceId status type evidenceDueBy evidenceSentOn
        initiatedAt finalizedOn
        amount { amount currencyCode }
        reasonDetails { reason networkReasonCode }
        order { id name }
      } }
    }
  }
}
"""

EVIDENCE_QUERY = """
query Evidence($id: ID!) {
  dispute(id: $id) {
    id
    disputeEvidence {
      id submitted
      customerFirstName customerLastName customerEmailAddress customerPurchaseIp
      productDescription
      accessActivityLog cancellationPolicyDisclosure cancellationRebuttal
      refundPolicyDisclosure refundRefusalExplanation uncategorizedText
      shippingAddress { address1 address2 city provinceCode zip countryCodeV2 }
      billingAddress  { address1 address2 city provinceCode zip countryCodeV2 }
      fulfillments { shippingCarrier shippingTrackingNumber }
      disputeFileUploads { id fileType fileSize originalFileName disputeEvidenceType }
    }
  }
}
"""

ORDER_QUERY = """
query OrderFacts($id: ID!) {
  order(id: $id) {
    id name createdAt processedAt confirmationNumber cancelledAt
    displayFinancialStatus displayFulfillmentStatus sourceName
    totalPriceSet { shopMoney { amount currencyCode } }
    totalRefundedSet { shopMoney { amount } }
    shippingLine { title }
    lineItems(first: 50) {
      nodes { title quantity sku variantTitle unfulfilledQuantity
              discountedTotalSet { shopMoney { amount } }
              originalUnitPriceSet { shopMoney { amount } }
              product { handle onlineStoreUrl } }
    }
    fulfillments(first: 25) {
      id status displayStatus createdAt deliveredAt inTransitAt estimatedDeliveryAt
      trackingInfo { company number url }
      events(first: 50) { nodes { status happenedAt message province country } }
    }
    transactions(first: 25) {
      kind status gateway processedAt
      amountSet { shopMoney { amount } }
      paymentDetails {
        ... on CardPaymentDetails { avsResultCode cvvResultCode company wallet }
      }
    }
    risk {
      recommendation
      assessments { riskLevel facts { description sentiment } }
    }
    events(first: 60, sortKey: CREATED_AT) {
      nodes { __typename createdAt ... on BasicEvent { message } }
    }
  }
}
"""

POLICY_QUERY = """
{ shop { name contactEmail url shopPolicies { type title url body } } }
"""


def _money(block, key="shopMoney"):
    try:
        return float(((block or {}).get(key) or {}).get("amount") or 0.0)
    except (TypeError, ValueError):
        return 0.0


def _legacy(gid):
    return (gid or "").rsplit("/", 1)[-1]


def list_disputes(client, limit=100):
    """Every dispute on the Shopify Payments account, newest first."""
    out = []
    cursor = None
    while len(out) < limit:
        data, _ = client.execute(
            DISPUTES_QUERY, {"first": min(50, limit - len(out)), "after": cursor}
        )
        account = (data or {}).get("shopifyPaymentsAccount") or {}
        block = account.get("disputes") or {}
        for edge in block.get("edges") or []:
            node = edge["node"]
            reason = node.get("reasonDetails") or {}
            order = node.get("order") or {}
            money = node.get("amount") or {}
            dispute = Dispute(
                gid=node["id"],
                legacy_id=str(node.get("legacyResourceId") or _legacy(node["id"])),
                amount=float(money.get("amount") or 0.0),
                currency=money.get("currencyCode") or "USD",
                reason=reason.get("reason") or "",
                network_reason_code=reason.get("networkReasonCode") or "",
                status=node.get("status") or "",
                dispute_type=node.get("type") or "",
                initiated_at=parse_ts(node.get("initiatedAt")),
                evidence_due_by=parse_ts(node.get("evidenceDueBy")),
                evidence_sent_on=parse_ts(node.get("evidenceSentOn")),
                finalized_on=parse_ts(node.get("finalizedOn")),
                order_gid=order.get("id") or "",
                order_name=order.get("name") or "",
            )
            dispute._admin_url = (
                "https://admin.shopify.com/store/%s/payments/disputes/%s"
                % (client.cfg["shop"].split(".")[0], dispute.legacy_id)
            )
            out.append(dispute)
        info = block.get("pageInfo") or {}
        if not info.get("hasNextPage"):
            break
        cursor = info.get("endCursor")
    return out


def fetch_evidence(client, dispute):
    """Read Shopify's prefilled evidence record. Degrades if the scope is absent."""
    state = EvidenceState()
    try:
        data, _ = client.execute(EVIDENCE_QUERY, {"id": dispute.gid})
    except ScopeMissing as exc:
        state.readable = False
        state.read_error = "Access scope %s is not granted to this app." % (
            exc.scope or "read_shopify_payments_dispute_evidences"
        )
        dispute.evidence = state
        return state

    node = ((data or {}).get("dispute") or {}).get("disputeEvidence") or {}
    if not node:
        state.readable = False
        state.read_error = "Shopify returned no evidence record for this dispute."
        dispute.evidence = state
        return state

    state.gid = node.get("id") or ""
    state.submitted = bool(node.get("submitted"))
    state.customer_first_name = node.get("customerFirstName") or ""
    state.customer_last_name = node.get("customerLastName") or ""
    state.customer_email = node.get("customerEmailAddress") or ""
    state.customer_ip = node.get("customerPurchaseIp") or ""
    state.product_description = node.get("productDescription") or ""
    state.shipping_address = node.get("shippingAddress") or {}
    state.billing_address = node.get("billingAddress") or {}
    state.fulfillments = node.get("fulfillments") or []
    state.file_uploads = node.get("disputeFileUploads") or []
    state.existing_text = {
        key: node.get(key) or ""
        for key in (
            "accessActivityLog",
            "cancellationPolicyDisclosure",
            "cancellationRebuttal",
            "refundPolicyDisclosure",
            "refundRefusalExplanation",
            "uncategorizedText",
        )
    }
    dispute.evidence = state
    return state


def _shipments_from_order(node):
    shipments = []
    epoch = parse_ts("1970-01-01T00:00:00Z")
    for ful in node.get("fulfillments") or []:
        info = (ful.get("trackingInfo") or [{}])[0]
        events = []
        for raw in (ful.get("events") or {}).get("nodes") or []:
            where = [raw.get("province"), raw.get("country")]
            events.append(
                {
                    "status": raw.get("status") or "",
                    "at": parse_ts(raw.get("happenedAt")),
                    "message": raw.get("message") or "",
                    "location": ", ".join(p for p in where if p),
                }
            )
        events.sort(key=lambda e: e["at"] or epoch)
        delivered = parse_ts(ful.get("deliveredAt"))
        if not delivered:
            for event in events:
                if event["status"] == "DELIVERED":
                    delivered = event["at"]
        last = events[-1] if events else {}
        shipments.append(
            Shipment(
                carrier=info.get("company") or "",
                tracking=info.get("number") or "",
                tracking_url=info.get("url") or "",
                status=ful.get("displayStatus") or ful.get("status") or "",
                shipped_at=parse_ts(ful.get("createdAt")),
                delivered_at=delivered,
                last_event=last.get("message", ""),
                last_event_location=last.get("location", ""),
                events=events,
                source="shopify",
            )
        )
    return shipments


def fetch_order(client, dispute):
    """Order facts, excluding every protected-customer-data field."""
    facts = OrderFacts()
    if not dispute.order_gid:
        dispute.order = facts
        return facts
    try:
        data, _ = client.execute(ORDER_QUERY, {"id": dispute.order_gid})
    except ProtectedDataBlocked:
        facts.pii_blocked = True
        facts.name = dispute.order_name
        dispute.order = facts
        return facts

    node = (data or {}).get("order") or {}
    if not node:
        dispute.order = facts
        return facts

    facts.gid = node.get("id") or ""
    facts.legacy_id = _legacy(facts.gid)
    facts.name = node.get("name") or dispute.order_name
    facts.created_at = parse_ts(node.get("processedAt") or node.get("createdAt"))
    facts.confirmation_number = node.get("confirmationNumber") or ""
    facts.cancelled_at = parse_ts(node.get("cancelledAt"))
    facts.financial_status = node.get("displayFinancialStatus") or ""
    facts.fulfillment_status = node.get("displayFulfillmentStatus") or ""
    facts.source_name = node.get("sourceName") or ""
    facts.total = _money(node.get("totalPriceSet"))
    facts.currency = (
        ((node.get("totalPriceSet") or {}).get("shopMoney") or {}).get("currencyCode")
        or "USD"
    )
    facts.refunded = _money(node.get("totalRefundedSet"))
    facts.shipping_line = (node.get("shippingLine") or {}).get("title") or ""
    facts.line_items = [
        {
            "title": item.get("title") or "",
            "quantity": item.get("quantity") or 0,
            "variant": item.get("variantTitle") or "",
            "sku": item.get("sku") or "",
            "url": (item.get("product") or {}).get("onlineStoreUrl") or "",
            "unfulfilled_quantity": item.get("unfulfilledQuantity") or 0,
            "line_total": _money(item.get("discountedTotalSet")),
            "unit_price": _money(item.get("originalUnitPriceSet")),
        }
        for item in ((node.get("lineItems") or {}).get("nodes") or [])
    ]
    facts.shipments = _shipments_from_order(node)

    # Value of goods that were never shipped. When a dispute is for roughly
    # this amount, the cardholder is disputing what they never received, and
    # no amount of delivery proof on the rest of the order answers that.
    unfulfilled = 0.0
    for item in facts.line_items:
        qty = item.get("quantity") or 0
        pending = item.get("unfulfilled_quantity") or 0
        if pending and qty:
            unit = (item.get("line_total") or 0.0) / qty
            unfulfilled += unit * pending
    facts.unfulfilled_value = round(unfulfilled, 2)

    transactions = node.get("transactions") or []
    facts.payment_attempts = len(
        [t for t in transactions if t.get("kind") in ("SALE", "AUTHORIZATION")]
    )
    for txn in transactions:
        facts.gateway = facts.gateway or (txn.get("gateway") or "")
        details = txn.get("paymentDetails") or {}
        facts.avs_result = facts.avs_result or (details.get("avsResultCode") or "")
        facts.cvv_result = facts.cvv_result or (details.get("cvvResultCode") or "")
        facts.card_company = facts.card_company or (details.get("company") or "")
        facts.wallet = facts.wallet or (details.get("wallet") or "")

    risk = node.get("risk") or {}
    facts.risk_recommendation = risk.get("recommendation") or ""
    assessments = risk.get("assessments") or []
    if assessments:
        facts.risk_level = assessments[0].get("riskLevel") or ""
    for assessment in assessments:
        for fact in assessment.get("facts") or []:
            description = fact.get("description") or ""
            facts.risk_facts.append(
                {"text": description, "sentiment": fact.get("sentiment") or ""}
            )
            match = re.search(
                r"Location of IP address used to place the order is (.+?)\.?$",
                description,
            )
            if match:
                facts.ip_location = match.group(1).strip()
            match = re.search(r"Shipping address is ([\d.]+) miles from", description)
            if match:
                try:
                    facts.ip_distance_miles = float(match.group(1))
                except ValueError:
                    pass

    import re as _re
    for ev in ((node.get("events") or {}).get("nodes") or []):
        message = _re.sub(r"<[^>]+>", "", ev.get("message") or "").strip()
        if message:
            facts.events.append({"at": parse_ts(ev.get("createdAt")), "message": message})

    facts._admin_url = "https://admin.shopify.com/store/%s/orders/%s" % (
        client.cfg["shop"].split(".")[0],
        facts.legacy_id,
    )
    dispute.order = facts
    return facts


def _strip_html(html):
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html or "", flags=re.S | re.I)
    text = re.sub(r"<br\s*/?>|</p>|</li>", "\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = text.replace("&nbsp;", " ").replace("&amp;", "&")
    text = re.sub(r"[ \t]+", " ", text)
    return re.sub(r"\n\s*\n+", "\n", text).strip()


PLACEHOLDER_RE = re.compile(r"\$?\[[^\]]{1,40}\]|\{\{[^}]+\}\}|\bTBD\b|\bXXX+\b")


def fetch_policies(client):
    """Return {type: {title, url, text, placeholders}} for the store policies."""
    data, _ = client.execute(POLICY_QUERY)
    shop = (data or {}).get("shop") or {}
    policies = {}
    for policy in shop.get("shopPolicies") or []:
        text = _strip_html(policy.get("body"))
        policies[policy.get("type")] = {
            "title": policy.get("title") or "",
            "url": policy.get("url") or "",
            "text": text,
            "placeholders": PLACEHOLDER_RE.findall(text),
        }
    policies["_shop"] = {
        "name": shop.get("name") or "",
        "contact_email": shop.get("contactEmail") or "",
        "url": shop.get("url") or "",
    }
    return policies
