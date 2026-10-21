# 三種 policy 的 workload、效能與公平性比較計畫

## Material Passport

- Origin Skill: Academic Research Suite / experiment-agent
- Origin Mode: plan
- Origin Date: 2026-10-22 (Asia/Taipei)
- Verification Status: UNVERIFIED — 實驗設計提案，尚未實作或執行
- Version Label: application_evaluation_plan_v0.1
- 依據：owner 要求規劃 FCFS／RR／FAI 在相同 application workload 下之 IPC、throughput、speedup、slowdown、延遲、公平性與 bandwidth/utilization 比較。

本檔完成規劃；以下數值是建議設定，不是已批准的新架構或已完成結果。
既有 Spec v1.0、九組 PPA、RTL／模型與 accepted datasets 保留不變。
總報告目前仍只能聲稱 descriptor-level hardware-cost comparison；新的 application 結果須另行實跑驗收。

## 1. 研究問題與比較層級

RQ1：在共同介面、相同負載與 backpressure 下，三種政策如何改變服務順序、等待分布及各 source 取得的服務？

RQ2：當記憶體完成時間能回饋 CPU 進度時，上述差異是否轉化為 application IPC／slowdown／system performance 的差異？

RQ3：差異是重新分配服務，還是提升完成率／memory goodput？何種需求與 ready 模式下才會出現？

不預設 FAI 必勝。相同吞吐但延遲分布不同、平均效能提高但最大 slowdown 惡化，均為有效結果。

| 層級 | 實驗平台 | 可以報告 | 不可冒充 |
| --- | --- | --- | --- |
| A：descriptor 行為 | 現有 Verilator/cocotb + independent Python models；合成流不變 | descriptors/cycle、FIFO 等待、producer delay、服務分布、output slot utilization | application IPC／slowdown、DRAM bandwidth、實體 CXL utilization |
| B：application simulation | 指令／CPU timing frontend → project scheduler → memory timing backend → completion feedback | simulated IPC、normalized progress、weighted speedup、application slowdown、完整模擬路徑延遲、memory goodput | 實機 IPC、協定完整 CXL 效能、RTL 與新系統之共同實體 signoff |

工作優先順序：A 的可解釋指標及控制組 → B 的最小閉迴路 pilot → N=4 comparison → 視實際結果與成本擴 N=8/16。
Algorithm-2 維持 supplementary，不能代換三個主要 policy 中的 Main。

## 2. 維持公平的共同框架

- 主政策固定 FCFS、RR quantum10、FAI-inspired Main；N=4/8/16、D16、M1、full105、FAI W=5,000,000。
- 不改 FIFO／hold／時間契約、不加不同 policy 專用 bypass、buffer 或 pipeline。
- 主比較沿用共同 switch clock 25 ns。CPU、memory clocks 與跨域 tick 比率另明定；W 以 **switch cycles** 計數，不能誤當 CPU cycles。
- timestamp lifetime <2^31 switch cycles 仍適用；量測、預熱、drain 合計及 backpressure 要檢查此假設。
- B 的 CPU/cache/prefetch/address mapping/DRAM timing/channel count/return path/queue capacities 全部相同，只變更 switch policy。
- 排程位置在各 source 的 cache-miss request stream 與共同 memory backend 之間。DRAM controller 自己的排程規則固定，不能把 FCFS switch 偷換成 FCFS DRAM controller。
- 不對三 policy 分別調參；更改 clock、W、quantum 的敏感度實驗獨立標示，不能混入主表。

### 相同 workload 的兩種不同含義

**A：open-loop。** 每組 policy 使用相同 generation-cycle、descriptor/tag/address sequence 與 downstream-ready trace 的 SHA256。
Producer 被阻塞時必須保持 pending request，不能丟棄／重抽；實際 acceptance 可不同，分別記錄。

**B：closed-loop。** 固定相同 application/instruction trace、輸入資料、ROI 起點、source placement、seed、初始設定與完成回饋模型。
不同政策會改變 CPU issue 進度、miss 產生時間與 backend ready；這正是效應的一部分。
不能強迫三政策使用相同實際 request timestamps 或預錄 ready sequence，否則切斷 application feedback。
比較相同「工作與模型」，不是相同「每 cycle 接受集合」。A 的 hash-equality 規則不能直接套到 B 的實際事件流。

