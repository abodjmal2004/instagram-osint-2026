#!/usr/bin/env python3
"""Minimal Instagram profile dossier via a pay-per-request REST backend.

Usage:
    export HIKERAPI_TOKEN=...
    python dossier.py <username>

Cost: ~4-6 requests per run (~$0.001 each at the $1/1000 tier).
Note: 4xx responses are billable on most providers - keep retries off.
"""
import json
import os
import sys
from pathlib import Path

from hikerapi import Client

TOKEN = os.getenv("HIKERAPI_TOKEN")
if not TOKEN:
    sys.exit("Set HIKERAPI_TOKEN first.")

if len(sys.argv) < 2:
    sys.exit("Usage: python dossier.py <username>")

target = sys.argv[1]
cl = Client(token=TOKEN)
out = {"target": target, "errors": [], "data": {}}


def call(name, fn, **kw):
    """Call an endpoint, treating {'state': False} as an error, not a result."""
    try:
        r = fn(**kw)
    except Exception as e:
        out["errors"].append({name: f"{type(e).__name__}: {e}"})
        print(f"[!] {name}: {type(e).__name__}")
        return None

    if isinstance(r, dict) and r.get("state") is False:
        out["errors"].append({name: r.get("error")})
        print(f"[!] {name}: {r.get('error')}")
        return None

    print(f"[+] {name}: ok")
    return r


profile = call("user_by_username_v2", cl.user_by_username_v2, username=target)
user = (profile or {}).get("user") or profile or {}
out["data"]["profile"] = user
pk = user.get("pk") or user.get("id")

if pk:
    out["data"]["about"] = call("user_about_v1", cl.user_about_v1, user_id=pk)
    out["data"]["highlights"] = call("user_highlights_v2", cl.user_highlights_v2, user_id=pk)
    out["data"]["medias"] = call("user_medias_g2", cl.user_medias_g2, user_id=pk, count=12)
    out["data"]["stories"] = call("user_stories_v2", cl.user_stories_v2, user_id=pk)

path = Path(f"dossier_{target}.json")
path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"\nSaved -> {path.resolve()}")

if out["errors"]:
    print("Errors:", json.dumps(out["errors"], ensure_ascii=False, indent=2))
