"""Typed containers for the facts a dispute response is built from.

Every string that reaches Shopify must be traceable to a Fact collected here.
Nothing in this module invents or infers anything.
"""
import datetime as _dt
from dataclasses import dataclass, field


def parse_ts(value):
    if not value:
        return None
    text = str(value).replace("Z", "+00:00")
    try:
        stamp = _dt.datetime.fromisoformat(text)
    except ValueError:
        try:
            return _dt.datetime.strptime(text[:10], "%Y-%m-%d").replace(
                tzinfo=_dt.timezone.utc
            )
        except ValueError:
            return None
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=_dt.timezone.utc)
    return stamp


def fmt_utc(stamp):
    """Human date+time, always labelled UTC so a bank reviewer can align it."""
    if not stamp:
        return ""
    return stamp.astimezone(_dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def fmt_day(stamp):
    if not stamp:
        return ""
    return stamp.astimezone(_dt.timezone.utc).strftime("%B %d, %Y").replace(" 0", " ")


@dataclass
class Shipment:
    """One parcel. `source` records who vouches for the delivery."""

    carrier: str = ""
    tracking: str = ""
    tracking_url: str = ""
    status: str = ""
    shipped_at: object = None
    delivered_at: object = None
    last_event: str = ""
    last_event_location: str = ""
    events: list = field(default_factory=list)
    source: str = "shopify"          # shopify | supplier
    supplier_reference: str = ""
    evidence_files: list = field(default_factory=list)

    @property
    def is_delivered(self):
        return bool(self.delivered_at) or self.status.upper() == "DELIVERED"

    @property
    def has_tracking(self):
        return bool(self.tracking)


@dataclass
class OrderFacts:
    gid: str = ""
    name: str = ""
    legacy_id: str = ""
    created_at: object = None
    confirmation_number: str = ""
    cancelled_at: object = None
    financial_status: str = ""
    fulfillment_status: str = ""
    source_name: str = ""
    total: float = 0.0
    refunded: float = 0.0
    currency: str = "USD"
    shipping_line: str = ""
    line_items: list = field(default_factory=list)
    shipments: list = field(default_factory=list)
    payment_attempts: int = 0
    gateway: str = ""
    avs_result: str = ""
    cvv_result: str = ""
    card_company: str = ""
    wallet: str = ""
    risk_recommendation: str = ""
    risk_level: str = ""
    risk_facts: list = field(default_factory=list)
    ip_location: str = ""
    ip_distance_miles: object = None
    pii_blocked: bool = False
    unfulfilled_value: float = 0.0
    events: list = field(default_factory=list)

    @property
    def delivered_shipments(self):
        return [s for s in self.shipments if s.is_delivered]

    @property
    def admin_url(self):
        return self._admin_url

    _admin_url: str = ""


@dataclass
class EvidenceState:
    """What Shopify has already prefilled on the dispute evidence record."""

    gid: str = ""
    submitted: bool = False
    customer_first_name: str = ""
    customer_last_name: str = ""
    customer_email: str = ""
    customer_ip: str = ""
    product_description: str = ""
    shipping_address: dict = field(default_factory=dict)
    billing_address: dict = field(default_factory=dict)
    fulfillments: list = field(default_factory=list)
    existing_text: dict = field(default_factory=dict)
    file_uploads: list = field(default_factory=list)
    readable: bool = True
    read_error: str = ""


@dataclass
class Dispute:
    gid: str = ""
    legacy_id: str = ""
    amount: float = 0.0
    currency: str = "USD"
    reason: str = ""
    network_reason_code: str = ""
    status: str = ""
    dispute_type: str = ""
    initiated_at: object = None
    evidence_due_by: object = None
    evidence_sent_on: object = None
    finalized_on: object = None
    order_gid: str = ""
    order_name: str = ""
    order: OrderFacts = None
    evidence: EvidenceState = None

    @property
    def days_left(self):
        if not self.evidence_due_by:
            return None
        now = _dt.datetime.now(_dt.timezone.utc)
        return (self.evidence_due_by - now).days

    @property
    def is_open(self):
        return self.status == "NEEDS_RESPONSE"

    @property
    def admin_url(self):
        return self._admin_url

    _admin_url: str = ""
