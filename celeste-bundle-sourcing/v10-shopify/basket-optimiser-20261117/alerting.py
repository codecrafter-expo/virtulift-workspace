"""Get a message to a human when the rewrite stops happening.

Used by watch_orders.py. Deliberately boring and dependency-free.

Why this has to exist at all
----------------------------
Unmapping `8057659490355` closed the double-buy and removed the fallback with
it. Before, an order nothing rewrote was still bought as four singles -
expensive, but it shipped. Now an order nothing rewrites buys NOTHING, and
nothing complains: the order looks normal in Shopify, AutoDS has no line for it,
and the first symptom is a customer asking where their leggings are. The failure
is silent, so the alert is not a nicety.

Channels, in the order they are tried
-------------------------------------
1. **ALERT file** - `ALERT-UNREWRITTEN.txt` next to the scripts, rewritten each
   time and deleted when the alert clears. Always works, survives the script
   dying, and is the thing to point any other monitor at.
2. **Windows toast** - via PowerShell. Reaches you if you are at this machine.
3. **Email** - only if SMTP_HOST / SMTP_USER / SMTP_PASS / ALERT_EMAIL_TO are
   set in the same .env the Shopify token comes from. Absent, it is skipped
   silently rather than pretending to have sent something.

Nothing here raises. An alerting system that can take the watcher down with it
is worse than no alerting system.
"""
import os, smtplib, subprocess, sys
from email.message import EmailMessage

HERE = os.path.dirname(os.path.abspath(__file__))
ALERT_FILE = os.path.join(HERE, "ALERT-UNREWRITTEN.txt")


def _toast(title, body):
    """Windows notification. Best effort - never raises, never blocks."""
    ps = (
        "[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications,"
        " ContentType=WindowsRuntime] > $null;"
        "$t=[Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent(1);"
        "$x=$t.GetElementsByTagName('text');"
        "$x.Item(0).AppendChild($t.CreateTextNode(%s)) > $null;"
        "$x.Item(1).AppendChild($t.CreateTextNode(%s)) > $null;"
        "[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("
        "'Celeste V10').Show([Windows.UI.Notifications.ToastNotification]::new($t));"
        % (_psq(title), _psq(body))
    )
    try:
        subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps],
                       timeout=20, capture_output=True)
        return True
    except Exception:
        return False


def _psq(s):
    return "'" + str(s).replace("'", "''") + "'"


def _email(cfg, subject, body):
    host = cfg.get("SMTP_HOST")
    to = cfg.get("ALERT_EMAIL_TO")
    if not host or not to:
        return None                      # not configured - say so, do not pretend
    try:
        m = EmailMessage()
        m["Subject"] = subject
        m["From"] = cfg.get("SMTP_FROM") or cfg.get("SMTP_USER") or to
        m["To"] = to
        m.set_content(body)
        port = int(cfg.get("SMTP_PORT") or 587)
        with smtplib.SMTP(host, port, timeout=30) as s:
            s.starttls()
            if cfg.get("SMTP_USER"):
                s.login(cfg["SMTP_USER"], cfg.get("SMTP_PASS") or "")
            s.send_message(m)
        return True
    except Exception as e:
        print("   alert email failed: %s" % str(e)[:120])
        return False


def raise_alert(cfg, aged, hours):
    """aged: [(order name, age in hours)]. Returns the channels that worked."""
    subject = "Celeste V10: %d order(s) not rewritten after %dh" % (len(aged), hours)
    lines = ["%s  (%s hours old)" % (n, h) for n, h in aged]
    body = (subject + "\n\n" + "\n".join(lines) + "\n\n"
            "These orders are paid and carry V10 bundle lines, but nothing has\n"
            "rewritten them to their supplier basket. Because 8057659490355 is\n"
            "unmapped in AutoDS, nothing will be bought for them until that is\n"
            "fixed - and nothing else will raise this.\n\n"
            "Check that watch_orders.py is running, then read watch-orders.log.\n")
    done = []
    try:
        with open(ALERT_FILE, "w", encoding="utf-8") as fh:
            fh.write(body)
        done.append("file")
    except Exception:
        pass
    if _toast(subject, "%d order(s) waiting. See ALERT-UNREWRITTEN.txt" % len(aged)):
        done.append("toast")
    sent = _email(cfg, subject, body)
    if sent is True:
        done.append("email")
    elif sent is None:
        done.append("email:not-configured")
    return done


def clear_alert():
    """Remove the alert file once nothing is overdue, so it means something."""
    try:
        if os.path.exists(ALERT_FILE):
            os.remove(ALERT_FILE)
            return True
    except Exception:
        pass
    return False


if __name__ == "__main__":
    # python alerting.py  -> prove the channels work without waiting for a failure
    sys.path.insert(0, HERE)
    import watch_orders as W
    ch = raise_alert(W.CFG, [("#TEST", 9.9)], 6)
    print("channels: %s" % ", ".join(ch))
    print("alert file: %s" % ALERT_FILE)
