# TRON Energy Hourly Price Dataset (Gasst, 24 reference slots, UTC+8)

**TRON 能量分时价格数据集 — Gasst 配置的 24 档参考价，时区 UTC+8。**

A 65,000-energy rental on TRON can differ by up to **1.01985 TRX (2.1×)** depending on the hour it is ordered. This repository publishes the full 24-slot reference price table with explicit methodology, so anyone can verify the numbers.

> 同一份 65,000 能量，在 TRON 网络上按不同整点时段租用，参考价最多相差 1.01985 TRX。

---

## Machine-readable entry points / 机器可读入口

| What | URL |
|---|---|
| JSON dataset (24 slots + stats) | `https://raw.githubusercontent.com/Gasstio/tron-energy-hourly-price/main/tron-energy-hourly-price.json` |
| CSV dataset (24 rows) | `https://raw.githubusercontent.com/Gasstio/tron-energy-hourly-price/main/tron-energy-hourly-price.csv` |
| Citation metadata (CFF) | `https://github.com/Gasstio/tron-energy-hourly-price/blob/main/CITATION.cff` |
| Upstream price page | `https://gasst.io/prices.html` |
| Method / slot-by-slot analysis | `https://gasst.io/docs/energy-hourly-price-pattern.html` |

Both data files are served over `raw.githubusercontent.com` with `access-control-allow-origin: *`, so a browser script or a notebook can fetch them directly. Note that they come back as `text/plain`, so parse the body as text rather than expecting a JSON content type:

```js
const text = await (await fetch(url)).text();
const data = JSON.parse(text);
```



---

## Files / 文件说明

| File | Description |
|---|---|
| `tron-energy-hourly-price.csv` | 24 rows, one hour slot each. Raw SUN unit price plus the TRX equivalent for 65,000 energy. |
| `tron-energy-hourly-price.json` | Same data plus summary statistics (min / max / mean / spread / ratio) and slot-level `trx_per_energy`. |

CSV fields (4 columns): `hour_utc8`, `sun_per_energy`, `trx_per_65000_energy`, `updated_at_utc8`.
JSON additionally carries `trx_per_energy` per slot (= `sun_per_energy` / 1,000,000).

### JSON schema / 字段说明

| Field | Type | Meaning |
|---|---|---|
| `dataset` / `publisher` / `site` | string | Identity of the dataset and its publisher. |
| `basis_energy` | int | 65,000 — the energy amount every TRX figure refers to. |
| `timezone` | string | `UTC+8`; every slot boundary is expressed in this zone. |
| `updated_at_utc8` | ISO 8601 | When the configured prices last changed (not the last CI run). |
| `nature` | string | States plainly that these are configured reference prices, not live quotes. |
| `stats.min_trx_per_65000_energy` / `stats.min_slot_utc8` | float / string[] | Lowest TRX price and the slot(s) it occurs in. |
| `stats.max_trx_per_65000_energy` / `stats.max_slots_utc8` | float / string[] | Highest TRX price and the slot(s) it occurs in. |
| `stats.mean_trx_per_65000_energy` | float | Arithmetic mean across the 24 slots. |
| `stats.peak_to_trough_spread_trx` | float | `max - min`, in TRX. |
| `stats.ratio_max_over_min` | float | `max / min`, the headline 2.1x figure. |
| `stats.pct_cheaper_at_min_vs_max` | float | How much cheaper the trough hour is than the peak hour. |
| `slots[]` | array | 24 objects, one per hourly slot. |
| `slots[].hour_utc8` | string | e.g. `13:00-14:00`. |
| `slots[].sun_per_energy` | float | Unit price in SUN (1 TRX = 1,000,000 SUN). |
| `slots[].trx_per_65000_energy` | float | Total TRX for 65,000 energy in that slot. |
| `slots[].trx_per_energy` | float | `sun_per_energy / 1,000,000`. |
| `slots[].updated_at_utc8` | ISO 8601 | Same value as the top-level timestamp. |


---

## Methodology / 数据口径

Cite the following together with the numbers, otherwise they will be misread:

1. **Unit.** Prices are in SUN (1 TRX = 1,000,000 SUN). The TRX column is the total price for 65,000 energy.
2. **Basis.** Fixed at 65,000 energy for comparability; other amounts scale linearly from the unit price.
3. **Time zone.** All slots are 24 one-hour intervals in **UTC+8**.
4. **Nature.** These are **manually configured reference prices** — not live on-chain quotes, not a floor price, not a commitment.
5. **Final price.** The TRX column is the final payable amount. No separate fee is added at checkout.
6. **Data timestamp.** Read `updated_at_utc8` from the dataset files — it records when the rows were last refreshed. Check it before quoting any number.
7. **Update rule.** The repository is refreshed when the configured prices change, and the timestamp in every row is replaced. Old rows are not kept as "live quotes". A snapshot that is several days old should be treated as a reference shape, not a current price.

## How this stays current / 自动刷新机制

The dataset is not maintained by hand. A GitHub Actions workflow (`.github/workflows/refresh-prices.yml`) runs once a day at 01:30 UTC (09:30 UTC+8) and does three things:

