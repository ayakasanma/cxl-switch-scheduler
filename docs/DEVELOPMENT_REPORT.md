# CXL Scheduler 開發與實驗總紀錄

更新：2026-10-21（Asia/Taipei）。本檔是持續更新的工程紀錄與總報告素材；原始 Spec、測試、合成報告仍是各項主張的依據。只記錄實際結果，規劃不算完成，工具指令 exit0 不等於功能、時序或 signoff 驗收。

最新完成：共同v2九組（source759f86b、canonical6f4777f0…）全部實跑並通過Codex與native獨立審查，接受為**pre-layout comparative area／STA**資料。Setup／hold／電氣9/9 MET；最小setup+1.158148ns，542065used output-driver pins均通過原始limit核對。140個untested checks全部constant_disabled，非全測／physical signoff。完整新表與review見[PPA_RESULTS_2026-10-21](PPA_RESULTS_2026-10-21.md)及第9節；前面原v1／pilot歷史保留，不混用。

## 1. 目前總結與報告邊界

Spec v1.0 已由 Project owner 於2026-10-13批准。FCFS、RR10、FAI-inspired Main 已完成既有功能驗收，原始九組 DC/PT 量測完成。原始 Main N16 setup 未達標，九組均有電氣違規。後續 cap075 方法在 FCFS4、Main16 兩組 pilot 消除原始 library 限制下的電容/slew 違規，但 Main16 仍有32個setup違規、最差−0.907946ns。功耗尚未量測，Algorithm-2 尚未實作。

2026-10-21 共用時間戳比較器的等價改善已完成完整功能回歸；新的Main16同cap075條件pilot實際DC/PT完成，setup+1.158148ns、hold+0.084335ns，timing／電氣違規與untested皆0，area437622.506788。這是單組新來源量測，不能替換原始九組矩陣；全輸出driver-load核對與後續共同九組重測另記。

總報告可以使用的結論：已建立可重現、共用硬體框架下的三政策實作與驗證；已完成原始九組硬體成本／時序量測及兩組電氣收斂pilot；共享比較器改善後已通過完整功能回歸，並實際量得Main16單組setup／hold／電氣皆達標。尚不可聲稱：新共同九組全部收斂、功耗優勢、佈局後signoff、Main的實測公平性收益、Algorithm-2結果或cycle-identical IEEE paper重現。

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
| Comparator候選 | d82f1b5；數學等價審查、實際RTL比較與完整功能回歸通過，未改Spec／pipeline／FIFO／policy語意。 |
| 等價證明／有限檢查 | selector hash `3418505168ca4a0c93422101f1e1a7a042833c935e0f9b021661535b7b6a2c20`；實際新舊RTL共21組、81,108,288向量均無不一致，run `20261020T165027Z_1281`。基準HEAD當時解析為b54aa64。32-bit部分為邊界及4個N的任意／clustered隨機，非完整窮舉。未使用SMT。 |
| 新RTL lint／M3 unit | `scripts/run_verify.sh M3 -j 8 --make-jobs 2` exit0，550PASS，12strict lint；run `20261020T165234Z_2953`。Codex獨立核對32份JUnit，零failure/error/skip、無build relaxations。 |
| 新RTL M5 unit | `scripts/run_verify.sh M5 -j 8 --make-jobs 2` exit0，805PASS，27strict lint、9structural probes、3expected rejections；run `20261020T165357Z_386`。Codex獨立核對32份JUnit，零failure/error/skip、無build relaxations。 |
| 更廣回歸與production | 原batch完成前三scope後受SIGHUP中斷；resume1剩餘六scope已全部exit0。9個完成stage前後76功能來源hash均通過；最後功能來源亦一致。原始JUnit、full_scope與新舊metrics已獨立核對。 |
| 新候選DC/PT | Main16探索性cap075 pilot DC/PT/wrapper exit0，setup+1.158148／hold+0.084335ns，0timing/electrical violations、0untested；單組結果不替換共同九組。 |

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
| Main primary | 完整重跑60/60 PASS；raw JUnit/full_scope通過，60筆run records與舊Main基線相同；三政策primary共180/180。 | `20261020T172737Z_382` |
| Main production | 3/3 PASS；每個N實際20million non-reset measured cycles、四完整W5,000,000視窗，共60million／12視窗，不time skip或preload；排空outstanding=0。功能metrics與舊production相同，僅主機效能欄位不同。 | `20261020T173518Z_3766` |
| M1 | 286PASS；raw JUnit已核對。 | `20261020T190753Z_4587` |
| M2 | 526PASS；raw JUnit已核對。 | `20261020T190823Z_5191` |
| M4 | 430PASS；raw JUnit已核對。 | `20261020T190924Z_6959` |
| M4-q1 | 195PASS；raw JUnit已核對。 | `20261020T191009Z_7942` |

執行前的Main16本地export紀錄（其後已完成實跑）：乾淨來源`b257ee8d878b94c14fb7ad78d03ff0ddb2ee7ee6`，payload SHA256 `f122192ee6ca7f4d9cc5d0f86f7325a7bb3377c86ebf87d5c334e9df31771093`，相同cap075 canonical profile `51a518e98d01ffd5788ee73ab4e39951e680411f494294c59da52bd4cb98fe6f`。位置：ignored `artifacts/ppa-prep/comparator-cap075-main-n16-20261021a/`。初次指定不存在parent及非artifacts輸出位置被既有guard拒絕，改用允許目錄後exit0；沒有因此變更guard。這是可重現payload，實際量測結果另列下方。

2026-10-21已依原批准host key重新登入FastX，唯讀preflight exit0：backend `fastx4-23.ews.illinois.edu`，DC/PT均為W-2024.09既有路徑，library雜湊仍為844d4474…，home/cxl所在檔案系統空間足夠。原始log `.setup-logs/fastx-20261020/remote/170852-comparator-readonly-preflight.*`（延用既有helper目錄，不代表執行日期為20日）。未下載library，尚未合成新RTL；task SSH master完成後須關閉，未保存憑證。

續接時實際觀察到中斷：原batch於2026-10-21 01:25:53 Asia/Taipei收到SIGHUP，exit129；WSL其後重啟，無殘留模擬／SSH master。已完成的M3-primary、M4-primary、M5-stress保留有效；Main primary run20261020T172119Z_10354僅部分完成，原summary停留RUNNING但程序已不存在，**NOT_ACCEPTED_INCOMPLETE**，不是完整PASS，也不是RTL功能失敗。原始log／summary不覆寫，另記interruption JSON。以`.setup-logs/implementation/comparator-20261021/regression-resume1/`重跑完整Main primary及後續階段，不重跑前三個已完成scope。尚未合成候選。

執行順序更新：完整Main primary重跑通過後（主矩陣180/180、Main stress30/30、focused units均過），production run `20261020T173518Z_3766`啟動並持續模擬。Codex將**單組探索性Main16 pilot**改為與production並行，以利用長測試等待時間；不是新九組sweep，也不提前採納／宣布功能或時序驗收。候選最終採納仍以production、共同／RR回歸與實際PPA審查為gate。此更新取代本輪先前「所有回歸完成後才開始任何合成」的執行排序，沒有放寬任何測試／PPA條件。

重新登入後第一次remote helper在master認證尚未完成時遭BatchMode拒絕（SSH255），沒有建立遠端run。確認master `-O check`成功後，使用同一不可覆寫stage腳本重試；payload21檔及SHA驗證通過才會執行。失敗與重試log分別保留`173811-comparator-cap075-main16-run.*`與`comparator-cap075-main16-run-retry1.*`。啟動時列RUNNING，最終DC/PT與wrapper均exit0。

pilot此次backend實際為`fastx4-16.ews.illinois.edu`（17:39:04 UTC觀察），與先前readonly preflight的4-23分開。remote root `~/cxl/experiments/comparator-cap075-main-n16-20261021a/cxl-ppa-syn-fai-main-n16`；sourceb257ee8、cap075 profile／library／clock等與已準備manifest一致。`dc_shell -version`的非零退出附有效W-2024.09 banner，沿用既有flow列為informational，不拿版本查詢退出代表compile成功。

### 本輪Main16實際量測與採納界線

| Same cap075 Main16 | 舊aa89771 | 新b257ee8 |
| --- | ---: | ---: |
| Total cell area（library units） | 437228.837383 | 437622.506788 |
| FF cells | 35773 | 35773 |
| PT setup slack ns | -0.907946 | +1.158148 |
| PT hold slack ns | +0.085328 | +0.084335 |
| Timing violated／untested checks | 32／0 | 0／0 |
| PT cap／slew violations | 0／0 | 0／0 |

setup改善2.066094ns，總面積增加393.669405units（+0.09004%）；143344個PT checks全tested/met。390/390暫時限制還原，SDC未帶出cap overlay，fresh PT讀原始library。完整116993used output-driver pins皆有正原始限制、ordinary／CCS零cap違規；20constant pseudo drivers另列。driver survey只read/relink，不compile、不改mapped netlist/SDC，前後source hashes一致。兩次download allowlist與remote/local hashes均過，未下載proprietary assets。

新最差path是FIFO0 read pointer→source3 class state；該path selector區段16.676499ns。舊cap075最差path selector20.314253ns，兩者endpoint/mapping不同，不冒稱逐cell同路徑差。雖FIFO／hold RTL未改，mapped subtree area也因load／mapping變化而不同；總面積差不能叫純selector成本。

**採納：共享比較器功能驗收通過；Main16單組pre-layout pilot timing／electrical達標。未替換原始九組dataset，cap075 profile仍PILOT。** 下一步凍結共同新methodology、相同來源重測並審查九組，之後再進行Algorithm-2補充及activity-based power。完整數值、驗證run IDs與raw paths見[本輪收尾報告](PPA_COMPARATOR_PILOT_2026-10-21.md)與[JSON](ppa/comparator-main16-20261021.json)。

最終遠端唯讀核對再次確認library hash未變、dc_exit=0／pt_exit=0及survey source-before/after一致。task SSH master以`-O exit`正常關閉（exit0）；Windows互動式保持連線wrapper隨後exit1，僅為關閉後wrapper狀態，不改寫已完成remote腳本exit0。resume1 foreground batch回收exit0，無繼續中的模擬或EDA job。原中斷、認證race、harness及parser失敗均保留，沒有靜默捨棄。

## 8. 總報告撰寫規則與尚缺工作

本檔按「原始baseline／改動候選／新量測」區分版本。總報告比較表必須使用同一已審查共同methodology，不能把舊medium九組、high pilot與cap075兩組混成同一公平比較。政策subtree與完整switch差值分開；完整差值含metadata與mapping context，不能稱純selector cost。

後續必需：共用比較器等價／功能回歸、實際合成改善評估、同一採納方法的九組重測與審查。Algorithm-2補充仍獨立；power需要真實workload activity annotation與能力／coverage確認；商用equivalence、APR、post-layout與multicorner未跑。Formal不應把局部combinational proof誤稱完整switch等價signoff。

每次更新至少記錄：日期、來源commit／dirty-file hashes、agent與actual model／effort、改動原因、實際commands／run IDs／exit、PASS/FAIL/SKIP/NOT_RUN、失敗原因與修復範圍、原始證據位置、是否改變共同條件、採納／拒絕與下一步。進度總覽同步[STATUS](STATUS.md)、[PROGRESS_TRACKER](PROGRESS_TRACKER.md)與[續接說明](RESUME_CLAUDE.md)。

## 9. 2026-10-21共同v2九組量測（已完成與驗收）

本輪起點clean `e131f85f1164725ab7a3d186a8b8fbccd574ae27`，沿用已驗收比較器及完整功能結果，不重跑未變更RTL的長回歸。新增`saed32-rvt-tt-25ns-forqa-cap075-v2` profile作為共同固定方法；除profile_id、status與review metadata外，與成功cap075 pilot全部欄位完全相同。25ns、TT corner、I/O、uncertainty、transition、FO4、ForQA/top、compile-medium／one core及0.75記憶體內限制收緊均未改；PT仍以原始library限制驗收。FROZEN只表示固定比較方法，不表示九組已達標。原v1與PILOT profile保留。

v2 canonical SHA256 `6f4777f001fba4e80c28ebda22bd071bc316d6ff3b2b267ff688145d8aa9774d`。Codex已以既有validator實際檢查並assert所有非metadata欄位相同。Claude Code2.1.304／RTL Agent Team0.14.6已再次確認；實際native `synthesis-reviewer` session`b73c8c4f-2906-4b42-956e-098749f8d110`以Opus5.5/medium完成exit0，68個assistant response records均為`claude-opus-5-5`，無fallback／permission denial。Read/Bash/Write probe成功，已讀frozen Spec與actual pilot／functional gates。97/97 profile綁定檢查通過；Windows generator suite44collected、36PASS、8有明確platform原因的SKIP，屬流程基礎測試，不是scheduler coverage。最初Windows Python收到POSIX path而失敗，改用Windows path後檢查exit0，原失敗log保留。審查[PASS_COMMON_METHOD](../reviews/phase-5-verify/common-profile-v2-review.md)，唯一執行前條件是提交profile並從單一clean commit準備九組。native logs／prompt／diff位於`.setup-logs/implementation/rebaseline-20261021/native-review/`；Codex單獨維護本報告，native只寫指定review。凍結時九組仍NOT_RUN，方法通過不預先代表數值達標。

本輪SSH以原批准pinned key登入，唯讀preflight exit0：backend `fastx4-34.ews.illinois.edu`，DC/PT W-2024.09既有路徑，library hash844d4474…未變，遠端新control目錄不存在、可安全新建，home/cxl空間足夠。證據`.setup-logs/fastx-20261020/remote/230812-v2-preflight.*`。後續依相同source/profile依序執行FCFS／RR／Main × N4/8/16；工具或傳輸失敗保留並停止，不能以exit0代替timing／電氣／coverage審查。預定每組另做唯讀used-driver負載核對，確認0.75 remap後不靠未定義library限制漏檢。Power與Algorithm-2本輪尚未開始。

