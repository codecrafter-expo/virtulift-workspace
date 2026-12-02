"""Write evidence to Shopify, and record what was written.

What "submit" means here matters. The Admin API has no submit mutation: there
is only disputeEvidenceUpdate, which saves the evidence. Shopify then sends
whatever is saved to the issuing bank when the evidence deadline passes
(a merchant can also submit it early from the admin).

So saving is not a harmless draft. It is the response, scheduled. That is why
writing requires an explicit --yes and why every write is logged.
"""
import datetime as _dt
import json
import os

from . import config, files

EVIDENCE_UPDATE = """
mutation UpdateEvidence($id: ID!, $input: ShopifyPaymentsDisputeEvidenceUpdateInput!) {
  disputeEvidenceUpdate(id: $id, input: $input) {
    disputeEvidence {
      id submitted
      dispute { id status evidenceSentOn evidenceDueBy }
    }
    userErrors { field message }
  }
}
"""


def _now():
    return _dt.datetime.now(_dt.timezone.utc).isoformat()


def audit(entry):
    os.makedirs(os.path.dirname(config.AUDIT_LOG), exist_ok=True)
    entry = dict(entry)
    entry.setdefault("at", _now())
    with open(config.AUDIT_LOG, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, default=str) + "\n")


def write_packet(client, packet, upload_attachments=True):
    """Push one packet to Shopify. The caller has already confirmed intent."""
    dispute = packet.dispute
    evidence = dispute.evidence
    if not packet.ok:
        raise RuntimeError("Refusing to write a packet that failed verification.")
    if not evidence or not evidence.gid:
        raise RuntimeError(
            "No evidence record id; cannot write. (A packet drafted with "
            "--simulate-evidence is for review only and can never be filed.)"
        )

    payload = dict(packet.fields)
    uploaded = []

    if upload_attachments:
        for attachment in packet.attachments:
            try:
                file_gid = files.upload(client, attachment["path"])
            except Exception as exc:  # an attachment must never lose the text
                packet.warnings.append(
                    "Attachment %s was not uploaded (%s). The written evidence still "
                    "went through." % (os.path.basename(attachment["path"]), exc)
                )
                continue
            payload[attachment["slot"]] = {"id": file_gid}
            uploaded.append({"path": attachment["path"], "file": file_gid})

    result = client.mutate(
        EVIDENCE_UPDATE, {"id": evidence.gid, "input": payload}, "disputeEvidenceUpdate"
    )

    audit(
        {
            "action": "evidence_written",
            "dispute": dispute.legacy_id,
            "order": dispute.order_name,
            "reason": dispute.reason,
            "amount": dispute.amount,
            "currency": dispute.currency,
            "decision": packet.decision.action,
            "score": packet.decision.score,
            "fields": sorted(packet.fields),
            "field_lengths": {k: len(v) for k, v in packet.fields.items()},
            "attachments": uploaded,
            "evidence_due_by": str(dispute.evidence_due_by),
            "result": result,
        }
    )
    return result


def record_decision(dispute, packet, action_taken):
    """Log a decision that did not result in a write (accept, skip, dry run)."""
    audit(
        {
            "action": action_taken,
            "dispute": dispute.legacy_id,
            "order": dispute.order_name,
            "reason": dispute.reason,
            "amount": dispute.amount,
            "decision": packet.decision.action if packet.decision else None,
            "score": packet.decision.score if packet.decision else None,
            "headline": packet.decision.headline if packet.decision else None,
            "errors": packet.errors,
            "warnings": packet.warnings,
        }
    )
