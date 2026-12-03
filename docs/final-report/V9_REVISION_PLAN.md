# CXL Scheduler V9 改寫與進階投稿強化計畫

- **計畫日期**：2026-11-28
- **基準 Git 版本**：`0b83fe12e306bc604450919fc796af85c7c3fe12`
- **證據邊界聲明**：本計畫中所有新執行之 **E1 / E2** 數據皆屬 **`MODEL_ONLY`**（Cycle-Accurate Python 參考模型），不得跨越邊界升級為 `RTL_SIM` 或 `SAED32_DC_PT_FM` 硬體主張；**Track 2（E3a / E3b / E4）** 目前為可執行實驗規格，尚未在本任務中執行。

---

## 1. 版本邊界與雙軌策略 (Version Boundary & Two-Track Strategy)

為兼顧 **ECE 509 課程報告快速定稿（Track 1）** 與 **進階研討會／期刊投稿強化（Track 2）**，V9 工作切分為兩條獨立軌道並嚴守檔案隔離與證據分層原則：

1. **檔案邊界與不可變基線（Immutable Baselines）**：
   - V9 報告撰寫與圖表生成須建立**全新版本檔案**：
     - `docs/final-report/main-v9.tex`
     - `docs/final-report/sections/hotnets-body-v9.tex`
     - `docs/final-report/generate_v9_figures.py`（及對應新生成檔案，如 `generated/v9_results.tex` 與 `output/pdf/cxl-scheduler-v9-*.pdf`）
   - **禁止修改**既有 V7／V8 產物（`main-v8.tex`、`sections/hotnets-body-v8.tex`、`generate_v8_figures.py`、`output/pdf/cxl-scheduler-v8-20261119.pdf`）、既有凍結腳本（`scripts/run_v7_literature_controls.py`、`.setup-logs/implementation/cgof-n-screen-20261119/screen.py`）、`rtl/`、`refc/`、`sim/` 以及 2026-10-28／10-29 歷史快照目錄。
   - **本任務範圍聲明**：本次工作僅完成 **E1／E2 `MODEL_ONLY` 對照實驗執行與驗證**、本改寫計畫 `docs/final-report/V9_REVISION_PLAN.md`、以及 `docs/DEVELOPMENT_REPORT.md` 開發紀錄更新；`main-v9.tex` 與 `hotnets-body-v9.tex` 將於計畫審閱通過後再行撰寫與編譯。

2. **雙軌推進定位**：
   - **Track 1（ECE 509 V9 課程報告改寫）**：在不新增昂貴 RTL／EDA 實驗的前提下，將本次已完成的 `E1`／`E2`（`MODEL_ONLY`）診斷對照與完整排隊機制推導（queueing bridges）融入 V9，一次性解決審稿發現之理論跳躍、數字未閉環與排版缺失（Major-1..4、Important-5、Major-6、Important-7）。
   - **Track 2（進階投稿強化路線：`E3a -> E3b -> E4a/E4b`）**：依優先順序補齊 `RR1` SAED32 硬體 PPA（E3a）、無時間戳 `CGOF-Eligible-RR` 面積／時序收斂探索（E3b）、以及 $N{=}16$ CGOF RTL 驗證（E4a 5-seed trained RTL 與 E4b finite-Heavy 多種子確認）。

3. **三層證據分層紀律（Evidence-Tier Discipline）**：
   - **`MODEL_ONLY`**：週期精確 Python 模型結果（如 E1、E2、`screen.py` N16 對照、`p1-sparse` 文獻控制）。撰寫時必須明示模型邊界，清楚區分「週期級仲裁邏輯」與「合成後閘級時脈」。
   - **`RTL_SIM`**：Verilator + cocotb 暫存器傳輸級模擬（含 `switch_top` 與 `cgof_unit_top`）。僅在實際完成 RTL 模擬並檢視紀錄後才可升級主張。
   - **`SAED32_DC_PT_FM`**：FastX Synopsys Design Compiler / PrimeTime / Formality 於 SAED32 pinned corner 之面積、時序、等效與功耗數據（不得使用 NanGate45 或 NAND2 換算替代，亦不得對 FIFO 黑盒化）。

---

## 2. E1 與 E2 實測結果與機理解析 (`MODEL_ONLY`)

### 2.1 實驗執行與再現性驗證摘要

- **執行腳本與測試**：`scripts/run_v9_model_controls.py`（SHA-256 `8010913b7f52739aaf057b5a641f80a95d142f45584ea3646ed3b58c58d4d6b2`）與 `scripts/test_v9_model_controls.py`（SHA-256 `2259d2e9a009ec84aa38f7d232cd07d8bc688b606cb334770d91e44e8a63f913`）。
- **單元測試與輸出驗證**：執行前 `7 passed in 57.46s`、執行後 `7 passed in 75.81s`（0 failed、0 skipped，含 post-run manifest SHA-256 校驗）。總計完成 **1,400** 筆 `MODEL_ONLY` 模擬任務（E1a=600、E1b=200、E2=600）。
- **產出位置與校驗碼**（`artifacts/implementation/v9-model-controls-20261128/`）：
  - `manifest.json`：`130b936a41b281b679b3d226113e9fef302b997af9a2bf9b175c185ec3d2f0c2`
  - `summary.json`：`2a505968c298df08e7ab786f4b2d5294fc39751e7a46973e4930ebf1948d1e01`
  - `e1-drain-holdout.json`：`16a5131fcb695cc0d117b81b2b5d8756aa281a4743e9dcf7a367b229c57d437e`
  - `e2-burst-matched-share.json`：`f63ca736acad257bdd2437c70b350c7681f1c66e918cc0b9de5e9bd812835d7d`
- **Holdout Bit-Exact 比對**：E1 `forced_ready` 與凍結檔案 `.setup-logs/implementation/cgof-n-screen-20261119/holdout-results.json`（SHA-256 `956ce95f07a151fc8e6e1c3b55d18f0610a9ccec411146362e74cc1785a8d1fd`）達成 **300 / 300 筆 bit-exact 完全吻合**。
- **Bootstrap 統計規格**：所有均值與 95% 信賴區間皆採用 20 顆隨機種子（E1：`18501..18520`；E2：`529..548`）與 `10,000` 次 percentile nearest-rank bootstrap（seed `20261128`）。

---

### 2.2 E1a：$N{=}16$ 排空敏感度（`forced_ready` vs `continued_p090`）與 `CGOF (1:1)` 對照

`screen.py:80` 在 `horizon` 結束後強制 `ready=True` 進行排空，與正文所述全域 `ready_p=0.90` 存在差異。E1a 以同一批 20 顆種子同步對比 `forced_ready` 與 `continued_p090`，並顯式列出 V8 Table 4 隱藏之 `CGOF (1:1)` 與 `RR1`。

#### 表 E1a-1：排水模式對 `drain_cycles` 與關鍵指標之影響（`continued_p090` minus `forced_ready`，20 seeds）

