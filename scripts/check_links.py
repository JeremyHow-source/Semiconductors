#!/usr/bin/env python3
"""Zero-dependency Link & Dossier Health Verifier for JeremyHow-source/Semiconductors.

Runs in two modes (Python 3 stdlib only — zero pip/npm installs):
  1. Static mode (default, < 1s):
     Validates every local link across all HTML, JS, and Markdown files against git HEAD
     and the working tree (catches missing files, case mismatches, unescaped parentheses
     in Markdown URLs, and paths escaping /Semiconductors/).
  2. Browser E2E mode (--browser, ~45s with Chrome/Chromium):
     Serves the repo strictly under /Semiconductors/ (exact GitHub Pages prefix mirror),
     renders the Consolidated Hub, Explore Hub modal, all 6 Equipment Studio dossiers,
     real click-through dossier chaining & ?book= navigation, Wafer Fab TSMC dossier,
     CMP Lab 25-source dossier, Dep Lab, CMP Defect Lab, FA Video Lab, AZtec Console,
     and all 7 full-read handbooks — asserting 0 JS exceptions and 0 local HTTP >= 400.
"""

from __future__ import annotations

import argparse
import base64
import http.server
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


# ---------------------------------------------------------------------------
# 1. STATIC LINK VERIFICATION (Pure Python stdlib, < 1 second)
# ---------------------------------------------------------------------------
def get_repo_files() -> set[str]:
    files = set(
        subprocess.check_output(
            ["git", "-C", str(ROOT), "-c", "core.quotepath=false", "ls-tree", "-r", "--name-only", "HEAD"],
            text=True,
        ).splitlines()
    )
    # Include working-tree untracked/new files (excluding .git & vendor)
    for p in ROOT.rglob("*"):
        if ".git" in p.parts or p.is_dir():
            continue
        files.add(p.relative_to(ROOT).as_posix())
    return files


def read_repo_text(rel: str) -> str:
    p = ROOT / rel
    if p.exists():
        return p.read_text(encoding="utf-8", errors="ignore")
    return subprocess.check_output(["git", "-C", str(ROOT), "show", f"HEAD:{rel}"], text=True, errors="ignore")


def run_static_check() -> tuple[int, list[str]]:
    repo_files = get_repo_files()
    lower_map = {f.lower(): f for f in repo_files}
    targets = sorted(
        f for f in repo_files
        if f.endswith((".html", ".js", ".md"))
        and not f.startswith(("vendor/", ".github/"))
        and f != "Packaging/pkg3d_embedded.js"
    )

    checked = 0
    errors: list[str] = []

    def validate(src_rel: str, raw_href: str, allow_dir_only: bool = False):
        nonlocal checked
        href = raw_href.strip()
        if not href or href.startswith(("#", "mailto:", "javascript:", "data:", "tel:")):
            return
        if "${" in href or "{{" in href or href.startswith(("/World/", "/Asset/")):
            return
        if href.startswith(("http://", "https://")):
            # Catch unescaped parentheses inside Markdown GitHub links that truncate URLs
            if "github.com/JeremyHow-source/Semiconductors/blob/" in href and "(" in href and ")" not in href:
                errors.append(f"[TRUNCATED_PAREN] {src_rel}: {href}")
            return

        clean = href.split("#", 1)[0].split("?", 1)[0]
        if not clean:
            return
        checked += 1

        # shared/nav.js resolves paths relative to repo root
        base_rel = "index.html" if src_rel == "shared/nav.js" else src_rel
        base_url = "https://example.com/Semiconductors/" + base_rel
        resolved = urllib.parse.urljoin(base_url, clean)
        parsed = urllib.parse.urlparse(resolved)

        if not parsed.path.startswith("/Semiconductors/"):
            errors.append(f"[ESCAPES_REPO] {src_rel} -> {raw_href!r} (resolved {parsed.path})")
            return

        rel = urllib.parse.unquote(parsed.path[len("/Semiconductors/"):])
        if rel == "" or rel.endswith("/"):
            cand = rel + "index.html"
            if cand in repo_files:
                return
            if allow_dir_only and any(f.startswith(rel) for f in repo_files):
                return
            errors.append(f"[MISSING_DIR_INDEX] {src_rel} -> {raw_href!r} (expected {cand})")
            return

        if rel in repo_files or (rel + "/index.html") in repo_files:
            return
        if allow_dir_only and any(f.startswith(rel + "/") for f in repo_files):
            return
        if rel.lower() in lower_map:
            errors.append(f"[CASE_MISMATCH] {src_rel} -> {raw_href!r} (actual: {lower_map[rel.lower()]})")
            return
        errors.append(f"[MISSING] {src_rel} -> {raw_href!r} (resolved: {rel})")

    for rel in targets:
        txt = read_repo_text(rel)
        is_readme = rel.endswith("README.md")
        if rel.endswith(".md"):
            for m in re.finditer(r"(?<!!)\[([^\]]*)\]\(([^)\s]+)\)", txt):
                validate(rel, m.group(2), allow_dir_only=is_readme)
            for m in re.finditer(r'href=["\']([^"\']+)["\']', txt):
                validate(rel, m.group(1), allow_dir_only=is_readme)
        else:
            for m in re.finditer(r'href\s*=\s*["\']([^"\'${}]+)["\']', txt):
                validate(rel, m.group(1))
            for m in re.finditer(r'window\.location(?:\.href)?\s*=\s*["\']([^"\'${}]+)["\']', txt):
                validate(rel, m.group(1))
            for m in re.finditer(r'(?:url|path|href|dossierFile|repoLink|glb)\s*:\s*["\']([^"\'${}]+)["\']', txt):
                val = m.group(1)
                if "/" in val or val.endswith((".html", ".md", ".glb", ".pdf")):
                    validate(rel, val)

    print(f"[static] Scanned {len(targets)} files, verified {checked} local links -> {len(errors)} errors.")
    for e in errors:
        print("  ERROR:", e)
    return checked, errors


