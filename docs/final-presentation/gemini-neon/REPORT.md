# ECE 509 期末報告簡報交付報告（`gemini-neon` 獨立版本）

**結論：** 本版本（`gemini-neon`）已全部製作完成並通過自動化結構驗證（`validate.py`）、字數與禁忌詞稽核，以及全部 26 頁轉檔預覽圖之逐頁視覺檢查與第二輪修訂。

- **PPTX 路徑：** `docs/final-presentation/gemini-neon/deck/ECE509_Final_Presentation.pptx`
- **投影片頁數：** 共 **26 頁實體投影片** — 包含 **11 頁邏輯主投影片**（展開為 **17 幀**漸進步驟頁）+ **1 頁 Q&A 停留頁（實際暫停頁，無口白）** + **1 頁 Backup 分隔目錄頁** + **7 頁 Backup 投影片（B1–B7）**
- **口白總字數：** **867 字**（低於 880 字上限；完全同步嵌入於 PPTX 第 1–17 頁原生備忘稿中）
- **預估演講時間：** 以每分鐘 130 字（130 WPM）計算，純口白為 **6 分 40 秒**（Speaker A：502 字 / 3:52；Speaker B：365 字 / 2:49），於 7:00 硬性上限內保留 **約 20 秒**供 6 次建置點擊、10 次換頁與 A→B 交接；另附 5 句標記為 `(Optional)` 之彈性刪減句，全刪可額外省下 **23.1 秒**（50 字）。
- **驗證與檢查結果：**
  - `assets/make_figures.py` 與 `deck/build_deck.py` 皆從乾淨狀態成功執行（exit code 0）。
  - `pptx` skill 之 `validate.py` 回報 `All validations PASSED!`（含原生可編輯 XY 折線圖與三組柱狀圖之 OOXML 檢查）。
  - 自動化腳本確認：全部文字皆使用 `Arial`、最小字級 `16.0 pt`、無殘留佔位符、0 個禁說縮寫（Bulk/Bursty/HP/LP/FCT/P99/SLO/PPA/RTL/SAIF）、嵌入備忘稿字數與 `script.md` 完全一致（867 = 867）。
  - 已採用經獨立驗證之桌面版 **Microsoft PowerPoint 16.0 原生匯出 PDF**（來源：`.setup-logs/implementation/presentation-20261207/gemini-neon/office-render.pdf`，對應未更動 PPTX SHA-256 `840dc4900387aeef7ef1566eaab1d289be269eff6e35c77279d4b891af8c289c`）取代先前 LibreOffice 匯出 PDF，徹底消除 PyMuPDF 讀取時的 `No common ancestor in structure tree` 警告（實測 0 個 MuPDF 警告／錯誤），並據此於原解析度（180 dpi，`2400 × 1350`）全數重製 26 張 PNG 預覽圖且再次目視檢查確認。

---

## 1. 產出檔案清單（全數位於 `docs/final-presentation/gemini-neon/`）

- `assets/make_figures.py`：一鍵重製全部 5 組繪圖（共 10 幀 300 dpi PNG）與 8 張期末報告 PDF 裁切圖（350 dpi PNG），頂端集中標註所有數據與頁碼出處。
- `assets/port-analogy-1.png`, `port-analogy-2.png`（主頁 2，兩步驟）
- `assets/time-scales-1.png`（主頁 3，單步驟，依 `related-work-notes.md` 核對）
- `assets/grant-timeline-1.png`, `-2.png`, `-3.png`（主頁 5，三步驟）
- `assets/burst-fct-1.png`, `-2.png`（主頁 7 備用高解析圖檔；PPTX 內採用原生可編輯 XY 圖表）
- `assets/hardware-cost-1.png`, `-2.png`（主頁 8 備用高解析圖檔；PPTX 內採用三組原生可編輯柱狀圖）
- `assets/report/`：`eq2_formula.png`, `table1_n4_trained.png`, `fig2_multi_bulk.png`, `fig3_load_sweep.png`, `table2_hardware.png`, `table3_h8_metrics.png`, `table4_policy_guide.png`, `fig4_closed_loop.png`
- `script.md`：11 頁完整英文 A/B 口白、點擊記號、舞台提示、逐頁字數與時間表，以及超時刪減清單。
- `qa-notes.md`：14 題快速掃描 Q&A 小抄（最可能 5 題置頂，涵蓋所有 Backup 表格問題及 IRN/Falcon/CXL-CCL/WRR 等課程關聯提問）。
- `deck/build_deck.py`：從 `assets/` 與 `script.md` 完整重製可編輯 PPTX 的建置腳本。
- `deck/ECE509_Final_Presentation.pptx`：最終可編輯簡報檔（16:9，原生文字、形狀、圖表與備忘稿）。
- `deck/ECE509_Final_Presentation.pdf`：桌面版 Microsoft PowerPoint 16.0 匯出之原生 PDF（26 頁、`2,249,093` bytes、SHA-256 `6394b55f1c2548117979e53b32ac75ffb28bac4db973b296d5d6f1aacfdc7688`，零 MuPDF 結構警告）。
- `deck/preview/slide-01.png` 至 `slide-26.png`：由上述原生 Office PDF 以 180 dpi（`2400 × 1350`）重製之全部 26 頁渲染預覽圖。
- `README.md`：重建步驟、逐頁數據溯源總表與人工待辦清單。
- `REPORT.md`：本報告。