方法凍結commit `759f86b24f13ed5984c19034eeeea2ca43b0e971`已解決native review的MJ-1（先提交、clean export）。9份manifest全部`worktree_clean=true`、相同source759f86b／canonical6f4777f0…；8個RTL files hashes與已驗收comparator pilot逐檔相同，沒有新的RTL變更。準備清單`.setup-logs/fastx-20261021/v2-prepared-inventory.json`，封包`artifacts/ppa-prep/primary-20261021-v2-{policy}-n{N}/`。9份21檔payload上傳與SHA核對均通過，remote staging exit0，log`231337-v2-stage-all.*`。

九組已實際啟動，RUNNING，尚未驗收。沿用原先順序／fail-fast控制script，只改新prefix：`.setup-logs/fastx-20261021/primary-20261021-v2-run.sh`，remote control `~/cxl/experiments/primary-20261021-v2-control/`；每case保存開始／結束UTC與exit、獨立console、原始DC/PT reports及hash。來源／方法不可在case之間改動，report updates不影響已提交export。原始v1／pilot目錄完全保留。最終仍需逐組原始數值、constraints、coverage reasons、mapped storage、library restoration與used-driver負載核對。

早期觀察（不是完整九組驗收）：FCFS4、RR4工具與wrapper均exit0，84files/case已經allowlist取回且hash驗證；FCFS4 setup+13.071612／hold+0.033790ns、0timing／電氣違規，但64untested皆`constant_disabled`，不宣稱全tested；RR4 setup+20.519341／hold+0.049066ns、27356checks全tested/met。其餘仍依序執行。最後獨立總audit會逐組核對，未完成者保持NOT_RUN／RUNNING。

進度觀察：已完成8/9工具命令，最後Main16 RUNNING。N8 FCFS／RR／Main setup分別+8.714740／+19.669725／+5.713676ns，hold皆+0.103860ns；N16 FCFS setup+3.891612／hold+0.103860ns，RR setup+18.694050／hold+0.095469ns。已取回的所有結果均0timing／電氣違規。N4 Main有68untested、N8 FCFS與Main各4untested，皆明確`constant_disabled`；RR全tested，N16 FCFS全tested。原始six-case audit已核對source/result/SDC/storage/area/reference/coverage，最後仍須完整nine-case與used-driver audit。數字屬v2同方法，不能拼入原v1 table。

九組最後均完成exit0（remote case-exits UTC23:13:50至23:38:41，即Asia/Taipei2026-10-21 07:13:50至07:38:41），整批wrapper exit0。756個own report／netlist／SDC／manifest檔案已依allowlist取回，無proprietary assets。完整原始audit核對profile/source/result hashes、原始library、SDC完整I/O/clock/reset、mapped cell／reference area、storage metadata與coverage，9/9timing與電氣MET；140個untested分屬FCFS4=64／Main4=68／FCFS8=4／Main8=4，皆`constant_disabled`，不宣稱全九組全tested。Main16重跑結果與pilot相同：area437622.506788、FF35773、setup+1.158148／hold+0.084335ns。機讀[新九組摘要](ppa/primary-20261021-v2.json)先標記review PENDING；driver surveys正在執行，native最終結果審查尚未完成，不能把命令完成當最終採納。

九組唯讀driver survey其後全部exit0，90個reports經allowlist取回，hash驗證通過。逐pin核對542065個used output drivers原始limit均defined／positive，ordinary／CCS cap violations皆0；80個constant pseudo-drivers另列。netlist／SDC source-before/after一致，survey不compile、不寫netlist。各組pin數FCFS4=27243／RR4=20719／Main4=29458／FCFS8=54818／RR8=41529／Main8=58674／FCFS16=109599／RR16=83032／Main16=116993。證據`.setup-logs/fastx-20261021/v2-nine-full-load-audit.json`與`artifacts/fastx/primary-20261021-v2-loads-*/`。native synthesis-reviewer已實際續接同一session、要求Opus5.5/medium，審查全部新結果／警告／constraints／storage／load等證據；最終review尚未完成，仍保持採納PENDING，Codex維護[新九組報告](PPA_RESULTS_2026-10-21.md)。

### 最終審查、失敗紀錄與採納

Native synthesis-reviewer最終完成exit0，verdict[ACCEPTED_FOR_PRE-LAYOUT_COMPARATIVE_AREA_STA](../reviews/phase-5-verify/primary-v2-results-review.md)。獨立492/492 assertions通過，重新計算hash／mapped storage／area／SDC／coverage／driver loads；67個實際assistant response records均為Opus5.5、effort medium，無fallback／permission denial。同session期間有一次API `server_error` mid-response，synthetic錯誤record保留，隨後恢復並實際寫出review／checks／inventory，未將錯誤本身當完成。

Native首次strict check因九組emitted SDC `set_load 2.65683`與profile2.656828fF不完全相等而exit1。檢查確認DC固定五位小數serialization且舊pilot／v1相同，依實際表示精度使用5e-6fF界限，差值2e-6fF，最終492checks過。原strict失敗outputs保留，沒有更動profile、SDC或電氣limit。Codex再算area partition發現review概略FIFO占比93–98%應為92.40–98.63%，已標明Codex數值校正，不影響verdict／raw results。

原始檢查確認完整descriptor storage=N*16*105bits；FCFS／Main timestamp=N*16*32＋32bit counter，RR無timestamp。Disabled arcs僅propagated constant，沒有user／case／loop停用。所有九組390/390限制還原、20undefined library outputs未被用來漏檢；542065實際driver limits皆正，0ordinary／CCS超限。資料核對見`.setup-logs/fastx-20261021/codex-v2-stage-checks.json`及native-results-review內原始Python／JSON／logs。

| N | Policy | Cell area（library units） | FF cells | Setup ns | Hold ns | Untested |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 4 | FCFS | 103970.058316 | 8856 | +13.071612 | +0.033790 | 64 |
| 4 | RR10 | 79047.172316 | 6782 | +20.519341 | +0.049066 | 0 |
| 4 | Main | 110089.845892 | 9011 | +10.496409 | +0.039940 | 68 |
| 8 | FCFS | 208437.730604 | 17677 | +8.714740 | +0.103860 | 4 |
| 8 | RR10 | 158260.808962 | 13556 | +19.669725 | +0.103860 | 0 |
| 8 | Main | 219344.574607 | 17932 | +5.713676 | +0.103860 | 4 |
| 16 | FCFS | 416886.135213 | 35318 | +3.891612 | +0.103860 | 0 |
| 16 | RR10 | 316614.126327 | 27102 | +18.694050 | +0.095469 | 0 |
| 16 | Main | 437622.506788 | 35773 | +1.158148 | +0.084335 | 0 |

九組timing／電氣皆MET；只有上表四組共140constant_disabled未測checks。Main相對FCFS完整switch面積增幅N4/8/16為5.89%／5.23%／4.97%，相對RR為39.27%／38.60%／38.22%；差值含必要metadata與mapping context。最小setup margin在Main16，pre-layout wireload／ideal clock下達標不代表加入physical parasitics後仍保證達標。沒有Fmax、功耗、公平收益或paper cycle-identical主張。

全部實驗與survey及846個own files取回／hash驗證完成後，額外remote收尾查詢遇SSH master timeout／broken pipe；該查詢無輸出，終止卡住的唯讀程序後helper exit241。重新連線也未正常返回並結束，最後本機`ps -C ssh`確認無殘留SSH程序。既有九組library logs與最後成功完整control讀取均證實844d4474…未變；不把失敗收尾查詢冒稱再次核對成功。失敗／重試紀錄保留，沒有影響先前EDA／survey／transfer exit0。

**最終採納：v2取代舊v1作為新的共同pre-layout area／STA比較資料，舊資料完整保留作歷史。不是physical／multicorner／commercial-equivalence signoff。** 更新[JSON](ppa/primary-20261021-v2.json)、[結果報告](PPA_RESULTS_2026-10-21.md)、STATUS／TRACKER／RESUME。下一milestone為獨立Algorithm-2 N4實作／功能與行為驗證，再採同方法合成比較；power需另外建立實際activity annotation與coverage／工具能力。架構／Spec決策無新阻塞，沒有在本輪開啟RTL實作。

## 2026-10-21 VPN恢復與Algorithm-2補充實作啟動

Owner通知VPN重連並授權續推。現有唯一repo仍為cxl-scheduler，開始時HEAD `f0a75c5b08ec178c4e75acd9687167673447bb96`，工作目錄乾淨；未重建repo／工具。依Spec8.6，九組主實驗完成後開始獨立Algorithm-2 N4，不將其替換Main或加入主九組。共同FIFO／output hold／timestamp／10-fire visits／window accounting／timing contract不變，只實作核准的Buffer target-priority與KEEP/idle retention。Codex先核對AGENTS／批准文件／相關現有RTL、model、TB與runner callers；無新架構決策。

使用已批准host key、原有WSL SSH helper重新實際登入FastX backend `fastx4-16.ews.illinois.edu`。唯讀preflight保留於`.setup-logs/fastx-20261020/remote/001012-alg2-reconnect-preflight.*`；library仍為SHA256 `844d4474c02f771189fef1f57130f1fa9115760b1bb5cd235feedce86f434094`。DC `-version`實際列W-2024.09但exit1，故原`set -e`探測停在DC，沒有將PT未執行冒稱成功；後續`001024-alg2-tool-version-status.*`分別記錄DC_VERSION_EXIT=1與PT_VERSION_EXIT=0，兩工具版本均W-2024.09。該探測不compile、不合成、不算新scheduler結果，無下載proprietary資產或存密碼。

Native Claude Code2.1.304/plugin RTL Agent Team0.14.6確認啟用。以實際CLI `--agent rtl-agent-team:rtl-coder --model claude/claude-opus-5-5 --effort medium --permission-mode acceptEdits --allowedTools 'Read Write Edit Bash Glob Grep'`啟動fresh session `77281b50-edbf-4a55-9539-a77ad9d0736d`，stream真實model欄為`claude-opus-5-5`。完整prompt／settings／before-hashes／PID／stream／stderr與結束時diff inventory由`.setup-logs/implementation/alg2-20261021/native/launch.py`保留。要求先證明frozen Spec讀取與ignored Write/Bash，再依Spec先完成abstract reference、後讀RTL實作，model-free TB另定transition table。單一native writer負責RTL/model/TB/runner/focused M6文件；Codex獨占本報告與status/tracker/resume。尚未宣稱功能或PPA驗收；未用fallback。

### 獨立模型與共同架構先行檢查（尚非M6驗收）

Native實際完成ignored Write/Bash/WSL probe、frozen Spec blob一致性與model provenance核對，先從Spec／abstract Main contract寫Algorithm-2模型及tests，之後才讀FAI RTL body。初次Main+Algorithm-2模型148tests通過。Codex另以`git show f0a75c5:refc/cxl_model/*`載入修改前模型，對修改後Main模型跑N4/8/16 × W64/256/5,000,000，每組30,000週期，共270,000週期，比較所有view／edge records、class/window/visit state，含持續push／stall／reset／backpressure，9/9一致。前後model source hashes穩定；證據`.setup-logs/implementation/alg2-20261021/codex-review/main-model-parity.{json,stdout.log,stderr.log,exit.txt}`與可重跑Python保存。不把模型一致當RTL等價證明。

Codex實際WSL執行`python -m pytest refc/tests sim/common/tests -q --junitxml=.../reference-helper.xml`，280/280通過（241reference＋39helper），18.78秒；stdout／JUnit／exit保留於同codex-review目錄。此時RTL／TB仍在建置，尚無新Algorithm-2 cocotb結果。初步diff確認FIFO／out_hold／FCFS selector未更動，Main default分支／hierarchy保留，POLICY3使用同一FAI scheduler的compile-time INTERP=1及共同5bit context，只在closing transition套用target-priority table。

Native早期quick lint helper把所有非空stdout都當FAIL，誤將Verilator成功的普通summary（rc0、無warning/error）標成FAIL；原`quick_lint_1.log`保留，不能冒稱該helper exit0。真正功能/驗收lint將使用既有runner的diagnostic解析與嚴格flags；POLICY4及INTERP2的預期USERFATAL另算負面驗證，不算功能PASS。

### M6定向與行為比較完成／獨立限範圍採納

Native session最終exit0，無quota fallback。共同FAI新增compile-time INTERP=1，Main default0保留原classification，switch_top POLICY3使用相同module／5bit context。新增獨立abstract Algorithm-2 model與TB literal8.6 table，無改FIFO/out_hold/FCFS selector、pipeline、ports、Spec或constraints。

第一輪M6 `20261021T002805Z_856`確實FAIL：8failed jobs、3NOT_RUN，已啟動8jobs中共有10test failures，未接續合成。test09原要求2次tie，但情境實際只有1次；native重推情境，加上明確較舊高ID勝出並精確要求tie=1／older-win=1。test16 W256 seeds509/510未觸發BufferHigh/UP，刺激由48windows延長為100windows（W64由96至200），保留transition checks；native報告將缺少的state誤寫BufferLow/UP，Codex在review指出原log是BufferHigh/UP。修改僅測試刺激／期望，RTL/model/harness未因此改動。

第二輪M6 `20261021T003108Z_1588` PASS，最終穩定source再跑 `20261021T004406Z_12107` PASS441：241reference＋39helpers＋160cocotb（N4,W64/256,5seeds,16tests）＋1production-parameter20k smoke。另45strict lint、12structure probes、4XREJECT（POLICY4×N4/8/16及INTERP2），不是功能test counts，未放寬warning。Smoke無W5M closing，明確不能算完整production驗證。

共同baseline六scope實際回歸全部PASS：M1 `20261021T003658Z_4971`331；M2 `20261021T003730Z_5556`571；M3 `20261021T003840Z_7305`595；M4 `20261021T003951Z_9043`475；M4-q1 `20261021T004043Z_10025`195；M5 `20261021T003506Z_3137`850。增加的45modeltests是各scope重複pytest collection，不是額外RTL獨立coverage。先前longMain30stress／60primary／3production本輪未重跑，舊結果僅其歷史source有效；本輪受限採納根據unit／模型parity與generated-code structural比較，不假稱新longregression。