| Workload ($N{=}16$) | Policy | `drain_cycles` (`forced` $\to$ `p090`) | $\Delta$ `drain_cycles` [95% CI] (W/T/L) | Sparse P99 (`forced` $\to$ `p090`) | $\Delta$ P99 (W/T/L) | `sparse_completed_in_drain` (`p090`) | Heavy Max Gap (`p090`) |
|---|---|---|---|---|---|---|---|
| `fixed-total/random` | `CGOF (2:1)` | 2.50 $\to$ 2.95 | +0.45 [+0.10, +0.90] (0/15/5) | 4.30 $\to$ 4.30 | 0.00 (0/20/0) | 0.00 | 6.20 [5.80, 6.60] |
| `fixed-total/random` | `CGOF (1:1)` | 2.50 $\to$ 2.95 | +0.45 [+0.10, +0.90] (0/15/5) | 5.60 $\to$ 5.60 | 0.00 (0/20/0) | 0.00 | 4.95 [4.65, 5.25] |
| `fixed-total/random` | `RR1` | 2.50 $\to$ 2.95 | +0.45 [+0.10, +0.90] (0/15/5) | 5.75 $\to$ 5.75 | 0.00 (0/20/0) | 0.00 | 4.85 [4.55, 5.15] |
| `fixed-total/random` | `Main` | 2.50 $\to$ 2.95 | +0.45 [+0.10, +0.90] (0/15/5) | 13.55 $\to$ 13.55 | 0.00 (0/20/0) | 0.05 | 7.00 [6.30, 7.70] |
| `fixed-total/random` | `RR10` | 2.50 $\to$ 2.95 | +0.45 [+0.10, +0.90] (0/15/5) | 14.45 $\to$ 14.45 | 0.00 (0/20/0) | 0.10 | 6.75 [6.15, 7.35] |
| `per-host/random` | `CGOF (2:1)` | 45.40 $\to$ 50.65 | +5.25 [+3.50, +7.15] (0/2/18) | 21.45 $\to$ 21.45 | 0.00 (0/20/0) | 0.80 | 9.75 [9.00, 10.50] |
| `per-host/random` | `CGOF (1:1)` | 45.40 $\to$ 50.65 | +5.25 [+3.50, +7.15] (0/2/18) | 27.55 $\to$ 27.55 | 0.00 (0/20/0) | 0.95 | 6.70 [6.35, 7.10] |
| `per-host/random` | `RR1` | 45.40 $\to$ 50.65 | +5.25 [+3.50, +7.15] (0/2/18) | 28.10 $\to$ 28.10 | 0.00 (0/20/0) | 0.95 | 6.45 [6.05, 6.90] |
| `per-host/random` | `RR10` | 45.40 $\to$ 50.65 | +5.25 [+3.50, +7.15] (0/2/18) | 29.10 $\to$ 29.10 | 0.00 (0/20/0) | 1.05 | 31.30 [27.85, 34.90] |
| `per-host/random` | `Main` | 45.40 $\to$ 50.65 | +5.25 [+3.50, +7.15] (0/2/18) | 42.20 $\to$ 42.20 | 0.00 (0/20/0) | 0.95 | 15.10 [14.60, 15.60] |
| `per-host/sync-15` | `CGOF (2:1)` | 105.90 $\to$ 118.55 | +12.65 [+10.30, +15.00] (0/0/20) | 140.40 $\to$ 140.45 | +0.05 (0/19/1) | 5.60 | 39.50 [38.90, 40.20] |
| `per-host/sync-15` | `CGOF (1:1)` | 105.90 $\to$ 118.55 | +12.65 [+10.30, +15.00] (0/0/20) | 144.85 $\to$ 145.00 | +0.15 (0/18/2) | 5.85 | 31.95 [29.15, 34.50] |
| `per-host/sync-15` | `RR1` | 105.90 $\to$ 118.55 | +12.65 [+10.30, +15.00] (0/0/20) | 144.95 $\to$ 145.05 | +0.10 (0/19/1) | 5.85 | 21.90 [21.55, 22.25] |
| `per-host/sync-15` | `RR10` | 105.90 $\to$ 118.55 | +12.65 [+10.30, +15.00] (0/0/20) | 142.40 $\to$ 142.45 | +0.05 (0/19/1) | 5.80 | 140.15 [139.05, 141.25] |
| `per-host/sync-15` | `Main` | 105.90 $\to$ 118.55 | +12.65 [+10.30, +15.00] (0/0/20) | 274.50 $\to$ 274.50 | 0.00 (0/20/0) | 11.00 | 16.30 [15.95, 16.65] |

*(註：W/T/L 為 `wins_lt0 / ties_eq0 / losses_gt0`，負值代表減少延遲或縮短時間。)*

#### 表 E1a-2：`continued_p090` 模式下 `CGOF (2:1)` 成對差異對照

| Workload ($N{=}16$) | Contrast (`A minus B`) | $\Delta$ Sparse P99 [95% CI] (W/T/L) | $\Delta$ Heavy Max Gap [95% CI] (W/T/L) |
|---|---|---|---|
| `fixed-total/random` | `CGOF (2:1) - CGOF (1:1)` | **-1.30** [-1.50, -1.10] (20/0/0) | +1.25 [+0.90, +1.60] (0/3/17) |
| `fixed-total/random` | `CGOF (2:1) - RR1` | **-1.45** [-1.65, -1.25] (20/0/0) | +1.35 [+1.00, +1.70] (0/2/18) |
| `fixed-total/random` | `CGOF (2:1) - Main` | **-9.25** [-9.70, -8.80] (20/0/0) | -0.80 [-1.45, -0.10] (9/7/4) |
| `fixed-total/random` | `CGOF (2:1) - RR10` | **-10.15** [-10.85, -9.60] (20/0/0) | -0.55 [-1.25, +0.15] (8/7/5) |
| `per-host/random` | `CGOF (2:1) - CGOF (1:1)` | **-6.10** [-6.65, -5.60] (20/0/0) | +3.05 [+2.45, +3.65] (0/0/20) |
| `per-host/random` | `CGOF (2:1) - RR1` | **-6.65** [-7.25, -6.05] (20/0/0) | +3.30 [+2.70, +3.95] (0/0/20) |
| `per-host/random` | `CGOF (2:1) - RR10` | **-7.65** [-8.65, -6.65] (20/0/0) | **-21.55** [-24.65, -18.60] (20/0/0) |
| `per-host/random` | `CGOF (2:1) - Main` | **-20.75** [-23.75, -18.10] (20/0/0) | -5.35 [-6.20, -4.55] (20/0/0) |
| `per-host/sync-15` | `CGOF (2:1) - CGOF (1:1)` | **-4.55** [-5.05, -4.15] (20/0/0) | +7.55 [+5.10, +10.25] (0/0/20) |
| `per-host/sync-15` | `CGOF (2:1) - RR1` | **-4.60** [-5.10, -4.20] (20/0/0) | +17.60 [+17.05, +18.15] (0/0/20) |
| `per-host/sync-15` | `CGOF (2:1) - RR10` | **-2.00** [-2.80, -1.20] (14/5/1) | **-100.65** [-101.50, -99.70] (20/0/0) |
| `per-host/sync-15` | `CGOF (2:1) - Main` | **-134.05** [-149.05, -124.40] (20/0/0) | +23.20 [+22.55, +23.80] (0/0/20) |

**E1a 科學解讀**：
1. **`screen.py:80` 僅影響尾端排空週期（`drain_cycles` / `heavy_done`）**：當排空維持 `ready_p=0.90`，`drain_cycles` 依 $\approx 1/0.90$ 比例增加（`45.40 -> 50.65`，+5.25；`105.90 -> 118.55`，+12.65），且在 `per-host/sync-15` 下 `Main` 的 `heavy_done` 增加 `+11.70 [9.30, 14.15]`。相對地，**`sparse_p99` 於 `fixed-total/random` 與 `per-host/random` 完全無變化（20/20 ties）**，在 `per-host/sync-15` 僅變動 `+0.05..+0.15` cycles，`heavy_max_gap` 亦完全不變。V8 Table 4 的 Sparse P99 與 Heavy gap 排序與結論全數穩健成立。
2. **揭示 `CGOF (1:1)` 之關鍵拆解**：在 `per-host/random`，`CGOF (1:1)`（`p99=27.55, gap=6.70`）與 `RR1`（`28.10, 6.45`）表現極為接近；唯有將 Sparse:Heavy 權重設為 **2:1** 後，`CGOF (2:1)` 才把 Sparse P99 降至 `21.45`（對 `CGOF (1:1)` 改善 `-6.10`，20/20 勝出；對 `RR1` 改善 `-6.65`，20/20 勝出），代價是 Heavy gap 增加 `+3.05..+3.30`（`6.70/6.45 -> 9.75`）。換言之，**`per-host/random` 中約九成以上的 P99 降幅來自 2:1 的輕重載額度比，而非純粹的 per-host 結構本身**（餘下 0.55 週期差異亦同時改變了 oldest-first 與 round-robin 授權排序，不能單獨歸因於 per-host 狀態）。

---

### 2.3 E1b：$N{=}16$ 同步主機數掃描（在固定總負載與單主機 8-req burst 下分離同步效應）

V8 Table 4 從 `per-host/random` 切換到 `fixed-total/synchronized` 時同時改變了負載率（$\rho = 0.997 \to 0.893$）與單主機 burst 大小（$8 \to 1\text{--}2$）。E1b 固定 `per-host` 條件（$\rho \approx 0.997$、每主機 burst = 8、排水採 `continued_p090`），僅將同週期齊發（in-sync）之 Sparse 主機數掃描 `sync_hosts ∈ {1, 4, 8, 15}`：

#### 表 E1b：固定負載與 burst 下 `sync_hosts` 對 Sparse P99 與 Heavy Max Gap 之影響（`continued_p090`, 20 seeds）

