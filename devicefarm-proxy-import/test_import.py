"""Runs import-proxies.ps1 against a fake local DeviceFarm with fake logins."""
import ctypes, json, subprocess, sys, tempfile, threading, time
from ctypes import wintypes
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

SCRIPT = Path(__file__).with_name("import-proxies.ps1")
KEY = "fake-key-123"
saved, auth_ok = [], []

class Fake(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def reply(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        good = self.headers.get("Authorization") == f"Bearer {KEY}"
        auth_ok.append(good)
        if not good: return self.reply(401, {"data": None, "error": {"code": "unauthorized", "message": "bad key"}})
        self.reply(200, {"data": [{"host": p["host"], "port": p["port"]} for p in saved], "error": None})
    def do_POST(self):
        p = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if p["port"] == 666:
            return self.reply(422, {"data": None, "error": {"code": "proxy_refused", "message": f"bad login {p['username']} {p['password']}"}})
        saved.append(p); self.reply(201, {"data": {"city": "Testville", "country_code": "US"}, "error": None})

def run(text, *args, stored=KEY, typed=None, after=None):
    with tempfile.TemporaryDirectory() as d:
        lst, key = Path(d, "list"), Path(d, "key")
        lst.write_text(text)
        ps = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass"]
        stored = stored if stored.startswith("([char]") else f"'{stored}'"
        subprocess.run(ps + ["-Command", f"ConvertTo-SecureString {stored} -AsPlainText -Force | ConvertFrom-SecureString | Out-File '{key}' -Encoding ascii"], check=True)
        if typed: threading.Thread(target=fill_key_window, args=(typed,), daemon=True).start()
        r = subprocess.run(ps + ["-File", str(SCRIPT), "-ListPath", str(lst), "-KeyFile", str(key), "-BaseUrl", URL, *args], capture_output=True, text=True, timeout=30)
        if after: after(key)
        return r.returncode, r.stdout + r.stderr

def fill_key_window(text):
    """Types into the key window with window messages: no real keyboard or clipboard."""
    u = ctypes.windll.user32
    u.FindWindowW.restype = wintypes.HWND
    u.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, ctypes.c_wchar_p]
    u.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    u.GetClassNameW.argtypes = [wintypes.HWND, ctypes.c_wchar_p, ctypes.c_int]
    u.IsWindowEnabled.argtypes = [wintypes.HWND]
    for _ in range(100):
        win = u.FindWindowW(None, "DeviceFarm API key")
        if win: break
        time.sleep(0.2)
    else: return
    time.sleep(1)
    kids = {}
    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def each(h, _):
        buf = ctypes.create_unicode_buffer(200); u.GetClassNameW(h, buf, 200)
        for kind in ("EDIT", "BUTTON"):
            if f".{kind}." in buf.value.upper(): kids[kind] = h
        return True
    u.EnumChildWindows(wintypes.HWND(win), each, 0)
    window["disabled_when_empty"] = not u.IsWindowEnabled(kids["BUTTON"])
    u.SendMessageW(kids["EDIT"], 0x000C, 0, f" {text} ")   # WM_SETTEXT
    window["enabled_with_key"] = bool(u.IsWindowEnabled(kids["BUTTON"]))
    u.PostMessageW(kids["BUTTON"], 0x00F5, 0, 0)            # BM_CLICK

window = {}
srv = HTTPServer(("127.0.0.1", 0), Fake)
URL = f"http://127.0.0.1:{srv.server_port}"
threading.Thread(target=srv.serve_forever, daemon=True).start()

def test_import():
    PW = 'S3cr:t@"x'
    forms = f"# comment\n\np.example.com:1001:usr1:{PW}\nusr1:{PW}@p.example.com:1002\nusr1:{PW}:p.example.com:1003\nhttp://usr1:pw%40x@p.example.com:1004\n10.0.0.1:1005:usr1:{PW}\n"
    code, out = run(forms, "-DryRun"); assert code == 0 and not saved, out
    code, out = run(forms)
    assert code == 0 and "Saved 5" in out, out
    assert [p["port"] for p in saved] == [1001, 1002, 1003, 1004, 1005], saved
    assert all(p["username"] == "usr1" for p in saved)
    assert [p["password"] for p in saved] == [PW, PW, PW, "pw@x", PW], saved
    assert [p["type"] for p in saved] == ["socks5"] * 3 + ["http", "socks5"]
    assert PW not in out and "usr1" not in out and all(auth_ok)
    code, out = run(forms); assert "Saved 0, already there 5" in out and len(saved) == 5, out
    saved.clear(); code, out = run(f"p.example.com:10001:usr1:{PW}", "-Count", "10")
    assert [p["port"] for p in saved] == list(range(10001, 10011)), out
    saved.clear(); code, out = run("gate.example.com:7777:sess-a:pw\ngate.example.com:7777:sess-b:pw")
    assert [p["username"] for p in saved] == ["sess-a", "sess-b"], out
    saved.clear(); code, out = run("p.example.com:1:usr1:pw\ngarbage-secret"); assert code == 1 and not saved and "garbage" not in out, out
    code, out = run("p.example.com:666:usr1:hunter2"); assert code == 1 and "proxy_refused: bad login ***" in out and "fresh list" in out and "hunter2" not in out and "usr1" not in out and "***" in out, out

def test_key():
    # The reported bug: Ctrl+V stored one control character. It must ask again and recover.
    saved.clear()
    code, out = run("p.example.com:1:usr1:pw", stored="([char]22+'')", typed=KEY)
    assert window == {"disabled_when_empty": True, "enabled_with_key": True}, (window, out)
    assert code == 0 and "not usable" in out and "Saved 1" in out and KEY not in out, out
    # A key DeviceFarm rejects is forgotten, not kept.
    saved.clear(); gone = []
    code, out = run("p.example.com:1:usr1:pw", stored="wrong-key-99999", after=lambda k: gone.append(not k.exists()))
    assert code == 1 and "did not accept" in out and gone == [True] and not saved and "wrong-key" not in out, out

# "python test_import.py import" or "key" runs one half; no argument runs both.
for name in sys.argv[1:] or ["import", "key"]:
    globals()[f"test_{name}"]()
    print(f"{name}: passed")
