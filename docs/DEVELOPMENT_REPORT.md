# CXL Scheduler 開發與實驗總紀錄

更新：2026-10-21（Asia/Taipei）。本檔是持續更新的工程紀錄與總報告素材；原始 Spec、測試、合成報告仍是各項主張的依據。只記錄實際結果，規劃不算完成，工具指令 exit0 不等於功能、時序或 signoff 驗收。

## 1. 目前總結與報告邊界

Spec v1.0 已由 Project owner 於2026-10-13批准。FCFS、RR10、FAI-inspired Main 已完成既有功能驗收，原始九組 DC/PT 量測完成。原始 Main N16 setup 未達標，九組均有電氣違規。後續 cap075 方法在 FCFS4、Main16 兩組 pilot 消除原始 library 限制下的電容/slew 違規，但 Main16 仍有32個setup違規、最差−0.907946ns。功耗尚未量測，Algorithm-2 尚未實作。

2026-10-21 正在進行共用時間戳比較器的等價改善。這是候選實作；尚未得到新的功能／合成結果之前，不能把先前驗收或pilot數字直接套用到修改後RTL。下方新增的執行條目會記錄精確版本、測試、失敗與採納決定。

總報告可以使用的結論：已建立可重現、共用硬體框架下的三政策實作與驗證；已完成原始九組硬體成本／時序量測及兩組電氣收斂pilot。尚不可聲稱：所有配置時序收斂、功耗優勢、佈局後signoff、Main的實測公平性收益、Algorithm-2結果或cycle-identical IEEE paper重現。

## 2. 問題、架構與批准範圍

本專案是UIUC ECE509的CXL-inspired descriptor-level switch scheduler研究，不包含CXL封包、coherence、link-credit engine或真實DRAM controller。Memory output固定M=1，N=4/8/16個request sources，每來源D=16個FIFO entries。完整105-bit descriptor：Tag32、Address32、Opcode1、Length8、Payload32；每次成功fire是等成本atomic transfer，Length不增加服務週期。Response tracking與tag matching留在testbench。

一個policy-selectable `switch_top` 共用descriptor representation、FIFO實作、佔用量與握手語意、output hold/stall控制、memory sink抽象、可見選擇時序與合成邊界。禁止用政策專用pipeline/bypass/buffering偏袒某政策。RR不儲存未使用timestamp；FCFS/Main保留32-bit arrival metadata。

| 政策／決策 | 批准行為 |
| --- | --- |
| FCFS | 比較各eligible FIFO head的arrival timestamp；同時到達取較小source ID；modular age假設未完成request的age小於2^31週期。 |
| RR10 | reset pointer0；每visit最多10個成功fire；stall不消耗quota；以post-edge push/pop occupancy判斷下一週期eligibility；quota到期必須前進。 |
| Main FAI | H/B_H/L/B_L四狀態；buffer保留原有效priority，第二個支持window才改變；KEEP與零服務window取消pending transition。 |
| Class visits | High/Low最多10個成功transfer交替；空class放棄餘額、不bank；window邊界不獨立重置quota；held grant保留source/class/quota context。 |
| Window | production W=5,000,000；B[h]/S是window-local fire counters，closing-edge fire先納入再分類；次週期生效，清空下一window counters，S=sum(B)。 |
| Arithmetic | production B/S為23-bit；threshold是32-bit unsigned widened arithmetic。 |
| Algorithm-2補充 | 另一個獨立variant：Buffer立即以stored target priority服務；KEEP/idle保留Buffer；先N4比較，後續擴大視PPA影響與時間。尚未實作。 |

主九組是FCFS/RR10/Main × N4/8/16。Multi-memory outputs、APR與其他選配延後。High/Low單輸出10/10 dispatch是本專案重建，不能冒稱原paper唯一指定的cycle行為。IEEE Algorithm2引用與行為來源為owner提供；未宣稱本地看過未取得的PDF。