| `sync_hosts` (批次總請求數 `8×sync`) | `CGOF (2:1)` P99 / Gap | `CGOF (1:1)` P99 / Gap | `RR1` P99 / Gap | `RR10` P99 / Gap | `Main` P99 / Gap | `CGOF(2:1)-CGOF(1:1)` P99 [95% CI] | `CGOF(2:1)-RR1` P99 [95% CI] | `CGOF(2:1)-RR10` P99 [95% CI] |
|---|---|---|---|---|---|---|---|---|
| **1** (8 reqs) | **21.45** / 9.75 | 27.55 / 6.70 | 28.10 / **6.45** | 29.10 / 31.30 | 42.20 / 15.10 | -6.10 [-6.65, -5.60] (20/0/0) | -6.65 [-7.25, -6.05] (20/0/0) | -7.65 [-8.65, -6.65] (20/0/0) |
| **4** (32 reqs) | **43.20** / 16.20 | 48.20 / 10.15 | 48.55 / **9.55** | 48.45 / 52.70 | 80.00 / 15.35 | -5.00 [-5.50, -4.50] (20/0/0) | -5.35 [-5.85, -4.85] (20/0/0) | -5.25 [-7.35, -3.05] (16/1/3) |
| **8** (64 reqs) | **80.65** / 24.60 | 86.20 / 16.10 | 86.30 / **14.15** | 82.65 / 91.60 | 154.15 / 15.85 | -5.55 [-6.05, -5.10] (20/0/0) | -5.65 [-6.15, -5.20] (20/0/0) | -2.00 [-3.20, -0.70] (13/4/3) |
| **15** (120 reqs) | **140.45** / 39.50 | 145.00 / 31.95 | 145.05 / 21.90 | 142.45 / 140.15 | 274.50 / **16.30** | -4.55 [-5.05, -4.15] (20/0/0) | -4.60 [-5.10, -4.20] (20/0/0) | -2.00 [-2.80, -1.20] (14/5/1) |

**E1b 科學解讀**：
- 在**完全相同 Offered Load 與每主機 burst 長度**下，單純提高同步齊發主機數 `1 -> 4 -> 8 -> 15` 會令單批次排空需求從 `8` 線性放大至 `120` 筆，決定性最小排空時間為 $8 \to 120$ 週期，而在 Bernoulli `ready_p=0.90` 下的工作保守（work-conserving）期望排空時間則從 $8/0.90 \approx 8.9$ 拉高到 $120/0.90 = 133.3$ 週期。
- `CGOF (2:1)` 相對於 `1:1`/`RR1` 的**絕對 P99 優勢穩定維持在約 `4.5–6.7` 週期**（對 `1:1`：`-6.10, -5.00, -5.55, -4.55`，皆 20/20 勝），本質上是每回合減少一次 Heavy 插入所省下的週期；隨著批次排空總時間被 $133.3$ 週期期望排空時間主導，其**相對百分比從 `-22.1%` 壓縮至 `-3.1%`**，驗證了為何高度同步齊發下三種工作保守 per-host 排程器在 Sparse P99 上收斂，同時 `RR10` 以災難性 Heavy 飢餓（`31.30 -> 52.70 -> 91.60 -> 140.15`）換取略多一點 Sparse 連發，`Main` 則因 50% Low 回合把 P99 加倍至 `274.50`。

---

### 2.4 E2：$N{=}4$ Burst Regime 下之 Equal-Share（1:2:2:2 / 6:1 / 12:2）對照實驗

為補強 V8 §5.2 僅在 `p1-sparse`（過度負載 $\rho=1.28$ Bernoulli）比較 `WRR`/`IWRR`/`Class_6_1` 與 `CGOF (2:1)` 之缺口，E2 在 **`N=4`、8-request burst** 工況下測試全體 equal-share 變體。

1. **飽和權重校正（Saturated Calibration, `horizon=21,001`）**：
   七組 matched-share 排程器（`Class_6_1`、`Class_12_2`、`WRR_1_2_2_2`、`IWRR_1_2_2_2`、`CGOF_1_2_2_2_OF`、`CGOF_1_2_2_2_RR`、`CGOF_2_4_4_4_OF`）於全飽和對照中皆精確產生 `[3000, 6000, 6000, 6000]` 筆 active grants，總計 `21,000` 筆，確證穩態頻寬比嚴格等於 **`(1/7, 2/7, 2/7, 2/7)`**。

2. **三組 Burst 工況實測表現（20 seeds `529..548`）**：

#### 表 E2-1：$N{=}4$ 8-Request Burst 三工況全政策比較（Mean [95% CI]，單位：cycles）

| Policy | E2a `independent_bursts` Sparse P99 / Heavy Gap | E2a `sparse_a2f` / `max` | E2b `synchronized_bursts` Sparse P99 / Heavy Gap | E2b `sparse_a2f` / `max` | E2c `indep_ready090` Sparse P99 / Heavy Ready Gap / Wall Gap | E2c `sparse_a2f` / `max` |
|---|---|---|---|---|---|---|
| `Main_10_10` | 21.00 [19.55, 22.55] / 11.00 | 5.74 / 36 | 51.80 [51.60, 52.00] / 11.00 | 21.01 / 84 | 23.45 [22.45, 24.45] / 11.00 / 14.30 | 5.63 / 40 |
| `RR10` | 17.85 [17.40, 18.35] / 16.60 | 5.64 / 28 | 31.80 [31.60, 32.00] / 25.30 | 13.48 / 54 | 20.70 [20.30, 21.10] / 16.60 / 19.40 | 5.51 / 29 |
| `RR1` | 16.65 [16.10, 17.25] / **3.05** | 4.63 / 26 | 31.00 [31.00, 31.00] / **4.00** | 12.51 / 58 | 20.30 [20.00, 20.65] / **3.15** / **6.15** | 5.64 / 30 |
| `CGOF_1_1_1_1_OF` | 16.45 [15.95, 17.00] / **3.05** | 4.62 / 26 | 31.00 [31.00, 31.00] / **4.00** | 12.51 / 58 | 20.00 [19.70, 20.35] / 4.10 / 6.35 | 5.50 / 29 |
| `WRR_1_2_2_2` | 13.55 [13.00, 14.15] / 5.00 | 3.61 / 21 | 28.00 [28.00, 28.00] / 7.00 | 11.51 / 51 | 16.75 [16.45, 17.05] / 5.00 / 7.55 | 4.40 / 25 |
| `IWRR_1_2_2_2` | 13.50 [12.95, 14.10] / 5.00 | 3.61 / 21 | 28.00 [28.00, 28.00] / 7.00 | 11.51 / 51 | 16.75 [16.45, 17.05] / 5.00 / 7.55 | 4.40 / 25 |
| `CGOF_1_2_2_2_OF` | 12.35 [11.80, 12.90] / 5.10 | 2.59 / 19 | **27.00** [27.00, 27.00] / 7.00 | **10.51** / **50** | 15.45 [15.15, 15.75] / 5.10 / 7.60 | 3.39 / 25 |
| `CGOF_1_2_2_2_RR` | 12.30 [11.80, 12.85] / 6.05 | 2.59 / 19 | **27.00** [27.00, 27.00] / 7.00 | **10.51** / **50** | *—* | *—* |
| `CGOF_2_4_4_4_OF` | 12.20 [11.70, 12.75] / 9.20 | 2.58 / 19 | **27.00** [27.00, 27.00] / 13.00 | 10.51 / **50** | *—* | *—* |
| `Class_6_1` | **10.30** [9.70, 10.90] / 7.00 | **1.34** / **18** | **27.00** [27.00, 27.00] / 7.00 | **10.51** / **50** | **13.15** [12.80, 13.50] / 7.00 / 11.60 | **2.00** / **24** |
| `Class_12_2` | **10.25** [9.65, 10.85] / 13.00 | 1.58 / 19 | **27.00** [27.00, 27.00] / 13.00 | 10.51 / **50** | *—* | *—* |

*(註：E2a/E2b 含 16 idle + 16 ready Heavy 前導使 Host 0 FIFO 飽和，`g2a_mean` 皆為 `3.50` (`0..7` 序列注入下限)；E2a 中 `Main / RR10 / RR1 / CGOF_1_2_2_2_OF` 之 Sparse P99 分別為 `21.00 / 17.85 / 16.65 / 12.35`，與 V8 Table 3 Trained RTL Arm B 之 `21.05 / 17.70 / 16.65 / 12.35` 相差僅 `<= 0.15` cycles。E2c 起於空佇列且無 `CGOF_1_2_2_2_RR` / `2_4_4_4` / `Class_12_2` 測試項目。)*

#### 表 E2-2：E2 關鍵成對差異（Mean [95% CI]，`wins_lt0 / ties_eq0 / losses_gt0`）

