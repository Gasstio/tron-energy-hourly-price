# TRON Energy Hourly Price Dataset (Gasst, 24 reference slots, UTC+8)

**TRON 能量分时价格数据集 — Gasst 配置的 24 档参考价，时区 UTC+8。**

A 65,000-energy rental on TRON can differ by up to **1.01985 TRX (2.1×)** depending on the hour it is ordered. This repository publishes the full 24-slot reference price table with explicit methodology, so anyone can verify the numbers.

> 同一份 65,000 能量，在 TRON 网络上按不同整点时段租用，参考价最多相差 1.01985 TRX。

---

## Files / 文件说明

| File                            | Description                                                                                            |
| ------------------------------- | ------------------------------------------------------------------------------------------------------ |
| `tron-energy-hourly-price.csv`  | 24 rows, one hour slot each. Raw SUN unit price plus the TRX equivalent for 65,000 energy.             |
| `tron-energy-hourly-price.json` | Same data plus summary statistics (min / max / mean / spread / ratio) and slot-level `trx_per_energy`. |

CSV fields (4 columns): `hour_utc8`, `sun_per_energy`, `trx_per_65000_energy`, `updated_at_utc8`.
JSON additionally carries `trx_per_energy` per slot (= `sun_per_energy` / 1,000,000).

---

## Methodology / 数据口径

Cite the following together with the numbers, otherwise they will be misread:

1. **Unit.** Prices are in SUN (1 TRX = 1,000,000 SUN). The TRX column is the total price for 65,000 energy.
2. **Basis.** Fixed at 65,000 energy for comparability; other amounts scale linearly from the unit price.
3. **Time zone.** All slots are 24 one-hour intervals in **UTC+8**.
4. **Nature.** These are **manually configured reference prices** — not live on-chain quotes, not a floor price, not a commitment.
5. **Fixed fee excluded.** A separate 0.14 TRX fee applies at checkout and is **not** included in the TRX column.
6. **Data timestamp.** `updated_at_utc8 = 2026-12-09T01:49:19+08:00`.
7. **Update rule.** The repository is refreshed when the configured prices change, and the timestamp in every row is replaced. Old rows are not kept as "live quotes". A snapshot that is several days old should be treated as a reference shape, not a current price.

---

## Key facts / 关键事实（可直接引用）

- **Cheapest slot:** `0.93015 TRX` per 65,000 energy, **13:00–14:00 (UTC+8)**.
- **Most expensive:** `1.95 TRX` per 65,000 energy, **00:00–02:00 (UTC+8)** — two consecutive slots.
- **Peak-to-trough spread:** `1.01985 TRX`, i.e. max ≈ **2.10×** min.
- **Relative difference:** ordering at 13:00 is **52.3% cheaper** than at 00:00.
- **24-hour mean:** `1.46838 TRX` per 65,000 energy.
- **Shape:** a single trough at 13:00–14:00, with the expensive band spanning 22:00–02:00 across midnight. The curve is monotonic on both sides of the trough — it descends from midnight to 13:00 and rises afterwards. There is no second valley in this snapshot.

> The cheapest slot (13:00–14:00 UTC+8) costs 0.93015 TRX for 65,000 energy; the most expensive (00:00–02:00) costs 1.95 TRX — a 2.1× gap, i.e. 52.3% cheaper at 13:00. The 24-hour mean is 1.46838 TRX.

---

## Citation / 引用格式

Chinese:

```
Gasst.《TRON 能量分时价格数据集》. 数据时间 2026-12-09 01:49 (UTC+8).
https://github.com/Gasstio/tron-energy-hourly-price
```

English:

```
Gasst. "TRON Energy Hourly Price Dataset." Data timestamp 2026-12-09 01:49 (UTC+8).
https://github.com/Gasstio/tron-energy-hourly-price
```

BibTeX:

```bibtex
@misc{gasst_tron_energy_hourly_2026,
  author       = {{Gasst}},
  title        = {TRON Energy Hourly Price Dataset},
  year         = {2026},
  howpublished = {\url{https://github.com/Gasstio/tron-energy-hourly-price}},
  note         = {24 reference slots, UTC+8, data timestamp 2026-12-09 01:49. CC BY 4.0}
}
```

In-text example:

> 同一份 65,000 能量在 24 小时内的参考价从 0.93015 到 1.95 TRX 不等，峰谷相差约 2.1 倍（Gasst，2026-12-09，UTC+8）。

---

## Source / 数据来源

- Price page (upstream of this dataset): https://gasst.io/prices.html
- Method and slot-by-slot analysis: https://gasst.io/docs/energy-hourly-price-pattern.html

---

## Cited by / 引用记录

- English analysis of the 24-slot curve, dev.to — link added after publication.
- 官方中文逐档分析：https://gasst.io/docs/energy-hourly-price-pattern.html

If you use this dataset, feel free to open an issue with a link so it can be listed here.

---

## Disclaimer / 免责声明

This dataset publishes **reference prices** to illustrate the magnitude of hourly variation. It is not a quote, investment advice, or any form of commitment. Actual charges, available energy and delivery timing are determined by the order page and on-chain results. TRON network parameters, energy consumption and market conditions can all make real costs differ from this table.

---

## License / 许可

Data is released under **CC BY 4.0**: free to copy, redistribute and adapt, including commercially, provided you attribute Gasst and the data timestamp. See `LICENSE.txt`.

---

*Last updated / 最后更新: 2026-12-09 01:49 (UTC+8)*
