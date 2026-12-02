"""Offline tests. No network, no credentials.

    python tests/test_pipeline.py

These cover the parts that decide whether money is defended or conceded, and
the two guards that keep false or private statements out of a bank filing.
"""
import datetime as _dt
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cbauto import classify, evidence, narrative, supplier
from cbauto.model import Dispute, EvidenceState, OrderFacts, Shipment

UTC = _dt.timezone.utc


def ts(text):
    return _dt.datetime.fromisoformat(text).replace(tzinfo=UTC)


def make_dispute(reason="PRODUCT_NOT_RECEIVED", amount=49.95, days_left=5, **order_kw):
    now = _dt.datetime.now(UTC)
    order = OrderFacts(
        gid="gid://shopify/Order/1",
        name="#1227",
        created_at=now - _dt.timedelta(days=40),
        confirmation_number="Y58NEVZPY",
        financial_status="PAID",
        total=order_kw.pop("total", 49.95),
        refunded=order_kw.pop("refunded", 0.0),
        currency="USD",
        payment_attempts=order_kw.pop("payment_attempts", 1),
        risk_recommendation=order_kw.pop("risk_recommendation", "ACCEPT"),
        risk_level="LOW",
        **order_kw
    )
    dispute = Dispute(
        gid="gid://shopify/ShopifyPaymentsDispute/1",
        legacy_id="1",
        amount=amount,
        currency="USD",
        reason=reason,
        status="NEEDS_RESPONSE",
        initiated_at=now - _dt.timedelta(days=4),
        evidence_due_by=now + _dt.timedelta(days=days_left),
        order_name="#1227",
        order=order,
    )
    dispute.evidence = EvidenceState(gid="gid://shopify/ShopifyPaymentsDisputeEvidence/1")
    return dispute


def delivered_shipment(source="shopify", with_events=True):
    now = _dt.datetime.now(UTC)
    events = []
    if with_events:
        events = [
            {"status": "IN_TRANSIT", "at": now - _dt.timedelta(days=22),
             "message": "USPS in possession of item", "location": "TX, US"},
            {"status": "DELIVERED", "at": now - _dt.timedelta(days=20),
             "message": "Delivered, In/At Mailbox", "location": "TX, US"},
        ]
    return Shipment(
        carrier="USPS",
        tracking="9361289739069320908033",
        status="DELIVERED",
        shipped_at=now - _dt.timedelta(days=25),
        delivered_at=now - _dt.timedelta(days=20),
        last_event="Delivered, In/At Mailbox",
        last_event_location="TX, US",
        events=events,
        source=source,
    )


class DecisionRules(unittest.TestCase):
    def test_carrier_delivery_is_contested(self):
        dispute = make_dispute(ip_distance_miles=4.0)
        dispute.order.shipments = [delivered_shipment()]
        decision = classify.classify(dispute)
        self.assertEqual(decision.action, classify.CONTEST)
        self.assertEqual(decision.confidence, "high")

    def test_no_shipment_is_conceded_not_fought(self):
        dispute = make_dispute()
        dispute.order.shipments = []
        decision = classify.classify(dispute)
        self.assertEqual(decision.action, classify.ACCEPT)

    def test_supplier_only_delivery_still_contests(self):
        dispute = make_dispute(ip_distance_miles=10.0)
        dispute.order.shipments = [delivered_shipment(source="supplier")]
        decision = classify.classify(dispute)
        self.assertEqual(decision.action, classify.CONTEST)

    def test_full_refund_is_never_contested(self):
        dispute = make_dispute(amount=49.95, refunded=49.95)
        dispute.order.shipments = [delivered_shipment()]
        decision = classify.classify(dispute)
        self.assertEqual(decision.action, classify.ACCEPT)

    def test_cancelled_order_is_never_contested(self):
        dispute = make_dispute()
        dispute.order.cancelled_at = ts("2026-10-01T00:00:00")
        dispute.order.shipments = [delivered_shipment()]
        decision = classify.classify(dispute)
        self.assertEqual(decision.action, classify.ACCEPT)

    def test_already_submitted_is_skipped(self):
        dispute = make_dispute()
        dispute.evidence.submitted = True
        decision = classify.classify(dispute)
        self.assertEqual(decision.action, classify.SKIP)

    def test_expired_deadline_is_skipped(self):
        dispute = make_dispute(days_left=-1)
        dispute.order.shipments = [delivered_shipment()]
        decision = classify.classify(dispute)
        self.assertEqual(decision.action, classify.SKIP)

    def test_closed_dispute_is_skipped(self):
        dispute = make_dispute()
        dispute.status = "LOST"
        decision = classify.classify(dispute)
        self.assertEqual(decision.action, classify.SKIP)