| Arm | Contrast (`A minus B`) | $\Delta$ Sparse P99 [95% CI] (W/T/L) | $\Delta$ Heavy Max Wall Gap [95% CI] (W/T/L) |
|---|---|---|---|
| E2a `indep` | `CGOF_1_2_2_2_OF - IWRR_1_2_2_2` | **-1.15** [-1.30, -1.00] (20/0/0) | +0.10 [0.00, +0.30] (0/19/1) |
| E2a `indep` | `CGOF_1_2_2_2_OF - WRR_1_2_2_2` | **-1.20** [-1.40, -1.05] (20/0/0) | +0.10 [0.00, +0.30] (0/19/1) |
| E2a `indep` | `Class_6_1 - CGOF_1_2_2_2_OF` | **-2.05** [-2.25, -1.85] (20/0/0) | **+1.90** [+1.70, +2.00] (0/1/19) |
| E2a `indep` | `Class_12_2 - CGOF_2_4_4_4_OF` | **-1.95** [-2.10, -1.80] (20/0/0) | **+3.80** [+3.40, +4.00] (0/1/19) |
| E2a `indep` | `CGOF_1_2_2_2_RR - CGOF_1_2_2_2_OF` | -0.05 [-0.15, 0.00] (1/19/0) | **+0.95** [+0.85, +1.00] (0/1/19) |
| E2a `indep` | `CGOF_1_2_2_2_OF - RR1` | **-4.30** [-4.55, -4.05] (20/0/0) | +2.05 [+2.00, +2.15] (0/0/20) |
| E2a `indep` | `CGOF_1_2_2_2_OF - RR10` | **-5.50** [-5.80, -5.15] (20/0/0) | **-11.50** [-12.00, -10.60] (20/0/0) |
| E2a `indep` | `CGOF_1_2_2_2_OF - Main_10_10` | **-8.65** [-9.65, -7.65] (20/0/0) | **-5.90** [-6.00, -5.70] (20/0/0) |
| E2b `sync` | `CGOF_1_2_2_2_OF - WRR/IWRR` | **-1.00** [-1.00, -1.00] (20/0/0) | 0.00 (0/20/0) |
| E2b `sync` | `Class_6_1 - CGOF_1_2_2_2_OF` | **0.00** (0/20/0) | **0.00** (0/20/0) |
| E2b `sync` | `CGOF_1_2_2_2_RR - CGOF_1_2_2_2_OF` | **0.00** (0/20/0) | **0.00** (0/20/0) |
| E2b `sync` | `CGOF_1_2_2_2_OF - RR1` | **-4.00** [-4.00, -4.00] (20/0/0) | +3.00 [+3.00, +3.00] (0/0/20) |
| E2b `sync` | `CGOF_1_2_2_2_OF - RR10` | **-4.80** [-5.00, -4.60] (20/0/0) | **-18.30** [-18.90, -18.00] (20/0/0) |
| E2b `sync` | `CGOF_1_2_2_2_OF - Main_10_10` | **-24.80** [-25.00, -24.60] (20/0/0) | -4.00 [-4.00, -4.00] (20/0/0) |
| E2c `ready090` | `CGOF_1_2_2_2_OF - WRR/IWRR` | **-1.30** [-1.50, -1.10] (20/0/0) | +0.05 [-0.10, +0.20] (1/17/2) |
| E2c `ready090` | `Class_6_1 - CGOF_1_2_2_2_OF` | **-2.30** [-2.50, -2.10] (20/0/0) | **+4.00** [+3.45, +4.45] (0/1/19) |
| E2c `ready090` | `CGOF_1_2_2_2_OF - RR1` | **-4.85** [-5.05, -4.65] (20/0/0) | +1.45 [+1.15, +1.75] (0/1/19) |
| E2c `ready090` | `CGOF_1_2_2_2_OF - RR10` | **-5.25** [-5.60, -4.90] (20/0/0) | **-11.80** [-12.55, -10.90] (20/0/0) |
| E2c `ready090` | `CGOF_1_2_2_2_OF - Main_10_10` | **-8.00** [-8.80, -7.25] (20/0/0) | **-6.70** [-7.25, -6.20] (20/0/0) |

**E2 誠實且深層的科學發現（必須完整寫入 V9，不可選擇性隱瞞）**：
1. **為何 `CGOF_1_2_2_2` 在三個 burst 工況皆穩定擊敗靜態輪詢 `WRR` / `IWRR`**：
   - 在完全相同的 `(1/7, 2/7, 2/7, 2/7)` 飽和頻寬分額下，`CGOF_1_2_2_2_OF` 比 `WRR_1_2_2_2` / `IWRR_1_2_2_2` 穩定改善 Sparse P99 **`-1.00..-1.30` cycles**（E2a/E2b/E2c 皆 **20/20** 全勝），同時維持幾乎相同的 Heavy 最大間隔（`5.10/7.00/7.60` vs `5.00/7.00/7.55`）。原因是靜態框格 `WRR/IWRR` 依固定輪詢順序步進，遇突發抵達時會先輪到 Heavy Slot 或空轉推進框架；CGOF 的 per-host carry-over 額度與資格即時挑選可立刻給予剛恢復資格之 Sparse 主機連續兩次發送。
2. **為何孤立突發下 `Class_6_1` 的 Sparse P99（10.30 / 13.15）反而優於 `CGOF_1_2_2_2_OF`（12.35 / 15.45）**：
   - 這揭露了**類別共享額度（class-level bandwidth borrowing）**與**逐主機隔離（per-host strict cap）**的根本權衡！
   - 在 E2a / E2c 單一 Sparse 主機突發 8 筆請求時，另外兩台 Sparse 主機處於空閒。類別級 `Class_6_1` 將原本屬整個 High 類別的 **6 次額度**全部借給單一突發 Sparse 主機，使其一口氣排出 6 筆（僅插 1 筆 Heavy，再排完剩餘 2 筆），故 Sparse `a2f` 壓低至 `1.34`、`P99 = 10.30`；相對地，`CGOF_1_2_2_2` 強制執行逐主機權重配額 `[1,2,2,2]`，每回合僅給予單一 Sparse 主機 `2` 筆額度（相對於 `1` 筆 Heavy 額度；跨 refill 邊界連續兩回合至多可連續排出 `4` 筆該 Sparse 主機請求後才再度輪到 Heavy），無法借用另兩台空閒同儕的 4 筆額度，故 Sparse P99 為 `12.35`，並將 20 顆種子的 Heavy ready gap 均值壓在 `5.10`（單次種子最大值為 `5` 或 `7`，相較 `Class_6_1` 的均值 `7.00`）！當加入 `ready_p=0.90` 反壓時（E2c），`Class_6_1` 的 Heavy wall gap 擴大到 **`11.60`**，比 `CGOF`（`7.60`）惡化 **`+4.00` cycles**（19/20 seeds 變差）；另在 E2a／E2b 中，`Class_12_2` 的 Heavy gap 亦達 `13.00`。
   - 當三台 Sparse 主機**同時突發（E2b）**、沒有閒置同儕可供借用時，類別總額度 `6` 均分為每主機 `2` 次，與 `CGOF_1_2_2_2` 在數學上等價，因此兩者 **20/20 完全平手**（`P99 = 27.00`、`Heavy gap = 7.00`）。
   - V9 必須據此將核心主張精準校準為：**CGOF 並非在所有突發工況都絕對壓倒 class-level `6:1`，而是透過 per-host weighted credit-carryover 提供「可預期且隨同儕行為解耦的 Heavy 間隔上界 + 高負載持續競爭穩定性（`p1-sparse`: Class 6:1 `3.25` (gap `9.65`) vs CGOF (2:1, OF) `3.45` (gap `9.20`), WRR `5.50` (gap `8.20`) / IWRR `5.45` (gap `8.20`)）」；若允許單一孤立突發借用閒置同儕頻寬以極端壓低 Sparse P99（且在 `p1-sparse` 中亦將 Heavy gap 由 `9.20` 放寬至 `9.65`），才選擇 class-quota。**
3. **`CGOF_1_2_2_2_RR`（無時間戳 Eligible-RR）之重大結構性啟示**：
   - 與 `CGOF_1_2_2_2_OF`（需全主機 timestamp + 比較樹）相比，`CGOF_1_2_2_2_RR` 在 E2a 的 Sparse P99 為 `12.30` vs `12.35`（`-0.05 [-0.15, 0.00]`，19/20 平手、1 勝），僅在 Heavy max gap 微增 `+0.95` cycles（`6.05` vs `5.10`）；在 E2b 則 **20/20 完全平手**（P99 `27.00`、Heavy gap `7.00`）。這為 Track 2 **E3b（移除 $N{=}16$ timestamp comparator tree 以消除 Table 5 timing cliff）** 提供了最強烈的理論動機！