# ---------------------------------------------------------------------------
# 2. HEADLESS CHROME E2E VERIFICATION (Exact /Semiconductors/ Prefix Mirror)
# ---------------------------------------------------------------------------
def find_chrome() -> str:
    for cand in [
        os.environ.get("CHROME_BIN", ""),
        shutil.which("google-chrome") or "",
        shutil.which("chromium") or "",
        shutil.which("chromium-browser") or "",
        "/usr/bin/google-chrome",
        "/usr/bin/chromium",
    ]:
        if cand and Path(cand).exists():
            return cand
    raise RuntimeError("No Chrome/Chromium binary found (set CHROME_BIN or install google-chrome).")


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class PrefixedRepoHandler(http.server.SimpleHTTPRequestHandler):
    """Serves repo strictly under /Semiconductors/ so escaping paths 404 identically to GitHub Pages."""
    def translate_path(self, path: str) -> str:
        clean = path.split("?", 1)[0].split("#", 1)[0]
        if clean == "/Semiconductors":
            clean = "/Semiconductors/"
        if not clean.startswith("/Semiconductors/"):
            return str(ROOT / "__OUTSIDE_REPO_404__")
        rel = urllib.parse.unquote(clean[len("/Semiconductors/"):])
        return str((ROOT / rel).resolve())

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def log_message(self, fmt, *args):
        pass