權威文件：[CXL_SPEC](../specs/CXL_SPEC.md)、[APPROVAL](../specs/APPROVAL.md)、[DECISIONS](../specs/DECISIONS.md)、[Spec review](SPEC_REVIEW.md)。

## 3. 可重現環境與代理分工

唯一repository沿用 `cxl-scheduler`，無第二個專案checkout。Windows原生Claude Code搭配RTL Agent Team；WSL Ubuntu的Python3.12.3、Verilator5.052、cocotb2.1.0、pytest9.1.1執行開源驗證。詳見[WSL setup](WSL_SETUP.md)與[環境紀錄](ENVIRONMENT.md)。

商用實驗在實際可登入的UIUC FastX執行：`Synopsys_x86-64/2024` module，DC/PT W-2024.09，既有SAED32 RVT `tt0p78v25c` library。Library/PDK/license/executables留在校方主機，未複製進repo；帳密與機器絕對路徑不寫入本檔或Git。SSH使用owner已批准的pinned host key，未關閉host-key checking。

Codex負責協調、獨立審查、實際remote orchestration與此報告。Claude Code RTL Agent Team是主要實作／驗證agent；2026-10-20 owner將後續Opus5.5 effort改為medium，額度耗盡可用GPT6.1 Sol/high續接。代理實際啟動、回應model、退出狀態與fallback均需記錄。不可把無報告的失敗session當成已完成工作。各任務採單一寫入者；Codex維護本檔，實作agent不並行改寫本檔。

## 4. 版本與已驗收功能基線

| 版本 | 用途與限制 |
| --- | --- |
| `a518e1e` | Spec RC1。 |
| `1af80967bbc2fb83224f4725c4fb450889e69c62` | owner批准的frozen Spec v1.0。 |
| `cefbbb0bda8dab21c9dd962378041fc5e0c4a426` | 既有已驗證功能來源，修正M5 testbench closing-boundary accounting。 |
| `3006b23` | Main功能驗收紀錄。 |
| `081f8a219911909bda8472ae4b257d3e6ed3122d` | 原始九組乾淨export／共同量測flow。 |
| `046721b0130c93819887645e0face3d9a300372d` | cap075精確float32回讀修復；成功FCFS4 pilot來源。 |
| `aa89771d5b5bc48bb7e054d8a8df9558de32b4ee` | cap075 Main16 pilot來源；功能RTL與原九組相同。 |
| `b54aa645480b891c349bf4b5814f8b6f66034a01` | 2026-10-20電氣pilot／剩餘setup失敗收尾紀錄；本輪比較器改善起點。 |
| `d82f1b54ca54af2344ad07d914680547003f526f` | 共享比較器候選、實際RTL對比harness及focused review；單元已過，完整回歸／新PPA另記，不代表timing closure。 |

既有功能驗收不是本輪新RTL的驗收：

| 範圍 | 實際通過 | Run ID |
| --- | ---: | --- |
| M1 descriptor/FIFO | 286 | `20261017T034126Z_13943` |
| M2 common output/hold | 526 | `20261017T034156Z_14547` |
| M3 FCFS | 550 | `20261017T034300Z_16317` |
| M4 RR10 | 430 | `20261017T034404Z_18077` |
| RR1 supplement | 195 | `20261017T034453Z_19058` |
| Main unit | 805 | `20261017T012755Z_5680` native；`20261017T012115Z_2007`獨立執行 |
| Main stress | 30 runs | `20261017T013952Z_8032` |
| Main primary | 60 runs | `20261017T015238Z_9805` |
| Main production | 3 runs | `20261017T015838Z_13196` |

Main805包含196reference pytest、39TB-helper pytest及570cocotb；每次完整unit也檢查27strict lint configurations、9structural probes及3個Algorithm-2預期拒絕。重複收集的Python測試不算新的獨特RTL coverage。