---

## 3. Track 1 — ECE 509 V9 逐章改寫與排版藍圖

> 目標檔案：`docs/final-report/main-v9.tex`、`docs/final-report/sections/hotnets-body-v9.tex`、`docs/final-report/generate_v9_figures.py`（V8 檔案保持唯讀不動）。

### 3.1 審稿缺失（Major-1..4, Important-5, Major-6, Important-7）到 V9 改寫對照表

| 編號 | V8 問題位置與性質 | V9 具體改寫與數據補強方案 | 預計篇幅影響 |
|---|---|---|---|
| **Major-1a** | **§5.1**（N4 Burst RTL）停在「seven High turns expire」，未推導延遲與間隔公式 | 插入 1 段 **Queueing Mechanism Bridge**（英文寫作骨架如下）：計算 Host 0 FIFO 飽和與 `Main` 8-req burst 遭遇剩餘 Low/High hysteresis 之行為——僅排出部分請求後其餘 6 筆必須跨越 10 週期 Low 視窗才完成（解釋 `sparse_p99 = 21.05`）；`RR10` 單次量子為 10 足以清光單台 8-req burst，但多台重疊突發時可插入至多 30 筆其他主機傳輸（20 種子實測每輪最大 Heavy 間隔均值為 `17.00` 週期，單次種子最高達 `25` 週期）；`CGOF (2:1)` 每回合配 1 筆 Heavy 與至多 $3 \times 2 = 6$ 筆 Sparse 額度，跨回合界線至多插入 $2 \times 6 = 12$ 筆 Sparse 傳輸（always-ready 突發 20 種子實測最大間隔均值為 `5.10` 週期），同時將 P99 壓至 `12.35`。 | +1 段（~90 words） |
| **Major-1b** | **§5.3**（N16 Synchronized Model）缺乏工作保守期望排空時間推導 | 插入工作保守期望排空時間推導：15 台 Sparse 主機同週期各發 8 筆共 `120` 筆，決定性最小排空時間為 `120` 週期，於 Bernoulli `ready_p = 0.90` 下之期望工作保守排空時間為 $120 / 0.90 = 133.3$ 週期，精準解釋為何 `RR1`（`145.05`，原 `forced_ready` `144.95`）、`RR10`（`142.45` / `142.40`）、`CGOF (2:1)`（`140.45` / `140.40`）全部聚集於該尺度附近，而 `Main` 因浪費 50% 回合給 Heavy（僅發 Low）導致 P99 倍增至 `274.50`；同時以單回合 `30` 筆 High 額度之期望間隔尺度 $30 / 0.90 = 33.3$ 週期（實測均值 `39.50`）解釋 CGOF 如何把 Heavy gap 控制於單回合尺度（對比 `RR10` 的 `140.15`）。 | +1 段（~85 words） |
| **Major-2** | 全文（摘要、§3、§5.1、§5.3、Table 5、§6）：`RR1` 行為多數優於 `RR10`，但 Table 5 `RR1` 欄為 `--` | 1. 明示為何原主要實驗／PPA 以 `RR10` 為基線（符合 `Main 10/10` 等量子寬度與專案核准主要九組合成設定；`RR1` 為補充對照）。<br>2. 誠實定位 `RR1` vs `CGOF (2:1)`：在等成本單筆輸出下，`RR1` 已於 N4 獨立突發（`16.65 / gap 3.05` vs `RR10 17.70 / 17.00`）、N16 `per-host/random`（`28.10 / gap 6.45` vs `29.10 / 31.30`）、N16 `fixed-total`（`5.75 / 4.85` vs `14.45 / 6.75`）與 N16 `sync-15` Heavy gap（`21.90` vs `140.15`）明顯勝出 `RR10`。<br>3. 精確表述 `CGOF (2:1)` 相對 `RR1` 的實質增益：N4 獨立突發 P99 再降 `4.30` 週期（`16.65 -> 12.35`）、N16 `per-host/random` 再降 `6.65` 週期（`28.10 -> 21.45`），代價是輕微放寬 Heavy max gap（`3.05 -> 5.10` 與 `6.45 -> 9.75`）；在 N16 `sync-15` 則從 `145.05` 降至 `140.45`（僅 `-4.60` 週期，主體由 `133.3` 週期期望排空時間主導）。<br>4. 明載 `RR1` SAED32 合成尚未執行（留待 Track 2 E3a，不可推估其面積）。 | 分散於 §1/§3/§5/§6（~80 words） |
| **Major-3a** | **§5.2** 未交代 `p1-sparse` 工況參數，亦未整合圖 4(a) 中的 `WRR`/`IWRR` | 明列 `p1-sparse` 完整設定（`20,000` cycles、Bernoulli `heavy_p=1.0`, `sparse_p=0.05` per source, `ready_p=0.90`, 總負載過載 $\rho = 1.28$）。顯式在正文引述圖 4(a) 的 `WRR (5.50, gap 8.20)` 與 `IWRR (5.45, gap 8.20)`（均劣於 `Class (6:1) 3.25, gap 9.65` 與 `CGOF (2:1, OF) 3.45, gap 9.20`），並**納入本次 E2 結果**：補齊 E2 `(1/7, 2/7, 2/7, 2/7)` saturated calibration，呈現 CGOF 在 8-req burst 下勝過 `WRR/IWRR`（`-1.00..-1.30` 週期，20/20 勝），並誠實解析孤立突發下 `Class_6_1` 的 class borrowing 現象（E2a P99 `10.30` vs `12.35`，E2c Heavy wall gap 惡化 `+4.00` 週期至 `11.60`）以及同期突發平手（E2b 20/20 tie `27.00`）。 | +2 段含 E2 小表（~160 words + 小表） |
| **Major-3b** | **§5.2 (`L151`, `L155`)** 缺少過渡銜接與具名結論 | 在 `L151` 前加上過渡句：「To test whether per-host weighting introduces overhead when all hosts share equal priority (`[1,1,1,1]` vs `[2,2,2,2]` at doubled round length), we compare all-High near-load RTL variants」；在 `L155`（`21,874,605` active cycles and zero drain）明確點名三個受測排程器（**`Main`、`CGOF (1:1)`、`CGOF (2:1)`**）並總結：三者在該 all-High 工況下均不發生排空停滯，確認均等高優先權時雙倍回合權重無吞吐懲罰。 | ~45 words |
| **Major-4a** | **§5.3 (`screen.py:80`)** `forced_ready` 與 `ready_p=0.90` 描述落差 | 引述本次 **E1a（`MODEL_ONLY`）**：在 `per-host/random`、`per-host/sync-15` 與 `fixed-total/random` 三組工況下，把 drain 期從 `forced_ready` 修正為 `continued_p090` 後，`drain_cycles` 如預期依 $1/0.90$ 增加（`+0.45 / +5.25 / +12.65`），而 **`sparse_p99` 均值變動 $\le 0.15$ 週期（同步工況下每政策至多 2/20 種子對位移 1–2 週期）且 `heavy_max_gap` 不變（random/fixed-total 為 20/20 ties）**，直接消除方法論疑慮並修正 V9 敘述使其明示原始腳本 drain 條件。 | ~70 words |
| **Major-4b** | **§5.3（Table 4）** 負載與同步變因糾纏、隱藏 `CGOF (1:1)` | 納入 **E1b（`MODEL_ONLY`）** `sync_hosts ∈ {1, 4, 8, 15}` 掃描作為 §5.3 第二張圖／子表，在固定 $\rho=0.997$、burst=8 下孤立出同步效應；並將 **`CGOF (1:1)`** 顯式納入 Table 4 主表，呈現其 `per-host/random` 表現（`27.55 / 6.70`）與 `RR1`（`28.10 / 6.45`）幾乎一致，突顯 **2:1 權重配比**才是促成 `21.45` P99 跨越的關鍵。 | +1 小圖或子表 + ~80 words |
| **Important-5a** | **Table 3** Host 0 `239,102.55` 未解釋明細 | 補充拆解：`239,102.55 = 239,087.55 (g2a) + 15.00 (a2f)`，說明千萬週期訓練後於 Arm A 測量首週期上游 Host 0 Producer 累積 `233,699–235,178` 筆積壓並於測量期緩增，使測量期 Heavy 請求平均承受 `239,087.55` 週期入隊前等待與 `15.00` 週期滿載 16-entry FIFO 延遲，並非排程器內部異常。 | ~35 words |
| **Important-5b** | **`FAI-ImmBuf`**（`21.35` vs `21.05`）與 **`BLISS-inspired`**（`1.15 -> 33.00`）僅報數字未釋因 | 各補 1 句機理解說：(1) `FAI-ImmBuf` 依目標優先權 Buffer 模式保有 `KEEP`/idle 狀態維持能力，但在訓練後立即飽和的 Host 0 與 Low 視窗交錯下仍呈與 `Main` 相近的 `21.35` P99；(2) `BLISS-inspired` 在 Arm B 高飽和爭搶中於 **89.3%** 的週期（對應 `MODEL_ONLY` 重播驗證重現 RTL P99 `33.00`）觸發全體 4 主機同時入黑名單並退化為 FCFS 後備機制，導致 Sparse P99 劇烈惡化。 | ~50 words |
| **Important-5c** | **Table 5** $N{=}16$ `RR10` (`18.694 ns`) vs `Main` (`1.158 ns`) / `CGOF` (`1.249 ns`) 時序斷崖 | 明示 Table 5 setup slack 數據證明 **$N{=}16$ 時序關鍵路徑並非 CGOF 新增的 2-bit per-host credit（`Main` 與 `CGOF 2:1` 在 N16 幾乎同為 `1.158 ns` vs `1.249 ns`）**，而是 `Main` 與 `CGOF-OF` 共用的全主機到達時間戳（arrival timestamps）與比較樹（comparator tree），直接導向 §6「未來 work：以 Eligible-RR 移除時間戳以換回 `>15 ns` 裕度」的前瞻設計建議（並對應 Track 2 E3b）。 | ~60 words |
| **Major-6** | **排版與頁面配置**（`hotnets-body-v8.tex:215` `\newpage` 導致 p.6 空 40%、Table 5 被推至 p.7 §6 後） | 1. **刪除 `L215` 之 `\newpage`**（改以調整段落密度、適當縮減非關鍵重複敘述或微調圖高讓 §5–§6 自然接續至 Reference 前）。<br>2. 將 Table 1–5 與 Fig. 1–5 程式碼位置提早放至對應首次討論段落之**前或頂部**，配合 `[t]` / `[tb]` 確保圖表落於討論當頁或次頁頂部，消除 Table 5 落於結論之後的飄移。<br>3. 若新增 E1b／E2 數據導致超過 6–7 頁空間預算，將 V8 冗餘重複敘述精簡並用緊湊多欄表格收斂於乾淨無 `\newpage` 的 **7 頁（含參考文獻與附註）或規格允許之定稿頁數**，且必須維持 `0 overfull/underfull hbox/vbox warnings`。 | 淨結構優化，無空白頁欄 |
| **Important-7** | **圖表與標題品質缺陷**（Figs. 2, 3, 4(a), 5, Table 5） | 1. **Fig. 2**：明確標註該軌跡為「單一代表性隨機種子（single representative run）」，並於說明解釋 Pre-FIFO serialization lower bound $3.50$（`(0+1+...+7)/8 = 3.50`）與最大同週期排隊深度 `7`。<br>2. **Figs. 3 & 5**：補充明確的**圓圈半徑／面積比例圖例（circle-size legend）**，清楚標示面積或頻寬／gap 對應尺度。<br>3. **Fig. 4(a)**：於 `p1-sparse` 左子圖補畫 **Heavy max gap（橘色菱形標記 / 右軸）**，使其與 Fig. 4(b) 視覺對齊；並考慮新增 **Fig. 4(c)**（或獨立圖）呈現 E2 `N4` 8-req burst 對照（`CGOF` vs `WRR/IWRR` vs `Class_6_1` vs `RR1/RR10/Main`）。<br>4. **Table 5 Caption**：統一術語，將 `busy/occasional` 對齊正文的 `Heavy/Sparse`，並明定義 `N4/N8/N16` 與 SAED32 corner/時脈週期 `25 ns`。 | 腳本 `generate_v9_figures.py` 重繪 |

