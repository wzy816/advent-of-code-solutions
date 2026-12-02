#!/usr/bin/env python3
"""Fetch/submit Advent of Code pages, refreshing cookie.json via headless Chrome.

adventofcode.com sits behind an AWS WAF JavaScript challenge: a bare curl gets
202 + empty body.  A real Chrome clears the challenge and mints a fresh
aws-waf-token, which this script copies into cookie.json for plain HTTP use.

Usage:
    python3 tools/aoc.py refresh
    python3 tools/aoc.py get <url> [-o out.html]
    python3 tools/aoc.py submit <url> <level> <answer>

Only the Python stdlib is used.  No cookies are printed.
"""

import base64
import hashlib
import json
import os
import re
import socket
import struct
import subprocess
import sys
import time
import urllib.request

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COOKIE_JSON = os.path.join(ROOT, "cookie.json")
PROFILE = os.path.join(ROOT, ".cache", "chrome-profile")
WAF_HOST = "https://adventofcode.com/"


# ---------------------------------------------------------------- websocket
class WS:
    """Bare-bones RFC 6455 client: text frames only, enough for CDP."""

    def __init__(self, url, timeout=20):
        m = re.match(r"ws://([^:/]+):(\d+)(/.*)", url)
        host, port, path = m.group(1), int(m.group(2)), m.group(3)
        self.sock = socket.create_connection((host, port), timeout=timeout)
        key = base64.b64encode(os.urandom(16)).decode()
        req = (
            f"GET {path} HTTP/1.1\r\nHost: {host}:{port}\r\n"
            "Upgrade: websocket\r\nConnection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode())
        resp = b""
        while b"\r\n\r\n" not in resp:
            resp += self.sock.recv(4096)
        accept = base64.b64encode(
            hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()
        ).decode()
        if accept.encode() not in resp:
            raise RuntimeError("websocket handshake rejected")
        self.buf = b""

    def _recv_exact(self, n):
        while len(self.buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise ConnectionError("devtools socket closed")
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def send(self, obj):
        payload = json.dumps(obj).encode()
        header = b"\x81"
        n = len(payload)
        if n < 126:
            header += bytes([0x80 | n])
        elif n < 65536:
            header += bytes([0x80 | 126]) + struct.pack("!H", n)
        else:
            header += bytes([0x80 | 127]) + struct.pack("!Q", n)
        mask = os.urandom(4)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(header + mask + masked)

    def recv(self):
        frags = b""
        while True:
            b1, b2 = self._recv_exact(2)
            fin, opcode = b1 & 0x80, b1 & 0x0F
            n = b2 & 0x7F
            if n == 126:
                n = struct.unpack("!H", self._recv_exact(2))[0]
            elif n == 127:
                n = struct.unpack("!Q", self._recv_exact(8))[0]
            data = self._recv_exact(n)
            if opcode == 8:
                raise ConnectionError("devtools closed connection")
            if opcode == 9:
                continue
            frags += data
            if fin:
                return json.loads(frags)

    def call(self, method, params=None, **kw):
        self.send({"id": kw.get("id", 1), "method": method, "params": params or {}})
        while True:
            msg = self.recv()
            if msg.get("id") == kw.get("id", 1):
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg.get("result", {})

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


# ------------------------------------------------------------------- chrome
def _http_json(url, method="GET"):
    req = urllib.request.Request(url, method=method)
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read() or b"{}")


def _devtools_ready(deadline):
    while time.time() < deadline:
        try:
            return _http_json("http://127.0.0.1:9222/json/version")
        except Exception:
            time.sleep(0.2)
    raise RuntimeError("chrome devtools did not start")


def refresh_cookies(target_url=WAF_HOST, timeout=40):
    """Launch headless Chrome, clear the WAF challenge, return fresh cookies."""
    os.makedirs(PROFILE, exist_ok=True)
    args = [
        CHROME, "--headless=new", "--no-sandbox", "--disable-gpu",
        "--disable-breakpad", "--disable-crash-reporter", "--no-first-run",
        "--no-default-browser-check", "--remote-debugging-port=9222",
        f"--user-data-dir={PROFILE}", "about:blank",
    ]
    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        _devtools_ready(time.time() + timeout)
        page = _http_json("http://127.0.0.1:9222/json/new?about:blank", method="PUT")
        ws = WS(page["webSocketDebuggerUrl"])
        try:
            ws.call("Network.enable", id=1)
            for c in load_cookies():
                ws.call("Network.setCookie", {
                    "name": c["name"], "value": c["value"],
                    "domain": c.get("domain", ".adventofcode.com"),
                    "path": c.get("path", "/"),
                    "secure": c.get("secure", False),
                    "httpOnly": c.get("httpOnly", False),
                }, id=2)
            ws.call("Page.enable", id=3)
            ws.call("Page.navigate", {"url": target_url}, id=4)
            # The challenge sets aws-waf-token early but only finalises it once the
            # real page renders; saving at first sight yields a token curl cannot use.
            deadline = time.time() + 30
            while time.time() < deadline:
                time.sleep(1.0)
                probe = ws.call(
                    "Runtime.evaluate",
                    {"expression": "(document.body ? document.body.innerText.length : 0)"},
                    id=5,
                )
                if probe["result"].get("value", 0) > 400:
                    break
            else:
                raise RuntimeError("WAF challenge not cleared; is cookie.json still valid?")
            return list(ws.call("Network.getAllCookies", id=6)["cookies"])
        finally:
            ws.close()
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()


# ------------------------------------------------------------------ cookies
def load_cookies(path=COOKIE_JSON):
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def save_cookies(cookies, path=COOKIE_JSON):
    now = time.time()
    out = []
    for c in cookies:
        if "adventofcode.com" not in c.get("domain", ""):
            continue
        out.append({
            "domain": c["domain"],
            "expirationDate": c.get("expires") or c.get("expirationDate") or now + 86400,
            "hostOnly": not c["domain"].startswith("."),
            "httpOnly": c.get("httpOnly", False),
            "name": c["name"],
            "path": c.get("path", "/"),
            "sameSite": "lax" if c["name"] == "aws-waf-token" else "unspecified",
            "secure": c.get("secure", False),
            "session": False,
            "storeId": "0",
            "value": c["value"],
        })
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    os.chmod(path, 0o600)
    return out


def cookie_header(path=COOKIE_JSON):
    return "; ".join(f"{c['name']}={c['value']}" for c in load_cookies(path))


# -------------------------------------------------------------------- http
def get(url, data=None, out=None, refresh=True):
    """GET/POST with cookie.json; on a WAF 202, refresh cookies and retry once."""
    for attempt in (1, 2):
        headers = {"Cookie": cookie_header(), "User-Agent": "Mozilla/5.0 (aoc-solver)"}
        body = data.encode() if isinstance(data, str) else data
        req = urllib.request.Request(url, data=body, headers=headers)
        with urllib.request.urlopen(req, timeout=30) as r:
            status, payload = r.status, r.read()
        if status != 202 or not refresh or attempt == 2:
            if out:
                with open(out, "wb") as f:
                    f.write(payload)
            return status, payload
        print("WAF challenge (202) -> refreshing cookie.json", file=sys.stderr)
        save_cookies(refresh_cookies())
    raise SystemExit("unreachable")


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "refresh":
        cookies = save_cookies(refresh_cookies())
        print(f"cookie.json refreshed: {len(cookies)} cookies")
    elif cmd == "get":
        url = rest[0]
        out = rest[rest.index("-o") + 1] if "-o" in rest else None
        status, payload = get(url, out=out)
        print(f"{status} {len(payload)} bytes" + (f" -> {out}" if out else ""))
    elif cmd == "submit":
        url, level, answer = rest[0], rest[1], rest[2]
        _, payload = get(url, data=f"level={level}&answer={answer}")
        text = re.sub(r"<[^>]+>", " ", payload.decode("utf-8", "replace"))
        text = re.sub(r"\s+", " ", text)
        m = re.search(r"(That's the right answer[^.]*\.|That's not the right answer[^.]*\.|"
                      r"You have completed Day \d+!|You don't seem to be solving[^.]*\.)", text)
        print(m.group(1) if m else text[:300])
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
