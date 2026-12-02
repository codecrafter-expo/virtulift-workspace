"""Supplier-side delivery proof (AutoDS and anything else off-Shopify).

Celeste routes a large share of orders so that the parcel is shipped by the
supplier and the Shopify fulfillment is never created or never carries carrier
events. For those orders the only proof of delivery lives in the supplier's
dashboard, so it has to be carried into the dispute response by hand.

This module reads data/supplier_delivery.json. Records are keyed by Shopify
order name ("#1227"). Shape:

{
  "#1227": {
    "supplier": "AutoDS",
    "supplier_order_id": "1227-45111677780019",
    "carrier": "Cainiao",
    "tracking": "GTTYM3757315078TT",
    "tracking_url": "https://t.17track.net/en#nums=GTTYM3757315078TT",
    "status": "Delivered",
    "shipped_at": "2026-10-11T00:14:00Z",
    "delivered_at": "2026-11-11T18:55:00Z",
    "history": [
      {"at": "2026-11-11T18:55:00Z", "message": "Delivered successfully"}
    ],
    "evidence_files": ["data/evidence/1227-autods-delivered.png"],
    "recorded_by": "operator initials",
    "recorded_at": "2026-12-01T00:00:00Z"
  }
}

A record is a sworn statement that goes to a bank, so it is validated hard:
a delivered status with no delivered_at, or a delivery date before the order
was placed, is rejected rather than quietly used.
"""
import json
import os

from . import config
from .model import Shipment, parse_ts


class SupplierRecordError(ValueError):
    pass


def load_records(path=None):
    path = path or config.SUPPLIER_FILE
    if not os.path.isfile(path):
        return {}
    with open(path, "r", encoding="utf-8") as handle:
        raw = json.load(handle)
    return {k: v for k, v in raw.items() if not k.startswith("_")}


def validate(order_name, record, order_created_at=None):
    """Return a list of problems with a supplier record. Empty list means usable."""
    problems = []
    status = (record.get("status") or "").strip()
    delivered_at = parse_ts(record.get("delivered_at"))
    shipped_at = parse_ts(record.get("shipped_at"))

    if not record.get("tracking"):
        problems.append("no tracking number")
    if not record.get("supplier"):
        problems.append("no supplier named")
    if status.upper().startswith("DELIVER") and not delivered_at:
        problems.append("status says delivered but delivered_at is missing")
    if delivered_at and order_created_at and delivered_at < order_created_at:
        problems.append("delivered_at is before the order was placed")
    if delivered_at and shipped_at and delivered_at < shipped_at:
        problems.append("delivered_at is before shipped_at")
    for rel in record.get("evidence_files") or []:
        candidate = rel if os.path.isabs(rel) else os.path.join(config.PKG_ROOT, rel)
        if not os.path.isfile(candidate):
            problems.append("evidence file not found: %s" % rel)
    if not record.get("recorded_by"):
        problems.append("no recorded_by: a supplier record must name who entered it")
    return problems


def to_shipment(record):
    history = []
    for item in record.get("history") or []:
        history.append(
            {
                "status": item.get("status") or "",
                "at": parse_ts(item.get("at")),
                "message": item.get("message") or "",
                "location": item.get("location") or "",
            }
        )
    history.sort(key=lambda e: e["at"] or parse_ts("1970-01-01T00:00:00Z"))
    last = history[-1] if history else {}
    files = []
    for rel in record.get("evidence_files") or []:
        files.append(rel if os.path.isabs(rel) else os.path.join(config.PKG_ROOT, rel))
    return Shipment(
        carrier=record.get("carrier") or "",
        tracking=record.get("tracking") or "",
        tracking_url=record.get("tracking_url") or "",
        status=record.get("status") or "",
        shipped_at=parse_ts(record.get("shipped_at")),
        delivered_at=parse_ts(record.get("delivered_at")),
        last_event=last.get("message", ""),
        last_event_location=last.get("location", ""),
        events=history,
        source="supplier",
        supplier_reference="%s order %s"
        % (record.get("supplier") or "Supplier", record.get("supplier_order_id") or ""),
        evidence_files=files,
    )


def attach(dispute, records=None):
    """Merge supplier shipments into the order facts.

    Returns (added, problems). A supplier shipment whose tracking number already
    appears in Shopify is skipped, so nothing is ever counted twice.
    """
    records = load_records() if records is None else records
    order = dispute.order
    if order is None:
        return [], []

    record = records.get(order.name) or records.get(dispute.order_name)
    if not record:
        return [], []

    problems = validate(order.name or dispute.order_name, record, order.created_at)
    if problems:
        return [], problems

    known = {(s.tracking or "").strip().upper() for s in order.shipments if s.tracking}
    shipment = to_shipment(record)
    if shipment.tracking.strip().upper() in known:
        return [], []

    order.shipments.append(shipment)
    return [shipment], []