### 3.2 Track 1 V9 逐章寫作指導（具體英文 LaTeX 段落方向）

1. **Title & Abstract（`sections/hotnets-body-v9.tex` 開頭）**：
   - **題旨調整**：保留對 *When Does Per-Host Credit Scheduling Help?* 的精準回答，但收斂宣稱口徑：區分 **sustained Bernoulli contention（`p1-sparse`）**、**isolated single-host bursts（`E2a/E2c`，class-level `6:1` 可藉閒置頻寬壓低 P99 至 `10.30` 但放寬 Heavy gap）**、與 **per-host weighted isolation + bounded Heavy gap（`CGOF 2:1`）**；同時明確把 `RR1` 與 `RR10` 皆納入行為基準線，並點出 N16 時序斷崖來自 time-stamp comparator tree（`1.249 ns` vs `RR10 18.694 ns`）而非 2-bit credits。
2. **§1 Introduction & §2 Background / Problem**：
   - 建立單出口（100% single-transfer, $D{=}16$）與 CXL Type 3 pooling 中「一個 Heavy 主機推擠 $N{-}1$ 個 Sparse 主機」之公平性與尾端延遲矛盾。
   - 提前在 §2 點明 Pre-FIFO `(0+...+7)/8 = 3.50` 序列化下限與工作保守期望排空時間尺度，為 §5 機制橋接鋪路。
3. **§3 Scheduler Taxonomy & Mechanism Design**：
   - 明確區分 **Class-level quota（`Main 10/10`, `Class 6:1`, `Class 12:2`, `FAI-ImmBuf`）**、**Work-conserving per-host round-robin（`RR1`, `RR10`）**、**Static-frame WRR/IWRR**、與 **Per-host CGOF weighted carry-over（`1:1`, `2:1`, `OF` vs `Eligible-RR`）**。
   - **明確解釋為何選擇 `RR10` 作為主表（Table 5）SAED32 合成基線，同時於行為實驗對照 `RR1`**：因 `RR10` 對應 `Main 10/10` 相同量子尺度並屬於已核准主體設計點；而補充行為指標納入 `RR1` 能更嚴苛檢驗「純粹單拍輪轉」與「2:1 加權 carry-over」間的淨貢獻（$N{=}4$ `-4.30`、$N{=}16$ random `-6.65` 週期）。
4. **§4 Methodology & Verification Boundary**：
   - 明列 `MODEL_ONLY` vs `RTL_SIM` vs `SAED32_DC_PT_FM` 標籤規則。
   - 主動揭露並用 **E1a** 證實 N16 model `drain_cycles` 差異（改採 `continued_p090` 而非原始腳本的 `forced_ready` 時，主要加長 `drain_cycles`，`heavy_max_gap` 全數不變，`sparse_p99` 於 random/fixed-total 為 20/20 平手、於 sync-15 均值位移至多 `0.15` 週期且每政策至多 2/20 對位移 1–2 週期）。
   - 寫明 Table 3 Host 0 `239,102.55`（`239,087.55 g2a + 15.00 a2f`）來源自 Arm A 上游積壓。
5. **§5 Evaluation（四小節核心重整）**：
   - **§5.1（$N{=}4$ Trained Burst RTL + Mechanism Bridge）**：呈現 Table 3、補上 `Main / RR10 / RR1 / CGOF` 排隊機制橋接推導、並於 Fig. 2 補齊 single representative run 與 `3.50 / 7` 解析說明、以及用 1 句各解釋 `FAI-ImmBuf`（`21.35`）與 `BLISS-inspired`（`33.00`，對應 `MODEL_ONLY` 重播顯示 89.3% 全黑名單回退 FCFS）。
   - **§5.2（Matched-Share Controls：`p1-sparse` 與 E2 8-Request Burst 雙工況對比）**：補齊 `p1-sparse` 参数與 `WRR/IWRR` 數據、Fig. 4(a) 補橘色菱形 Heavy gap、加入 E2 飽和校正 `(1/7, 2/7, 2/7, 2/7)` 與表 E2-1/E2-2（如實解析孤立突發 `Class_6_1` class-borrowing vs `CGOF` 嚴格 per-host Heavy 邊界 + E2b 20/20 平手 + 穩定擊敗 `WRR/IWRR`），加上 `L151` 過渡句與 `L155`（`21,874,605` active cycles）具名結論。
   - **§5.3（$N{=}16$ Scale, Synchrony Decomposition & Drain Control）**：表 Table 4 新增 **`CGOF (1:1)`** 列、加入 $120/0.90 = 133.3$ 與 $30/0.90 = 33.3$ 推導、嵌入 **E1a** 排空敏感度結論與 **E1b** `sync_hosts ∈ {1, 4, 8, 15}` 曲線／表（呈現 `-6.10 -> -4.55` 穩定絕對削減與百分比壓縮機制）。
   - **§5.4（Hardware Cost, Timing Cliff & Timestamp Tradeoff）**：統一 Table 5 caption（`Heavy/Sparse`, `N4/N8/N16`）、維持 `RR1` 欄位為待補並明確歸因 N16 `18.694 ns` $\to$ `1.158/1.249 ns` 的 setup slack 斷崖為 timestamps + comparator tree；接著引述 E2a `CGOF_1_2_2_2_RR`（Sparse P99 `12.30` vs `12.35`, Heavy gap `6.05` vs `5.10`; E2b 20/20 tie `27.00 / 7.00`）作為硬體最佳化的實證動機（`MODEL_ONLY` 階段）。