---

## 2. 相對 `OUTLINE.md` 所作調整與理由

1. **時間微調（總預算 6:55 → 6:50，口白 6:40）：**
   - Slide 3（0:45 → 0:40）、Slide 5（1:00 → 0:55）、Slide 7（0:50 → 0:45）各挪出 5 秒，撥給 Slide 10（0:20 → 0:25）與 Slide 11（0:10 → 0:15）。
   - **理由：** 讓 Slide 10 誠實交代研究限制、Slide 11 完整說出具名之真實 AI 歸屬（非舊版佔位符）而不顯急促，並保留約 20 秒給 6 次點擊與 Speaker A→B 交接，確保在 7:00 內穩定結束。
2. **Slide 3 關聯論文取捨：**
   - 依任務指示與 `related-work-notes.md`，主頁 3 以 **CXL-CCL [9]**（共享交換式記憶體池）、**Pond [2]**、**Levis et al. [3]**（成本／複雜度／效用三點質疑）、**TPP [6]**（作業系統頁面配置）與 **MemChannel [7]**（100 µs 主機排程視窗）為主軸；**IRN [10]** 與 **Falcon [11]** 移至 Q&A（`qa-notes.md` Q1），避免在 40 秒內壓縮失焦或誤述授課教授第一作者論文。
3. **Slide 6 建置步驟（1 → 2 步驟）：**
   - 將 `CGOF -> CGRR` 拆為兩幀（先展示 Step 1 CGOF 保留時間戳，再點出 Step 2 CGRR 改用輪詢指標並揭示簡化公式 `~8(H+1) -> ~4(H+2)`），口白採用「eight rounds of H plus one cycles become four rounds of H plus two」清楚分組。
4. **Slide 7 與 Slide 8 採用 PowerPoint 原生可編輯圖表：**
   - 在 `assets/` 保留完整的 300 dpi `burst-fct-1..2.png` 與 `hardware-cost-1..2.png` 同時，PPTX 內直接嵌入原生可編輯 XY 折線圖（Slide 7）與三組原生可編輯柱狀圖（Slide 8），方便兩位同學在 PowerPoint 中微調文字與標註。
5. **Slide 11 真實 AI 歸屬取代舊版佔位符：**
   - 依最新任務與協調者指示，以真實分工取代 `[TEAM: list the AI tools used]`：專案與報告（Claude Code / RTL Agent Team 協助 RTL 與驗證腳本；Codex 協助編排、實驗整理、獨立審查與報告編輯）；本簡報（Grok 協助大綱；Antigravity / Gemini 4 Neon 實作本版圖表、講稿、Q&A 與投影片；協調端 Codex 核對文獻與交付物）；並以現在式陳述團隊擁有成果與最終審查權，不宣稱講者已完成彩排或親自核對，完整紀錄附於 Slide 11 備忘稿。
6. **統一色彩策略（無紅綠依賴）：**
   - 保留論文 v12 原始配色中 **CGRR（`#D55E00` 鮮明橘紅）** 與 **CGOF（`#0072B2` 深藍）**，將基線 **RR-1** 設為中性灰藍（`#748290`）、**FAI-10** 設為紫灰（`#6A4C8B`），同時滿足「CGRR 最醒目、RR-1 中性灰、FAI-10 第三色且不依賴紅綠區分」與投影機高對比需求。

---

## 3. 數據核對與差異紀錄（`OUTLINE.md`、專案資料 vs. 最終報告 PDF）