## 3. 指標、分母及解讀

令 C 為共同量測 switch cycles、f_sw 為 switch clock Hz、F 為量測區間內 output fires、R 為 backend 完成 requests。
每筆 request 保留 t_gen、t_push、t_fire、t_done；同一時基下，L_sched=t_fire−t_push、L_input=t_push−t_gen、L_end=t_done−t_gen。
CPU 另保留 retired instructions 與 elapsed CPU cycles。

| 指標 | 定義／方向 | 必要限制 |
| --- | --- | --- |
| Descriptor throughput | F/C，越高越好 | 不是 IPC；input pushes/C 與 R/C 另列 |
| Output slot utilization | U_slot=F/C | 與上列數值相同，是等成本 M1 一次/cycle 契約的結果 |
| Ready opportunity utilization | F / Σ(out_ready)，分母非零才有值 | 另列 had-demand 與 ready/idle 原因；不可改稱實體 link utilization |
| Mean／P99／max scheduler wait | 對 t_push 在 ROI 的 request 計 L_sched | 依 Spec nearest-rank P99；max 是 observed maximum，不是 worst-case bound |
| Generation-to-acceptance delay | 同一 generated cohort 的 L_input | 揭露 upstream backlog，不只挑已進 FIFO 的短等待 |
| End-to-end simulated latency | 同一 generated cohort 的 L_end，mean/P99/max | B 才具有 timing-backend 意義；A 的任意 TB response delay 不是 CXL latency |
| IPC_i,p | retired_i,p / CPUcycles_i,p | 需要會因 completion 而 stall/retire 的 CPU timing frontend |
| Normalized progress x_i,p | IPC_i,p / IPC_i,alone | alone 使用同一 pooled-memory path、clock、core/cache、ROI convention |
| Application slowdown s_i,p | 1/x_i,p | 沒有進度而 alone>0 時為 +∞，不可刪除該 app 或加 epsilon 隱藏 |
| Maximum / mean slowdown | max_i(s_i,p)；(Σs_i,p)/N，越低越好 | 同時給 per-app 列；不是 max request latency |
| Weighted speedup WS_p | Σ_i x_i,p，越高越好 | system-performance 指標；不把裸 ΣIPC 當不同 workloads 的公平比較 |
| Harmonic speedup HS_p | N / Σ_i s_i,p，越高越好 | 任一完全無進度時為 0；與 WS 同報 |
| WS relative to FCFS | WS_p / WS_FCFS | 標為 normalized weighted speedup，不是完成一項工作花費時間之 speedup |
| Fixed-work speedup（另軌） | T_FCFS / T_p，完全相同 retired-work/operation 目標 | 要另定 job completion/makespan；不可由固定 request trace 直接叫 application speedup |
| Application progress fairness | J_x=(Σx_i)^2 / (NΣx_i²)，越接近1越均等 | 所有 x=0 為 N/A；與 WS/max slowdown 同報，公平不等於高效能 |
| Backlogged-source service fairness（A） | 在共同持續 backlogged 視窗對各 source fires 計 Jain J | 零需求 source 不應被解讀為受害者；不挑 policy 各自不同的活躍集合來造公平分數 |
| Memory goodput（B） | backend 完成的有用 data bytes / elapsed seconds | request dispatch 和 DRAM completion 分開；讀回／寫入分別定義，避免 double count |
| Link utilization（需 link model） | 各方向 wire occupancy time / elapsed link time，或 wire bits/(raw direction capacity ×time) | 必須模型化 serialization、headers/encoding、credits／retry 與方向；未建模則 N/A |

公平性輔助圖：per-source service share、最長連續無服務區間及 backlog 時序，並列 idle-ready / stalled-ready / busy 組成。
對 burst/低需求 workload，raw equal-count Jain 不是主要公平指標；以 normalized application progress 或明確共同 demand 條件為主。