6. **§6 Discussion / Limitations & §7 Conclusion**：
   - 直接接續排版（絕不插 `\newpage`），誠實列出當前限制：`RR1` 尚無 SAED32 實測數據、$N{=}16$ `CGOF` 目前為 `MODEL_ONLY`（RTL 留待 Track 2 E4）、`Eligible-RR` 尚未於 SAED32 證實時序回彈（留待 Track 2 E3b）。

### 3.3 Track 1 V9 編譯與驗收標準（Acceptance Criteria）

1. `docs/final-report/generate_v9_figures.py` 必須以 SHA-256 鎖定所有上游證據檔（含 `artifacts/implementation/v9-model-controls-20261128/manifest.json` 及其來源數據）。
2. `pdflatex --disable-installer -interaction=nonstopmode -halt-on-error -file-line-error` 兩次編譯後，`0` unresolved references、`0` citation warnings、`0` overfull/underfull box warnings。
3. 人工目視檢查 PDF 每一頁：無 40% 以上異常留白、每張圖表皆出現在討論所在頁或緊鄰次頁頂部、Figs. 3 & 5 具備圓圈大小圖例、Fig. 4(a) 具 Heavy gap 橘色菱形標記。
4. 逐字核對所有證據標籤，確認沒有將任何 `MODEL_ONLY`（E1/E2/E1b/CGOF-RR）誤寫為 `RTL_SIM` 或 `SAED32_DC_PT_FM`。

---

## 4. Track 2 — 進階投稿強化實驗規格 (Executable Specs: E3a -> E3b -> E4)

> 本節為頂會／期刊投稿級補強規劃，須依序通過 Go/No-Go 閘門後方可投入遠端 FastX EDA 或長時程 RTL 模擬。任何對 `rtl/` 或 `sim/` 的授權修改均必須依 `AGENTS.md` 委派 Claude Code (`rtl-agent-team`) 並使用 `claude-opus-5-5` + **medium** effort，Codex 負責唯讀審查與驗證。

### 4.1 E3a：`RR1` SAED32 DC + PrimeTime + Formality（可選 $N{=}4$ SAIF 功耗）

- **實驗目標**：填補 Table 5 `RR1` 欄位的 `--` 缺口，以實測 SAED32 面積／時序／等效證明 `RR1`（無時間戳、quantum=1）與 `RR10`、`Main`、`CGOF (2:1)` 在 $N{=}4, 8, 16$ 的真實硬體成本差異，回答審稿人「為何不用接近免費的 `RR1`？」之核心質疑。
- **RTL 現狀檢核**：`rtl/top/switch_top.sv:87-88, 127-130` **已原生支援 `RR_QUANTUM=1`**（`L_RR_QUANTUM_PRIMARY = 10; L_RR_QUANTUM_SUPP = 1;`，`POLICY=1` 且 `L_TS_EN=0`），**無需修改任何 `.sv` 檔**！
- **腳本微調需求（非破壞性 opt-in）**：
  - `scripts/prepare_ppa_run.py:40,43` 目前硬編碼 `POLICIES = {"fcfs": 0, "rr": 1, "fai-main": 2}` 與 `RR_QUANTUM = 10`，需加入 CLI 旗標（例如 `--rr-quantum 1`，預設維持 `10` 不破壞既有批次流程）並允許 `rr1` 標籤輸出。
  - 若執行 SAIF 功耗量測，`sta/power_pt.tcl:44` 目前檢查 `if {$::PARAM_RR_QUANTUM != 10 ...}`，需同樣改為可接收 `{1 10}`（預設批次仍驗證 `{10}`）。
- **Pinned EDA 環境與規格**：
  - 遠端環境：FastX Synopsys Design Compiler / PrimeTime / Formality（`W-2024.09` 工具鏈，維持不把 PDK / `.db` / 授權複製進 repo）。
  - 合成 Profile：`syn/profiles/saed32-rvt-tt-25ns-forqa-cap075-v2.json`
    - Profile SHA-256：`6f4777f001fba4e80c28ebda22bd071bc316d6ff3b2b267ff688145d8aa9774d`
    - 目標製程庫：`saed32rvt_tt0p78v25c.db`（SHA-256：`844d4474c02f771189fef1f57130f1fa9115760b1bb5cd235feedce86f434094`）
    - 時脈週期：`25.0 ns`（`40 MHz`），保留完整 FIFO 儲存與仲裁邏輯（禁止 blackbox FIFO，禁用 NAND2 換算）。
- **執行矩陣與留存證據**：
  - 必跑：`N ∈ {4, 8, 16}`、`POLICY=1, RR_QUANTUM=1` 之 DC 綜合 + PT STA + Formality RTL-vs-netlist 等效驗證。
  - 可選（成本許可時）：`N=4` 代表性 VCD/SAIF（由訓練後 workload 產生）投入 `power_pt.tcl` 取得切換功耗。
  - 證據留存：指令、Git revision、工具版本、corner、完整 log、exit status、timing/area/equivalence 報告放於 `.setup-logs/` 或對應 PPA 報告目錄。

### 4.2 E3b：Timestamp-Free `CGOF-Eligible-RR` 兩階段硬體探索

- **動機與 E2 支撐**：E2a 已證實無時間戳 `CGOF_1_2_2_2_RR` 與 `CGOF_1_2_2_2_OF` 在 N4 8-req bursts 表現幾近無差別（P99 `12.30` vs `12.35`，Heavy max gap `6.05` vs `5.10`；E2b 20/20 完全平手），極有潛力消除 Table 5 $N{=}16$ setup slack 斷崖（`1.249 ns`）。
- **現有 RTL 瓶頸定位**：
  - `rtl/experimental/cxl_cgof_sched.sv:24-25` 在 `ELIGIBLE_RR=1` 時已忽略 `i_head_ts`，但 `rtl/experimental/cgof_unit_top.sv:66, 184-199` 目前**寫死 `localparam bit L_TS_EN = 1'b1;`**，無條件在全 $N$ 個 `cxl_desc_fifo` 中實體化 `ts_mem_q` 及 `gen_arrival_ts.arrival_cnt_q`（相對 `rtl/common/cxl_desc_fifo.sv:14-15, 118` 只要 `TS_EN=0` 即可完全移除時間戳暫存器與計數器）。
- **兩階段 Gate 流程**：
  - **Stage 1（零 RTL 修改預檢，FastX DC）**：先於現有 `cgof_unit_top`（`ELIGIBLE_RR=1`）直接做 DC 合成或檢查既有報告，確認 Design Compiler 是否已能透過 dead-code elimination 自動修剪未被 `cxl_cgof_sched` 讀取的 `ts_mem_q` 與比較樹，並量測 `N=4, 8, 16` 實得面積與 PT slack。
    - *若 Stage 1 已自動完全剪除且 N16 slack 顯著回升* $\to$ 直接記錄此綜合結果並跳過 Stage 2。
    - *若 Stage 1 顯示 `ts_mem_q` 仍部分殘留或因跨階層未被剪淨* $\to$ 進入 Stage 2。
  - **Stage 2（條件式 Additive RTL 參數化 + 驗證 + PPA）**：
    - 經 `rtl-agent-team` 委派 `claude-opus-5-5`（medium effort），在 `rtl/experimental/cgof_unit_top.sv` 新增條件式參數 `localparam bit L_TS_EN = (ELIGIBLE_RR == 0);`（不影響 `ELIGIBLE_RR=0` 既有實驗位元行為）。
    - 在 WSL 執行 Verilator lint、cocotb 單元測試、`rtl` vs Python `CGOF_1_2_2_2_RR` 逐週期回歸、以及 $N{=}4$ 8-req burst `RTL_SIM` 確認（目標重現 E2a `~12.30 / 6.05`）。
    - 在 FastX 以相同 SAED32 profile（`25.0 ns`）完成 `N=4, 8, 16` 之 DC + PT + Formality 驗證，檢核 **N16 setup slack 是否從 `1.249 ns` 回彈接近 `RR10/RR1` 水準（`~18+ ns`），以及面積是否大幅下降**。

