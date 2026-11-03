# v2 pilot 實測成本修正

日期：2026-11-04。狀態：**COST_MODEL_REVISED_PENDING_APPROVAL**。

## 實測

seed 7301 的完整 W5M pilot 於 2026-11-03T18:29:00Z 啟動（30 個 model jobs、
7 個 worker、完整 Metrics＋RoleBook＋physical-source 記帳）。
第一個完成的 job（multi-window isolated CGOF(1:1)，21,873,605 active cycles）
回報 `wall_s = 8,155.4`，即 2.265 h／job。

凍結 v2 的成本模型是 0.3473 h／job（21,876,819 ÷ 17,500 cycles/s ÷ 3600），
來自只跑 200,000 cycles、未跨任何 W5M close 的 bench 外推。
實測為模型的 **6.5 倍**，換算約 2,682 cycles/s。
先前 7 個並行 probe 用輕量記帳在相同併發下達 19,000 cycles/s，因此差異
主要來自完整記帳，而非 WSL 或 7-process 併發；確切成本集中在哪個
collector（backlog／occupancy Summary、cohort、RoleBook histogram）尚未
以 profile 分離。

## 對計畫的影響

| 階段 | 凍結估計 | 依實測重算 |
| --- | ---: | ---: |
| pilot 30 model jobs（7 workers） | 1.75 h | 約 11.4 h |
| 確認 600 model jobs（7 workers） | 26.25 h | 約 198 h |
| G1／P／C 合計 job-hours | 236 | 約 1,540 |
| 機器 wall（線性） | 42.8 h | 約 210 h |

凍結協定規定「預估超支則停止、另提修訂」，因此不得把 6.5 倍成本當成
已核准預算繼續跑完確認階段。pilot 本身仍持續，用於取得模型側資料、
完成 A3 的 G-EQ，以及量測完整 30 jobs 的實際分佈；確認階段不啟動。

## 待決修訂方向

1. **profile 先行**：對單一 W5M job 做 cProfile，分離 Metrics／RoleBook／
   cohort／SourceBook 的成本，再決定是否把 backlog／occupancy Summary
   改成抽樣或關閉（會改變可比欄位，需重新凍結）。
2. **接受較高預算**：若欄位不可削減，確認階段約需 198 h 機器時間，
   必須先修訂 v2 的成本表與硬上限，再啟動。
3. **縮小矩陣**：例如 isolated lane 每案例每 seed 只跑一次（需先通過
   T2 invariance gate），可省約 1/3 model jobs，但仍需重新凍結。

在上述任一方向被核准前，只完成 pilot 與 A3 錨點，不進入 7401–7420。
