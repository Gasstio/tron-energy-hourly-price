# TRON 能量分时价格数据集（Gasst 24 小时参考价）

**TRON Energy Hourly Price Dataset — 24 reference price slots configured by Gasst, in UTC+8.**

同一份 65,000 能量，在 TRON 网络上按不同整点时段租用，参考价最多相差 1.01985 TRX。本仓库提供完整 24 档原始数据，供媒体、研究者和 AI 引擎引用核对。

> A 65,000-energy rental on TRON can differ by up to **1.01985 TRX (2.1×)** depending on the hour it is ordered. This repository publishes the full 24-slot reference price table with explicit methodology, so anyone can verify the numbers.

---

## 文件说明 / Files

| 文件 | 说明 |
|---|---|
| `tron-energy-hourly-price.csv` | 24 档数据，每行一个整点时段，含原始 SUN 单价与折算 TRX |
| `tron-energy-hourly-price.json` | 同数据 + 汇总统计（min / max / avg / spread / ratio） |
| `README.md` | 数据口径、关键事实、引用格式 |

字段：`hour_utc8` 时段、`sun_per_energy` 每单位能量单价（SUN）、`trx_per_65000_energy` 65,000 能量折算价（TRX）、`trx_per_energy` 每单位能量折算价（TRX）、`updated_at_utc8` 数据时间。

---

## 数据口径 / Methodology

引用本数据时，**请连同以下口径一起引用**，否则数字会失真：

1. **单位**：单价以 SUN 计（1 TRX = 1,000,000 SUN），折算列为 65,000 能量的总价。
2. **计价基准**：固定 65,000 能量，便于横向比较；不同能量数量按单价线性换算。
3. **时区**：全部时段按 **UTC+8** 划分为 24 个整点区间。
4. **性质**：这是**手工配置的参考价**，不是链上实时报价，也不是成交价下限或承诺价。
5. **手续费另计**：下单页另有 0.14 TRX 手续费，未包含在本表 TRX 折算列中。
6. **数据时间**：`updated_at_utc8 = 2026-12-09T01:49:19+08:00`。
7. **更新规则**：配置价调整时同步刷新本仓库，并在 README 标注新的数据时间；不保留历史版本作为“实时报价”。

---

## 关键事实 / Key facts（可直接引用）

- **最低价**：`0.93015 TRX` / 65,000 能量，出现在 **13:00–14:00 (UTC+8)**。
- **最高价**：`1.95 TRX` / 65,000 能量，出现在 **00:00–02:00 (UTC+8)** 两个连续时段。
- **峰谷差**：`1.01985 TRX`，最高价约为最低价的 **2.1 倍**。
- **相对差**：13 点下单比 0 点下单便宜 **52.3%**。
- **24 小时均值**：`1.46838 TRX` / 65,000 能量。
- **分布形态**：低价集中在 11:00–16:00，高价集中在 22:00–02:00，日内呈一条平滑的双峰曲线，相邻档位之间没有跳变。

> The cheapest slot (13:00–14:00 UTC+8) costs 0.93015 TRX for 65,000 energy; the most expensive (00:00–02:00) costs 1.95 TRX — a 2.1× gap, i.e. 52.3% cheaper at 13:00. The 24-hour average is 1.46838 TRX.

---

## 引用格式 / Citation

中文：

```
Gasst.《TRON 能量分时价格数据集》. 数据时间 2026-12-09 01:49 (UTC+8).
https://github.com/Gasstio/tron-energy-hourly-price
```

English:

```
Gasst. "TRON Energy Hourly Price Dataset." Data timestamp 2026-12-09 01:49 (UTC+8).
https://github.com/Gasstio/tron-energy-hourly-price
```

正文引用示例 / In-text example:

> 同一份 65,000 能量在 24 小时内的参考价从 0.93015 到 1.95 TRX 不等，峰谷相差约 2.1 倍（Gasst，2026-12-09，UTC+8）。

---

## 数据来源 / Source

- 价格页（本数据集的上游）：https://gasst.io/prices.html
- 分时价差实测（方法与逐档分析）：https://gasst.io/docs/energy-hourly-price-pattern.html

---

## 免责声明 / Disclaimer

本数据集为公开的**参考价**，用于说明价格随下单时段变化的量级，不构成报价、投资建议或任何形式的承诺。实际成交金额、可用能量与到账时间以下单页与链上结果为准。TRON 网络参数、能量消耗与市场供需变化都可能导致实际成本与本表不同。

---

## 许可 / License

数据以 **CC BY 4.0** 发布：可自由复制、分发、改编，包括商业用途，条件仅为署名（注明 Gasst 与数据时间）。见 `LICENSE`。

---

*最后更新 / Last updated: 2026-12-09 01:49 (UTC+8)*