M6-compare `20261021T004131Z_10929`20/20PASS，10pairs（N4,W64/256,seeds509..513），每pair相同intended source／ready／reset hash，總1,920,000tracecycles。W64兩版本fires合計Main223685／Alg2223695，W256 Main443530／Alg2443513；Low-visit fires由147649至180706、290994至369579。每pair的offer與actualpush時序均有差異，不能假裝acceptance完全相同；meanwait在10組中8組Alg2較高，不能由分類較快推出latency/fairness優勢。完整per-run表／JSON與metrics保留。Comparison discovery第一次未找到runner加前綴的artifact，已修正匹配`*__fai_compare_record.json`並加test，6/6script tests PASS；不是丟棄missing records。

原inline WSL batch錯把`$m`展成空而無scope啟動，`unit-regressions-attempt1-VOID-no-milestone-arg.log`保留；改成saved bash script後六scope全完成。`m6-run1/2.log`inline EXIT echoes不可靠，以runner JSON／final saved-script exit判定。Native stop-hook曾因marker未識別擋結束，實際讀hook且在真實PASS evidence後寫verification marker，未waive／delete tracking，最後exit0。

Codex獨立raw audit驗證全部accepted JUnit elements、每run counts與零fail/skip/NOT_RUN；20records的lengths／digests／push/fire/per-source counts／response completion／zerooutstanding、完整10pair矩陣與shared intended hashes／reset/closing positions。最終M6前後source hash一致並對實際檔案核對。審查[ACCEPT_DIRECTED_AND_BEHAVIOR_SCOPE_ONLY](../reviews/phase-4-rtl/codex-fai-alg2-review.md)。證據`.setup-logs/implementation/alg2-20261021/codex-review/unit-behavior-audit.json`，native[focused results](phase-5-verification/M6-results.md)。更新status/tracker與stale local guide pointers；完整Algorithm-2長stress／production與補充PPA仍NOT_RUN，下一步依相同profile補齊，未擴N8/16。

### 長視窗與補充PPA入口後續任務（進行中）

上列受限milestone已提交 `1cec68d8cca6dcb132f000fa72e5de45f3468383`，提交後工作目錄乾淨。接著依既有授權啟動新的native RTL Agent Team `func-verifier`，session `9a30d2e0-4d95-4f42-bb1a-67362c1441ab`，actual`claude-opus-5-5`/medium，無fallback。新task完整prompt/settings/before-hashes/PID/stream/stderr位於`.setup-logs/implementation/alg2-production-20261021/native/`。它獨占驗證與preparer檔案；Codex仍獨占status/本報告。禁止RTL/model/架構變更。

任務為最小共用production/stress harness解讀選擇，N4 Algorithm-2實際20,000,000non-resetcycles／4個W5Mwindows、較長W64/256十組stress，嚴格完整scope gates及Main/M6回歸；另外準備primary-nine之外顯式opt-in的Algorithm-2 N4 PPA入口及boundary/storage/payload tests，保留原profile/Tcl/constraints。實際合成由Codex在功能驗收與clean export之後才執行。預定測試不算已完成，不宣稱production或新PPA結果。

Session9a30d2e0實際在讀取階段收到Claude服務端safety-classifier停止訊息，未修改任何source／test／focused report、未啟動longrun。CLI最終exit0／result success但result文字空白，**不算工作成功**；stderr/stream完整保留，未報quota耗盡，故沒有擅自使用僅針對quota授權的Sol fallback。Codex保持已提交1cec68d成果，改以一次官方focused skill invocation `/rtl-agent-team:rtl-p5s-func-verify M6-long`重試純功能驗證，沒有重送被隱藏的response、改全域route或降低檢查。新invoke logs在`.setup-logs/implementation/alg2-long-workflow-20261021/native/`，允許Skill/Task以執行plugin指定workflow，要求實際agents均Opus5.5/medium與序列寫入。補充PPA入口暫不交給這次純verification任務；仍NOT_RUN。

官方workflow retry session `33d5c612-e591-4b35-83f2-f076cb4c58d7`實際連續10次HTTP429後明確回報「hit your session limit，resets12pm(Asia/Taipei)」，`result.is_error=true`；無Tool執行／source變更。CLI在最終error後仍未結束，Codex核對PID24908的ProcessName/Path確為本task的claude.exe，僅終止此CLI；不冒稱自然exit0。已保存API retry／最終error／launcher exit與diff記錄。這才觸發owner2026-10-20明確核准的quota fallback；未將前一classifier失敗誤當quota。

接續以multi-agent實際指定 `gpt-6.1-sol` / `high`，task `/root/sol_alg2_long`，從既有1cec68d與先前完整task prompt續接，不重建repo、工具或架構。該worker獨占剩餘verification/preparer/comparisonvalidation檔案，禁止spawn其他writer／RTL/model/Spec改動／SSH／commit；parent獨立審查且維護status/本報告。新證據目錄`.setup-logs/implementation/alg2-long-sol-20261021/`；尚未將計畫中的longtests/PPA標PASS。

### Sol延續實際長測試完成與Codex驗收

Sol/high以原Main streaming production/stress機制新增最小解讀選擇，Algorithm-2 literal四視窗state rows由Spec8.6手推，不從oracle算expected；Main defaults/schema保留。新增M6-stress/production gates要求完整非空矩陣、policy/schema/cycles、all16transitions或完整四視窗，missing/subset/smoke/extra/wrongpolicy等以小test驗證拒絕；RTL/model/Spec/DC/PTTcl/profile未改。

M6 units `20261021T010228Z_16709`447PASS（241reference+45helpers+161cocotb），MainM5 `20261021T010341Z_17581`856PASS。M6-stress `20261021T011237Z_23789`10/10PASS，N4×W64/256×5seeds400k/800kcycles，共6milliontracecycles，各run全16state/evidencepairs。M6-production `20261021T011237Z_23785`1/1PASS，實際20millionmeasurednonresetcycles，四W5Mwindows，另57draincycles，共20,000,057nonresetedges。runnerelapsed4136.8s／stress484.8s；longsourcesbefore與afterhash全部一致。

Production新classes按source0..3依序：[BPL,BPL,SH,BPL]、[SL,SH,SH,SL]、[BPH,BPL,BPL,SL]、[SH,SL,BPL,BPH]；Sclose2747980／2749750／2749186／2750244，Bsum各相等。視窗1/3held跨界，2/4closingfire；responses10997179issued/10997179completed，drainoutstanding0。Codex直接審查JUnit／每scopefullgate／countercycles／inequalities／literaltrajectory／all16coverage／sourcehashes，不以agent聲明代替結果；`codex-review/long-functional-audit.json`PASS。

同時準備explicit supplementary-alg2N4opt-in；原POLICIES仍三政策×三N=9，refuse無optin/N8/16/wrongpolicy/錯profile。Payload含6720descriptorbits＋2048timestamps、相同module／boundary，frozenv2profile canonical6f4777f0…。新增comparisonarraylength／digest／binaryfire-reset驗證與fullmatrix標籤，parent重驗前20records10pairs全有效。所有小checks最終329/329PASS，17.75s。PPAinfra Windows40PASS/8platformskips，WSLfinal34PASS/14platformskips/2885subtests；兩host的POSIX／Tclinterpreter測項互補，skip不算PASS，無EDA工具宣稱。

保留失敗：第一savedbash含CRLF；第一WSL PPAinfra1FAIL源自舊assert期望「primary nine」而新guard回explicit opt-in error，僅修正testexpectedmessage未移除guard，parentfinalWSLrerunexit0。Solworker在longtests已完成後，finalturn收到API429並終止，尚未寫focused report／結案，不將該agenterror當測試失敗或完成訊號。Codex接手剩餘read-onlyaudit／infra rerun／報告，以[長測試記錄](phase-5-verification/M6-long-results.md)記載實際source/commands/outcomes。採納LONG_FUNCTIONAL_ACCEPTED，可進cleancommit/export和同方法MainN4/Alg2N4補充合成；目前仍無新PPA結果。無新owner架構決策。

### 同source補充合成／STA啟動

長驗證及preparer提交 `c8e7ea8c0e4530572b3abf5b14ea9958e24f1789`，clean export兩case：MainN4與Algorithm-2N4，profile皆frozenv2 canonical6f4777f0…。兩manifest source／exportedfiles／expectedstorage完全相同，只policyselector與supplementmetadata不同；payload tar SHA256分別c8437759…／e9dbcd56…。每份21ownfiles，無proprietarylibrary/licenses/executables。原primarynine結果保持其source/provenance不被覆寫。

長測試期間SSH master／tmp known_hosts不再存在，首次strictconnect因此拒絕（沒有放寬hostkey）；從先前已批准pinnedkey檔還原並實際核對SHA256:5zgpZlHRW+DUNWDgSo8Qq8KhrCbOgNOXP+m5/sHY2L0，再登入。新backend `fastx4-11.ews.illinois.edu`。stage兩個全新remoteexperimentdirectories並sha256驗證成功，labels `supplement-20261021-main-n4`／`supplement-20261021-alg2-n4`。本次不重跑原九組，只為新variant準備同sourceMain對照。

2026-10-21UTC02:57:57（Taipei10:57:57）實際啟動遠端serialbatchPID592827，root`~/cxl/experiments/supplement-20261021-pair`，先Main後Alg2，前case失敗即停。batch／case exits/status／host／timestamps都寫在該目錄。log／exactlaunchscript在`.setup-logs/fastx-alg2-20261021/`及既有remotehelperlogs；未改profile/Tcl/constraints/RTL。當下仍RUNNING，不把PID或成功上傳當合成結果；後續須actualDC/PT成功、allowlistedretrieval與independentraw/SDC/storage/library/load審查。

### Algorithm-2 N4補充合成／STA實際完成與採納

Main UTC02:57:58–02:59:51，Alg2 UTC02:59:51–03:01:35，兩組DC/PT/wrapper全部exit0，batchstatusCOMMANDS_COMPLETED_REVIEW_REQUIRED；此marker仍不是最終採納。168ownresultsfiles經既有allowlist取回，無DB/lib/license/executable/DDC；source/manifests/profile/hash/sourceclean已驗證。Main重跑數字精確等於先前primaryv2N4：area110089.845892，sequentialcells9011，setup+10.496409／hold+0.039940ns。

Alg2area110058.332037，sequentialcells9011，setup+10.547482／hold+0.039940ns。同sourcepair總面積差−31.513855libraryunits（−0.0286255783%），policy-subtree7143.9879→7120.8608（−0.323728%），setupslack差+0.051073ns。共同RTL的mappedFIFO／holdsubtrees因mappingcontext略不同，故總差與policy-subtree差分開報，不能把差值宣稱純policygatecount，也不假設libraryunits=µm²／NAND2。僅singlemapping/corner測量，沒有variation/Fmax/power主張。

每組36404timingchecks=36336MET+0violated+68untested，untested均constant_disabled；沒有user/case/looparcdisabling例外。DC及PTsetup/hold/electrical皆MET；每組390temporarymaxcaplimits還原、20undefinedlibraryoutputtargets明列，原DB未改。Codexrawpairaudit重新核對mappedhierarchy/referencearea／full6720descriptor+2048timestampstorage＋commoncounter／allportsclockresetSDC／profile/sourcehashes／completionmarkers／warnings/errors／resultchecksums，保存`.setup-logs/fastx-alg2-20261021/pair-independent-audit.json`。

接著兩組read-onlydriver surveys各exit0，10+10ownreports取回，Main29458／Alg229448useddriverpins全都有positive/defined原始caplimits、0ordinary/CCS超限，9constantpseudodrivers各自另列。Survey不compile／不寫netlist，before/afterSDC/netlisthashes相同。`pair-full-load-audit.json`PASS。UTC03:03:39最後remote唯讀check實際exit0，兩case_RESULT_HASHES=OK且librarySHA256仍844d4474c02f771189fef1f57130f1fa9115760b1bb5cd235feedce86f434094，與前次連線收尾timeout歷史不同，本次明確成功。

**採納ACCEPTED_FOR_SUPPLEMENTARY_PRE_LAYOUT_AREA_STA**，與完整N4longfunctional一起完成核准補充milestone。新的[報告](PPA_FAI_SUPPLEMENT_2026-10-21.md)與[JSON](ppa/algorithm2-n4-20261021.json)記錄來源、方法、數字、coverage／限制／agentprovenance，原九組primarydataset未取代。Main與Alg2在20identicalstimulusrecords有明顯selection/acceptancetiming差，但N4總面積差約0.029%、FF相同、timing皆MET，不實質改變primaryhardwarecost結論。依owner「material才擴」條件，N8/16supplementdeferred，無新增owner架構決策需問。Power/activityannotation、physical、多corner、commercialformal仍NOT_RUN，不以功能／areaSTA測量代替。NativeClaude與Sol後續429已記錄；本次補充結果是Codex獨立rawaudits採納，沒有虛構freshnative synthesis-reviewerverdict。

## 2026-10-21 Activity-annotated power能力確認與方法延續

Owner再度要求續推。從clean`abe14394aa6919e7501c2db67e70459ee1a605f7`核對既有sole repo、approvedspec和已驗收area/STA；依Spec11「supported時attemptactivity-annotatedprelayoutpower」接續，不開新RTL/架構。NativeCLI已是2.1.305，RTLAgentTeam仍0.14.6啟用；實際power-analyzer invocation要求Opus5.5/medium，log`.setup-logs/implementation/power-method-20261021/native/`。連續10次HTTP429後明確sessionlimit/reset12pmTaipei，沒有實際inference/model欄或review，CLIexit1；不能把requestedmodel當已產生分析。依ownerquota授權改spawn`/root/sol_power_flow`，modelgpt-6.1-sol/efforthigh/forknone，獨占新verification/powerinfra，parent獨占report/status與SSH，無共同檔案衝突。