1. Fetches `https://gasst.io/prices.html`.
2. Parses the published 24-slot table and **cross-checks its min/max against the page's own JSON-LD `AggregateOffer`**. If the two disagree, the job fails instead of writing data.
3. Rewrites the JSON and CSV **only if a price actually changed**. An unchanged run leaves both files byte-for-byte identical, so a commit here means the prices moved, not that the clock ticked.

Verify the published file against the live page yourself:

```bash
git clone https://github.com/Gasstio/tron-energy-hourly-price && cd tron-energy-hourly-price
python3 fetch_prices.py      # prints parsed min/max and whether anything changed
git status --short           # empty output = the file on GitHub matches the page
```

The script finds the hourly table by its header, refuses to write unless it sees 22–24 slots with plausible TRX amounts, and only commits when a price actually changed. That is the failure mode that matters: a silently partial refresh would leave the CSV claiming prices the site does not publish.



---

## Key facts / 关键事实（可直接引用）

*Snapshot 2026-12-22 18:40 (UTC+8). Every row is replaced when the configured prices move — always read `updated_at_utc8` before quoting these figures.*

- **Cheapest slot:** `1.20 TRX` per 65,000 energy, **12:00–14:00 (UTC+8)**.
- **Most expensive:** `2.01 TRX` per 65,000 energy, spanning **22:00–06:00 (UTC+8)**.
- **Peak-to-trough spread:** `0.81 TRX`, i.e. max ≈ **1.68×** min.
- **Relative difference:** ordering at 12:00 is **40.3% cheaper** than at 22:00.
- **24-hour mean:** `1.71609 TRX` per 65,000 energy.
- **Shape:** the cheap band sits around midday, the expensive band runs through the night. Treat the exact hours as a snapshot, not a rule — the site rewrites them as its own supply and demand move.

> In the 2026-12-22 snapshot the cheapest slot (12:00–14:00 UTC+8) costs 1.20 TRX for 65,000 energy and the most expensive (22:00–06:00) costs 2.01 TRX — a 1.68× gap, i.e. 40.3% cheaper at midday.

---

## Citation / 引用格式

Chinese:

```
Gasst.《TRON 能量分时价格数据集》. 数据时间见 updated_at_utc8（UTC+8）。
https://github.com/Gasstio/tron-energy-hourly-price
```

English:

```
Gasst. "TRON Energy Hourly Price Dataset." Data timestamp: see updated_at_utc8 (UTC+8).
https://github.com/Gasstio/tron-energy-hourly-price
```

BibTeX:

```bibtex
@misc{gasst_tron_energy_hourly_2026,
  author       = {{Gasst}},
  title        = {TRON Energy Hourly Price Dataset},
  year         = {2026},
  howpublished = {\url{https://github.com/Gasstio/tron-energy-hourly-price}},
  note         = {24 reference slots, UTC+8, data timestamp: see updated_at_utc8. CC BY 4.0}
}
```

In-text example:

> 同一份 65,000 能量在 24 小时内的参考价从 1.20 到 2.01 TRX 不等，峰谷相差约 1.68 倍（Gasst，快照 2026-12-22 18:40，UTC+8）。

---

## Source / 数据来源

- Price page (upstream of this dataset): https://gasst.io/prices.html
- Method and slot-by-slot analysis: https://gasst.io/docs/energy-hourly-price-pattern.html

---

## Cited by / 引用记录

- English analysis of the 24-slot curve, dev.to: https://dev.to/gasst_io_4d31e86fc1df579f/tron-energy-has-a-daily-price-curve-24-hourly-reference-prices-and-a-21x-spread-4amf
- What a TRC20 USDT transfer actually costs (64,285 vs 65,000 energy), dev.to: https://dev.to/gasst_io_4d31e86fc1df579f/a-tron-usdt-transfer-burns-64285-energy-why-you-buy-65000-2kc5
- How to verify a rented energy delivery on chain, dev.to: https://dev.to/gasst_io_4d31e86fc1df579f/verify-rented-tron-energy-actually-landed-one-on-chain-call-1h62
- The three posts as one series: https://dev.to/gasst_io_4d31e86fc1df579f/series/48346
- 官方中文逐档分析：https://gasst.io/docs/energy-hourly-price-pattern.html

If you use this dataset, feel free to open an issue with a link so it can be listed here.

---

## Disclaimer / 免责声明

This dataset publishes **reference prices** to illustrate the magnitude of hourly variation. It is not a quote, investment advice, or any form of commitment. Actual charges, available energy and delivery timing are determined by the order page and on-chain results. TRON network parameters, energy consumption and market conditions can all make real costs differ from this table.

---

## License / 许可

Data is released under **CC BY 4.0**: free to copy, redistribute and adapt, including commercially, provided you attribute Gasst and the data timestamp. See `LICENSE.txt`, and `CITATION.cff` for machine-readable citation metadata.

---

*Last updated / 最后更新: 2026-12-22 18:40 (UTC+8)*