主功能matrix共180/180：FCFS60、RR60、Main60；相同intended traffic/ready trace，記錄backpressure造成的actual acceptance差異。短primary不會關閉production window，不能據此量得適應性收益。Main stress為18million trace cycles；production三個N各20million實際non-reset measured cycles，共60million、12完整windows，沒有time skip或state preload。詳見[STATUS](STATUS.md)、[M5 results](phase-5-verification/M5-results.md)與[獨立功能審查](../reviews/phase-4-rtl/codex-fai-main-review.md)。

曾發生的M5長測試失敗：7FAIL/2PASS、21NOT_RUN。原因為testbench把closing measurement fire後的ready觀察錯要求納入已凍結的measurement snapshot；第一個drain cycle才擁有該觀察。`cefbbb0`只修TB accounting與新增directed case，未改RTL/model/Spec；保留原失敗log，完整重跑後才驗收。

## 5. 原始九組合成／STA量測

共同條件：完整switch、105bit、D16/M1；TT0.78V/25°C；25ns clock，setup/hold uncertainty0.1/0.05ns；I/O min/max delay0/2ns；input/clock transition0.1ns；output load2.656828fF；ForQA/top wire-load estimate，DC auto selection off；compile-medium、DC單核心；synchronous reset正常timed，無false/multicycle/case-analysis exceptions。面積是library area units，未驗證為µm²；不從slack推算Fmax。

| N | 政策 | Cell area | FF cells | PT setup ns | PT hold ns | PT cap/slew違規 |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 4 | FCFS | 103009.393996 | 8856 | +9.860374 | +0.049066 | 1118/31 |
| 4 | RR10 | 78521.602529 | 6782 | +20.523260 | +0.103864 | 1067/0 |
| 4 | Main | 108913.413301 | 9011 | +7.318300 | +0.050358 | 1077/32 |
| 8 | FCFS | 206479.551075 | 17677 | +3.763228 | +0.103860 | 2069/0 |
| 8 | RR10 | 157209.161099 | 13556 | +19.612915 | +0.080139 | 2119/0 |
| 8 | Main | 217096.925035 | 17932 | +0.930581 | +0.103860 | 2058/0 |
| 16 | FCFS | 411575.287966 | 35318 | +0.000811 | +0.103860 | 4423/0 |
| 16 | RR10 | 314506.001866 | 27102 | +18.758562 | +0.103860 | 4260/0 |
| 16 | Main | 436249.874914 | 35773 | −0.870709 | +0.079660 | 4200/4 |

九組DC/PT指令均完成exit0，不等於九組timing pass。Main16有32setup違規；FCFS16只約0.81ps正裕量，不代表穩健收斂。所有組合cap規則OPEN。Coverage未測試項目FCFS4=64、Main4=68、FCFS8/Main8各4，均具體constant_disabled，不能以報告四捨五入100%冒充全測。Main16則0untested。

完整來源／profile／library／result hashes、硬體分項與raw-report links：[九組結果](PPA_RESULTS_2026-10-20.md)、[JSON](ppa/primary-20261020-v1.json)、[執行紀錄](PPA_EXECUTION_2026-10-20.md)、[獨立審查](../reviews/phase-5-verify/FastX-PPA-methodology-review.md)。原始profile canonical SHA256 `6baba481319955c0a0425e7fb50a20eed3c8c1a224f2a90ee86a60afd92783af`。

## 6. 電氣收斂診斷、失敗與兩組pilot

FCFS4全26731個mapped output-pin load資料，以ordinary/static與CCS receiver maximum load差異，逐pin重現1118個PT違規；ordinary/DC檢查為0。最小ordinary/maxCCS比值0.7725474722，先前三樣本推估0.85不覆蓋全population。這是FCFS4的完整比對，非全library／所有N的通用界限。

原生DC canary確認既有`lib_pin max_capacitance` application attribute可在記憶體中收緊：INVX2/Y16→13.6fF，實際DRC對相同net得到−2.117124fF；還原後恢復。未寫入`.db`。採候選cap075，compile期間乘0.75，所有390定義限制在compile後及失敗時還原；20未定義library outputs明確略過，兩組pilot的所有實際使用driver均有原始正限制。