SSH使用既有approvedpinnedkey重新登入FastX4-24。第一次remotehelper在master尚未登入完成就執行，exit255，保留而重試；tool discovery的`find|head`受pipefail得到141，只是SIGPIPE，不是工具/授權缺失。後續改用精確probe。第一猜測`saed32nm_rvt.v`不存在，probev1exit2；保留後搜尋同RVT目錄，實際檔名`lib/rvt/verilog/saed32nm.v`，hash`d4bf5a3e6279b7ef9814a5ddf68028bcb0f7cf61233f03c8dab8c8cd5381b286`，RVTmodule名確認；沒有下載/改寫任何cellmodel。

實際PTW2024.09 `power_enable_analysis=true`並checkout`PrimePower`license，`read_saif/read_vcd/report_switching_activity/check_power/update_power/report_power`均可用，mappedMainN4link成功。初probe讀SDCdefault版本產生2warnings，原因為已發出的SDC2.1與tooldefault不同；下一probe顯式`read_sdc -version2.1`，不靜音warning或改constraints。Detailedhelp直接來自現場tool，smallsyntaxreports保留於`artifacts/fastx/power-pt-syntax-20261021-v1/`，不是猜測API。

遠端VCS實際編譯既有mappedMainN4＋原remoteRVTmodel＋ignoredcapabilityTB，`-full64 -sverilog +delay_mode_zero +notimingcheck -debug_access+all`，compile0／sim0。三個resetedges後100idlecycles×25ns，透過`$set_toggle_region(tb.dut)`／`$toggle_start/stop/report`產生5.1MBSAIF，TIMESCALE1ns／DURATION2500，exactscope為tb/dut。Logs`artifacts/fastx/power-saif-smoke-20261021-v1/reports/`及`.setup-logs/power-20261021/saif-smoke.sh`。**這只是gateSAIF能力smoke，沒有workloadpower/coverage/functional/physicalsignoff主張**；後續必須真實pinreplay對independentmodel、排reset/drain活動視窗、驗annotationcoverage/default來源，zero-delay不含SDF/glitches/physicalclocktree。

### RR N4 workload pilot與工具回報校準

Sol/high完成獨立model pin-vector exporter、共用gate replay TB、isolated PTpower Tcl、runner、evidence checker及method文件，source凍結後parent才上傳。Windows7/7小測試、WSL6PASS/1明確Tkinter skip（Windows已覆蓋）、bash syntax、Verilator5.052 isolated stub syntax零warnings；這些不是gate功能結果。Native power-analyzer quota失敗已記錄，無虛構native review。

實際FastX pilot `power-20261021-rr-n4-pilot1` compile/sim/PT皆exit0；100,000cycles全105bit/source/ready/valid四態逐cycle比對成功。接受72698、fire72634、截止outstanding64（每source16），來源intendedtrace98db926f…。三resetedges在外，無drain，SAIF tb/dut、1ns×2,500,000duration。起訖negedge的事件排序留下199999clocktransitions、TX0，各6782FFclockpins皆file-source0.0799996transitions/ns；這是固定2.5ms窗的endpoint效應，不虛報200000。21276/21276nets與20660/20660leaf完全標註；toggle/static兩表全file、zero defaults/propagated/unannotated，427primaryinputnets亦全file。仍不等於每個內部state皆被激發。

原checker要求字串`check_power succeeded`，實際W2024.09輸出2out_of_range ramps/1load和0，故shell exit1且matrix停止。原attempt及rawreports完整保存，未抹除失敗。獨立diagnosis `power-rr-n4-pilot-diagnosis1` PTexit0證明兩ramp為共同hold未使用RRcontext `i_cand_ctx[0]`的constant0，兩pin實際toggle0/file；load0為`o_grant_ctx[0]`無loadpins，toggle0/file。disabletiming僅propagatedconstant，PTE-003保留；不是user exception或timingloop。本項保留作librarytable低端外插的限定，不能宣稱check_power乾淨PASS，也不改原netlist/constraints以消除warning。

VCS6736個TFIPC warnings逐項核對：6735DFFX1_RVT省略QNoutput、1共同hold省略o_grant_held output；remote唯讀modelportquery實際確認D/CLK均input、Q/QN均output，沒有下載model。所有被警告instance的必要inputs完整，無其他warningcode／runtimeerror，未靜音。Parent `.setup-logs/power-20261021/audit_case.py`核對每個FFclock、所有warninginstances、coverage來源、powerWunits、sum rounding、immutablehashes，pilotaudit保存；raw SAIF留FastX。Pilot total2.600e-3W僅此coldreset/zero-delay/prelayout/workload的有條件估計，非production/physical/glitchsignoff或FAItrained結果。新checker依現場格式修正後須重跑小測試、凍結source；九組正式matrix目前尚未啟動。


### 九組活動標註功耗實測完成與受限採納

Power tooling提交`f1e58de`，checkpoint提交`c0658fbad1ade809821809306adb4b62e1bff235`；九組向量均從clean c0658fb產生，source/file hashes逐項封裝；同N intended trace相同，policy-dependent actual接受序列分開保留。僅使用既有primary-v2 source759f86b的mapped netlists/SDC，不重新compile，不改RTL/model/Spec/profile/DC/STA。Native power-analyzer先前quota失敗、owner授權Sol/high fallback與parent獨立執行／採納仍如上記錄，沒有fresh native power review verdict。

FastX4-24 serialbatch UTC03:50:55–04:07:10（Taipei11:50:55–12:07:10），九組VCScompile/sim/PT/wrapper全部exit0，每組100000checkedcycles/2500000ns，共900000cycles。N4 aggregate接受/fire72698/72634，N8 75764/75637，N16 76131/75908，三政策各N總數相同但RR各source實際population不同，不把sameintendedtraffic當sameacceptance。截止未drain，outstanding總數64/127/223。Main全部allH、無W5M分類邊界；productionlong功能證據不等於此短活動窗已訓練。

PT報告總功耗mW：N4 FCFS3.397/RR2.600/Main3.500；N8 6.728/5.175/6.924；N16 13.4/10.3/13.8。保留原報告精度，不能補造有效位數。N16 RR最初parent加總assert以固定0.1%判斷而失敗，實際PT總值只印0.0103W；修正獨立audit，使用每欄最後顯示位數的半個量化單位相加作精確rounding bound，保留delta/bound及原string，非放寬功能test。所有九組以最終audit重驗PASS。Internal包含clockpinpower，但沒有CTS／routing／SDFglitch；不可當實際chip／productionpower。

553754/553754nets的toggle/static兩表皆activityfile-source，default/propagated/unannotatednets0；172007個FFclockpin逐一file-source0.0799996/ns、SAIF199999TC/TX0。70個未完全標註leaf精確對應literalconstantcellpins；獨立remote九case診斷exit0，逐pin確認impliedtoggle0與正確static0/1，clockfile-rate/.5已知。Implied是這些無net的constantpins，不與nettable的0implied混稱。三個resetedges在窗外，但start的resetdeassert轉換包含一次；文件已明列。

FCFS/RR六case check_power result0，皆2ramp/1load；remote逐case connectivity/activity診斷證明18個issuepins皆zero-toggle/file、constant0，涉及unusedcandidatecontext與無loadgrantcontext。Main三case check_power result1。所有warnings保留、有條件外插估計，不宣稱cleanpowercheck或signoff。PTE-003所有actualdisabledarcs僅propagatedconstants，沒有user/loopbreaking例外。171145個TFIPC逐instance/實際mappedmodule port signature核對，全部是unusedoutputomissions，無requiredinputmissing；原library四種DFFports的remote唯讀query均成功，未下載model。

九case各27ownreports＝243files，另finalhashcheck7files、diagnosis19files經allowlist取回。MainN8第一次在PT尚未結束時只取回14files，audit正確因missingptexit拒絕；此partial目錄保留，完整27files另取`power-fai-main-n8-final`，只有final採納。Parent warning-audit第一次只支援RRporttypes而拒絕FCFS comparator／第二DFFtype，改成按mappednetlist完整module介面與實際line查接線；沒有略過未知cell。第一次diagnostic audit對內層idx使用top相對名而查不到，改成唯一hierarchical suffix匹配並assert唯一；最終70constantcells/18rangepins全確認。另早期inline文件更新碰Windowscp1252讀取失敗，沒有覆寫文件；改用saved UTF8 Python完成。這些是保留的infra失敗，非隱藏RTL修正。

Final remoteimmutablecheckexit0，九組acceptedmanifest/netlist/SDC/config與poweruploadedsource、DB/modelhash皆未改，stageexits全0。RawSAIF留FastX。獨立完整audit在`.setup-logs/power-20261021/*-independent-audit.json`，含rawreportsha、units、roundedcomponent核對、clock/pin/annotation／source hashes；最後dataset[power JSON](ppa/power-20261021.json)與[power report](POWER_RESULTS_2026-10-21.md)可供總報告引用。原area/STA與frozenprofile的歷史power.status不改，另建本dataset。

採納**ACCEPTED_AS_QUALIFIED_COLD_RESET_PRELAYOUT_ESTIMATES**，不叫physical／multicorner／trainedFAI／Algorithm2power／commercialformal完成。Windows9/9 focusedchecks、WSL8PASS+1Tkinter skip互補；parent再跑Windows9/9、九組rawaudit與九組診斷／hash成功。Spec/RTL/model/原synthesisprofile不變，故未重跑既有longfunctionalregressions。下一milestone為從已驗收功能、九組area/STA、N4Alg2補充及受限power資料整理總報告；若需主張適應後FAI功耗，另做真實長活動窗及多seed，不能以本批代替。沒有新的owner架構決策。

收尾UTC04:13:35最後readonly遠端命令exit0，九份原SAIFhash與採納audit逐一相同，所有immutableinput再次sha256check通過。互動SSHshell收到exit後顯示sharedconnectionclosed（launcher exit1，非EDA結果），確認taskmaster PID769仍在後，以同一pinnedkey/socket的`ssh -O exit`明確關閉，只處理本task連線。最後文件檢查覆蓋新report／JSON／method的本地links、完整九矩陣/來源/量測數字/rawhashes、Spec/RTL/profile無diff與Gitwhitespace；不以文件檢查代替新功能回歸。

## 2026-10-21 補齊必要測試：多seed與真實分類後活動

Owner要求「繼續補齊需要的測試」，由clean4007f99續接。既有Main N4/8/16 production60millioncycles／Algorithm-2N4 production20millioncycles已驗收，不無故重跑。實際缺口為新powerflow只有cold100k/seed509；規劃新增seed510/511的同矩陣coldgate replay，及N4Main真實9,999,500cycle預熱+100000cycle活動窗（跨第二個W5Mclosing、接續分類後狀態），同N4 FCFS/RR用相同intendedproductiontrace對照。不得縮W／預載／跳時間；舊九組dataset不覆寫。預定工作不是PASS。

NativeClaude Code2.1.305／RTLAgentTeam0.14.6已實際查驗，啟動func-verifier session40d98956-6075-445a-974d-f310ee13d3b7，invocation-local Opus5.5/medium，stream真實modelclaude-opus-5-5已確認。Prompt／settings／beforehashes／PID／stream／stderr保存`.setup-logs/implementation/power-extension-20261021/native/`。唯一nativewriter擁有powerexport/check/TB/runner/tests與focusedplan；parent獨占report/status／SSH／獨立審查。先做boundedinfra／v1相容性／guard／phase-accounting測試並凍結，再由parent批准實際完整export／remoteexecution，不能把小Wfixture當production。

新SSH第一次因tmpknownhosts不在而strict拒絕，沒有關閉檢查；從先前已核准pinned檔重驗SHA256:5zgpZlHRW+DUNWDgSo8Qq8KhrCbOgNOXP+m5/sHY2L0並還原，再登入成功。ActualbackendFastX4-30，UTC04:20:20preflightexit0，VCS/PT路徑存在、原DB844d4474…與cellmodeld4bf5a3e…hash不變，home25GiB尚餘約23.5GiB、三N4acceptednetlists存在。沒有新EDA結果或library下載；credential不存檔。後續依真實test／longrun結果更新。

### Native補測中斷與授權fallback

第一native session40d98956實際只寫partial `scripts/check_power_replay.py`／`scripts/export_power_vectors.py`，尚未完成TB／runner／測試，對話壓縮後API safeguards以reasoning_extraction中斷，exit1。保留diff／所有stream，沒有將partial當可用或改用Codex寫RTL。以新的精簡focusedtask重試，logs`.setup-logs/implementation/power-extension-resume-20261021/native/`，actualclaude-opus-5-5/medium；此session後來明確HTTP429weeklylimit（Oct22 15:00Taipei reset），resultis_errortrue／CLIexit1，沒有完成新測試。

這次明確quota訊息才觸發owner已核准fallback，接續既有`/root/sol_power_flow`，保留其明確gpt-6.1-sol/high設定，由同一熟悉原powerflow的worker完成partial及小測試；兩nativewriter均已退出，無同檔並寫。新evidence `.setup-logs/implementation/power-extension-sol-20261021/`，parent仍獨占報告與remoteEDA。只規劃bounded驗證＋freeze，full10Mexport／commercial補測尚未啟動。

### 獨立 RTL/netlist Formality 檢查接續

既有review指出commercial equivalence未做，故parent獨立補正確性驗證。FastX4-30實際fm_shell W2024.09啟動exit0，工具help取自現場，不靠猜測license或API。原acceptedcase保留default.svf，可直接以各case自帶RTL／manifest／相同params及原DB比較已採納netlist，不重新合成。這是Codex獨立review活動，非替代Claude/Sol設計RTL；orchestration scripts/logs在ignored`.setup-logs/power-20261021/formality-*`，驗證結果須後續rawaudit後採納。

最初RRN4pilot1因先載入implementationDB再切reference而FM-236/無reference停止；不是RTL不等價，exit1與報告保留。修正readreference+set_top先行，pilot2實際6893comparepoints等價；但auto_setup啟用的undriven策略需核對，故pilot3使用synopsys_auto_setup=false、verification_verify_directly_undriven_output=true，保留defaultbinary:X，仍6893PASS、0failing/aborted/unmatched、1constantreg未比較。Dont_verify/userconstants皆None。scope限定的blackbox報告與setupstatistics確認實際switch無blackbox；整庫未使用的power-cellmodel warnings另留，不將全library blackbox表誤認activehierarchy。中間WindowsCRLFsavedbash在set-pipefail前拒絕，無任何EDA啟動，改LF後才執行。

