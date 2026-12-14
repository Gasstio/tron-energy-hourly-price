#!/usr/bin/env python3
"""Refresh the Gasst TRON energy hourly reference price dataset.

Source of truth: https://gasst.io/prices.html — a static table of the 24
configured hourly reference slots (UTC+8), plus a JSON-LD AggregateOffer with
the same low/high bounds.

Behaviour
---------
* Parses the published table and cross-checks its min/max against the page's
  own JSON-LD. A mismatch aborts the run instead of writing bad data.
* Rewrites tron-energy-hourly-price.json / .csv in exactly the same schema the
  repository already publishes, so existing consumers keep working.
* Timestamps are only moved when a price actually changed. A run that finds
  identical numbers leaves the files byte-for-byte alone, so the commit history
  stays meaningful instead of filling up with timestamp churn.
* Nothing is estimated or interpolated: only numbers printed on the page are
  written.

Exit codes: 0 = ok (changed or not), 1 = fetch/parse failure.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

SOURCE_URL = "https://gasst.io/prices.html"
TZ_UTC8 = timezone(timedelta(hours=8))
ROOT = Path(__file__).resolve().parent
JSON_PATH = ROOT / "tron-energy-hourly-price.json"
CSV_PATH = ROOT / "tron-energy-hourly-price.csv"
UA = "gasst-dataset-refresh/1.0 (+https://gasst.io)"

META = {
    "dataset": "TRON Energy Hourly Reference Price Dataset",
    "publisher": "Gasst",
    "site": "https://gasst.io",
    "basis_energy": 65000,
    "timezone": "UTC+8",
    "nature": "Manually configured reference prices, not live quotes",
    "license": "CC BY 4.0",
    "source_page": SOURCE_URL,
    "method_page": "https://gasst.io/docs/energy-hourly-price-pattern.html",
}


def fetch(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def strip_tags(fragment: str) -> str:
    return re.sub(r"<[^>]+>", "", fragment).strip()


def parse_slots(html: str) -> list[tuple[str, float, float]]:
    table = re.search(r"<table.*?</table>", html, re.S)
    if not table:
        raise ValueError("no <table> on the prices page")
    slots: list[tuple[str, float, float]] = []
    for row in re.findall(r"<tr.*?</tr>", table.group(0), re.S):
        cells = [strip_tags(c) for c in re.findall(r"<t[hd].*?</t[hd]>", row, re.S)]
        if len(cells) != 3:
            continue
        hour, sun, trx = cells
        if not re.match(r"^\d{2}:\d{2}-\d{2}:\d{2}$", hour.replace(" (UTC+8)", "")):
            continue
        slots.append((hour.replace(" (UTC+8)", ""), float(sun), float(trx)))
    if len(slots) != 24:
        raise ValueError(f"expected 24 slots, parsed {len(slots)}")
    return slots


def parse_bounds(html: str) -> tuple[float, float]:
    found = re.search(r'"highPrice":"([\d.]+)","lowPrice":"([\d.]+)"', html)
    if not found:
        raise ValueError("no AggregateOffer price bounds in JSON-LD")
    return float(found.group(1)), float(found.group(2))


def build_json(slots: list[tuple[str, float, float]], stamp: str) -> dict:
    trx = [s[2] for s in slots]
    lo, hi = min(trx), max(trx)
    mean = round(sum(trx) / len(trx), 5)
    doc = dict(META)
    doc["updated_at_utc8"] = stamp
    doc["stats"] = {
        "min_trx_per_65000_energy": lo,
        "min_slot_utc8": [s[0] for s in slots if s[2] == lo],
        "max_trx_per_65000_energy": hi,
        "max_slots_utc8": [s[0] for s in slots if s[2] == hi],
        "mean_trx_per_65000_energy": mean,
        "peak_to_trough_spread_trx": round(hi - lo, 5),
        "ratio_max_over_min": round(hi / lo, 3),
        "pct_cheaper_at_min_vs_max": round((1 - lo / hi) * 100, 1),
    }
    doc["slots"] = [
        {
            "hour_utc8": hour,
            "sun_per_energy": sun,
            "trx_per_65000_energy": trx_price,
            "trx_per_energy": sun / 1_000_000,
            "updated_at_utc8": stamp,
        }
        for hour, sun, trx_price in slots
    ]
    return doc


def build_csv(doc: dict) -> str:
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["hour_utc8", "sun_per_energy", "trx_per_65000_energy", "updated_at_utc8"])
    for slot in doc["slots"]:
        writer.writerow(
            [
                slot["hour_utc8"],
                int(slot["sun_per_energy"]) if slot["sun_per_energy"].is_integer() else slot["sun_per_energy"],
                slot["trx_per_65000_energy"],
                slot["updated_at_utc8"],
            ]
        )
    return out.getvalue()


def prices_changed(existing: dict | None, slots: list[tuple[str, float, float]]) -> bool:
    if not existing:
        return True
    old = existing.get("slots") or []
    if len(old) != len(slots):
        return True
    for old_slot, (hour, sun, trx) in zip(old, slots):
        if old_slot.get("hour_utc8") != hour:
            return True
        if float(old_slot.get("sun_per_energy", -1)) != sun:
            return True
        if float(old_slot.get("trx_per_65000_energy", -1)) != trx:
            return True
    return False


def main() -> int:
    try:
        raw = fetch(SOURCE_URL)
        html = raw.decode("utf-8", errors="ignore")
        slots = parse_slots(html)
        hi, lo = parse_bounds(html)
        parsed_lo = min(s[2] for s in slots)
        parsed_hi = max(s[2] for s in slots)
        if abs(lo - parsed_lo) > 1e-9 or abs(hi - parsed_hi) > 1e-9:
            raise ValueError(
                f"table ({parsed_lo}/{parsed_hi}) disagrees with JSON-LD ({lo}/{hi})"
            )
    except Exception as exc:  # noqa: BLE001
        print(f"::error::refresh failed: {exc}")
        return 1

    existing = None
    if JSON_PATH.exists():
        try:
            existing = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            existing = None

    digest = hashlib.sha256(raw).hexdigest()[:12]
    print(f"[refresh] source {SOURCE_URL} sha256:{digest} slots:{len(slots)}")

    if not prices_changed(existing, slots):
        print("[refresh] prices unchanged — dataset left untouched")
        print(f"[refresh] min={parsed_lo} max={parsed_hi}")
        return 0

    stamp = datetime.now(TZ_UTC8).isoformat(timespec="seconds")
    doc = build_json(slots, stamp)
    JSON_PATH.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    CSV_PATH.write_text(build_csv(doc), encoding="utf-8")
    print(f"[refresh] dataset updated at {stamp}")
    print(
        f"[refresh] min={doc['stats']['min_trx_per_65000_energy']} "
        f"max={doc['stats']['max_trx_per_65000_energy']} "
        f"ratio={doc['stats']['ratio_max_over_min']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
