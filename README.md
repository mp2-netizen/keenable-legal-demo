# Keenable × Legal AI — Live Search Benchmark Demo

Interactive first-meeting demo comparing **Keenable** against **Exa (Auto)** and **Parallel (Advanced)** for Legal AI platforms (**Harvey**, **Legora**, **Crosby**, **Filevine**, and **Sandstone**).

## What's Inside
- **Top Summary Card:** Publicly sourced Dec 2026 benchmarks across NEEDLE Legal (eCFR & CourtListener), latency (p50/p95), Artificial Analysis Search Index, Vals Legal/Finance evals, and per-1K pricing.
- **5 Live Legal AI Production Queries:** Executed live against Keenable Search (`realtime`) + Fetch (median **233ms** search, **1.3s** total), mapped so every target customer runs **2–4** of the 5 queries:
  1. **Anthropic Commercial Terms** (`anthropic.com/legal`) — *Crosby, Sandstone, Legora*
  2. **California CPPA 2026 Audit & ADMT Rules** (`cppa.ca.gov`) — *Sandstone, Harvey, Legora*
  3. **Google Ad Tech Remedies Order PDF** (`courtlistener.com` Doc. 1857) — *Harvey, Legora, Filevine*
  4. **EU AI Act Art. 50 Guidelines PDF** (`eur-lex.europa.eu`) — *Legora, Harvey, Crosby*
  5. **FDA Safety Recall (Abbott, Dec 26, 2026)** (`fda.gov`) — *Filevine, Harvey*
- **Live Query Runner (`Run live query`):** Calls `POST /api/live-query` on `server.py` (pure Python stdlib, zero dependencies) to execute real-time Keenable Search + Fetch queries directly from the browser.

## Deploy Free on Render (30 Seconds)
1. Open [Deploy to Render](https://render.com/deploy?repo=https://github.com/mp2-netizen/keenable-legal-demo) (or in Render click **New + → Blueprint** and select `mp2-netizen/keenable-legal-demo`).
2. *(Optional)* Enter `KEENABLE_API_KEY` from [app.keenable.ai/console/api-keys](https://app.keenable.ai/console/api-keys) for your org's 100K/month rate limits and usage telemetry (or leave blank to use Keenable's keyless `/public` endpoint).
3. Click **Apply** — Render deploys `server.py` (zero dependencies) and gives you a live HTTPS URL (`https://keenable-legal-demo.onrender.com`).

## Deploy on Replit (60 Seconds)
1. Click **Import from GitHub** in Replit and paste this repo URL (or open `https://replit.com/github/mp2-netizen/keenable-legal-demo`).
2. *(Optional but recommended)* Open **Tools → Secrets** in Replit and add `KEENABLE_API_KEY` from [app.keenable.ai/console/api-keys](https://app.keenable.ai/console/api-keys) for your organization's 100K/month rate limits and usage telemetry. (Without a key, it still works via Keenable's keyless `/public` endpoint.)
3. Click **Run** to preview, then click **Deploy** (Autoscale / Cloud Run) to get your permanent shareable `*.replit.app` URL.