接著啟動同嚴格設定primary9 serialbatch，UTC04:29:33開始，timeout15min/case、failure即停，仍RUNNING。負向控制另複製RRN4mappednetlist僅反轉topo_out_valid，沒有修改production來源；實際verifyFAILED，唯一failure精確o_out_valid，6892其餘PASS、0aborted/unverified，外層EXPECTED_MISMATCH_DETECTED／exit0；此證明checker可抓錯，不冒稱該故意突變case等價。各case含sourcebefore/afterhashes、原RTLmanifest／SVF／DB，reportsetup／guidance／constants／dontverify／status，獨立postmatchdiagnostics用來列undriven網路。原power與area/STA資料不覆寫。

### Formality十四案例完成、獨立採納

primary9全部完成UTC04:50:57；supplement Main/Alg2N4 pair完成04:40:31；currentMain C8 RTL對原759mappednetlist bridges N4/8/16最後04:54:17完成。14/14 fm_shell exit0、verify_return1，0failing/aborted/unverified/unmatched/activeblackbox/userconstants/dontverify。FCFS/RR primary六case各1constantreg未比較，其他0；passingDFF+constantreg與registertotal逐項一致。primary9 postmatch diagnostics皆0undrivennets；setup前implementation可有未連接leftovers，原undriven.rpt在match前不可用，兩階段不混稱。原嚴格auto_setup=false/binary:X/直接undrivenoutputverify不變。參考七RTL檔逐一對Git blob SHA，mapped/config/manifest/DB/SVF等before/afterhash及14次finalremotehashcheck全部通過（UTC04:59:54）。全部rawreporthash／warnings／SVFguidance保留[JSON](ppa/formality-20261021.json)，詳見[equivalence報告](FORMAL_EQUIVALENCE_2026-10-21.md)。這是specifiedsource/param RTL-netlistequivalence，不是英文Spec formalcorrectness。N4 lexicalnetlist比較失敗由直接semanticbridge解決，沒有謊稱textequal。獨立postmatchaudit初用錯誤零網路字串而拒絕，讀raw後改成實際0 Undriven nets:，再全14重新audit成功。

### Power補測工具凍結與parent複驗

Sol/high完成六個assignedfiles後freeze，沒有RTL/model/Spec/profile/sta變更，沒有SSH或commercialtest。parent檢閱export/check/runner/commonTB/test及命令結果，獨立Windows23tests=18PASS5明列simulatorskips，WSL23=22PASS1TkinterTclskip（Windows補足）均exit0；bash-n通過。三policy實際RTL strictVerilatorbuild零warning、各768cyclephasefixture，共2304cycle；actuallegacyRR100k；14格式／pinmutation拒絕；Icarus真正四態Xready/valid/source/full105/clock五拒絕及knowncontrol／fixtureproductionguard通過。沒有-Wno-fatal或縮productionW來報結果。原v1defaultgzip/plaintextbitwisehash相同；18coldcase與三productionboundary此刻尚未跑。證據.setup-logs/implementation/power-extension-sol-20261021/READY.md、parent-windows-tests.txt、parent-wsl-tests.txt與parent-simulator-runs/。

原nativepartial經owner明確授權GPT6.1Sol/high接續，非freshnativePASS。保留timescale/Icarus/sscanf/fixtureassumption失敗修復、worker-final.diff及source-hashes-final.json；parent僅改plan中「explicitly requested」為cold-only/singleseed缺口說明及clocknotation，沒有code功能修正。凍結後預計cleancommit再full10Mexport與commercialruns；只有實跑完成及rawaudit後更新結果。Boundary活動窗為刻意跨classification的100k sample，classification頻率1/100k不是natural1/5M，不能當productionaveragepower。

### Clean export、實際補測啟動與中途核查

凍結提交43bf9755810cb5ce920b14cc16deb258f352f150，Gitclean後WSL產生18cold510/511 exports（UTC05:01:10–05:02:55），各100kcycle；Mainboundary export05:01:10–05:09:02，FCFS05:11:21–05:16:53，RR05:16:53–05:22:36，各10,099,500actualmodelcycles、warmup9,999,500＋measure100000，W5M不縮窗。三boundarygzip各約208MB、streamtar/upload/hash檢查，只傳六個project-ownedfiles，原DB/model/netlist/SDC不動。所有實際exportexit0、clean來源43bf975，literal兩closing與held/fire/S=sumB/clear核查成功。Main第一closingB=(883155,881279,102611,883078),S2750123且heldHigh/source3/used5；第二B=(1099386,103310,447616,1097318),S2747630含closing source3 fire，classes下一cycleL,H,H,L。量測model High44207fires、Low10901fires；這些先是model evidence，尚不能當未完成gate結果。

獨立streamingpin比較：六coldseed/N FCFS/Main pair共600k列一致；boundary pair前10M列相同，第一次差異正好global10000000，第二closing9999999的下一cycle；之後11173列不同、validsource9589、validfull105 11169、inputready571、inputvalid94、inputdesc924，sinkready與outputvalid零差異。相同intendedproductionhash f231af66…；actualacceptance/backpressure差異分開保留。這是檔案關係檢查，不灌水成新增RTLcycles；待各gate rawaudit成功後才把兩者綁定實際pin結果。

FastXseed510RRN4先pilot（05:02:17啟動）compile/sim/PT/shell0，actualrawaudit通過後才啟動17case serial補測05:04:29，fail即停。N4Main長gate05:12:18、FCFS05:18:46、RR05:26:03分別nohup啟動，各獨立exclusiveexecution、不縮warmup、三小時outerbound，PT仍1core；截至UTC05:27尚RUNNING，不報power結果。已完成coldcases逐一allowlist取回與audit，14/18通過；monitor-cold.py（local session84045）與monitor-boundary.py（18705）保留remotequery/audit/fetchlog；jobs與PID在各remote batch檔，斷線亦保留。首Mainstarter因Windows generated CRLF在set-pipefail前拒絕，無EDA啟動；生成器改明確LF並在local remote.py加CR字元拒絕，修後成功，原失敗保留。

額外唯讀SAIF核查發現cold初始化TX不能等同fileannotation已知。RRseed510N4 pilot29731個SAIFrecords中21841曾TX、0TZ；最大資料record初始化TX1287ns，另rot_valid[1]全窗TX。獨立PT實際確認gen_policy_rr_u_rr_sched/rot_valid[1]為1net/0pins/0ports孤立宣告；不是有效介面X或activeundriven。原四態逐cycle有效介面比對通過，clockTX0。不要將alias/port重複record數當uniquePTnet數，也不以此估算power加權誤差。準備21case同樣knownness＋constant/range-pin診斷，須全測完後實跑。初inspector未支援DURATION2500000.00而拒絕，修正為實際數字格式，knowncontrol＋3個hierarchy/residency/truncation突變拒絕通過；原probe failure保留。

另發現Synopsysmodule把timeout解析到自帶cmlp/cerberus版本，已完成的case留20m idlewatchdog（bash parent只有sleep20m child）。沒有影響已完成的EDAexit。後續RRstarter明確/usr/bin/timeout；不改任何runner/PT方法。嚴格驗證本task run-owned.sh命令、同UID、completedcase cwd、run-status及shell_exit0、唯一sleep20m/3hchild後，只清理8個已完成own idlewatchdogs，未終止activeEDA或licensehelper。最後還需在全部完成後再清理剩餘ownwatchdogs。禁止廣泛pkill或清理其他工作。

FinalFormalityhash時間精確為UTC04:59:54開始、04:59:55結束；早先JSON「at04:59:54」指啟動，最終文件會用區間更正。所有accepted14sourcehash仍未改。下一步完成18cold＋3boundary gate/SAIF/PT，診斷42rangepins與literalconstant/alwaysXrecords，再finalhashcheck、結果report/JSON、更新statuses與commit；不得以RUNNING/PID代替PASS。

### 補測實際全部完成與受限採納

18coldseed510/511所有compile/sim/PT/shellexit0，pilot＋17case batch最後UTC05:36:40完成，parent18rawaudits05:37:19全通過。新增1800000checkedcycles；逐組原netlist/SDC/config/manifest、uploadedTB/checker/runner/PT、gzip/plaintext、DB/model起訖hash皆相同。三policy/N/seed grouping intendedhash一致，FCFS/Main cold600krows相同。三個coldseed總功耗排序均RR<FCFS<Main，N16列印精度有限，不能宣稱數值完全相同或statisticalsignificance。

真實boundary gate三case每組10099500cycles、warmup9999500＋measure100000，無減W/預載/跳時間/phasecutreset。FCFS05:18:46啟動，完整gate CPU1595.91秒；Main05:12:18啟動、RR05:26:03啟動。各1Mprogress、全部validfull105/source/ready/valid逐cycle與independentPython一致。FCFSrawaudit05:46:36、Main05:50:42、RR05:52:45成功，全三compile/sim/PT/shell0。總新增gatecycles32,098,500，warmup29,998,500＋measured2,100,000，勿把model export或pin檔比較再加成RTLcycle。Main過兩次實際productionclosing，模型B/S/ctx/classes符合literalexpectation，gate外部pins一致；TB沒直接probe mappedclassregisters，藉既有RTLproductionprobes＋Formalitybridge補強，不能冒稱有新internalgateprobe。

N4boundary PT totalmW FCFS3.383/RR2.586/Main3.495，三case measured接受55109/fire55108，per-source及cut/end populations分別保存。Main modelHigh44207/Low10901fires，不當作gate直接classprobe。窗內分類頻率1/100k比natural1/5M高50倍，是boundary-focused sample，不是steady-state/productionaveragepower；cold與此workload不同不能用差額隔離classifierpower。原seed509primarypower9／areaSTA／profile歷史status不改寫，新dataset獨立保存。

21case independentrawaudit累計1,186,585nets toggle/static file來源、368,663FFclockpins全file，clockTC199999/TX0、duration2.5ms，每組100k量測risingedges。206literalconstantcells逐pinimpliedstatic/toggle與clock核對，42rangeissuepins皆unusedconstantcontext/zero-loadcontext、toggle0/file。Main7case check_power1，其餘14case仍各2ramp/1load且result0，保留qualifiedtableextrapolation限制。366814TFIPC逐instance確認unusedoutput omissions，無必要input缺接；PTE003僅constantarcs。原unannotatedleaf不報100%coverage，fileannotation也不是全state激發或全程known。

SAIFknownness21份完成：cold有限transientTX、最長單record82737ns（3.30948%窗，非powerweightederrorbound），預熱後三measurement窗transientTX0/TZ0。1476case-localalwaysXrecords逐net唯一解析、0leafconnections/0topports/hierpins僅out；包含孤立rot_valid與unusedcomparatoroutputs。原0pins要求發現hierout1pin後拒絕，獨立PT report_net證明0driver/0load再按實際leafconnectivity收斂，全部21重新診斷；不是略過activeunknown。SAIFalias/port重複不能當unique-net數。ColdTX推定未resetstorage在未寫入/invalid期，residency摘要本身沒有time位置，不能宣稱已直接定位每段X時序。

獨立診斷的失敗與修復：DURATION實際小數格式最初parser拒絕；module選舊Python無removeprefix而exit1，改compatible slicing並重驗knowncontrol/3mutations。diagnosis3完整21loop exit0，但parent檢閱最終PTsummary抓出6errors，追到redirectedN16 reports的empty get_cells SEL005（這三netlist沒有DFFSSRX literalconstantcell），原audit只查主log而漏掉。已撤provisional採納文件並保存ignored版本，改quietcollection＋明確CONSTANT_CELL_COUNT=0、只重跑受影響6N16的完整唯讀診斷。最後每份採納pins/saifreports逐檔Error/Fatal0、修復PTsummary0errors，再重新audit21全通過；沒有用exit0/marker掩蓋errors。歷史原nine-diagnostics亦有同類3emptyqueryerror，本次對相同N16netlist補足0inventory證據，原measurementvalue/raw不覆寫。

採納diagnosis15case用artifacts/fastx/power-supplementary-diagnostics3/reports，6N16用diagnostics4-n16/reports；原失敗保留。Final21immutableinput＋SAIFcheck UTC05:53:05開始exit0，另postreviewUTC06:01:55再核14Formalityinputs／21powerinputs及SAIF全不變。原DB/model均未下載／更動。各ownremotejobs完成，嚴格identity/cwd/exit確認後清除19個completedidlewatchdogs（17coldvendor20m＋2boundaryvendor3h），GNUtimeout RR不留此問題；無activeEDA或licensehelper終止。NativeOpus5.5mediumpartial/guard、freshweekly429及ownerSolhighfallback皆保留，無新nativePASS背書。

本地parent23testcases在Windows18PASS5simskips／WSL22PASS1Tclskip互補，五codeSHA與43bf975一致；執行時HEAD4007f99待提交，不能說當時clean43bf975。ActualstrictRTLfixtures2304cycles／v1RR100k及14mutation／5trueXrejects為infra證據，不當productionresults。最後檔案／JSON／links／source/status一致性查核另留local log；RTL/models/Spec/profile/PT自freeze不變，沒有無故重跑已採納longregression。

完整新[補充結果](POWER_SUPPLEMENT_2026-10-21.md)、[機讀資料](ppa/power-supplement-20261021.json)、[Formality](FORMAL_EQUIVALENCE_2026-10-21.md)已備總報告使用。採納QUALIFIED_SUPPLEMENTARY_PRELAYOUT，非physicalsignoff／英文Specformalcorrectness；APR、SDFglitch/CTS/multicorner、Alg2power、trainedN8/16及更廣workload仍deferred，沒有新owner架構決策。下一milestone整理總報告，並保留以上限制。

