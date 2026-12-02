"""Decide whether a chargeback should be contested, conceded, or escalated.

Fighting a chargeback you cannot evidence is not free: it costs the dispute fee
either way, it delays the refund the cardholder is owed, and a pattern of
losing representments is visible to the acquirer. So the default is not
"always fight" -- it is "fight what the records support".

Every decision carries the signals that produced it, so a human can audit it.
"""
from dataclasses import dataclass, field

CONTEST = "CONTEST"
ACCEPT = "ACCEPT"
REVIEW = "REVIEW"
SKIP = "SKIP"

# Reasons where delivery proof is the centre of the case.
DELIVERY_REASONS = {"PRODUCT_NOT_RECEIVED", "FRAUDULENT", "UNRECOGNIZED", "GENERAL"}
# Reasons where the customer admits receipt and argues about the goods.
QUALITY_REASONS = {"PRODUCT_UNACCEPTABLE", "SUBSCRIPTION_CANCELED", "CREDIT_NOT_PROCESSED"}


@dataclass
class Signal:
    name: str
    points: int
    detail: str


@dataclass
class Decision:
    action: str = REVIEW
    score: int = 0
    confidence: str = "low"
    headline: str = ""
    signals: list = field(default_factory=list)
    blockers: list = field(default_factory=list)
    best_shipment: object = None

    def add(self, name, points, detail):
        self.signals.append(Signal(name, points, detail))
        self.score += points

    @property
    def positives(self):
        return [s for s in self.signals if s.points > 0]

    @property
    def negatives(self):
        return [s for s in self.signals if s.points < 0]


def _best_shipment(order):
    """The shipment that carries the strongest proof, preferring carrier events."""
    if not order or not order.shipments:
        return None
    def rank(shipment):
        if shipment.is_delivered and shipment.source == "shopify" and shipment.events:
            return 4
        if shipment.is_delivered and shipment.source == "shopify":
            return 3
        if shipment.is_delivered and shipment.source == "supplier":
            return 2
        if shipment.has_tracking:
            return 1
        return 0
    return max(order.shipments, key=rank)


