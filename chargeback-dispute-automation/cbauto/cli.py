"""Command line for the chargeback responder.

    python run.py status                 what is open, and how long is left
    python run.py preflight              can this token actually do the job
    python run.py plan                   build every response, write nothing
    python run.py plan --dispute 10660708403
    python run.py respond --yes          write the responses to Shopify
    python run.py watch --days 5         non-zero exit if a deadline is near

`plan` is the default and is always safe: it reads, decides, and writes
markdown packets to out/ for a human to read. `respond` needs --yes.
"""
import argparse
import sys

from . import classify, config, evidence, fetch, pack, report, submit, supplier
from .shopify import Client, ScopeMissing, ShopifyError


def _load(client, dispute, records, simulate_evidence=False):
    fetch.fetch_order(client, dispute)
    state = fetch.fetch_evidence(client, dispute)
    if simulate_evidence and not state.readable:
        # Let the prose be generated and verified before the evidence scope is
        # granted. There is no evidence id, so submit.write_packet still refuses.
        state.readable = True
        state.gid = ""
        state.read_error = ""
    added, problems = supplier.attach(dispute, records)
    return added, problems


def _select(disputes, args):
    if args.dispute:
        wanted = {str(d) for d in args.dispute}
        return [
            d for d in disputes
            if d.legacy_id in wanted or (d.order_name or "").lstrip("#") in wanted
        ]
    if getattr(args, "all", False):
        return disputes
    return [d for d in disputes if d.status == "NEEDS_RESPONSE"]


def cmd_preflight(args):
    client = Client()
    print("shop         : %s" % client.cfg["shop"])
    print("api version  : %s" % client.cfg["api_version"])
    print("credentials  : %s" % (client.cfg["env_path"] or "environment"))
    handles, title = client.granted_scopes()
    print("app          : %s" % report.ascii_safe(title))
    print("")
    missing = []
    from .shopify import REQUIRED_SCOPES

    for scope in REQUIRED_SCOPES:
        ok = scope in handles
        print("  %s %s" % ("OK     " if ok else "MISSING", scope))
        if not ok:
            missing.append(scope)

    print("")
    try:
        disputes = fetch.list_disputes(client, limit=5)
        print("  OK      disputes are readable (%d found)" % len(disputes))
    except ShopifyError as exc:
        print("  FAILED  cannot list disputes: %s" % exc)
        return 2

    if disputes:
        try:
            state = fetch.fetch_evidence(client, disputes[0])
            if state.readable:
                print("  OK      evidence records are readable")
            else:
                print("  MISSING evidence records: %s" % state.read_error)
                missing.append("read_shopify_payments_dispute_evidences")
        except ShopifyError as exc:
            print("  FAILED  evidence read: %s" % exc)

    if missing:
        print("")
        print("This app cannot file a response yet. Add these scopes to the custom app,")
        print("then reinstall it so the token picks them up:")
        for scope in sorted(set(missing)):
            print("    %s" % scope)
        return 1
    print("")
    print("Ready to file responses.")
    return 0


def cmd_status(args):
    client = Client()
    disputes = fetch.list_disputes(client, limit=args.limit)
    print(report.status_table(disputes))
    open_now = [d for d in disputes if d.status == "NEEDS_RESPONSE"]
    lost_silent = [
        d for d in disputes if d.status == "LOST" and not d.evidence_sent_on
    ]
    print("")
    print(
        "%d dispute(s) awaiting a response, %.2f at stake."
        % (len(open_now), sum(d.amount for d in open_now))
    )
    if lost_silent:
        print(
            "%d past dispute(s) were lost with no evidence ever sent (%.2f)."
            % (len(lost_silent), sum(d.amount for d in lost_silent))
        )
    return 0


def cmd_watch(args):
    client = Client()
    disputes = fetch.list_disputes(client, limit=args.limit)
    urgent = [
        d for d in disputes
        if d.status == "NEEDS_RESPONSE"
        and d.days_left is not None
        and d.days_left <= args.days
    ]
    if not urgent:
        print("No dispute deadline within %d day(s)." % args.days)
        return 0
    print("%d dispute(s) due within %d day(s):" % (len(urgent), args.days))
    for dispute in urgent:
        print(
            "  %s  order %s  %.2f %s  %d day(s) left  %s"
            % (
                dispute.legacy_id,
                dispute.order_name,
                dispute.amount,
                dispute.currency,
                dispute.days_left,
                dispute.admin_url,
            )
        )
    return 3