最終N16六case修復query UTC06:03:23啟動、06:07前後完成exit0；實際PTsummary只印「4 warnings,119 informationals」而省略zero-error欄位，所有case pins/saif與主log逐檔沒有Error/Fatal，非硬要求工具一定列出字串0errors。原6emptyqueryerrors仍保留superseded目錄與provisional文件。補充finalaudit、rawhash、doclinks/count/sourcecheck均通過，UTC06:08:11最後FastXreadonlyquery確認activeownedpowerbatches為空。之後明確ssh -O exit只關本taskmaster，control命令exit0／Exit request sent；原互動shell隨之sharedconnectionclosed/launcherexit1，這是關線不是EDA失敗。沒有activewriter或remotejob，credentials未存檔，所有需補測項目已完成而限制仍明列。


## 2026-10-21 Academic final report / LaTeX delivery

Owner requested an academic total report matching the first progress report, then explicitly
selected LaTeX editing/rendering. Work continues in the sole existing repository from clean
9141dfe3303d60b2f00747811eee80cb16db7269. No Claude/Opus, SSH, synthesis or scheduler simulation
was launched for report preparation. Codex authored the manuscript and independently checked
accepted evidence; no RTL/model/Spec/profile/result-dataset change.

The actual parent-folder ECE509.pdf is a five-page English two-column progress report with the
title Hardware Implementation and PPA Evaluation of CXL Switch Schedulers and author line Jay
Chiang / Daniel Chou. All five pages were extracted/rendered/inspected. The supplied eight-page
FAI-CXL PDF was also available now: metadata and Algorithm2 page5 were read, with the complete
page visually inspected; BLISS metadata/abstract supplied contextual related work. The PDF
hashes and precise inspection scope are in docs/final-report/README.md. Historical Spec approval
statements about then-unavailable PDFs were preserved, not retroactively rewritten. Algorithm2
stored-target state operations agree with the approved supplementary interpretation; the paper
does not uniquely fix our one-output10/10 schedule. No new architecture decision follows.

Created a dedicated docs/final-report LaTeX project using the desktop project tool, kept its
main.tex open in the native editor and actually compiled it successfully. Source follows the
progress report's Letter/Times/two-column/numbered academic layout; includes abstract, related
work, common framework, policy semantics, functional/equivalence evidence, frozen methodology,
primary area/STA, qualified power and derived whole-switch energy, Algorithm2 supplement,
threats to validity, conclusion, factual AI-use acknowledgment, references and reproduction
appendix. Author names follow the supplied title page; no human contribution allocation invented.

Numerical table rows and PGFPlots vector coordinates are generated from five accepted result
JSONs plus the frozen profile by standard-library-only generate_results.py. Canonical input
hashes are pinned; complete matrices, margins, equivalence outcomes, shared traffic hashes,
power ordering and fire counts checked. Repeat generation is deterministic. An in-memory
one-unit primary-area mutation is rejected before writing, with original JSON/output unchanged.
Do not count these reporting checks as new RTL coverage. Energy uses reported total watts times
measured seconds divided by measured fires; leakage included, printed N16 precision respected.

Native editor compile success and standalone MiKTeX25.12 PDFLaTeX final two-pass exit0 were
actually observed. First local export used the wrong relative generator path and stopped on
missing fancyhdr with installer disabled; corrected the path and replaced that dependency with
standard page styles. No package/system install. Bitmap default monospace was replaced with
embedded Type1 Courier. Draft float/justification/orphan issues were fixed and all final eight
pages rendered at125dpi and inspected. Final log has0overfull/0underfull-vbox/0undefined refs or
citations/0missing glyph/0LaTeX errors;15underfull-hbox notices remain, paragraphs visually
reviewed with no clipping/overlap. MiKTeX update reminder retained, no update performed.

Local delivery output/pdf/cxl-scheduler-final-report.pdf:8pages,177632bytes,SHA256
89e16f6debdb60704bcfb4140032df7c913d03ac9785fbd14cb575b5bc6e50ed. All9fontsubsets embeddedType1,
noType3. Exact inputs and final checks in generated/evidence_manifest.json and QA.md. PDF/build
products are ignored; editable source/generated table inputs and QA are tracked and reproducible.
Source main.tex is multifile, include generated/results.tex when moving it. Raw commercial
artifacts remain ignored/local and require deliberate archival for transfer; no proprietary
libraries, models, licenses or credentials added.

Report consolidates actual accepted primaryv2, supplementaryN4,14Formality pairs,27cold and
3true-boundary power cases without mixing old pilots or treating repeated exports/tests as new
RTLcoverage. Explicit limits:140constant-disabled timing checks, FCFS/RR table-range warnings,
coldtransientX,50xboundary-eventdensity, noFmax/fullCXL/generalizedfairness/physicalsignoff,
Algorithm2power/trainedN8/16/naturallyweightedlongaveragepower deferred. Owner wording and any
course-specific submission/page-limit check remain; no submission or grade acceptance claimed.


## 2026-10-22 Application-performance evaluation plan (not executed)

Owner requested planning three-policy same-application IPC/throughput/speedup,
application slowdown, latency/fairness and memory-bandwidth/link-utilization comparisons.
Codex used ARS experiment-agent plan guidance inline, with current project context rather
than reopening approved architecture. Added docs/APPLICATION_EVALUATION_PLAN.md v0.1;
status PLAN_ONLY/UNVERIFIED, all implementation/runs NOT_RUN. No Claude/model delegation,
SSH, simulator installation, trace download, RTL/model/Spec/profile/result modification.

The checkout already contains uncommitted final-report/literature/section changes at entry;
those were read for context and left untouched. New plan is a separate document linked by
additive STATUS/PROGRESS_TRACKER entries. It is not a claim of revised PDF compilation or
adoption of pending manuscript content as verified application evidence.

Plan distinguishes open-loop descriptor traces (identical intended timestamps/ready hashes,
different acceptance allowed) from closed-loop CPU/memory comparisons (same application and
initial model, policy-dependent request/ready timing caused by completion feedback). Defines
matched pooled-path alone baseline, normalized IPC, weighted/harmonic speedup, maximum/mean
slowdown, Jain on normalized progress with zero-progress handling, generation/acceptance
latency cohorts and drain/censoring, useful-byte backend goodput versus M1 slot utilization.
105-bit descriptor/32-bit payload/Length do not establish transferred cacheline bytes. Proposed
64B/request external mapping gives an analytical2.56GB/s dispatch ceiling at25ns, not a CXL
line-rate or measured bandwidth claim. Real wire utilization needs an explicit link model.

N4-first proposed4mixes*3sourceplacements*3policies=36shared runs plus keyed isolation runs;
not36independent samples, not an automatic full sweep. Production W5M retained, warmup and
measurement windows explicit; CPU and switch cycle domains separate. Frozen timestamp lifetime,
32-bit address mapping, memory-controller policy and feedback/return-path assumptions retained
as adapter validation items. No guarantee FAI will improve aggregate throughput or fairness.

Official ChampSim and CMU-SAFARI/ramulator2 READMEs searched/opened2026-10-22 to establish
candidate instruction/IPC frontend and DRAM timing-backend roles. Candidate versions and actual
coupling remain unverified, no existing project adapter claimed. Existing BLISS supplied PDF
Sec6.3 was consulted for metrics context, but no new external performance numbers were reused.
Plan formulas, pairing/cohorts, local links and matrix arithmetic checked independently; these
are document checks, not simulation or application validation. Owner choices remaining: A-only
versus Bclosed-loop scope, actuallegalapplicationtrace/inputset, fixed64Bgoodput/slotutilization
versus addedCXLwiremodel. No fixed hardware architecture decision was reopened.

## 2026-10-22 — Owner-scoped descriptor performance gaps closed; Final untouched

Owner confirmed descriptor-level RTL/project-owned workloads only; gem5 deferred, Algorithm-2
supplementary and outside the primary matrix. Latest steering explicitly holds Final edits/builds.
The old v0.1 application plan is superseded by v0.2; no application/byte/link decision is needed
for this stage. No new RTL/architecture, reference model, Spec, synthesis profile or PPA change.

[Evidence inventory](performance/EVIDENCE_INVENTORY_2026-10-22.md) records reusable/incomparable
and missing evidence, failures/incomplete siblings, exact accepted run/source hashes. Actual audit
verified180 archived primary and44 long/stress raw JUnit jobs; regenerated60 primary trace groups
match complete summaries/hash. This is0 new RTL cycles. Original Main production3x20M and
stress30cases are reused, with production9/16 bins versus stress16/16 explicitly separated.

Actual Claude Code2.1.306/plugin0.14.6 invocation of focused
`/rtl-agent-team:rtl-p5s-func-verify descriptor-performance-phase-gaps`, requested Opus5.5/medium,
session6f0f88a0-fc44-44b5-b154-cf1ceab97f0a failed exit1 weekly429 before implementation.
Owner-authorized GPT6.1Sol/high fallback wrote passive recorder/common-TB observer/hand tests;
Codex reviewed independently. Fallback frozen before full replay; no concurrent source writes.
Native prompt/settings/stream/stderr/exit, fallback diff/hashes/pilots and parent commands/JUnit
are preserved in ignored .setup-logs/implementation/descriptor-perf-20261022. No native PASS claim.

Three actual N4seed509 infrastructure pilots100k each pass (M3:20261022T002800Z_277;
M4:20261022T002816Z_442; M5:20261022T002816Z_445); no milestone-scope inflation. Initial ignored
launcher path/import failure before simulation retained, repaired before pilots. Parent's first
pytest launch used nonexistent Ubuntu-24.04, retried installed Ubuntu successfully:27 tests plus
10 subtests PASS/no skips. Hand fixtures and rejection controls cover cohort/histogram/FIFO-depth,
partition, legacy mutation, raw-JUnit failure, nonzero exits and incomplete/relaxed acceptance.

Actual full180 replay, primary100k, FCFS/RR10/Main, N4/8/16,seeds509..528:
M3-primary/20261022T003252Z_406; M4-primary/20261022T003252Z_407;
M5-primary/20261022T003252Z_404. All180 cocotb cases/fullscope gates PASS, zero failures/errors/skips;
nine lint configurations and metadata controls pass. Three scopes ran concurrently with -j3,
--make-jobs2; elapsed FCFS866.94s/RR854.48s/Main1127.81s (not independent serial costs).
New measured RTL cycles18M+0.3Mpilot=18.3M; reset/drain/model/file audits not added to that count.

Parent replay audit compares every original nested metric except host wall time, validates180
JUnit/exits, matrix, original trace hashes, phase cycle/ready partitions, histograms/cohorts,
depth bounds and pooled histograms: PASS. No silent metric drift. New records:1,080 pooled-kind
rows,10,080 source rows, run-level20-seed mean/sampleSD/t19 95% intervals and paired deltas.
[Detailed outcome/reproduction](performance/TEST_RECORD_2026-10-22.md),
[phase audit](performance/phase-audit.json),[source/execution manifest](performance/replay-source-execution.json).

Warmup0/initial3reset excluded; no measurement reset. Same offered/ready traces; actual acceptance
can differ. Accepted-phase waits include measured accepts fired in C1 ready1 drain; generation-phase
waits are measurement-accepted subset with censored count/age snapshots. Boundary-held drain-only
accepts stay excluded, other producer backlog does not drain. Occupancy is pre-edge pin-history
state, backlog sampled pre-push/post-edge; no full time series/internal hardware probe claimed.
Idle phases can dispatch carried-over work. Main100k closes no W5M windows, allHigh/FCFS mirror;
primary is not adaptive fairness evidence. Source shares require offered-demand context.
Unmeasured continuously-backlogged service gap is a remaining gap, not a starvation bound.

Final acceptance checks:188 pre-existing manuscript/literature files and58 frozen functional
files hash-identical; protected RTL/refc/specs/syn/sta/docs/ppa diff empty. No Final edit/compile/
render, SSH, workload download or new PPA result. No active test batch/writer remains for this task.
FastX wording remains only:「目前帳號可見環境未確認 SPEC 安裝或使用授權。」No new license audit.
IPC/application slowdown, byte bandwidth/full CXL utilization and gem5 integration remain deferred.

## 2026-10-22 — Controlled descriptor follow-up implemented; real long runs active

Owner accepted the independent review's four tests; scope recorded in
[follow-up plan](performance/FOLLOWUP_PLAN_2026-10-22.md),
[execution/result record](performance/FOLLOWUP_RESULTS_2026-10-22.md). Final report remains on
hold, including its identified policy-subtree transcription error; no edits/build/render.
No architecture/RTL/refc/Spec/PPA, SSH, external workload, Algorithm-2 matrix or gem5 work.

Native CLI2.1.306/plugin0.14.6 verified; focused workflow actually requested Opus5.5/medium.
Sessionb257b3e2-ae45-498c-a0db-d6edee42dba3 returned weekly429 after195.141s,exit1, no implementation.
Owner-authorized GPT6.1Sol/high fallback /root/sol_perf_followup wrote/froze five isolated files,
reused strict run_verify build/execution and existing per-policy cycle-exact oracles/pin rules.
Parent independent audit code imports no new instrument/model to recompute histogram statistics.
Before full scopes parent73 tests/16 subtests pass, including43 new unit/rejection tests.
Final frozen pilot DF-pilot/20261022T012452Z_282 INFRA_SMOKE_PASS, captured processexit0,
21 actual cocotb cases/nine strict lint sets. W64/256 pilots are not W5M production evidence.

Retain all four pilot attempts: first summary's overbroad acceptance flag corrected, original
record not overwritten; attempts1/2 have empty outer-exit files, numeric exit NOT_RECORDED.
Attempts3/4 actual process0 recorded. Raw simulations passed; no failed simulation relabelled.
Code, source manifest, patch, prompts/settings/streams/exits/pilot evidence/failure-rejection checks
retained under .setup-logs/implementation/descriptor-followup-20261022. Single writer frozen.

Formal scopes launched concurrently, each -j3/--make-jobs2:
DF-controls/20261022T012724Z_281:36/36actual cases runnerPASS/exit0, elapsed397.469s;
DF-finite/20261022T012724Z_283:3/3actual cases runnerPASS/exit0, elapsed20.110s;
DF-trained/20261022T012724Z_287:three10Mreal-warmup+100k cases RUNNING, no aggregateacceptance yet.
Parent independent partialaudit all39 completed metrics PASS;9 intentional actual-evidence mutations
correctly rejected. Longsource hashes97files stable;188 dirtyFinal/lit and52 protectedfiles unchanged.