### Byte 計量不能從 descriptor 寬度猜

105 bits 包含 tag/address/control，Payload32 也不是每筆完整 cacheline。
Spec 的 Length 欄位不改變 service cost，不能自行乘 Length 宣稱量測 bandwidth。
若應用層採固定64 B cacheline：將「一筆 descriptor 對應一個64 B request」當作外部 adapter 的新假設，owner 確認後寫入 metadata；不改 packing/原 RTL timing。
此時 dispatch 等價 goodput 上限為64×40M=2.56 GB/s（十進位、25ns、1 request/cycle），只是該假設的理想上限，**不是實測 CXL line rate 或 DRAM bandwidth**。
真正 wire utilization 在未加入 link model 前保持 N/A，先報 descriptor slot utilization 與 backend useful-byte goodput。

## 4. Workload 與成對設計

### A：先確認效應與指標正確性

建議四種 workload families：均勻持續需求、單一 heavy 搭配 sparse sources、交替 bursts、phase-changing heavy/low-demand。
每類都要有一個低於瓶頸的 offered load 與一個可維持競爭的 load；sink 分別有 always-ready 與有界 stall 控制組。
先用短 trace 做儀表與算式 smoke，明確不作 W5M adaptation 結果。
再以 production W 跑足兩個 warmup windows 和至少兩個 measurement windows，窗口內保留每 source B/S/turn/service/wait 記錄；初始 cold transient 另列。
20M switch cycles/run 是第一個長測建議，不是通用穩態證明。若 phase 效應尚未穩定，增加觀察窗，保留原結果。

always-ready、非空持續需求的等成本 M1 對照預期三政策可有相同 aggregate F/C，服務順序／tails 仍可不同。
若此情境出現大幅吞吐優勢，先查 artificial bubbles、producer supply、selection timing 或統計 cohort，再解讀為 policy 效益。

### B：以 N4 為起點的 application comparison

先選4個有合法可用 trace/input 的代表工作：2個 high-memory-demand（其中包含低 MLP／latency-sensitive），1個 medium，1個 compute-heavy。
依 **alone characterization** 的 MPKI、MLP、讀寫比與 row locality 分類；不能只憑 benchmark 名稱當作已知強度。
同一 source 對應一個單執行緒 application/core 是第一版建議；避免先導入多執行緒 synchronization 額外混雜。

提出四類 mix：all-heavy、heavy+compute、heavy+latency-sensitive、phase-changing mix；為每類固定具名成員/trace-region/input。
低 source-ID tie 可有 placement 效應，先使用3個事先指定 cyclic permutations，所有政策共享。
N4 首批 shared-run 計畫為4mix×3placement×3policy=36 runs；完全相同且確定性的重跑不是獨立樣本。
Alone 基準另外執行並依 (application, region/input, source-ID/address mapping, CPU/memory configuration, initialization) 去重；不能省略或套用別的 machine 數值。
每個 alone 保留 N4/D16 的同一 topology，其餘 sources idle，使用 FCFS 作固定 isolation reference。
另用一個單 active-source workload 比較三政策：FIFO 初始狀態與 sink 相同時 service stream 應一致，確認 adapter 不製造 policy-dependent delay。

主分析先採固定共同 wall-time ROI：對齊相同 workload 起點與 warmup方法，量測共同 switch cycles；不同政策的 retired-work 和記憶體事件時間可不同。
CPU/cache warmup長度與2W scheduler warmup是不同條件，不能用 warmup-instructions 數直接充當 W 覆蓋。
若 instruction traces 在 ROI 內耗盡，不默默循環；列為不完整並換足夠長的合法 region，所有政策重新配對。
固定工作量 runtime speedup 另作次要實驗；須先寫清每app ROI instruction/operation budget、完成後背景執行/停止規則及 makespan。
孤立與共享均採同一規則。不能混用固定時間 throughput 與不同停止條件的 runtime speedup。

N8/16 擴充保持代表 mix 的組成比例與相同 memory capacity；複製同 app 時使用獨立 address spaces，標示 replication。
不要一邊增加 sources、一邊增加 memory channels/link capacity，然後把差額歸因於 scheduler scalability。