第一個完整candidate在compile前因requested50.76502425/readback50.765026停止：8applied/9attempted均還原，未當成合成成功。原生precision canary確認float32儲存＋六位小數回報；`046721b`按精確表示方式檢查，不加入任意容差。最終44個工具流程測試跨Windows／WSL均至少實跑一次，非新的scheduler coverage。

| Pilot | 變更／實際結果 | 處置 |
| --- | --- | --- |
| FCFS4 high effort | 與medium mapped module bodies相同；area/slack/cap/slew均未改善。 | 不採納，未擴大sweep。 |
| FCFS4 cap075/medium | area103730.908806（+0.7004%）；FF8856；setup+9.881229/hold+0.033790ns；cap/slew0/0；64constant-disabled untested。 | 單組pilot通過，非全專案signoff。 |
| Main16 cap075/medium | area437228.837383（+0.2244%）；FF35773；setup−0.907946/hold+0.085328ns；cap/slew0/0；32setup違規、0untested。 | 電氣改善，timing未達標；保留失敗，不採為全九組新baseline。 |

兩個pilot均實際DC/PT與wrapper exit0，390/390限制還原，SDC無cap overlay外洩，fresh PT讀原始library。FCFS4新27231、Main16新116345個used output pins全有正原始limit，CCS/ordinary均0cap違規。Library SHA256始終 `844d4474c02f771189fef1f57130f1fa9115760b1bb5cd235feedce86f434094`。

候選profile canonical SHA256 `51a518e98d01ffd5788ee73ab4e39951e680411f494294c59da52bd4cb98fe6f`，維持PILOT。完整過程含失敗、remote backend、傳輸與數值校準：[收斂診斷](PPA_CLOSURE_DIAGNOSIS_2026-10-20.md)。

## 7. 時序瓶頸與2026-10-21比較器候選

原始Main16最差路徑FIFO9讀指標→source13 class state，arrival25.729298ns。共用FCFS selector約20.249199ns，其中四個32-bit ripple subtractor、120carry cells佔約18.095890ns。Tree本來已balanced；問題不是16來源串行掃描。輸出descriptor payload mux不在這條class-state path。

cap075 Main16最差改為FIFO15讀指標→source12 class state，arrival25.749029ns；selector20.314253ns，後段走`fire→pop[12]→B_close→160*B_close→class`，而原始最差尾端走S_close。只改舊S乘法路徑可能留下新的B路徑；不允許漏算closing fire或加multicycle掩蓋問題。

本輪scope：保留balanced tree，只尋找`ts_older`行為等價寫法。候選由lower-bit borrow與MSB XOR得到modular difference sign，嚴格保留nonzero、wrap、ties、exact-half-range及TS_W>=2。若採用，FCFS與Main同時使用；RR不額外插入timestamp。沒有新pipeline、storage、policy-specific bypass。

本輪執行紀錄（待實際結果更新，不是完成宣告）：