Fixedload controls separate generation0.3/0.9/1.2 underready1, plus0.6 with periodicready0.75;
seeds509..511,10kwarmup+100kmeasurement,complete all producer/FIFO/response work after generation
stops. Finite batch4096 completes fullcommonpopulation, direct g2fP99, explicit measurement/drain.
New per-source latency/cohort/censor snapshots, FIFO/backlog, initial/interservice clock/readygap
and bubble/slot metrics; continuouslyFIFOeligible work distinct from producerbacklog/sinkstall.
No stageP99summing, no pendinggap reported as complete, no WCET/starvation theorem claim.

Trained case uses realW5M and exact counts designed source0DOWN twice, othersKEEP. No preload/
time skip. After10M warmup expectedLow/H/H/H then persistent equal offered demand for100k.
This is a deliberate finite classification-state transient, not a full-window response to changed
load or evidence of general fairness. Expensive seed509 mechanism study only; controls3seeds,
no primary20-seed t19 interval reused. Fullresult acceptance and finalreport adoption stillpending.

## 2026-10-22 — Controlled follow-up accepted:42actual RTL runs, class-quota limitation observed

Source tooling checkpoint662c0e547d392cf37c5a03d7156c7f81db6b43a4; full scopes started at dirty
fe728d0 before checkpoint commit. Runtime97filemanifest retained:93exactGitblob byte matches,
4CRLF/LF-only matches (two parentauditscripts and two existingSpecfiles), all functional content
reconciles to662c0e5. Final independent audit PASS42formalruns/14matched intendedtracegroups,
actualrawJUnit/strictbuildexits/scope/length/params/histogram/cohort/snapshot/conservation checks.
All three captured outer exits0. No oracle-only export or JSONaudit counted as RTL cycles.

Run IDs: DF-controls20261022T012724Z_281 (36/36), DF-finite20261022T012724Z_283 (3/3),
DF-trained20261022T012724Z_287 (3/3). Full trained outerelapsed2471.797s, about41minutes;
controls397.469s, finite20.110s, scopes concurrent. Every trained policy really ran10M warmup,
100kmeasurement andcompleteproducer/FIFO/responsedrain. Actualformalnonresetcycles35,376,594:
warmup30,360,000;measurement3,903,072;drain/response1,113,522;126initialresetcyclesexcluded.
Selectedfinal21casepilot46,167nonresetcycles separate; historicalrepeatedpilots not newseeds.
Parent73tests/16subtests PASS and9actual-evidencemutations correctlyrejected (noadditionalRTL).

[Detailed accepted results](performance/FOLLOWUP_RESULTS_2026-10-22.md) and durablefollowup-*.CSV/
JSON recordsource/runtimehashes,42rawmetricpaths/digests,per-sourcecohorts/gaps,three-seedSD/min/
maxandrawexecution. Rawhistograms/reportsremainignoredartifacts, no largegeneratedlogs inGit.

Main actualclosingclassesB_H/H/H/H thenL/H/H/H fromtwoW5Mwindows; source0DOWN,otherKEEP,
closingB/Sexactcounterchecked,nextcyclepinschecked. No preload/time skip/reducedW productionlabel.
During100kmeasurement every source generates100krequests and is FIFO-nonempty/ready99,999cycles.
Allthreepolicies throughput0.99999, zeroavoidablebubbles. Main source0Low receives50.001%fires,
threeHighsources~16.667%each, versus~25%each FCFS/RR. Jainofequal-demand descriptorservice
Main0.7499925 versusFCFS/RR0.9999999997; do not call this an applicationfairness result.
Completeobservedeligible-readygapmaxFCFS4/RR31/Main13, withright/leftcensoredgaps separate.

This directlyexposes an approvedreconstruction limitation: classvisits10/10 allocateperclass,
sooneLowhost competes forhalf ofoutput whilethreeHighhostssharetheotherhalf. Higherclasslabel
alone doesnotimplymoreper-hostservice. Observedsourceinequality is notsilentlyfixed asRTLbug;
changing quotas/dispatch wouldneednewarchitectureapproval. NouniversalFAIbenefit claimed.
Mainmeasurementgenerationcohortmeanwaittofire:source0~49,996cycles,others~183,335–183,337,
comparedtoFCFS~150,000each. Allpolicywholecohortmean150,001; pooledP99FCFS/RR297,001,
Main297,334. AcceptedmeasurementcohortwaitP99FCFS63/RR75/Main97; populationslabelled.

Fixedcontrols3seedmeans demonstratecapacity/producerqueueing:FCFS ready1load1.2 fires1/cycle,
measurement-generationcohort meanG2A11,989.813+A2F62.866=G2F12,052.679,endingproducerpending
21,977mean;finite-windowoverload,notstationarydelay. Belowcapacitycohortsendingproducerpending0.
Finite4096generatedallcompleted foreachpolicy:globalG2Fmean2234.666748,P994415,max4469cycles;
per-sourcewaitsdiffer. Fixedcompletion/generationtimesumidentity explainsidenticalglobalmean,
notuniversalP99equality. Everyrequestcompletedonlyunderdocumentedfinitegeneration/drainpolicy.

Limitations:trainedmeasurement shorterthanthirdW,oneexpensiveseed,N4only,nochanged-loadlater
reclassification/recovery,source-placementinvariance,applicationIPC/slowdown/DRAMbandwidth/full
CXLutilization orWCET/starvationproof. FurtherN8/16/trainedpower/gem5/Algorithm-2matrixdeferred.
Finalchecks188dirtyFinal/litfiles,52protectedfiles,97frozenruntimefilesallunchanged. NoFinal
edit/build/render,SSH,Spec/RTL/model/PPAchange. Alltaskscopes/writersfinished; no activejobremains.

## 2026-10-22 — Source placement and class cardinality accepted

Owner authorized only the two recommended additions: move trained Low among source IDs and
vary class sizes1L/3H,2L/2H,3L/1H. [Plan](performance/PLACEMENT_PLAN_2026-10-22.md),
[actual results](performance/PLACEMENT_RESULTS_2026-10-22.md), placement-*.CSV/JSON preserve
the complete matrix and provenance. All14 nonempty proper Low subsets×FCFS/RR10/Main=42.
No RTL/refc/Spec/PPA changes; Final188 pre-existing dirty files remain byte-identical/unbuilt.

Actual Claude2.1.306/plugin0.14.6 focused workflow requested Opus5.5/medium,
session2ba93411-d537-4805-aca1-1290f21f43c2, weekly429/childexit1 after205.071s before writes.
Wrapper saved childexit1 then consoleprint UnicodeEncodeError; both retained. Approved fallback
GPT6.1Sol/high /root/sol_placement_sensitivity wrote/froze five isolated test files; Codex
reviewed independently. No concurrent writer; worker completed before full-scope execution.
Ignored evidence .setup-logs/implementation/descriptor-placement-20261022 preserves exact prompt,
settings,stream,stderr,exit,diff,legacy golden trace hashes,source/protection snapshots,pilots,
full command/exits,audits and rejection controls. No credentials/proprietary assets added.

First pilot20261022T024254Z_281/exit1 failed strict lint on unsupported W4096; simulations
NOT_RUN. Corrected to existing supported stress W256,512 natural training+240 measuredcycles,
128fill/112postfill, entirely before thirdclassification. No parameter guard suppression or
RTL extension. Passed pilot20261022T024506Z_270/exit0:lint3,units98,realRTL9;13,605nonresetcycles
separate from formal matrix, not independent extra placements. Naturaltraining eachwindow:
102//k perLow and12perHigh,252 active+4quiet slots, actualB/S exact and two DOWN/KEEPwindows
produce B_H thenL only on targetsubset. Main measurementclasses checkedfixed; no preload/skip.

Formal DF-placement20261022T024651Z_297/outerexit0,147.356seconds: **42/42actualRTL PASS**,
98units/3strictlint and actualcompile/make/sim/JUnit clean. Rawindependentaudit42/14matched
externaltracegroupsPASS. Actual63,498nonresetcycles:21,504training+10,080measurement+31,914drain;
126resetedgesexcluded. Completeall generatedproducer/FIFO/responsework; classifyduringdrain
withoutpoolingdrainclassservice withfixedmeasurement. Exactstage/directlatencycohorts/P99,
censoring,gaps/backlog/occupancy and acceptancecountsremaininspectable. This is short-window
mechanistic sensitivity, not productionW5M or random/statistical replication/long-termfairness.

Everyrun239fires/240measurementcycles,0avoidablebubbles,everysourcegenerated240/nonemptyready239.
FCFS/RR eachsource59or60fires/Jain0.999947. MainallplacementsLow120/High119; postfillLow53/High59,
classsourcecountspread<=1,12fullLow/11fullHighvisitsplus9Highrightpartialfires. Mainshares:
1L50.2092%,3H16.3180–16.7364%/Jain0.746836;
2L25.1046%,2H24.6862–25.1046%/Jain0.999947;
3L16.7364%,1H49.7908%/Jain0.753138. Similarhalfoutputfollowstheclass, notpermanentsource0.
Finiteboundaryoffsetsexplicit, no cycleidenticalpermutationclaim. ReinforcespreviousW5M result:
classquota can redistributewaiting/service without increasingtotalcapacity and can reduce
per-sourceequality underunequalclasssizes. Higherprioritylabelaloneisnot aper-hostshareguarantee.

Parent6histogram/quota tests+11subtestsPASS,10actualevidencemutationscorrectlyrejected; old42rawaudit
PASSagain(0RTLcycles). All99executionmanifestfilesstablethroughfullrun/adoption,52protectedfiles
and188Finalfilesunchanged. AfteradoptionrepairREADMEtextencodingonly andmake readonlyaudit
replaycomparesimulationdependencies, excludingdocs/auditscriptsthemselves; retainoriginalasrun
andpostprocessinghashesseparately. No executable simulation change/no unnecessary rerun.
Final42rawauditPASSagain. No activeagentwriter/simulation/SSH remains. Application/gem5,
N8/16placementmatrix,production-windowallplacementadaptation,power/APR remainoutside taskscope.

## 2026-10-22 — Heavy-host/sparse-host experiment designed; previous evidence preserved

Owner clarified the intended latency-protection use case and requested an experiment design,
with prior tests retained. Codex inspected frozen Spec class/hold/quota rules and current
traffic/metrics implementation; used ARS experiment-agent plan workflow inline, no worker
or Claude invocation for this documentation-only task. No new RTL/model/test code or run.
[Plan](performance/HOG_SPARSE_PLAN_2026-10-22.md) is explicitly UNVERIFIED/NOT_RUN.

Design separates sparse latency from total throughput: one heavy host generates1/cycle,
three sparse hosts each1/128 Bernoulli; second equal-mean-load profile eight-request bursts
per1024-cycle block. Background stays active until measured sparse cohorts complete in
separate1024-cycle guards; only then full heavy-backlog drain. Primary endpoint direct
generation-to-fire sparseP99 vsFCFS; independent RR10 comparison; allseed/source outcomes,
means/tails, acceptance, heavy service/backlog and total outputslots retained. No expectation
of automatic RR10 advantage; both use ten-fire visits. EmptyHigh quota is relinquished so
heavy service is not permanently capped50%. No uniform-share fairness objective under
asymmetric demand, application IPC/slowdown or physical bandwidth claim.

Planned scope: W256 three-policy seed509 infrastructure/sensitivity pilot, then N4/D16/M1/
full105 productionW5M, seeds509–513×3policies=15 actualruns, two measured profiles/run.
Two real5Mwindows before trained measurement, no deposit/skip/frozenclasses. Cold control
near end of training checks effective-allHigh Main=FCFS; actualclosingfire/B/S/state evidence
required. Before finaldrain active length10,204,448 per formalrun;15run total153,066,720
active cycles planned, not executed. Productionmeasurement100k+102400 perrun, guards separate.
This may require hours based on earlier41minute three-policy10M runs; pilot costs/memory must
be recorded, not extrapolated as certainty. Five-seed summaries descriptive, no power/95%
population claim; no selective extra seeds, changing quotas or discarding losing profiles.

Preservation operation read31 tracked performance documents/data and all264 indexed raw
metrics (phaseprimary180+controlled42+placement42); everySHA256 matched current durable
audit. [Preservation manifest](performance/EVIDENCE_PRESERVATION_2026-10-22.json) adds file
hashes/sourcecommit a74d29c and previous suite checkpoints. Hash checks add0RTLcycles;
raw files/logs/failures remain in place, no overwrite/delete. Existing188 dirtyFinal/lit
files hashed for final continuity check; no Final edit/build/render. Plan and preservation
record only, implementation CLI remains explicitly NOT_IMPLEMENTED. Native Opus5.5/medium
and approved quota-triggered Sol/high fallback remain the future controlled workflow.

## 2026-10-22 — Heavy/sparse execution: pilot accepted, formal15 running

Owner explicitly authorized executing the saved plan. Native Claude2.1.306/plugin0.14.6
focused /rtl-agent-team:rtl-p5s-func-verify hog-sparse-latency-experiment requested Opus5.5/
medium; sessionba43dac0-d728-4c88-9e91-25be271a795b weekly429/exit1 after248.676s beforewrites.
Global routing/auth untouched. Approvedfallback GPT6.1Sol/high /root/sol_hog_sparse implemented
fiveNEWverification files, noexistingRTL/model/test/Spec/PPA edits. Codex independently reviewed
and owns two new read-only audit/test scripts and records. Workerfrozen/completed beforefullrun.
Tooling+pilot checkpoint70bc6006eaecaaa93b5c9a56939a9a3e2bcf633b; runtime started from906ac86
withthese isolatednewfiles dirty, exactfrozenbytehashes retained. Sourcefiles notchangedduringrun.

