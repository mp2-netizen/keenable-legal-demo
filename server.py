#!/usr/bin/env python3
"""Zero-dependency Python server for the Keenable Legal AI Benchmark Demo (Replit-ready).

- Serves index.html on 0.0.0.0:$PORT (default 8080 for Replit).
- Proxies POST /api/live-query to Keenable Search (realtime) + Fetch APIs.
- Reads KEENABLE_API_KEY from environment (Replit Secrets) or ~/.config/keenable/api_key,
  and falls back cleanly to Keenable's keyless /public endpoints if unset.
"""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parent
INDEX_PATH = ROOT / "index.html"
DEFAULT_KEY_FILE = Path.home() / ".config" / "keenable" / "api_key"


def get_api_key() -> str:
    env_key = os.environ.get("KEENABLE_API_KEY", "").strip()
    if env_key:
        return env_key
    if DEFAULT_KEY_FILE.exists():
        return DEFAULT_KEY_FILE.read_text().strip()
    return ""


def call_keenable_live(entity: str, query: str, site: str = "", prompt: str = "") -> dict:
    api_key = get_api_key()
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["X-API-Key"] = api_key
        search_url = "https://api.keenable.ai/v1/search"
        fetch_url_ep = "https://api.keenable.ai/v1/fetch"
    else:
        headers["X-Keenable-Title"] = "Keenable Legal AI Benchmark Demo"
        search_url = "https://api.keenable.ai/v1/search/public"
        fetch_url_ep = "https://api.keenable.ai/v1/fetch/public"

    search_body = {
        "query": query,
        "mode": "realtime",
        "max_results": 3,
        "objective": (
            f"Find the authoritative primary legal, regulatory, court docket, or official "
            f"corporate legal page for {entity} answering: {query}."
        )[:1000],
    }
    if site:
        search_body["site"] = site

    t0 = time.perf_counter()
    sreq = urllib.request.Request(
        search_url, data=json.dumps(search_body).encode(), headers=headers, method="POST"
    )
    with urllib.request.urlopen(sreq, timeout=20) as resp:
        sdata = json.loads(resp.read().decode())
    search_ms = round((time.perf_counter() - t0) * 1000)

    results = sdata.get("results") or []
    top = results[0] if results else {}
    target_url = top.get("url", "")
    search_cost = (sdata.get("usage") or {}).get("cost", {}).get("amount", 0.004)

    fetch_ms = 0
    fetch_cost = 0.0
    fetched_text = ""
    if target_url:
        t1 = time.perf_counter()
        fbody = {
            "urls": [target_url],
            "content": {
                "prompt": prompt or f"Extract the exact legal facts, dates, and citations answering: {query}",
                "max_chars": 550,
            },
        }
        freq = urllib.request.Request(
            fetch_url_ep, data=json.dumps(fbody).encode(), headers=headers, method="POST"
        )
        try:
            with urllib.request.urlopen(freq, timeout=25) as fresp:
                fdata = json.loads(fresp.read().decode())
            fetch_ms = round((time.perf_counter() - t1) * 1000)
            fetch_cost = (fdata.get("usage") or {}).get("cost", {}).get("amount", 0.001)
            fres = (fdata.get("results") or [{}])[0]
            fetched_text = fres.get("content") or fres.get("markdown") or fres.get("text") or ""
        except Exception as exc:
            fetch_ms = round((time.perf_counter() - t1) * 1000)
            fetched_text = f"Fetch fallback (using search snippet): {exc}"

    clean_summary = (fetched_text or top.get("snippet") or top.get("title") or "").replace("\n", " ").strip()
    if len(clean_summary) > 155:
        clean_summary = clean_summary[:152].rstrip() + "…"

    return {
        "search_ms": search_ms,
        "fetch_ms": fetch_ms,
        "cost": round(float(search_cost) + float(fetch_cost), 4),
        "title": top.get("title", ""),
        "url": target_url,
        "snippet": top.get("snippet", ""),
        "fetched_text": fetched_text or top.get("snippet", ""),
        "summary": clean_summary,
        "signed_in": bool(api_key),
    }


class DemoHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def _send_json(self, code: int, payload: dict):
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = INDEX_PATH.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/health":
            self._send_json(200, {"ok": True, "signed_in": bool(get_api_key())})
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/api/live-query":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode() or "{}")
            entity = (payload.get("entity") or "Target").strip()
            query = (payload.get("query") or "").strip()
            site = (payload.get("site") or "").strip()
            prompt = (payload.get("prompt") or "").strip()
            if not query:
                self._send_json(400, {"error": "query is required"})
                return
            result = call_keenable_live(entity=entity, query=query, site=site, prompt=prompt)
            self._send_json(200, result)
        except urllib.error.HTTPError as e:
            self._send_json(e.code, {"error": f"Keenable API error ({e.code})"})
        except Exception as e:
            self._send_json(500, {"error": str(e)})


if __name__ == "__main__":
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8080"))
    print(f"Keenable Legal AI Live Demo listening on http://{host}:{port} (signed_in={bool(get_api_key())})")
    ThreadingHTTPServer((host, port), DemoHandler).serve_forever()