| 項目 | 狀態／證據 |
| --- | --- |
| 起點 | clean `b54aa645480b891c349bf4b5814f8b6f66034a01`；Spec1af80967不改。 |
| Native agent | Claude Code2.1.304、RTL Agent Team0.14.6 `rtl-coder`；session `322c1671-e1c8-4f12-a942-50d733089ea1`，要求Opus5.5/medium；實際response model `claude-opus-5-5`，最終exit0，無fallback。 |
| Spec／權限probe | agent已讀frozen Spec；實際Bash/Write probe成功，證據為native `tool-inventory.txt`、`write-probe.txt`及stream。 |
| Comparator候選 | IN_PROGRESS，不能以規劃算已完成。 |
| 等價證明／有限檢查 | selector hash `3418505168ca4a0c93422101f1e1a7a042833c935e0f9b021661535b7b6a2c20`；實際新舊RTL共21組、81,108,288向量均無不一致，run `20261020T165027Z_1281`。基準HEAD當時解析為b54aa64。32-bit部分為邊界及4個N的任意／clustered隨機，非完整窮舉。未使用SMT。 |
| 新RTL lint／M3 unit | `scripts/run_verify.sh M3 -j 8 --make-jobs 2` exit0，550PASS，12strict lint；run `20261020T165234Z_2953`。Codex獨立核對32份JUnit，零failure/error/skip、無build relaxations。 |
| 新RTL M5 unit | `scripts/run_verify.sh M5 -j 8 --make-jobs 2` exit0，805PASS，27strict lint、9structural probes、3expected rejections；run `20261020T165357Z_386`。Codex獨立核對32份JUnit，零failure/error/skip、無build relaxations。 |
| 更廣回歸與production | unit後Codex已啟動fail-fast batch，`.setup-logs/implementation/comparator-20261021/regression/run_batch.sh`；先M3/M4 primary，再Main stress/primary/production及共同/RR scopes。每stage前後核對76個功能來源hash。RUNNING不等於PASS。 |
| 新候選DC/PT | NOT_RUN；不得引用舊baseline數字冒充新候選量測。 |

本輪原始prompt、response stream、stderr、exit、before-hashes與diff在ignored `.setup-logs/implementation/comparator-20261021/native/`。報告僅引用必要證據與結果，不內嵌憑證、完整library或大量機器log。

2026-10-21首輪檢查遇到驗證harness問題，非已證實RTL功能失敗：boundary stimulus的動態array迴圈／wrap stimulus先行修正，之後N4 build因N2 boundary branch的concatenation寬度收到strict Verilator WIDTHEXPAND而exit1。agent保留strict warning gate、加入明確寬度cast後重跑。舊tool results保留在完整stream，Codex另存觀察到的console snapshot；尚未把失敗當成PASS或放寬warning。新的比較直接實例化working-tree selector與Git baseline改名module，另用integer／unwrapped-age oracle核對；32-bit測試是有限抽樣，不是完整formal signoff。

三個隔離mutant（移除tie guard、borrow改成<=、移除borrow）分別在W4窮舉及W32邊界測試被偵測，六次模擬均非零退出。此negative control的第三個mutant刻意留下unused borrow，因此隔離mutant build使用非fatal warning；正式21組檢查與M3/M5未放寬strict flags。預設Verible style另回報既有命名／array樣式衝突，未宣稱Verible全綠。M3首次指令把`--make-jobs 2`誤打成`--make-jobs2`，parser exit2、尚未執行測試，修正後完整M3 exit0；原argument-error log保留。

Codex審查發現新腳本預設baseline=HEAD，未來commit後可能讓新舊來源相同；Codex已將此驗證基礎設施預設固定為完整b54aa64 commit，並拒絕來源完全相同的比較。現有native21組結果仍有效，因summary明記實際baseline b54aa64與新舊不同hash；修正後的腳本另行獨立執行。更廣回歸已開始；單元通過不等於新RTL已完成production或PPA驗收。native詳細推導與檢查見[比較器結果](phase-5-verification/ts-older-comparator-20261021.md)。

修正後獨立run `20261020T165753Z_1026`：同樣21組、81,108,288向量ALL_PASS，程序exit0；script hash `d3aad33f9c7e36bd90b0c6a16ea8a6ae00eec6dd239f46010a414afa78328515`。提交d82f1b5後，以HEAD明確指定相同來源，確實exit2並顯示`refusing identical DUT and baseline sources`；不是意外零向量PASS。此腳本以Git executable mode100755保存。獨立[RTL／共同架構審查](../reviews/phase-4-rtl/codex-comparator-review.md)未發現新增架構衝突。Native74個assistant response records均為Opus5.5，最終result success、無permission denial；原本prompt／diff／logs完整保留。

### 本輪主要／長時間回歸追蹤