Actual strictpilotHS-pilot20261022T034155Z_369/outerexit0:3lint/26units/3RTL/completegatePASS,
actual629,217nonresetcycles (1536training+607200measurement+6144guards+14337drain),9resetexcluded.
Parentrawaudit3/3/1matchedtrace PASS and13actualevidencemutationsrejected; parent3pooledtail
unitchecksPASS. Firstpilot20261022T033946Z_567 realRTL/unitsPASS butouterexitcaptureblank due
crossshell expansion; numericexit NOT_RECORDED. CorrectedPython subprocessunits02/pilot02
numericexit0captured, bothattemptsretained. Repeats notindependentperformance samples.

Pilot A/B direct sparseP99FCFS18/34,RR11/18,Main10/23cycles:preliminaryW256sensitivityonly,
notproductionbenefit. Negative Main/RRburstcomparison retained. PilotpeakRSS~50MiB/job; prior
10Mtriplet~41min andcurrentpilotcostsupportseveralhoursbudget, notguaranteedETA. Heavybacklog
boundedonlybyfinitegeneration, noheavywarmuplatencyhist/ever-growingcompleted-tagset retained.

FullHS-main20261022T034507Z_311 launchedUTC03:45:02 with-j6/--make-jobs2 (resource-only
adjustment fromplaninitial3jobs;WSL16logicalCPU/~14GiBavailable). Exact15jobs,N4/D16/M1/full105,
FCFS/RR10/Main×seeds509–513,W5M,real10Mtraining+two sparseprofiles/guards+completeallworkdrain.
Initiallint3/units26PASS; sixsimulationsrunning. Formalaggregate NOT_ACCEPTED untilalljobs,
strictactualexits/rawJUnit/source/trace/cohort/guards/coldpins/independenttailauditfinish.

Entrybaseline348protectedfiles,including188existingdirtyFinal/litfiles,byte-identical afterpilot
andstartup. Original264rawmetricsand31trackedperformancerecordsremainpreserved viaearlier
manifest; nooldresultsoverwrite. Ignored .setup-logs/implementation/hog-sparse-20261022 hasnative
prompt/settings/stream/stderr/exit,workerpatch/hashes/commands/pilots/exits,parentaudits/negative
controls/sourcefreeze/protection/fullprocess/progress. NoSSH/PPA/gem5/Algorithm2orFinalbuild.
Live/acceptedoutcome trackedseparately in performance/HOG_SPARSE_RESULTS_2026-10-22.md.

## 2026-10-22 — Heavy/sparse production15 accepted; intended latency protection observed

**ACCEPTED15/15actualRTL PASS**, HS-main20261022T034507Z_311, fullouterexit0. StartedUTC03:45:02,
ended05:45:13,elapsed7210.594seconds (~2h00m11s). Allstrictlint3/units26/compile/make/simulation
andrawJUnitPASS,zerofailure/error/skip. Fivepairedexternaltracegroups,15runexactmatrix,
30measuredprofileobservations,fullscopegateandindependentCodexauditPASS. Nofailedproduction
simulation/seedexclusion/timeout; originalpilotcapturedefectandcorrectedrepeatsremainarchived.

Actual156,657,531nonresetRTLcycles:150,000,000training+3,036,000measurement+30,720heavy-on
guards+3,590,811drain/response.45initialresetedgesexcluded. Nooracleexport/audit/hashregeneration
countedasRTL. EveryMainnaturallyclosesB_H/H/H/HthenL/H/H/HattwoW5Mboundaries,actualB/S/fire
thresholdchecks; measuredandguardclassesfixedthroughbeforethirdwindow. Full10McoldpinFCFS/
Mainhashesmatchfor5seeds,exactcoldperseedhistogramsmatch. Sparsecohortsgeneratedequalscompleted
whileheavygenerationcontinuesguards;finaldraincompleteallheavyproducer/FIFO/responses.

MainintendedusecaseissupportedvsFCFSwithqualifiedRRcomparison. Five-runmeanofrunP99cycles:
isolatedAFCFS18.2(range18–19),RR11(all11),Main10(all10);burstBFCFS33.8(31–36),RR17.2(17–18),
Main20.8(17–24). MeanpairedpercentP99reductionMainvsFCFS45.0292%A/38.6401%B; vsRR9.0909%A,
negative20.7843%B (Mainworse4seeds,1tie;nostrongeruniversalclaim). DirectmeanlatencyA16.3921/
5.5979/5.5296 andB23.2989/9.1693/9.3243 forFCFS/RR/Main. Sparseper-sourceP99all15source-seed
pairsimprovevsFCFSinbothprofiles; AvsRR14improve/1tie, BvsRR1improve/4tie/10worse. Sources
withinarunarecorrelated,noseparateindependentreplications. ObservedmaxlatenotWCET.

ColdMain=FCFSmean16.3842/P9918;Mainprotectionwaitsfor2Whysteresis. Differentcold/trainedtime
cohortsnotidenticalrequests; matchedcrosspolicytracesareprimarycomparisons. Ageneration->accept
mean0, Bmean3.5allpolicies from8descsourceinjection; measuredirectG2FP99,notsumstageP99.
All30measuredintervalsthroughput1.0/zeroavoidablebubbles. Heavyhostretains~97.67%ofcapacity,
notpermanent50%:emptyHighvisitsrelinquishquota. Aheavyfiremeans.976728/.976726/.976724 for
FCFS/RR/Main; B.97657617/.97656445/.97656445. Smallcutboundarydifferences, noloadlossclaim.
Heavybacklog~236932atAend/~239332atBendexpectedfiniteoverload;completefinaldrain,notstationary
heavywait. This explainslatencybenefitwithouttotalcapacitygain andpreservesprior equal-demand
classcardinalityresultsratherthanrejectingthem. MainburstHighclasssharedquota vsRRpersource
isaplausiblemechanisticexplanation,notaseparatecausalablationorpermissiontochangearchitecture.

[Results](performance/HOG_SPARSE_RESULTS_2026-10-22.md) withhog-sparse-audit/runs/profiles/
sources/paired/summary/source-executionCSV/JSON retaincounts/cohorts/exactrawdigests/seedSD/
minmaxandprovenance. Rawhistograms/contextatarrival/visits/gaps/occupancy/backlog/snapshots/window
recordsremaininartifactpaths. Fivefixedseeds,descriptiveeffectsizes,no95%populationCI/p-value,
noapplicationIPC/slowdown/CXLbytebandwidth/PPAupdate. Mainfiniteposttrainingmeasurementbefore
thirdW,no long-termadaptationclaim. ARS11/11fallacycategoriesreviewedwithstratification,
completegeneratedcohorts,pairedseeds,allnegativefindingsandclaimscopeexplicit.

Parentindependent3statunitsPASS/13actualevidencemutationsrejectedforpilotandformal. All106
as-runsourcehashesbefore/afteridentical;fivenewworkerfilesmatchcommit70bc600. Subsequent
doccheckpoint5e1d9e7changesnocoexecutedfiles. PerjobpeakRSS75.19–76.18MiB. Completeformal
sourcesarefrozenandprovenancedas906ac86plusnewfilebytehashesreconciledto70bc600,notmislabelled
clean906ac86. Prior264rawmetricsand348protectedfiles(including188dirtyFinal)rehashedunchanged.
NoFinaledit/build/render,SSH/newdependency/RTL/refc/Spec/PPA/gem5/Algorithm2changes. Allfullrun
processesandimplementationwriterhavefinished;onlydocumentationandfinalGitcheckpointremain.

## 2026-10-23 — Main-SQ diagnosis complete; conditional implementation gate fails

Branch experiment/main-sq starts from bb7f407623812c1866bafe2352a0433ffad263c8 in the same
checkout. Owner made source-sub-quota implementation conditional on an actual diagnosed
benefit; accepted Main/Spec/PPA and the existing Final manuscript must remain unchanged.
All original15 HS-main records/five matched groups were independently re-audited PASS,
with156,657,531 historical nonreset cycles rechecked, zero newly simulated by that audit.
Five-run mean G2F P99: singles FCFS18.2/RR11/Main10; bursts33.8/17.2/20.8. Mean paired
Main-vs-FCFS reductions45.0292%/38.6401%; Main worse thanRR on burst tail in4/5 seeds,1tie.

Actual native Claude2.1.306/plugin0.14.6 Opus5.5/medium focused workflow session
9f4e4095-5ccb-4e8c-ba98-7769a01f1c44 returned outer0/140.459s but internal safeguard stopped
before implementation. Smaller installed rtl-agent-team:testbench-dev session
9ab3c007-4b1b-4a3d-b32b-526bdc477b88 returned0/713.204s and wrote four new passive files:
sim/performance/main_sq_diagnosis.py, test_main_sq_diagnosis.py, tests/test_main_sq_diagnosis.py,
and scripts/run_main_sq_diagnosis.py. No fallback. Existing traffic coroutine/TBs/models/RTL
were not changed. Wrapper records observed pins/contexts without changing scheduling.
Stale six-entry plugin RTL-modified hook list is retained, not evidence of new RTL edits.

Two initial recorder unit failures (4fail/2pass then1fail/5pass) were repaired before the
actual RTL pilot: count-after-deletion, fixture age expectation, first-row generation and
fixture depth. Raw returned failures remain in native stream and extracted tool output;
complete standalone pytest logs were not captured for those first two attempts. No failed
RTL simulation is omitted. MSQ-pilot/20261023T082655Z_633 outer0/92.4s: strict lint3,
32unit cases (6new+26existing),3actualRTL PASS. W256 is infrastructure/sensitivity only.
All stable metrics exactly match the accepted HS-pilot;629,217 real nonreset cycles.

Source frozen f479a9f; plot-only deterministic fix3e457ccdfcdf0cbc2b2e9f380895b1c7d7b62e05.
MSQ-main/20261023T083405Z_1850 ran UTC08:34:05.525004–09:21:11.092159, outerexit0,
2825.623s, jobs3/buildjobs2. Verilator5.052/cocotb2.1.0/Python3.12.3 WSL; strict lint3,
32units/3RTL/JUnit/scope PASS, no failures/errors/skips. W5M/N4/seed509/FCFS/RR10/Main;
each trains10M real cycles, no preload/time skip. Every nonvolatile metric equals original
seed509; only active_wall_s,total_wall_s,peak_rss_kib are excluded. Before/after/current110
runtime hashes match. Production31,333,251 cycles; pilot+production31,962,468 actual
nonreset cycles =30,001,536 training+1,214,400 measurement+12,288 guards+734,244 drain.
Six actualRTL cases, one seed/twoW settings; repeated32units are not64 distinct tests.

Codex independently reconstructs every103,424-row B+guard trace/policy and all2,400 sparse
requests (800/source), all stage histograms/nearest ranks/cohort completion and paired tags.
All Main2,400 High grants match oldest accepted head; actual stable L/H/H/H throughout B.
Production G2F mean/P99/max: FCFS23.337917/34/38, RR9.273333/17/24, Main9.415/24/31.
All G2A mean3.5/P99=7, exact100 at each0..7/source, sparsefull0: batch serialization,
not FIFO blockage. Main beats FCFS on2400tags; vsRR31faster/2315ties/54slower. Throughput
and eligible-ready utilization1 in measured A/B; zero bubbles/stalls. Heavy service is
heavy fires/all measured fires (~97.66%), not demand satisfaction or equal-share fairness.

Diagnosis H1 directly supported:7 High expiries leave pending High, visits286x8+7x10+7x6,
unused credits600. H2 concentration exists (max6 same-source High grants with competition),
but the key tail already alternates2,1: ten High fires10171357..10171366 leave6 requests;
Low then10171367..10171376. Source2/tag10410514 g10171350/a10171357/f10171381, latency31
versusRR22/FCFS37. H3 explains cold adaptation, not fixed-class trained-B difference.
H4 full-FIFO delay rejected for sparse cohorts. Main tail>=P99 includes26ties; exposure
sum148serialization+132predecessor+262Low+129otherHigh+26ownfire=697 request-cycles,
not disjoint scheduler cycles or causal runtime percentages.

Offline SQ screen holds observed admissions/classes/High slots fixed, rotates subquota1/2,
preserves partial usage across Low, and rejects FIFO/slot inconsistency. All three starting
pointers agree: Main/SQ1/SQ2 P99=24/24/25, max31/34/34, source2P99=21/28/29. Means all9.415
by fixed-slot identity, not independent performance evidence. W256 also worsens23->24/25.
FAIL proposed persistent SQ benefit gate; do not implement for this diagnosed objective.
Not a universal rejection of every SQ/refill rule/workload. Main unchanged; all candidate
RTL/model/five-policy matrix/Formality/PPA/power NOT_RUN by conditional stop. Main-HQ is
a plausible class-capacity hypothesis requiring separate owner design decision/Low-service
safeguards, not measured benefit. Main-AGE lacks direct current justification. No SSH.

Three read-only Codex reviewers cover passive recorder, full production reconstruction,
and independently recomputed SQ schedules; agree with stop. Parent analysis6tests/14subtests
PASS. New scientific plots distinguish actual versus offline, external legends and cycles.
Curated raw bundle22files/2,192,355bytes SHA256
e2e75552d02885568eb05b7a6503b4e980c546922807759b5de9b2afbf7bea66 contains raw results/traces,
JUnit, source manifests, accepted reference metrics and portable gate-summary projection;
original full summary/logs remain locally. Fresh bundle replay audit exactly matches the
original-directory audit. Archive manifest hashes every payload. Audits add zero RTL cycles.

[Evidence index](experiments/main-sq/README.md), six required reports, source/config/tool
manifest, actual/screen CSVs, audited JSON and reproducible plots preserve the negative
result. Ignored .setup-logs/implementation/main-sq-20261023 contains native prompt/settings/
logs/exits/failures, source/protection inventories, commands and independent review output.
Preserved694disjoint original protected/source files including518Final,264earlier rawmetrics,
and the owner's pre-existing15-line Final-v2 development entry. No Final edit/build/render,
Spec/oldRTL/model/PPA change or new hardware measurement. New report append is separate
from the owner's entry in the Git index. All simulations/native writers have finished.
