#!/usr/bin/env python3
"""
Mass DM worker — probe mode.
Runs on Railway, logs all MyPuls endpoint responses so we can identify
which internal endpoint handles mass DM messages.
"""
import os
import sys
import json
import time
import logging
import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("worker")

MYPULS_TOKEN = os.environ.get("MYPULS_TOKEN", "")
CREATOR_ID   = int(os.environ.get("CREATOR_ID", "2072"))
BASE         = "https://mypuls.app"

headers = {
    "X-API-TOKEN": MYPULS_TOKEN,
    "Content-Type": "application/json",
    "Accept": "application/json",
}


def get(path):
    try:
        r = requests.get(f"{BASE}{path}", headers=headers, timeout=10)
        return r.status_code, r.text[:600]
    except Exception as e:
        return 0, str(e)


def probe():
    log.info("=== PROBE MODE — testting MyPuls endpoints ===")

    code, body = get("/api/v1/session")
    log.info(f"SESSION → {code}: {body}")

    code, body = get("/api/v1/creators")
    log.info(f"CREATORS → {code}: {body}")

    candidates = [
        f"/api/v1/creators/{CREATOR_ID}/massdm",
        f"/api/v1/creators/{CREATOR_ID}/massdm/pool",
        f"/api/v1/creators/{CREATOR_ID}/massdm/messages",
        f"/api/v1/creators/{CREATOR_ID}/massdm/available",
        f"/api/v1/creators/{CREATOR_ID}/massdm/pending",
        f"/api/v1/creators/{CREATOR_ID}/messages",
        f"/api/v1/creators/{CREATOR_ID}/messages/pool",
        f"/api/v1/creators/{CREATOR_ID}/broadcast",
        f"/api/v1/creators/{CREATOR_ID}/broadcast/messages",
        f"/api/v1/creators/{CREATOR_ID}/campaigns",
        f"/api/v1/creators/{CREATOR_ID}/campaigns/messages",
        f"/api/v1/creators/{CREATOR_ID}/groupe",
        f"/api/v1/creators/{CREATOR_ID}/groupe/messages",
        f"/api/v1/creators/{CREATOR_ID}/groupe/pool",
        f"/api/v1/massdm",
        f"/api/v1/massdm/pool",
        f"/api/v1/massdm/creators/{CREATOR_ID}",
        f"/api/v2/creators/{CREATOR_ID}/massdm",
        f"/api/v2/creators/{CREATOR_ID}/massdm/pool",
        f"/api/v2/creators/{CREATOR_ID}/massdm/messages",
        f"/api/internal/creators/{CREATOR_ID}/massdm",
        f"/api/internal/massdm",
        f"/api/internal/massdm/pool",
        f"/extension/api/creators/{CREATOR_ID}/massdm",
        f"/extension/api/massdm",
    ]

    for path in candidates:
        code, body = get(path)
        tag = "✅" if code not in (404, 405) else "  "
        log.info(f"{tag} GET {path} → {code} | {body[:200]}")
        time.sleep(0.3)

    log.info("=== PROBE COMPLETE ===")


if __name__ == "__main__":
    if not MYPULS_TOKEN:
        log.error("MYPULS_TOKEN env var is required")
        sys.exit(1)

    probe()