## 5. Application 模型與 RTL 的接合選項

候選平台僅作 feasibility 規劃：ChampSim 提供 instruction-trace/IPC 前端；Ramulator 提供 DRAM timing backend。
兩者不等於現成 project adapter；版本、API、model integration與 trace availability 尚未驗證。
官方來源：[ChampSim repository](https://github.com/ChampSim/ChampSim)、[Ramulator repository](https://github.com/CMU-SAFARI/ramulator2)，2026-10-22查閱。
查閱不等於安裝／編譯／coupling 成功，不宣稱重現 FAI paper 的整套系統。

1. 先做外部 closed-loop adapter 的單 source smoke：issue、FIFO push、fire、memory accept、completion、CPU retire 一對一追蹤，full105/tag/epoch 不丟失。
2. 建議 pilot 使用 Verilator RTL-in-loop；memory backend completion 回饋 core dependency/retirement，非自由產生 response。
3. 共用 memory return path 必須明定 latency、capacity、ordering/backpressure，不能 response 直接零時間喚醒某 policy 的 CPU。
4. 模擬時間比率用整數 ticks/有理數累積，固定同時事件順序；backend capacity 先決定 ready，只有 fire 才送 request，禁止重試重送或同edge bypass。
5. CPU 64-bit address 對32-bit descriptor 的 adapter 必須採固定、policy-independent、collision-free mapping，保留 cacheline/bank 關係並記錄映射；不可直接截低32位造成 alias。
6. 若 RTL-in-loop 太慢，可用既有 cycle-exact policy/FIFO模型加速，但先對相同 trace/ready 驗證每cycle全介面與RTL一致；結果標為 software system simulation，保留 RTL pilot。不能把既有模型單獨跑出的 requests/sec 叫 IPC。
7. 25ns switch 為現有共同 timing profile，不因 CPU 模型方便直接變成4GHz仲裁。可另報一個明列 clock-ratio sensitivity，但不能放進 accepted PPA 冒充新時脈閉合。

只做外部 testbench/system adapter，不修改 approved scheduler 架構。若整合需要新 buffering、變更 handshake、beat engine 或多輸出，先提出架構變更，不能靜默擴充 Spec。
本階段沒有安裝模擬器、下載大型 trace、建立第二個 repository 或執行 SSH。

## 6. Cohort、失敗及統計規則

- throughput/utilization 使用共同 ROI 時間分母；acceptance 與 completion cohort 另外統計。
- latency 依生成/接受在 ROI 的 cohort，追到 completion/drain；ROI前的 carry-in 不加入新cohort，仍計入 ROI內 throughput。
- drain 不加入 ROI throughput；未完成、未接受、censored、trace EOF 分別計數。未完成時 mean/P99/max 必須標為 completed-only/有偏截尾，不能把 timeout 當作正常 max latency。
- maximum 是該 finite sample 的最大值；零服務／無進度 source 不從 max-slowdown/Jain 分母消失。
- 每app/source給 mean/P99/max，再給全體 request-weighted與equal-app summary，避免 heavy app 掩蓋 sparse app。
- workload/placement 是配對單位；先報每mix、每app及paired差值，再彙整。千萬筆 requests 不是千萬個獨立實驗樣本。
- runtime speedup ratio 使用 geometric mean；WS/slowdown 的定義保留，不任意把不同分母合併。跨N結果分開。
- 若採 bootstrap CI，按獨立 mix/region/placement群集配對重抽，標示是所選workload範圍的不確定性；36runs含三政策配對與相關placements，不是36獨立樣本。少量pilot以描述結果為主，不承諾統計顯著性。
- 每run保留總模擬時間／walltime、進度heartbeat與timeout reason。timeout budget由smoke實測吞吐估算後凍結，超時不當PASS，不挑policy提高上限。

## 7. 里程碑及驗收

| Milestone | 要交付的證據 | 執行狀態 |
| --- | --- | --- |
| E0：量測契約 | workload manifest、alone/ROI/clock/byte定義與檔案hash；採納owner選項 | PROPOSED |
| E1：A儀表 | conservation、FIFO／policy oracle、可手算latency/Jain/rate測例；負向截尾／零服務測例 | NOT_RUN |
| E2：A長窗 | 至少N4三policy同源trace的W5M四窗；初始／分類後分開圖表 | NOT_RUN |
| E3：B接合pilot | 單source三policy一致、completion→retirement因果、clock/address mapping、短paired mix trace/RTL對照 | NOT_RUN |
| E4：B N4主表 | 36 shared runs + manifest規定alone；IPC/WS/HS/max slowdown/latency/goodput；失敗全部列出 | NOT_RUN |
| E5：擴N與報告 | N8/16足夠時間才跑；結果進新dataset/LaTeX，不能覆寫原hardware-cost/PPA結果 | NOT_RUN |

未來實作仍依 AGENTS.md 使用 Claude Code RTL Agent Team focused workflow；Codex獨立審查。
目前只是規劃，沒有啟動委派或聲稱 Claude 已完成 instrumentation。
Open-source／CPU simulation 不要求 Synopsys SSH；只有需要重合成／STA／gate power時才再連FastX。

預期結果圖表：per-app IPC或normalized progress、WS vs max-slowdown散點、各policy latency CDF與P99/max、每source service/backlog時序、useful-byte goodput與output slot utilization。
未實作 link model 時圖上明寫「descriptor slot utilization」，不寫「CXL link utilization」。

建議新結果歸檔在 ignored `artifacts/application-eval/<run-id>/`，採納摘要放 `docs/application-eval/`，與原 `docs/ppa/` 分開。
每run至少記錄：source/tool commits、policy/N/D/M/W/quantum、clock ratios、workload/trace/license/input/region/mapping hashes、warmup/ROI/end rule、alone key、退休指令/時間、request cohort/counts、per-source metrics、exits、warnings及raw-log hashes。
實際 entry command 和套件版本待E3適配完成後凍結；此處不提供看似可跑但尚不存在的runner命令。

## 8. 真正需要 owner 確認的事項

1. **目標範圍**：先交付A的descriptor比較，或投入B的CPU+memory閉迴路；若要真正IPC／application slowdown，B不可省略。建議A作控制組、B先做N4 pilot，pilot成本確認後再啟動36run。
2. **Application/trace來源**：是否已有課程指定benchmark／合法trace？若無，先選合法可取得的4個代表trace/region，再凍結具名mix，不先承諾SPEC/Redis等未取得輸入。
3. **Byte/link目標**：是否接受固定64B/request的外部cacheline映射，只報模擬memory goodput與slot utilization？真正CXL link utilization需要另建傳輸模型，屬更大範圍。

其餘如共同baseline、報告欄位、保留失敗、N4先行及等價驗證規則可照本提案繼續細化，不必重新批准既有scheduler架構。

## 9. 來源與證據界線

- [Frozen Spec §10](../specs/CXL_SPEC.md)：既有acceptance-to-fire、generation delay、drain／P99規則；原v1.0不更動。
- [Current status](STATUS.md)、[development record](DEVELOPMENT_REPORT.md)：完成的是functional/PPA與qualifiedpower；新的application實驗未跑。
- [Existing full-text evidence matrix](final-report/lit-review/evidence_matrix_v2.md)：STFM、TCM、BLISS的slowdown/system-performance語境與不同控制器邊界。此計畫不新增文獻效能數字或挪用他人結果。
- [ChampSim official README](https://github.com/ChampSim/ChampSim/blob/master/README.md)：instruction simulation及IPC用途；目前repo整合可行性仍待驗證。
- [Ramulator official README](https://github.com/CMU-SAFARI/ramulator2/blob/main/README.md)：timing-backend/frontend與clock ratio設定；不假設附帶CXL project adapter。

WS/HS/slowdown/Jain是本研究提案中明確指定的估計式；未宣稱所有引用論文使用相同停止條件／模型。
只有E1–E4實跑且audit通過，才把本計畫對應結果寫成總報告的已完成實驗。
