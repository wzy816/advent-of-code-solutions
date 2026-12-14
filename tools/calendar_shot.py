#!/usr/bin/env python3
"""Render a year's logged-in Advent of Code calendar to <year>/calendar.png.

The calendar page is a <pre class="calendar"> whose artwork (with day numbers
and stars) sits in a small ink box inside a page-wide block, and some years
animate it (2026 runs a train across the mural).  Headless Chrome cannot be
told to crop to an element, so this script measures the union of the calendar's
text and element boxes, then screenshots exactly that box at 2x, the same
style as the calendar.png files committed for 2022-2025.

Usage:
    python3 tools/calendar_shot.py <year> [-o out.png] [--delay seconds]

It reuses cookie.json through tools/aoc.py (refreshing the WAF token if needed)
and needs nothing beyond Python 3 and Google Chrome.
"""

import base64
import json
import os
import struct
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from aoc import WS, get, load_cookies  # noqa: E402

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PROFILE = os.path.join(ROOT, ".cache", "calendar-profile")
PORT = 9225
MARGIN = 6  # CSS px of background kept around the artwork

INK_JS = r"""
(() => {
  const pre = document.querySelector('pre.calendar');
  if (!pre) return 'null';
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  const add = (r) => {
    if (r.width > 0 && r.height > 0) {
      minX = Math.min(minX, r.left); minY = Math.min(minY, r.top);
      maxX = Math.max(maxX, r.right); maxY = Math.max(maxY, r.bottom);
    }
  };
  const walk = (el) => {
    for (const n of el.childNodes) {
      if (n.nodeType === 3 && n.textContent.trim()) {
        const r = document.createRange(); r.selectNodeContents(n);
        for (const rr of r.getClientRects()) add(rr);
      } else if (n.nodeType === 1) {
        for (const rr of n.getClientRects()) add(rr);
        walk(n);
      }
    }
  };
  walk(pre);
  return JSON.stringify({x: minX, y: minY, w: maxX - minX, h: maxY - minY});
})()
"""


def http_json(url, method="GET"):
    req = urllib.request.Request(url, method=method)
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read() or b"{}")


def png_size(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    return struct.unpack(">II", data[16:24])


def shot(year, out, delay):
    url = f"https://adventofcode.com/{year}"
    get(url)  # refresh a stale WAF token before Chrome tries to render

    os.makedirs(PROFILE, exist_ok=True)
    proc = subprocess.Popen([
        CHROME, "--headless=new", "--no-sandbox", "--disable-gpu",
        "--disable-breakpad", "--disable-crash-reporter", "--no-first-run",
        "--no-default-browser-check", f"--remote-debugging-port={PORT}",
        f"--user-data-dir={PROFILE}", "--hide-scrollbars",
        "--window-size=1600,2400", "about:blank",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        deadline = time.time() + 30
        while True:
            try:
                http_json(f"http://127.0.0.1:{PORT}/json/version")
                break
            except Exception:
                if time.time() > deadline:
                    raise
                time.sleep(0.2)
        page = http_json(f"http://127.0.0.1:{PORT}/json/new?about:blank", method="PUT")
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
            ws.call("Page.navigate", {"url": url}, id=4)
            deadline = time.time() + 45
            while True:
                st = ws.call("Runtime.evaluate", {"expression":
                    "document.readyState + '|' + !!document.querySelector('pre.calendar')",
                    "returnByValue": True}, id=5)["result"]["value"]
                if st == "complete|true":
                    break
                if time.time() > deadline:
                    raise RuntimeError(f"no pre.calendar at {url} — is the year unlocked, and is cookie.json valid?")
                time.sleep(0.5)
            time.sleep(delay)  # some years animate the calendar (2026: the train)
            box = json.loads(ws.call("Runtime.evaluate",
                {"expression": INK_JS, "returnByValue": True}, id=6)["result"]["value"])
            if box["w"] <= 0 or box["h"] <= 0:
                raise RuntimeError("calendar ink box is empty")
            shot = ws.call("Page.captureScreenshot", {"format": "png", "clip": {
                "x": box["x"] - MARGIN, "y": box["y"] - MARGIN,
                "width": box["w"] + 2 * MARGIN, "height": box["h"] + 2 * MARGIN,
                "scale": 2}, "captureBeyondViewport": True}, id=7)
            data = base64.b64decode(shot["data"])
        finally:
            ws.close()
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()

    with open(out, "wb") as f:
        f.write(data)
    print(f"wrote {out} ({png_size(data)[0]}x{png_size(data)[1]})")


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    year = argv[0]
    out = os.path.join(ROOT, year, "calendar.png")
    delay = 2.5
    i = 1
    while i < len(argv):
        if argv[i] == "-o":
            out = argv[i + 1]; i += 2
        elif argv[i] == "--delay":
            delay = float(argv[i + 1]); i += 2
        else:
            print(f"unknown argument: {argv[i]}", file=sys.stderr)
            return 2
    shot(year, out, delay)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