def _run(args, apply_changes):
    client = Client()
    policies = fetch.fetch_policies(client)
    records = supplier.load_records()
    disputes = _select(fetch.list_disputes(client, limit=args.limit), args)

    if not disputes:
        print("No disputes matched.")
        return 0

    written = 0
    blocked = 0
    for dispute in disputes:
        _, problems = _load(
            client, dispute, records, getattr(args, "simulate_evidence", False)
        )
        decision = classify.classify(dispute)
        packet = evidence.build(dispute, decision, policies)
        for problem in problems:
            packet.warnings.append("Supplier record rejected: %s" % problem)
        if getattr(args, "keep_existing", False):
            evidence.apply_keep_existing(packet)

        print(report.ascii_safe(report.decision_summary(dispute, packet)))
        path = report.write_packet_file(dispute, packet)
        print("    packet: %s" % path)

        if getattr(args, "attachments", False) and dispute.order is not None:
            built, skipped = pack.build_pack(
                dispute,
                policies,
                str(config.OUT_DIR),
                mailbox_searched=getattr(args, "mailbox", None),
                inbound_found=getattr(args, "inbound_found", 0),
            )
            for item in built:
                print("    [%s] %s" % (item["slot"], item["path"]))
                print("        %s" % item["why"])
            for slot, reason in skipped:
                print("    [%s] NOT BUILT - %s" % (slot, reason))

        if not packet.will_write:
            submit.record_decision(dispute, packet, "no_write")
            if packet.errors:
                blocked += 1
            print("")
            continue

        if not apply_changes:
            submit.record_decision(dispute, packet, "dry_run")
            print("    DRY RUN - nothing written. Use `respond --yes` to file this.")
            print("")
            continue

        try:
            submit.write_packet(client, packet)
            written += 1
            print("    WRITTEN to Shopify. It is sent to the bank on the deadline.")
        except ShopifyError as exc:
            blocked += 1
            print("    FAILED to write: %s" % report.ascii_safe(str(exc)))
        print("")

    print("%d written, %d blocked, %d considered." % (written, blocked, len(disputes)))
    return 1 if blocked else 0


def cmd_plan(args):
    return _run(args, apply_changes=False)


def cmd_respond(args):
    if not args.yes:
        print(
            "respond writes the response that Shopify sends to the issuing bank when\n"
            "the evidence deadline passes. Re-run with --yes once you have read the\n"
            "packets in out/."
        )
        return 2
    return _run(args, apply_changes=True)


def build_parser():
    parser = argparse.ArgumentParser(
        prog="cbauto", description="Respond to Shopify Payments chargebacks."
    )
    sub = parser.add_subparsers(dest="command")

    def common(sp):
        sp.add_argument("--limit", type=int, default=100, help="disputes to scan")
        sp.add_argument(
            "--dispute",
            action="append",
            help="dispute id or order number; repeatable",
        )
        sp.add_argument("--all", action="store_true", help="include closed disputes")
        sp.add_argument(
            "--keep-existing",
            action="store_true",
            help="never overwrite evidence text that is already there",
        )
        sp.add_argument(
            "--attachments",
            action="store_true",
            help="render an evidence document for each slot on the admin form",
        )
        sp.add_argument(
            "--mailbox",
            help="support mailbox that was searched for contact from the cardholder",
        )
        sp.add_argument(
            "--inbound-found",
            type=int,
            default=0,
            help="how many messages from the cardholder that search returned",
        )
        sp.add_argument(
            "--simulate-evidence",
            action="store_true",
            help="draft and verify the wording before the evidence scope is granted",
        )
        return sp

    sp = sub.add_parser("status", help="list disputes and deadlines")
    sp.add_argument("--limit", type=int, default=100)
    sp.set_defaults(func=cmd_status)

    sp = sub.add_parser("preflight", help="check token, scopes and reachability")
    sp.set_defaults(func=cmd_preflight)

    sp = common(sub.add_parser("plan", help="build responses, write nothing"))
    sp.set_defaults(func=cmd_plan)

    sp = common(sub.add_parser("respond", help="write responses to Shopify"))
    sp.add_argument("--yes", action="store_true", help="required to write")
    sp.set_defaults(func=cmd_respond)

    sp = sub.add_parser("watch", help="exit non-zero when a deadline is near")
    sp.add_argument("--days", type=int, default=5)
    sp.add_argument("--limit", type=int, default=100)
    sp.set_defaults(func=cmd_watch)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    try:
        return args.func(args)
    except config.ConfigError as exc:
        print("Configuration problem: %s" % exc)
        return 2
    except ScopeMissing as exc:
        print("Shopify refused the call: %s" % exc)
        print("Run `python run.py preflight` for the full list of missing scopes.")
        return 2
    except ShopifyError as exc:
        print("Shopify error: %s" % report.ascii_safe(str(exc)))
        return 2


if __name__ == "__main__":
    sys.exit(main())