1. **CGRR 面積增幅四捨五入差異：** PDF 摘要（p.1）、§8.2（p.4）、Table 4（p.6）與結論（p.6）皆寫 **`+6.24%`**，Table 2（p.5）因欄位小數一位四捨五入顯示 **`+6.2%`**（`336.31 / 316.55 - 1 = +6.242%`）。投影片標註採正文精確值 `+6.24%`，口白說「six point two percent」。
2. **CGRR 在 `H = 1, 2, 4` 之中間點座標：** PDF 正文與 Table 3 明列 RR-1 全四點（`17.94, 26.08, 41.98, 72.56`）、CGOF 全四點（`13.30, 16.92, 24.09, 38.16`）與 CGRR 在 `H = 8` 之值（`38.50`），並說明 CGRR 全程與 CGOF 差距在 `0.35` 週期以內（p.5 §8.3）。經查專案原始匯總檔 `artifacts/implementation/v11-n16-rtl-20261129/rtl-summary.json`（條目 `CGOF (2:1, RR)`），CGRR 四點數值為 **`13.48, 17.15, 24.37, 38.50`**，與 CGOF 差值分別為 `+0.18, +0.23, +0.28, +0.35` 週期，與 PDF Fig. 2(a) 繪圖位置及協調者確認值完全一致。
3. **兩組獨立實驗之明確區隔：** 多主機實驗（`72.56 -> 38.50` 週期，下降 `46.9%`）與單一輕負載主機對照實驗（公式預測斜率降 `53.3%` vs. 模擬實測 `53.2%`，95% CI `52.8–53.6%`）以及 4 台忙碌主機負載掃描實驗（`2.0×` 20-seed 均值可承載忙碌負載、`2.7×` 至少 18/20 seeds 同時達標）均在投影片、口白與 Q&A 中分開敘述，未混為一談。
4. **FAI-CXL 論文與本專案 FAI-10 重建之區隔：** 依 `related-work-notes.md`，已發布的 FAI-CXL [12] 定義服務計數分類、類內 FCFS 與設為 10 的配額；本專案的單埠 10-turn 重建、32-bit 時間戳選型，以及 `+38.2%` 面積／`23.84 ns` 關鍵路徑皆明確歸屬為「本專案重建並量測的 FAI-10 基線」。

---

## 4. 無法由報告或文獻筆記支持之主張與證據限制

本簡報刻意不宣稱、並於投影片／Q&A 明確標示以下證據邊界：

1. **16 主機未跑動態分類器訓練：** 動態 10M 週期訓練僅在 4 主機驗證（Table 1）；16 主機模擬（8k–20k 週期）採預設類別。依報告 §9 限制 (1)，在 16 主機封閉迴路中輕負載份額全數高於 `1.875%` 升級門檻，且部分 CGOF 情境忙碌主機份額低於 `6.25%`，實務部署需調整門檻或額外提示。
2. **硬體成本為佈局前（pre-layout）結果：** 32 nm SAED32 教學製程、放寬之 25 ns 時脈（40 MHz）、無擺放佈線與時脈樹寄生參數，功耗為零延遲 SAIF 活動模擬（100k 週期 cold-reset，非 10M 訓練後活動）。
3. **未建構之架構與系統層級限制：** 未實作 `w > 2` 或無時間戳消除 `(1, 40)` 損失之變體；未模擬 CXL 封包格式、鏈路流控 credits 與真實 DRAM 時序，亦未在 CXL-CCL 應用上實測端對端加速。
4. **人類彩排與審閱狀態：** 本版尚未經兩位講者實際計時彩排或個人逐頁定稿確認，Slide 11 與文件皆如實未宣稱已完成人工審閱或彩排。

---

## 5. 視覺檢查紀錄與修正項目（26 頁全數目視檢查）

第一輪渲染檢視全部 26 頁 PNG 後，發現並修正下列問題，隨後重新匯出並於第二輪確認全數解決：