### 4.3 E4：$N{=}16$ CGOF 獨立 RTL 確認（`E4a` + `E4b`）

- **動機**：目前所有 $N{=}16$ `CGOF` 數據皆為 `MODEL_ONLY`（僅既有 `FCFS/RR1/RR10/MAIN/ALG2/BLISS` 有 `RTL_SIM`）。為使頂會／期刊論文具備一致的 $N{=}16$ RTL 主張，需透過 `cgof_unit_top` 之 cocotb 測試平台執行雙軌 RTL 確認（除非核准並委派 `rtl-agent-team` 進行 `switch_top` 整合，否則僅測試已驗證之獨立介面，不可混稱為 full `switch_top` PPA）。
- **E4a：$N{=}16$, $D{=}16$, $W{=}5,000,000$ Trained RTL（5 顆種子 `509..513`）**：
  - 直接延續既有 `docs/experiments/revision-20261023/N_EXPANSION_RESULTS.md:42-57, 87-100` 基線（該檔案已收錄 seeds `509..513` Arm B Sparse P99 均值：`FCFS 41.8`, `RR1 23.4`, `RR10 24.4`, `MAIN 34.8`, `ALG2 35.2`, `BLISS 41.6`，Heavy share `~88.28%`，`producer_peak_backlog 1,192,524..1,197,154`）。
  - 對相同 seeds `509..513` 跑 **`CGOF (2:1)`**（與選跑 **`CGOF (1:1)`**）`RTL_SIM`，嚴格比對 `cgof_unit_top` RTL vs `ExperimentalSwitchModel` 逐週期輸出，確認 $N{=}16$ 長訓練工況下 `CGOF (2:1)` 是否穩定優於 `RR1 (23.4)` 與 `MAIN (34.8)`。
- **E4b：$N{=}16$ Finite-Heavy Random vs Synchronized RTL（先 Pilot 再多顆種子）**：
  - 採用 **Cost-Freeze 紀律**：先以 **1 顆種子（`18501`）** 執行 Verilator + cocotb wall-time 與波形一致性 pilot（對齊 E1 `continued_p090` 準備狀態與輸入事件序），評估單種子執行時間與 CPU 負載。
  - 若 pilot wall-time 可接受且 bit-exact 對齊 Python 模型，則擴展為多顆隨機種子（建議至少 5 顆與 V9 E1a 對應之錨點種子，成本充裕時擴至 20 顆 `18501..18520`），將 $N{=}16$ `per-host/random` 與 `per-host/sync-15` 的 `CGOF (2:1)` / `CGOF (1:1)` / `RR1` / `RR10` / `Main` 核心結論正式從 `MODEL_ONLY` 升級為 **`RTL_SIM`**。

---

## 5. 整合路線圖、Go/No-Go 閘門與主張升級規則 (Roadmap, Gates & Claim-Upgrade Rules)

### 5.1 階段式執行總表

| Stage | 內容 | 相依前置 | 主要環境 / Agent | Go / No-Go 閘門條件 | 完成後可發布版本 |
|---|---|---|---|---|---|
| **Stage 0（已完成）** | E1a + E1b + E2 `MODEL_ONLY` 對照與本計畫定稿 | — | 本機 Python（已完成） | 300/300 holdout bit-exact；`pytest` 0 fail/skip；E2 `(1/7,2/7,2/7,2/7)` 校正通過 | `V9_REVISION_PLAN.md` |
| **Stage 1（近期目標）** | **Track 1 ECE 509 V9 報告**：撰寫 `main-v9.tex`、`hotnets-body-v9.tex`、`generate_v9_figures.py` 並生成 V9 PDF | Stage 0 | 本機 LaTeX / Matplotlib + Codex review | `pdflatex` 0 warnings/boxes；刪除 `\newpage`；補齊 Major-1..4 / Important-5..7 | **ECE 509 最終 V9 報告** |
| **Stage 2（Track 2 首站）** | **E3a**：`RR1` SAED32 `N=4/8/16` DC+PT+Formality（可選 N4 SAIF 功耗） | FastX 可連線性確認；`prepare_ppa_run.py` opt-in 支援 | FastX EDA + Codex wrapper 調整 | Formality PASS、PT setup/hold clean、PPA 與 V8 Table 5 同一 `saed32-rvt-tt-25ns` profile | 填補 Table 5 `RR1` 空白 |
| **Stage 3（Track 2 核心創新硬體閉環）** | **E3b**：`CGOF-Eligible-RR` Stage 1 DC 剪枝檢驗 $\to$ 條件式 Stage 2 `L_TS_EN` 參數化 (`claude-opus-5-5` medium) + cocotb + SAED32 PPA | Stage 2（確保 FastX 流程健康）+ E2a/E2b 數據已確認 | `claude-opus-5-5` (medium) RTL + WSL Verilator + FastX EDA | Verilator lint + cocotb regression PASS；N16 `Eligible-RR` PPA 完成 Formality 與 STA | 投稿版可主張「無時間戳 CGOF 消除 N16 時序斷崖並逼近 RR 成本」 |
| **Stage 4（Track 2 大規模 RTL 終局）** | **E4a**：`N16 D16 W5M` Trained RTL（seeds `509..513`）<br>**E4b**：`N16` Finite-Heavy RTL（先 1-seed pilot 再多顆） | Stage 0 驗證過 E1 `continued_p090` trace | WSL Verilator + cocotb（如需改 `switch_top` 則交 `claude-opus-5-5` medium） | Pilot bit-exact 吻合參考模型且執行時間落在預算內（Go），否則退回 N16 代表性種子對 | 投稿版可將 N16 CGOF 從 `MODEL_ONLY` 升級為 `RTL_SIM` |

### 5.2 主張升級規則（Claim-Upgrade Rules）

| 關鍵論文主張 | 目前最高可用證據等級 | 在該等級下 V9 唯一合法說法 | 升級至進階投稿強主張所需門檻 |
|---|---|---|---|
| **CGOF 在 N16 `per-host/random` / `sync-15` 降 P99 並防範 RR10 Heavy 飢餓（及 E1a/E1b 結論）** | `MODEL_ONLY`（`holdout` + E1a/E1b） | 明載係基於與 N4 RTL bit-accurate 對齊之週期級 Python 模型推論 | 完成 **E4a + E4b** 並通過 zero-mismatch RTL/model cross-check 后，始可稱 N16 **`RTL_SIM` 實證** |
| **CGOF (2:1) 在 8-req burst 下勝過 matched-share WRR/IWRR，且與 Class_6_1 呈「隔離 vs 借用」權衡** | `MODEL_ONLY`（E2 600 jobs；`p1-sparse` 亦為 `MODEL_ONLY`） | 明示係在 saturated `(1/7,2/7,2/7,2/7)` 校正下之模型對照結果；誠實報告 E2a/E2c 中 `Class_6_1` 因共享借用獲得更低 burst P99（代價為 Heavy wall gap `+4.00`） | 選取關鍵配置於 WSL cocotb 跑通 RTL 驗證（尤其若將 `WRR`/`Class_6_1` 視為競爭基線） |
| **`RR1` 為比 `RR10` 更強的行為競爭基線，且 `CGOF (2:1)` 僅較 `RR1` 再小幅降 P99（N4 `-4.30`, N16 `-6.65`）** | `RTL_SIM`（N4 `RR1`, N16 trained `RR1`）+ `MODEL_ONLY`（N16 finite-Heavy） | Table 5 `RR1` **必須維持 `--` / 未合成**，禁止推測 `RR1` 與 `CGOF` 的面積／時序倍數 | 完成 **E3a** 後，方可用實測 SAED32 數字比較 `CGOF` 與 `RR1` 之面積／時脈代價 |
| **`N16` 時序斷崖源於時間戳與比較樹；以 Eligible-RR 移除時間戳可在不犧牲突發 P99 下取回時序裕度** | `SAED32_DC_PT_FM`（觀察到 Table 5 斷崖原因：`RR10 18.694 ns` vs `Main 1.158 / CGOF 1.249 ns`）+ `MODEL_ONLY`（E2a/E2b `CGOF_1_2_2_2_RR` 行為近無損） | V9 只能寫「時間戳與比較樹是 N16 斷崖主因（PPA 事實），而模型顯示改用 Eligible-RR 僅微增 0.95 週期 Heavy gap（模型推論），是極具潛力的硬體削減方向」 | 完成 **E3b（Stage 1/2 + SAED32 DC/PT/Formality）** 後，方可將時序回彈與面積縮減升格為 **`SAED32_DC_PT_FM` 實證貢獻** |