| Scope | 狀態／實際結果 | Run ID |
| --- | --- | --- |
| M3-primary | 60/60 PASS，100,000 cycles/run；raw JUnit與full_scope核對通過；60筆summary run records與既有FCFS基線完全相同。 | `20261020T165716Z_534` |
| M4-primary | 60/60 PASS；raw JUnit/full_scope通過；60筆run records與舊RR基線完全相同。FCFS與RR共120個trace hashes均符合固定FCFS record。 | `20261020T170247Z_5075` |
| Main stress | 30/30 PASS，18million trace cycles；raw JUnit/full_scope通過，每run四狀態／16轉換均出現。完整功能metrics與舊stress結果相同，僅主機wall-time、cycles/s與RSS欄位有差異。 | `20261020T170825Z_8460` |
| Main primary | RUNNING。 | 以batch stages.tsv最終完成紀錄為準。 |
| Main production | 排程中，NOT_RUN。 | 同上。 |
| M1／M2／M4／M4-q1 | 排程中，NOT_RUN for candidate。 | 同上。 |

本輪Main16本地export已準備（尚未上傳／執行）：乾淨來源`b257ee8d878b94c14fb7ad78d03ff0ddb2ee7ee6`，payload SHA256 `f122192ee6ca7f4d9cc5d0f86f7325a7bb3377c86ebf87d5c334e9df31771093`，相同cap075 canonical profile `51a518e98d01ffd5788ee73ab4e39951e680411f494294c59da52bd4cb98fe6f`。位置：ignored `artifacts/ppa-prep/comparator-cap075-main-n16-20261021a/`。初次指定不存在parent及非artifacts輸出位置被既有guard拒絕，改用允許目錄後exit0；沒有因此變更guard。這是可重現payload，不是合成結果。

2026-10-21已依原批准host key重新登入FastX，唯讀preflight exit0：backend `fastx4-23.ews.illinois.edu`，DC/PT均為W-2024.09既有路徑，library雜湊仍為844d4474…，home/cxl所在檔案系統空間足夠。原始log `.setup-logs/fastx-20261020/remote/170852-comparator-readonly-preflight.*`（延用既有helper目錄，不代表執行日期為20日）。未下載library，尚未合成新RTL；task SSH master完成後須關閉，未保存憑證。

續接時實際觀察到中斷：原batch於2026-10-21 01:25:53 Asia/Taipei收到SIGHUP，exit129；WSL其後重啟，無殘留模擬／SSH master。已完成的M3-primary、M4-primary、M5-stress保留有效；Main primary run20261020T172119Z_10354僅部分完成，原summary停留RUNNING但程序已不存在，**NOT_ACCEPTED_INCOMPLETE**，不是完整PASS，也不是RTL功能失敗。原始log／summary不覆寫，另記interruption JSON。以`.setup-logs/implementation/comparator-20261021/regression-resume1/`重跑完整Main primary及後續階段，不重跑前三個已完成scope。尚未合成候選。

## 8. 總報告撰寫規則與尚缺工作

本檔按「原始baseline／改動候選／新量測」區分版本。總報告比較表必須使用同一已審查共同methodology，不能把舊medium九組、high pilot與cap075兩組混成同一公平比較。政策subtree與完整switch差值分開；完整差值含metadata與mapping context，不能稱純selector cost。

後續必需：共用比較器等價／功能回歸、實際合成改善評估、同一採納方法的九組重測與審查。Algorithm-2補充仍獨立；power需要真實workload activity annotation與能力／coverage確認；商用equivalence、APR、post-layout與multicorner未跑。Formal不應把局部combinational proof誤稱完整switch等價signoff。

每次更新至少記錄：日期、來源commit／dirty-file hashes、agent與actual model／effort、改動原因、實際commands／run IDs／exit、PASS/FAIL/SKIP/NOT_RUN、失敗原因與修復範圍、原始證據位置、是否改變共同條件、採納／拒絕與下一步。進度總覽同步[STATUS](STATUS.md)、[PROGRESS_TRACKER](PROGRESS_TRACKER.md)與[續接說明](RESUME_CLAUDE.md)。