- **圖表預檢（`make_figures.py`）：** 修正 `port-analogy-2.png` 左下文字逼近邊框、`grant-timeline-3.png` 右側 `Done: 8 rounds` 裁切、`hardware-cost-2.png` 標註框與 `436.77` 重疊、`time-scales-1.png` 右上 `Levis et al. [3]` 壓線，以及 `eq2_formula.png` 上緣 2px 殘點。
- **實體頁 5（主頁 4）：** 右側卡片標題折行重疊數字 → 縮短為單行 `FAI-Inspired Baseline (FAI-10)`（23 pt）並加大間距。
- **實體頁 10（主頁 6 Step 2）：** 右側標題 `(CGRR)` 折行重疊內文 → 調整卡片標題為 22 pt 單行並微調內文起點。
- **實體頁 12（主頁 7 Step 2）：** 右下藍框 `Zero fitted parameters` 跨出底線，且未區分「斜率降幅」與「平均時間降幅」 → 改標為 `Isolated Control: Slope Drop` + `Extra cycles per busy server`，將 `Zero fitted parameters` 留於口白與備忘稿，底框留白充裕。
- **實體頁 13–14（主頁 8 Steps 1–2）：** 三組原生柱狀圖重複出現指標標題且 LibreOffice 未顯示柱頂數值 → 關閉 `chart.has_title` 並明確啟用 `data_labels.show_value = True` 與 `number_format_is_linked = False`，二輪渲染確認 12 個柱頂精確數值皆清晰顯示且無重複標題。
- **實體頁 16 與 18（主頁 10 & Q&A 頁）：** 移除造成 `targets;` 孤立換行的手動斷行，改用自然排版與正式箭頭符號 `→`、`×`。
- **實體頁 23（Backup B4）：** 將橘色強調標籤對齊 `(H = 1, Tcomp = 40)` 群組下方，明確指向 CGRR 的 `-7.7%` 橘柱（區別於 FAI-10 的 `-37.0%`）。

**原生 Office 匯出驗證結果：** 改採桌面版 Microsoft PowerPoint 16.0 匯出 PDF（`powerpoint-check.json` 記錄來源 PPTX SHA-256 為 `840dc4900387aeef7ef1566eaab1d289be269eff6e35c77279d4b891af8c289c`，與現存 `ECE509_Final_Presentation.pptx` 完全一致）後，全部 26 頁皆以 `2400 × 1350` 無錯誤渲染，消除了 LibreOffice 匯出產生的 `No common ancestor in structure tree` 結構樹警告；所有柱狀圖數值標籤與圖表皆清晰呈現。在實體頁 12（主頁 7）上，Office 原生折線端點顯示 `38.5`，右側可編輯摘要框顯示 `38.50`，兩者為同一已驗證量測值（`H = 8` 之 `38.50` cycles）。

---

## 6. 團隊仍須手動完成事項

1. **決定 Speaker A（1–6 頁）與 Speaker B（7–11 頁）分工**，視需要將第 6 頁交接句 `"my teammate"` 改為隊友姓名。
2. **於教室報告電腦上做最後實機檢查**：桌面版 Microsoft PowerPoint 16.0 渲染與備忘稿已完成獨立檢查，剩餘之個人實機確認為在教室電腦測試投影片顯示、Presenter View 備忘稿、第 11 頁 AI 歸屬內容與 Backup 跳轉頁碼（B1–B7 對應實體頁 20–26），並可攜帶已驗證之原生 Office PDF 作為備援。
3. **計時彩排（7:00 硬性上限）**：完整練習 6 次點擊與交接流暢度，並熟悉 `script.md` 末尾 5 句可刪減句的取捨順序。

---

## 7. 最沒有把握、建議優先確認的 3 個地方

1. **口白時間餘裕（6:40 口白 + ~20 秒點擊／交接 ≈ 7:00）：** 雖然 867 字低於 880 字上限且留有 20 秒緩衝，但非母語講者緊張時語速可能低於 130 WPM（例如 120 WPM 會拉長約 33 秒）。若彩排超過 6:45，建議直接預先採用 `script.md` 中的第 1–3 句 `(Optional)` 刪減，可立刻再省 11–23 秒。
2. **教室投影機與現場電腦之實機顯示（含 Presenter View 與第 7 頁 `38.5`／`38.50` 一致性說明）：** 桌面版 PowerPoint 16.0 已確認所有圖表與資料標籤清楚無重疊，剩餘變因在於教室現場電腦的 PowerPoint 版本、投影機對比與雙螢幕備忘稿設定，建議課前實機開檔確認一次。
3. **第 5 頁建置點擊節奏與分類器說明密度：** 第 5 頁在 55 秒內包含 2 次點擊、信用定義（turns per round vs. link credits）、分類器視窗統計邏輯，以及 4 主機動態訓練 vs. 16 主機預設類別說明，是全場最關鍵也資訊密度最高的一頁；建議 Speaker A 在彩排時特別放慢這頁節奏並配合手勢指向時間軸。