def classify(dispute):
    """Return a Decision for one dispute."""
    decision = Decision()
    order = dispute.order
    evidence = dispute.evidence

    # --- states where nothing should be written at all --------------------
    if dispute.status != "NEEDS_RESPONSE":
        decision.action = SKIP
        decision.headline = "Dispute is %s, not awaiting a response." % dispute.status
        return decision
    if evidence is not None and evidence.submitted:
        decision.action = SKIP
        decision.headline = "Evidence was already submitted for this dispute."
        return decision
    days = dispute.days_left
    if days is not None and days < 0:
        decision.action = SKIP
        decision.headline = "The evidence deadline passed %d day(s) ago." % abs(days)
        return decision

    if order is None or (not order.gid and not order.pii_blocked):
        decision.action = REVIEW
        decision.headline = "Order could not be read; a human has to assemble this one."
        decision.blockers.append("order not readable through the API")
        return decision

    shipment = _best_shipment(order)
    decision.best_shipment = shipment

    # --- hard rules that override any score -------------------------------
    if order.cancelled_at:
        decision.action = ACCEPT
        decision.headline = "The order was cancelled; there is nothing to defend."
        decision.add("order_cancelled", -100, "Order cancelled on %s." % order.cancelled_at)
        return decision

    # The disputed amount, not the order total, is what has to be defended.
    # Shopify's API does not say which lines a dispute covers, but when the
    # amount lines up with goods that were never shipped, the answer is plain:
    # the cardholder is disputing what they never got. Delivery proof for the
    # rest of the order does not touch that, and arguing it would put a false
    # claim in front of a bank.
    unfulfilled = getattr(order, "unfulfilled_value", 0.0) or 0.0

    # An order shipped entirely by the fulfilment partner often has no Shopify
    # fulfillment at all, so every line reads as unfulfilled. That is a
    # bookkeeping gap, not an undelivered parcel: when the partner's validated
    # record shows the order delivered and Shopify holds no fulfillment of its
    # own, the partner's record covers the order. Where Shopify does hold
    # fulfillments, the unfulfilled lines are real and the partner record only
    # speaks for the parcel it names.
    supplier_delivered = any(
        s.is_delivered and s.source == "supplier" for s in order.shipments
    )
    shopify_shipped = any(s.source == "shopify" for s in order.shipments)
    if unfulfilled > 0 and supplier_delivered and not shopify_shipped:
        decision.add(
            "supplier_covers_unfulfilled",
            0,
            "Shopify holds no fulfillment for this order, but the partner's record "
            "shows it delivered; the unfulfilled flag is a bookkeeping gap.",
        )
        unfulfilled = 0.0

    if unfulfilled > 0 and dispute.amount > 0:
        tolerance = max(2.00, dispute.amount * 0.05)
        if abs(unfulfilled - dispute.amount) <= tolerance:
            decision.action = ACCEPT
            decision.headline = (
                "The disputed %.2f %s matches %.2f %s of goods on this order that "
                "were never shipped. This is a claim for undelivered items."
                % (dispute.amount, dispute.currency, unfulfilled, order.currency)
            )
            decision.add(
                "dispute_matches_unshipped_goods",
                -100,
                "%.2f %s of this order is still unfulfilled, within %.2f of the "
                "disputed amount." % (unfulfilled, order.currency, tolerance),
            )
            return decision
        decision.add(
            "order_partly_unshipped",
            -15,
            "%.2f %s of this order was never shipped, against a %.2f %s dispute."
            % (unfulfilled, order.currency, dispute.amount, dispute.currency),
        )

    if order.refunded >= dispute.amount > 0:
        decision.action = ACCEPT
        decision.headline = (
            "%.2f %s was already refunded against a %.2f %s dispute."
            % (order.refunded, order.currency, dispute.amount, dispute.currency)
        )
        decision.add("already_refunded", -100, "Refunds already cover the disputed amount.")
        return decision

    # --- delivery evidence -------------------------------------------------
    delivered_before_dispute = False
    if shipment and shipment.is_delivered:
        if shipment.source == "shopify" and shipment.events:
            decision.add(
                "carrier_delivery_confirmed",
                55,
                "%s recorded delivery on %s with %d scan events."
                % (
                    shipment.carrier or "The carrier",
                    shipment.delivered_at,
                    len(shipment.events),
                ),
            )
        elif shipment.source == "shopify":
            decision.add(
                "delivery_confirmed",
                40,
                "Shopify shows the shipment delivered on %s." % shipment.delivered_at,
            )
        else:
            decision.add(
                "supplier_delivery_confirmed",
                32,
                "%s records delivery on %s. Carrier scans are not in Shopify, so the "
                "supplier record and its screenshot carry this case."
                % (shipment.supplier_reference or "The supplier", shipment.delivered_at),
            )
        if dispute.initiated_at and shipment.delivered_at:
            if shipment.delivered_at < dispute.initiated_at:
                delivered_before_dispute = True
                decision.add(
                    "delivered_before_dispute",
                    10,
                    "Delivery predates the chargeback, so the goods were in hand when "
                    "the cardholder filed.",
                )
    elif shipment and shipment.has_tracking:
        decision.add(
            "tracking_only",
            8,
            "A tracking number exists (%s / %s) but no delivery scan has been recorded."
            % (shipment.carrier or "carrier", shipment.tracking),
        )
    else:
        decision.add(
            "no_shipment",
            -45,
            "No fulfillment or tracking of any kind is attached to this order.",
        )

    unshipped = [s for s in (order.shipments or []) if not s.is_delivered]
    if unshipped and shipment and shipment.is_delivered:
        decision.add(
            "partial_delivery",
            -8,
            "%d of %d shipments have no delivery confirmation."
            % (len(unshipped), len(order.shipments)),
        )

    # --- cardholder-identity signals --------------------------------------
    if order.ip_distance_miles is not None:
        if order.ip_distance_miles <= 50:
            decision.add(
                "ip_near_shipping",
                15,
                "The order was placed from an IP %.0f miles from the delivery address."
                % order.ip_distance_miles,
            )
        elif order.ip_distance_miles >= 200:
            decision.add(
                "ip_far_from_shipping",
                -10,
                "The order was placed from an IP %.0f miles from the delivery address."
                % order.ip_distance_miles,
            )
    if order.payment_attempts == 1:
        decision.add("single_payment_attempt", 5, "There was a single payment attempt.")
    elif order.payment_attempts > 3:
        decision.add(
            "many_payment_attempts",
            -10,
            "There were %d payment attempts on this order." % order.payment_attempts,
        )
    if order.risk_recommendation == "ACCEPT":
        decision.add(
            "low_fraud_risk",
            8,
            "Shopify's fraud analysis recommended accepting this order (%s risk)."
            % (order.risk_level or "low").lower(),
        )
    elif order.risk_recommendation == "CANCEL":
        decision.add(
            "high_fraud_risk",
            -25,
            "Shopify's fraud analysis flagged this order as high risk.",
        )
    if order.avs_result in ("Y", "X", "D", "M"):
        decision.add("avs_match", 10, "The billing address matched the card (AVS %s)." % order.avs_result)
    if order.cvv_result in ("M", "Y"):
        decision.add("cvv_match", 8, "The card security code matched (CVV %s)." % order.cvv_result)

    if order.refunded > 0:
        decision.add(
            "partial_refund",
            -12,
            "%.2f %s has already been refunded on this order."
            % (order.refunded, order.currency),
        )

    # --- reason-specific weighting ----------------------------------------
    if dispute.reason in QUALITY_REASONS and shipment and shipment.is_delivered:
        decision.add(
            "receipt_not_in_question",
            10,
            "The dispute reason concedes receipt; the delivery record still anchors it.",
        )
    if dispute.reason == "DUPLICATE":
        decision.blockers.append(
            "DUPLICATE disputes need the other order's details; add them by hand."
        )
    if dispute.reason == "CREDIT_NOT_PROCESSED" and order.refunded <= 0:
        decision.add(
            "no_credit_owed",
            12,
            "No refund has been issued and no return has been received.",
        )

    # --- evidence record reachable? ---------------------------------------
    if evidence is not None and not evidence.readable:
        decision.blockers.append(evidence.read_error or "evidence record unreadable")

    # --- resolve -----------------------------------------------------------
    score = decision.score
    has_delivery = bool(shipment and shipment.is_delivered)

    if not has_delivery and dispute.reason in DELIVERY_REASONS:
        decision.action = ACCEPT
        decision.headline = (
            "No delivery can be evidenced and the cardholder says the goods never "
            "arrived. Conceding costs the fee; contesting costs the fee and loses."
        )
    elif score >= 60:
        decision.action = CONTEST
        decision.confidence = "high" if score >= 80 else "medium"
        decision.headline = "Delivery is documented and the order signals are clean."
    elif score >= 32:
        decision.action = CONTEST
        decision.confidence = "low"
        decision.headline = (
            "There is a real case, but it rests on records a reviewer should see first."
        )
    else:
        decision.action = ACCEPT
        decision.headline = "The records do not support a representment."

    if decision.blockers and decision.action == CONTEST:
        decision.action = REVIEW
        decision.headline = "Case is arguable but something needs a human: %s" % (
            "; ".join(decision.blockers)
        )

    if days is not None and days <= 1 and decision.action == CONTEST:
        decision.headline += " Deadline is %d day(s) away." % days

    return decision
