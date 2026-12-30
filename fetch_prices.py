#!/usr/bin/env python3
"""Refresh the Gasst TRON energy hourly reference price dataset.

Source of truth: https://gasst.io/prices — the hourly table published with the
heading "时段（UTC+8）", one row per hour slot, listing the wholesale (API)
quote and the retail (余额租赁) quote for 65,000 energy / 1 hour.

Behaviour
---------
* Finds the hourly table by its header rather than by document position, so a
  new table placed above it (product summary, tier ladder, flash-rental tiers)
  does not break the parser. The previous version took the first <table> and
  silently parsed 0 slots once the page gained a comparison table above it.
* Publishes the wholesale API quote as trx_per_65000_energy. `sun_per_energy`
  is derived from it (trx * 1e6 / 65000) because the current page no longer
  prints SUN as its own column; it is a faithful inverse of the rounding the
  site applies when it turns SUN into TRX.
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
import io
import json
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

SOURCE_URL = "https://gasst.io/prices"
TZ_UTC8 = timezone(timedelta(hours=8))
ROOT = Path(__file__).resolve().parent
JSON_PATH = ROOT / "tron-energy-hourly-price.json"
CSV_PATH = ROOT / "tron-energy-hourly-price.csv"
UA = "gasst-dataset-refresh/1.0 (+https://gasst.io)"

BASIS_ENERGY = 65_000
MIN_SLOTS = 12
MAX_SLOTS = 48
# The page may prefix the slot with its date ("12-30 00:00-01:00") and may split
# the 24-hour window across more than one table. The hour key published in the
# dataset stays "HH:MM-HH:MM" so the schema does not change.
HOUR_RE = re.compile(r"^(?:\d{2}-\d{2}\s+)?(\d{2}:\d{2}-\d{2}:\d{2})$")
TRX_RE = re.compile(r"([0-9]+(?:\.[0-9]+)?)\s*TRX")

# A full UTC+8 day. The page may publish fewer priced slots than this when a
# slot has no price yet; those are excluded from the dataset and listed in
# `missing_slots` so a consumer can tell a genuine gap from a full day.
EXPECTED_SLOTS = 24
MISSING_SLOTS: list[str] = []

META = {
    "dataset": "TRON Energy Hourly Reference Price Dataset",
    "publisher": "Gasst",
    "site": "https://gasst.io",
    "basis_energy": BASIS_ENERGY,
    "timezone": "UTC+8",
    "nature": "Manually configured reference prices, not live quotes",
    "price_basis": "wholesale (API quote); sun_per_energy derived as trx * 1e6 / 65000",
    "license": "CC BY 4.0",
    "source_page": SOURCE_URL,
    "method_page": "https://gasst.io/docs/energy-hourly-price-pattern",
}


def fetch(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def strip_tags(fragment: str) -> str:
    return re.sub(r"<[^>]+>", "", fragment).strip()


def hourly_tables(html: str) -> list[str]:
    """Return every <table> whose header marks it as an hourly slot table.

    The page may split the rolling 24-hour window into two tables (e.g. 00-11
    and 12-23). Returning only the first one silently halved the dataset.
    """
    tables = []
    for table in re.findall(r"<table.*?</table>", html, re.S):
        head = re.search(r"<thead>.*?</thead>", table, re.S)
        if head and "时段" in head.group(0):
            tables.append(table)
    if not tables:
        raise ValueError("hourly slot table (header containing '时段') not found on the page")
    return tables


def parse_slots(html: str) -> list[tuple[str, float, float]]:
    """Return [(hour, sun, trx_wholesale)] for every published slot."""
    slots: list[tuple[str, float, float]] = []
    seen: set[str] = set()
    empty: list[str] = []
    for table in hourly_tables(html):
        for row in re.findall(r"<tr.*?</tr>", table, re.S):
            cells = [strip_tags(c) for c in re.findall(r"<t[hd].*?</t[hd]>", row, re.S)]
            if len(cells) < 2:
                continue
            m = HOUR_RE.match(cells[0].replace(" (UTC+8)", "").strip())
            if not m:
                continue
            hour = m.group(1)
            if hour in seen:
                continue
            prices = [float(x.group(1)) for c in cells[1:] for x in [TRX_RE.search(c)] if x]
            if not prices:
                # A published slot with no price yet is an operational gap, not a
                # parser failure. Record it, keep the rest of the dataset, and
                # surface it in the log so the gap gets filled.
                empty.append(hour)
                continue
            # First price column is the wholesale (API) quote — the published basis.
            trx = prices[0]
            if not 0.1 <= trx <= 50:
                raise ValueError(f"implausible price {trx} TRX in slot {hour}")
            sun = round(trx * 1_000_000 / BASIS_ENERGY, 2)
            seen.add(hour)
            slots.append((hour, sun, trx))
    slots.sort(key=lambda s: s[0])
    # The published window is a rolling set of closed slots; at the top of an
    # hour it holds 24 rows, later in the hour fewer. Anything outside the band
    # means the page changed shape again, which must fail loudly rather than
    # publish a partial dataset.
    if not MIN_SLOTS <= len(slots) <= MAX_SLOTS:
        raise ValueError(f"expected {MIN_SLOTS}-{MAX_SLOTS} slots, parsed {len(slots)}")
    MISSING_SLOTS[:] = empty
    if empty:
        print(
            f"::warning::published slots without a price, skipped: {', '.join(empty)}",
            file=sys.stderr,
        )
    return slots


def build_json(slots: list[tuple[str, float, float]], stamp: str) -> dict:
    trx = [s[2] for s in slots]
    lo, hi = min(trx), max(trx)
    mean = round(sum(trx) / len(trx), 5)
    doc = dict(META)
    doc["updated_at_utc8"] = stamp
    doc["slot_count"] = len(slots)
    doc["expected_slot_count"] = EXPECTED_SLOTS
    doc["missing_slots"] = list(MISSING_SLOTS)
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
            "trx_per_energy": round(trx_price / BASIS_ENERGY, 10),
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
                int(slot["sun_per_energy"]) if float(slot["sun_per_energy"]).is_integer() else slot["sun_per_energy"],
                slot["trx_per_65000_energy"],
                slot["updated_at_utc8"],
            ]
        )
    return out.getvalue()


def prices_changed(existing: dict | None, slots: list[tuple[str, float, float]]) -> bool:
    """True only when a slot the dataset already covers changed price.

    The rolling window may add or drop one hour at the boundary; keys are
    compared on the overlap so that a window slide alone does not produce a
    commit, while any real price move does.
    """
    if not existing:
        return True
    # A gap appearing or closing is a change worth committing even when every
    # overlapping price is identical.
    if sorted(existing.get("missing_slots") or []) != sorted(MISSING_SLOTS):
        return True
    old = {
        s.get("hour_utc8"): float(s.get("trx_per_65000_energy", -1))
        for s in (existing.get("slots") or [])
    }
    overlap = [(h, t) for h, _, t in slots if h in old]
    if not overlap:
        return True
    return any(abs(old[h] - t) > 1e-9 for h, t in overlap)


def main() -> int:
    try:
        html = fetch(SOURCE_URL).decode("utf-8", errors="ignore")
        slots = parse_slots(html)
    except Exception as exc:  # noqa: BLE001
        print(f"::error::refresh failed: {exc}")
        return 1

    existing = None
    if JSON_PATH.exists():
        try:
            existing = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            existing = None

    trx = [s[2] for s in slots]
    print(f"[refresh] source {SOURCE_URL} slots:{len(slots)}")
    print(f"[refresh] min={min(trx)} max={max(trx)}")
    if MISSING_SLOTS:
        print(f"[refresh] unpriced slots: {', '.join(MISSING_SLOTS)}")

    if not prices_changed(existing, slots):
        print("[refresh] prices unchanged — dataset left untouched")
        return 0

    stamp = datetime.now(TZ_UTC8).isoformat(timespec="seconds")
    doc = build_json(slots, stamp)
    JSON_PATH.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    CSV_PATH.write_text(build_csv(doc), encoding="utf-8")
    print(f"[refresh] dataset updated at {stamp}")
    print(
        f"[refresh] ratio={doc['stats']['ratio_max_over_min']} "
        f"mean={doc['stats']['mean_trx_per_65000_energy']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