class SimpleCDP:
    def __init__(self, ws_url: str):
        rest = ws_url[len("ws://"):]
        host_port, path = rest.split("/", 1)
        host, port = host_port.split(":")
        self.sock = socket.create_connection((host, int(port)), timeout=25)
        key = base64.b64encode(os.urandom(16)).decode()
        req = (
            f"GET /{path} HTTP/1.1\r\nHost: {host_port}\r\nUpgrade: websocket\r\n"
            f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.sock.recv(4096)
        self.buf = buf.split(b"\r\n\r\n", 1)[1]
        self.msg_id = 0
        self.events: list[dict] = []

    def _send(self, text: str):
        payload = text.encode("utf-8")
        mask = os.urandom(4)
        hdr = bytearray([0x81])
        n = len(payload)
        if n < 126:
            hdr.append(0x80 | n)
        elif n < 65536:
            hdr.append(0x80 | 126)
            hdr.extend(struct.pack("!H", n))
        else:
            hdr.append(0x80 | 127)
            hdr.extend(struct.pack("!Q", n))
        hdr.extend(mask)
        self.sock.sendall(bytes(hdr) + bytes(b ^ mask[i % 4] for i, b in enumerate(payload)))

    def _read_exact(self, n: int) -> bytes:
        while len(self.buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise EOFError("WebSocket closed")
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def _recv(self) -> str:
        while True:
            b1, b2 = self._read_exact(2)
            op = b1 & 0x0F
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._read_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._read_exact(8))[0]
            payload = self._read_exact(length)
            if op == 0x01:
                return payload.decode("utf-8")
            if op == 0x09:
                self.sock.sendall(b"\x8a\x80\x00\x00\x00\x00")
            elif op == 0x08:
                raise EOFError("Close frame")

    def call(self, method: str, params: dict | None = None) -> dict:
        self.msg_id += 1
        cid = self.msg_id
        self._send(json.dumps({"id": cid, "method": method, "params": params or {}}))
        while True:
            msg = json.loads(self._recv())
            if msg.get("id") == cid:
                if "error" in msg:
                    raise RuntimeError(f"CDP error in {method}: {msg['error']}")
                return msg.get("result", {})
            self.events.append(msg)

    def eval_js(self, expr: str, await_promise: bool = False):
        res = self.call(
            "Runtime.evaluate",
            {"expression": expr, "returnByValue": True, "awaitPromise": await_promise},
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS exception: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass


def wait_for(cdp: SimpleCDP, expr: str, timeout: float = 25.0, label: str = "condition"):
    t0 = time.time()
    while time.time() - t0 < timeout:
        val = cdp.eval_js(expr)
        if val:
            return val
        time.sleep(0.2)
    raise TimeoutError(f"Timed out waiting for {label}")


def verify_dom_links(cdp: SimpleCDP, selector: str, label: str) -> int:
    rows = cdp.eval_js(
        f"""(async () => {{
            const anchors = Array.from(document.querySelectorAll('{selector} a[href]'));
            const out = [];
            for (const a of anchors) {{
                const raw = (a.getAttribute('href') || '').trim();
                if (!raw || raw.startsWith('#') || raw.startsWith('mailto:') || raw.startsWith('javascript:')) continue;
                const u = new URL(a.href);
                if (u.origin !== window.location.origin) continue;
                const r = await fetch(u.origin + u.pathname, {{ method: 'HEAD' }});
                out.push({{ text: a.textContent.trim().slice(0, 50), href: u.href, status: r.status }});
            }}
            return out;
        }})()""",
        await_promise=True,
    )
    broken = [x for x in rows if x["status"] >= 400]
    print(f"  [browser:{label}] {len(rows)} local links checked ({len(broken)} broken)")
    if broken:
        raise AssertionError(f"Broken links in {label}: {broken}")
    return len(rows)


def run_browser_check() -> dict:
    chrome_bin = find_chrome()
    profile_dir = Path(tempfile.mkdtemp(prefix="semi_link_qa_"))
    http_port = find_free_port()
    cdp_port = find_free_port()
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", http_port), PrefixedRepoHandler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    proc = subprocess.Popen(
        [
            chrome_bin,
            "--headless=new",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            f"--user-data-dir={profile_dir}",
            f"--remote-debugging-port={cdp_port}",
            "--window-size=1440,900",
            "--use-gl=angle",
            "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader",
            "--ignore-gpu-blocklist",
            "--no-first-run",
            "--no-default-browser-check",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    cdp = None
    stats = {"dom_links": 0, "studio_dossiers": 0, "books": 0, "pages": 0}
    try:
        ws_url = None
        for _ in range(50):
            try:
                tabs = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{cdp_port}/json", timeout=2).read().decode())
                for t in tabs:
                    if t.get("type") == "page" and "webSocketDebuggerUrl" in t:
                        ws_url = t["webSocketDebuggerUrl"]
                        break
                if ws_url:
                    break
            except Exception:
                time.sleep(0.25)
        assert ws_url, "Chrome CDP failed to start"

        cdp = SimpleCDP(ws_url)
        cdp.call("Page.enable")
        cdp.call("Runtime.enable")
        cdp.call("Network.enable")
        base = f"http://127.0.0.1:{http_port}/Semiconductors"

        # 1. Consolidated Hub + Explore Hub Modal (all 21 links)
        cdp.call("Page.navigate", {"url": f"{base}/index.html"})
        wait_for(cdp, "Boolean(document.querySelector('#suite-nav-mount .semi-nav-trigger'))", 20, "hub trigger")
        cdp.eval_js("document.querySelector('#suite-nav-mount .semi-nav-trigger').click()")
        wait_for(cdp, "document.querySelectorAll('#semi-nav-grid a[href]').length >= 20", 10, "suite nav links")
        stats["dom_links"] += verify_dom_links(cdp, "#semi-nav-grid", "ExploreHubModal")
        stats["pages"] += 1

        # 2. All 6 Studio Dossiers + Real Click-Through Chaining
        cdp.call("Page.navigate", {"url": f"{base}/wafer-fab/studio.html?module=euv"})
        wait_for(cdp, "Boolean(window.SemiDossier) && document.querySelectorAll('#part-list .part-item').length === 7", 25, "studio")
        for mod in ["euv", "etch", "dep", "clean", "metro", "packaging"]:
            cdp.eval_js(f"document.querySelector('#module-strip [data-mod=\"{mod}\"]').click()")
            time.sleep(0.2)
            cdp.eval_js("document.getElementById('btn-dossier').click()")
            wait_for(cdp, "document.querySelectorAll('#dossier-body a[href]').length >= 3", 10, f"studio:{mod}")
            stats["dom_links"] += verify_dom_links(cdp, "#dossier-body", f"studio:{mod}")
            stats["studio_dossiers"] += 1
            cdp.eval_js("document.getElementById('btn-dossier-close').click()")
            time.sleep(0.1)

        # Real click-through: Zone 1 EUV Dossier -> TSMC Benchmark -> Zone 5 -> Back -> FA of ICs
        cdp.eval_js("document.querySelector('#module-strip [data-mod=\"euv\"]').click()")
        time.sleep(0.2)
        cdp.eval_js("document.getElementById('btn-dossier').click()")
        wait_for(cdp, "document.querySelectorAll('#dossier-body a[href]').length >= 3", 10, "euv reopen")
        cdp.eval_js("Array.from(document.querySelectorAll('#dossier-body a')).find(a => a.textContent.includes('TSMC GigaFab')).click()")
        wait_for(cdp, "document.getElementById('semi-md-modal')?.classList.contains('open') && document.querySelectorAll('#semi-md-body a').length >= 15", 10, "chained TSMC")
        stats["dom_links"] += verify_dom_links(cdp, "#semi-md-body", "chained:TSMC_GigaFab_Benchmark.md")
        cdp.eval_js("document.getElementById('semi-md-close').click()")
        cdp.eval_js("Array.from(document.querySelectorAll('#dossier-body a')).find(a => a.textContent.includes('Failure Analysis of ICs')).click()")
        wait_for(cdp, "window.location.search.includes('book=fa-ic') && document.getElementById('viewer-fa-ic')?.classList.contains('active')", 15, "click to fa-ic")
        stats["pages"] += 1

        # 3. Wafer Fab, CMP Lab, Dep Lab, CMP Defect Lab, FA Video Lab, AZtec Console
        cdp.call("Page.navigate", {"url": f"{base}/wafer-fab/index.html"})
        wait_for(cdp, "document.getElementById('loader')?.classList.contains('hidden')", 35, "wafer-fab")
        cdp.eval_js("document.getElementById('btn-open-dossier').click()")
        wait_for(cdp, "document.querySelectorAll('#dossier-body a[href]').length >= 15", 10, "fab dossier")
        stats["dom_links"] += verify_dom_links(cdp, "#dossier-body", "wafer-fab:TSMC_dossier")
        stats["pages"] += 1

        cdp.call("Page.navigate", {"url": f"{base}/wafer-fab/cmp-lab.html"})
        wait_for(cdp, "document.getElementById('loader')?.classList.contains('hidden')", 35, "cmp-lab")
        cdp.eval_js("document.getElementById('btn-open-research').click()")
        wait_for(cdp, "document.querySelectorAll('#research-body a[href]').length >= 15", 10, "cmp research")
        stats["dom_links"] += verify_dom_links(cdp, "#research-body", "cmp-lab:CMP_Research")
        stats["pages"] += 1

        for rel in [
            "/wafer-fab/dep-lab.html",
            "/CMP/index.html?tab=guide",
            "/Failure/video_lab/index.html",
            "/AZtec_EDS_TEM/real_time_aid/index.html",
        ]:
            cdp.call("Page.navigate", {"url": base + rel})
            wait_for(cdp, "Boolean(document.querySelector('#suite-nav-mount .semi-nav-trigger'))", 20, rel)
            stats["pages"] += 1

        # 4. All 7 ?book=<id> deep links
        for bid in ["fa-ic", "bazu", "packaging", "3d", "hitachi", "bruker-eds", "aztec-eds-tem"]:
            cdp.call("Page.navigate", {"url": f"{base}/index.html?book={bid}"})
            wait_for(cdp, f"document.getElementById('viewer-{bid}')?.classList.contains('active')", 15, f"book:{bid}")
            stats["books"] += 1

        # Verify zero JS exceptions & zero local HTTP >= 400
        js_errors = []
        http_errors = []
        for ev in cdp.events:
            m = ev.get("method")
            p = ev.get("params", {})
            if m == "Runtime.exceptionThrown":
                js_errors.append(p.get("exceptionDetails", {}).get("text", str(p)))
            elif m == "Network.responseReceived":
                resp = p.get("response", {})
                rurl = resp.get("url", "")
                st = resp.get("status", 200)
                if f"127.0.0.1:{http_port}" in rurl and st >= 400:
                    http_errors.append((st, rurl))

        print(f"[browser] Pages={stats['pages']} | Studio dossiers={stats['studio_dossiers']} | Books={stats['books']} | DOM links={stats['dom_links']}")
        print(f"[browser] JS exceptions={len(js_errors)} | Local HTTP>=400={len(http_errors)}")
        if js_errors:
            raise AssertionError(f"JS exceptions: {js_errors}")
        if http_errors:
            raise AssertionError(f"Local HTTP >= 400 errors: {http_errors}")
        return stats
    finally:
        if cdp:
            cdp.close()
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        httpd.shutdown()
        shutil.rmtree(profile_dir, ignore_errors=True)


def write_summary(static_checked: int | None, static_errors: list[str], browser_stats: dict | None):
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if not summary_path:
        return
    lines = []
    if static_checked is not None:
        lines.extend([
            "## Semiconductors Link & Dossier Health Report",
            "",
            f"- **Static Link Audit:** `{static_checked}` local links scanned across all HTML, JS, and Markdown files — `{len(static_errors)}` errors",
        ])
    if browser_stats:
        if not lines:
            lines.append(
                f"- **Headless Chrome E2E (`/Semiconductors/` prefix):** `{browser_stats['pages']}` entry pages, `{browser_stats['studio_dossiers']}` studio dossiers, `{browser_stats['books']}` full-read books, `{browser_stats['dom_links']}` rendered DOM links — **0 JS errors, 0 HTTP 404s**"
            )
        else:
            lines.append(
                f"- **Headless Chrome E2E (`/Semiconductors/` prefix):** `{browser_stats['pages']}` entry pages, `{browser_stats['studio_dossiers']}` studio dossiers, `{browser_stats['books']}` full-read books, `{browser_stats['dom_links']}` rendered DOM links — **0 JS errors, 0 HTTP 404s**"
            )
    with open(summary_path, "a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify all links, dossiers, and routes in Semiconductors.")
    ap.add_argument("--browser", action="store_true", help="Also run headless Chrome E2E verification under /Semiconductors/.")
    ap.add_argument("--browser-only", action="store_true", help="Run only headless Chrome E2E verification under /Semiconductors/.")
    args = ap.parse_args()

    static_checked = None
    static_errors: list[str] = []
    if not args.browser_only:
        static_checked, static_errors = run_static_check()
        if static_errors:
            write_summary(static_checked, static_errors, None)
            return 1

    browser_stats = None
    if args.browser or args.browser_only:
        browser_stats = run_browser_check()

    write_summary(static_checked, static_errors, browser_stats)
    print("ALL LINK HEALTH CHECKS PASSED!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