class DisputedAmountVsUnshippedGoods(unittest.TestCase):
    """The disputed amount, not the order total, is what must be defended."""

    def test_dispute_matching_unshipped_goods_is_conceded(self):
        # One parcel delivered, but the disputed amount is the value of the
        # lines that never went out. Arguing delivery here would be false.
        dispute = make_dispute(amount=52.41, total=117.23)
        dispute.order.shipments = [delivered_shipment()]
        dispute.order.unfulfilled_value = 53.31
        decision = classify.classify(dispute)
        self.assertEqual(decision.action, classify.ACCEPT)
        self.assertIn("never shipped", decision.headline)

    def test_unshipped_remainder_only_weakens_a_mismatched_dispute(self):
        dispute = make_dispute(amount=49.95, total=117.23, ip_distance_miles=4.0)
        dispute.order.shipments = [delivered_shipment()]
        dispute.order.unfulfilled_value = 10.00
        decision = classify.classify(dispute)
        self.assertEqual(decision.action, classify.CONTEST)
        self.assertTrue(
            any(s.name == "order_partly_unshipped" for s in decision.signals)
        )

    def test_supplier_delivery_covers_a_missing_shopify_fulfillment(self):
        # Shopify holds no fulfillment, so every line reads unfulfilled. The
        # partner's record shows the order delivered: a bookkeeping gap only.
        dispute = make_dispute(amount=49.95, total=49.95, ip_distance_miles=10.0)
        dispute.order.shipments = [delivered_shipment(source="supplier")]
        dispute.order.unfulfilled_value = 49.95
        decision = classify.classify(dispute)
        self.assertEqual(decision.action, classify.CONTEST)
        self.assertTrue(
            any(s.name == "supplier_covers_unfulfilled" for s in decision.signals)
        )

    def test_supplier_record_does_not_excuse_real_unfulfilled_lines(self):
        # Shopify did ship something, so unfulfilled lines are real and a
        # supplier record for a different parcel must not paper over them.
        dispute = make_dispute(amount=52.41, total=117.23)
        dispute.order.shipments = [
            delivered_shipment(),
            delivered_shipment(source="supplier"),
        ]
        dispute.order.unfulfilled_value = 53.31
        decision = classify.classify(dispute)
        self.assertEqual(decision.action, classify.ACCEPT)


class PIIGuard(unittest.TestCase):
    def test_email_is_refused(self):
        with self.assertRaises(narrative.PIILeak):
            narrative.assert_no_pii("Contact was buyer@example.com.", "uncategorizedText")

    def test_street_address_is_refused(self):
        with self.assertRaises(narrative.PIILeak):
            narrative.assert_no_pii("Delivered to 455 Harbor View Road.", "uncategorizedText")

    def test_phone_is_refused(self):
        with self.assertRaises(narrative.PIILeak):
            narrative.assert_no_pii("Reached them on 646-806-6060.", "accessActivityLog")

    def test_ordinary_text_passes(self):
        text = "Tracking number 9361289739069320908033 was delivered in TX, US."
        self.assertEqual(narrative.assert_no_pii(text, "uncategorizedText"), text)


class Verifier(unittest.TestCase):
    def _packet(self, text):
        dispute = make_dispute()
        dispute.order.shipments = [delivered_shipment()]
        decision = classify.classify(dispute)
        packet = evidence.Packet(dispute=dispute, decision=decision)
        packet.fields = {"uncategorizedText": text}
        return evidence.verify(packet)

    def test_invented_amount_is_caught(self):
        packet = self._packet("The order was paid in full (999.99 USD).")
        self.assertTrue(any("999.99" in e for e in packet.errors))

    def test_invented_tracking_is_caught(self):
        packet = self._packet("Tracking number 1Z999AA10123456784 was delivered.")
        self.assertTrue(any("1Z999AA10123456784" in e for e in packet.errors))

    def test_invented_date_is_caught(self):
        packet = self._packet("It was delivered on 1999-01-01 10:00 UTC.")
        self.assertTrue(any("1999-01-01" in e for e in packet.errors))

    def test_real_tracking_passes(self):
        packet = self._packet("Tracking number 9361289739069320908033 was delivered.")
        self.assertEqual(packet.errors, [])


class SupplierRecords(unittest.TestCase):
    base = {
        "supplier": "AutoDS",
        "supplier_order_id": "1227-451",
        "tracking": "GTTYM3757315078TT",
        "status": "Delivered",
        "delivered_at": "2026-11-11T18:55:00Z",
        "recorded_by": "owner",
    }

    def test_valid_record_passes(self):
        self.assertEqual(supplier.validate("#1227", dict(self.base)), [])

    def test_delivered_without_date_is_rejected(self):
        record = dict(self.base)
        record.pop("delivered_at")
        self.assertTrue(supplier.validate("#1227", record))

    def test_delivery_before_order_is_rejected(self):
        problems = supplier.validate(
            "#1227", dict(self.base), order_created_at=ts("2026-12-01T00:00:00")
        )
        self.assertTrue(any("before the order" in p for p in problems))

    def test_unattributed_record_is_rejected(self):
        record = dict(self.base)
        record.pop("recorded_by")
        self.assertTrue(any("recorded_by" in p for p in supplier.validate("#1227", record)))

    def test_backoffice_events_are_not_bank_facing(self):
        self.assertFalse(narrative.is_transit_event("Order was sent to automation"))
        self.assertFalse(
            narrative.is_transit_event("AutoDS status manually updated to Pending")
        )
        self.assertTrue(narrative.is_transit_event("Delivered successfully"))
        self.assertTrue(
            narrative.is_transit_event("Carrier has received the shipment information")
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
