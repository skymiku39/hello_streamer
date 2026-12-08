# PROGRESS

最後更新：2026-12-07

待辦一律放 GitHub issues（標題前綴 `[P1]`–`[P3]`，待觀察者加 `needs-observation` label）。一個 issue 對一個分支對一個 PR，PR 內文寫 `Closes #n`。本檔只留決策、現行規則與部署紀錄。

## 專案目標
Hello Streamer（套件名 `stream_monitor`）：桌面實況監控工具（CustomTkinter），追蹤 Twitch / YouTube 開播，通知、開直播頁，並以 CDP 頁面輔助處理 Twitch 播放恢復、Channel Points 寶箱領取與劇院模式。僅提供可攜版（資料都在執行檔同層）。

## 已定決策
- 只做可攜版，不寫 AppData / XDG：搬資料夾即搬設定、資料庫、log、瀏覽器 Profile。
- 寶箱領取只以 Twitch 伺服器的原生確認（ack）判定成功：按鈕被隱藏不等於成功，Twitch 可能樂觀隱藏卻回 `IntegrityCheckFailed`。
- 離線需連續兩次確認才觸發事件：避免平台短暫查詢異常造成誤通知／誤關窗。
- 自動整理（下播關窗等）只在「程式專用帳號 + 獨立視窗」可用：避免誤關使用者自己的瀏覽器。
- 測試只收 `tests/`（pyproject 的 testpaths）：release／artifacts 內可能有舊版套件副本。
- 登入觀看位置維持 2 個（`viewer_engagement.points_slot_count`，預設 2，限 1–4，無 UI）：2026-11-14 實測 3 個位置時第 3 台 30 分鐘 0 點，此帳號 Twitch 只認列同時 2 台，多開還會觸發停滯重啟打斷正常的兩台。不做 UI（#30 關閉）：只有 2 有效，加 UI 等於提供無效選項。
- 2026-11-16 改用 GitHub issues 管理待辦（使用者同意）：PROGRESS.md 的待辦清單混雜過時內容、編號混亂。
- 2026-11-17 GitHub Actions 額度用完：之後的 PR 改在本機驗證（`ruff`、`compileall`、完整測試跑 Python 3.14 與 3.11），Linux 無法驗證，PR 留言註明。本機預設是 3.14、CI 是 3.11，新測試要用 3.11 再跑一次（11/17 已遇到兩次只在 3.11 失敗）。 11/18 起 Actions 已恢復（CI 與 PR 檢查都正常跑完）。11/19 發現 CI 與 Build and Release 兩個 workflow 被手動停用（推 tag 不會觸發建置），經使用者同意重新啟用，以 workflow_dispatch 補跑 v1.3.3 發行。
- 2026-11-17 待決 issue 的決定（使用者同意 Claude 的建議）：
  - #62 有頻道狀態不明時整個分配暫停：維持保守設計。23 小時的 log 沒有任何一次 Twitch 查詢不可用；改成排除該頻道，可能讓排序較低者佔位。真的遇到再處理。
  - #66 同一輪多台開播：後面的頻道照常通知與開窗，只拿掉停止／結束效果。原因：原本連通知都略過，與 README 不符，漏通知比多開窗糟。
  - #58 `foreground_hold_seconds`：移除。程式從來沒執行到，修好反而會每次開窗都搶前景 15 秒。
  - #49 刪除 6 支壞掉或一次性的腳本，`extract_youtube_probe.py` 跑起來會覆寫維護中的程式碼。
- 領取紀錄不持久化（2026-11-16，#29 關閉）：只在部署重啟時歸零，後果是各台多輪一次；持久化要處理場次辨識，不划算。

## Twitch 點數位置分配（現行規則，v1.3.2 + 11/17 修正）
- **開關**（#91）：`viewer_engagement.points_allocation_enabled` 決定是否套用位置上限，不再看優先清單是否為空。原因：使用者清空清單後，所有開播頻道都開窗，第 3 台不會得到點數。
目標（使用者釐清）：名單中每個開播頻道每場都要至少輪過一次，排序靠上者優先。實作在 `app.py` `refresh_points_priority_allocation` 與 `stream_monitor/claim_registry.py`，測試 `tests/test_points_allocation_offline.py`。
- **輪過**＝（伺服器確認領到寶箱 或 點數增加 2 次）**且** 本場在位置上累計滿 10 分鐘（`MIN_TURN_WATCH_SECONDS = 600`）。下播清除；領取紀錄只存記憶體，重啟歸零。
  - 10 分鐘的原因：Twitch 會在剛進場時就給一個寶箱，11/14 jipandan 開窗 21 秒領到就被關，整場沒連觀。10 分鐘是 Claude 選的值，對齊「點數增加 2 次約 10 分鐘」，若仍中斷可調高。
  - 點數增加 2 次的原因：使用者確定「點數沒跳就一定沒被認列」，短場（如 10 分鐘）等不到寶箱。
  - 追蹤中斷不算觀看（#60，11/17）：兩次分配間隔超過 `max(120 秒, 3 × 輪詢間隔)` 視為中斷（停止監控、電腦睡眠），不計觀看時間、停滯計時重新起算。原因：停止 15 分鐘再開始，整段被記給佔位者，進場寶箱的頻道立刻輪過讓位。上限跟著輪詢間隔走，因為 `check_interval` 沒有上限。
- **未輪過者優先**（指定清單→主清單順序），未輪過的佔位者保留到輪過，不中途踢掉。
- **剩下的位置依排序給已輪過者**：讓位的是排序最低者，其他台輪過後排序高者拿回位置。（取代過去的「佔位到下播」黏著規則與「前任佔位者優先」。）
- **停滯重啟**：任何佔位者 20 分鐘（`STALLED_SLOT_SECONDS`）無點數、無領取 → 關閉**所有**佔位視窗再重開（只重開一個會回到同一個壞掉的瀏覽器）。每次最多 2 次（`STALL_RESTART_LIMIT`），點數上升或領到會恢復次數。用完後：未輪過者放棄本場順位（Claude 加的保險，使用者確認保留），已輪過者照排序保留、不再重啟。時間本身不是讓位條件（使用者決定）。
  - 只在同一輪會重開時才重啟（#61，11/17）：條件和端點重啟相同（`allow_open`、`open_on_live`、trigger 模式、有選中頻道）；`track_slot_holders` 只回報，次數由 `consume_stall_restart` 在實際重啟時扣。原因：watch／idle 模式下會關窗卻不重開，次數也白扣。
- **瀏覽器沒有除錯端點**（#21）：取得埠的結果是 `profile_nondebug` 時，Windows 上仍配一個新埠放進啟動參數，啟動後再做探索。原因：舊瀏覽器可能正在結束，新瀏覽器會變成主程序；若舊瀏覽器其實還活著，它會忽略轉送過來的參數。探索失敗、或重啟後復原的視窗遇到 `profile_nondebug` 時，請分配關閉**所有**佔位視窗再重開。限制：兩次重啟至少間隔 5 分鐘，在成功 attach 之前最多 2 次，之後交給停滯重啟處理。分配只在同一輪會重開視窗時才關窗。
- **開窗後探索逾時**（#63，11/17）：不是 `profile_nondebug` 的探索失敗，30 秒後只重試 attach，最多 2 次，不關窗。原因：冷啟動慢時視窗播放但沒有 page assist，要等 20 分鐘停滯重啟、還連帶重開正常的另一台。
- **raid**（#65，11/17）：頁面網址不是該頻道時不領寶箱、ack 也不記到原頻道。
- **下播**：確認下播立即套用該列狀態；開啟「下播關窗」時清理也涵蓋下播頻道殘留視窗；下播關窗後 120 秒內不把該頻道當開播（根因不再追查，#26 關閉：代價只是下播後 2 分鐘內重開台會晚一點開窗）。
- page assist 原有「連續 30 分鐘有效觀看無點數 → F5，最多 2 次」流程不變。

## 部署紀錄（`D:\Tools\HelloStreamer`）
| 時間 | 內容 | commit | 舊版備份（`D:\Tools\` 下） |
|---|---|---|---|
| 11/09 17:56 | v1.3.1 + 領取 log | — | `HelloStreamer_backup_20261109_pre-claim-log` |
| 11/10 02:05 | 下播後被重開、殘留視窗佔位 | — | `..._20261110_pre-offline-reopen-fix` |
| 11/10 10:26 | 黏著分配（已被取代） | — | `..._20261110_pre-sticky-slots` |
| 11/10 14:42 | 同 URL 受管開窗加鎖、狀態副標截短 | — | `..._20261110_pre-dup-window-fix` |
| 11/11 09:20 | 領獎保底分配 | — | — |
| 11/12 09:16 | 輪替時限（已被取代）、重用固定埠仍帶 `--remote-debugging-port` | `69fe910` | `..._20261112_pre-turn-timeout` |
| 11/12 10:49 | 點數增加 2 次算輪過、停滯重啟 | — | `..._20261112_pre-points-turn` |
| 11/12 18:08 | 已輪過者依排序分配 | `9f8ec59` | `..._20261112_pre-rank-slots` |
| 11/14 01:40 | 停滯重啟擴及已輪過者 | `c7e10f2` | `..._20261114_pre-served-stall` |
| 11/14 | `points_slot_count`、下播 120 秒緩衝、ytInitialData 警告細節 | `d20c8f4` `b1fee77` `dadc261` | `..._20261114_pre-slot-count`（含 config.json） |
| 11/16 09:48 | 佔位滿 10 分鐘才算輪過 | `dac156c` | `..._20261116_pre-min-watch`（含 config.json） |
| 11/16 14:36 | v1.3.2（程式與 `dac156c` 相同，只有版本號） | `4c0692f` | `..._20261116_pre-v1.3.2`（含 config.json） |
| 11/16 17:48 | #21 沒有除錯端點時自動恢復 | `6175218` | `..._20261116_pre-nondebug-recovery`（含 config.json） |
| 11/16 21:48 | #28 ytInitialData 嘗試每個指派並記錄後續內容（PR #38） | `76f4234` | `..._20261116_pre-yt-bootstrap` |
| 11/17 02:13 | #28 從頁面元素讀 ytInitialData（PR #39） | `2754157` | `..._20261117_pre-yt-data-element`（含 config.json） |
| 11/17 03:24 | 11/17 稽核後修正的 19 個 issue（#44–#67，PR #68–#85） | `e41ce08` | `..._20261117_pre-v1.3.3-fixes`（含 config.json） |
| 11/17 09:23 | #56 啟動補刷不算第二次離線確認（PR #88） | `7fac212` | `..._20261117_pre-startup-refresh`（含 config.json） |
| 11/17 10:46 | #91 點數位置上限的獨立開關（PR #92），部署版開啟 | `95ca461` | `..._20261117_pre-points-switch`（含 config.json） |
| 11/17 14:42 | 11/17 第二輪稽核：PR #93–#112（#49、#58、#66 與 16 個修正） | `54eda65` | `..._20261117_pre-audit-fixes`（含 config.json） |
| 12/01 21:07 | v1.3.3（程式與 `54eda65` 相同，只有版本號） | `c32e14a` | `..._20261201_pre-v1.3.3`（含 config.json） |
| 12/02 02:42 | #116–#119：#2000 整頁重載後備、停滯重啟保留其他台計時、恢復期間的診斷 log（PR #120–#123） | `bfb59a5` | `..._20261202_pre-player-2000-fixes`（含 config.json） |
| 12/02 14:43 | #125 #2000 診斷行記錄重載按鈕不可用的原因（只加 log） | `a0600e5` | `..._20261202_pre-button-block-reason`（含 config.json） |
| 12/08 12:02 | v1.3.4：#120–#123、#126、#133–#136（#2000 整頁重載含出錯前已暫停、Windows 關機、log 保留約 10 天、診斷 log） | `release/v1.3.4` 的 `5961e44`（程式與 main `dd9e6fe` 相同） | `..._20261208_pre-v1.3.4`（含 config.json） |

目前部署內容是 v1.3.4（12/08 12:02 部署）：exe 與 `_internal` 共 1066 個檔案與 `dist` 雜湊一致（VCRUNTIME 兩個 DLL 被鎖住未覆蓋，內容相同）。`config.json` 沿用，含 12/08 11:30 改的寶箱設定（檢查 5–10 秒、延遲 0–1 秒）。啟動後兩台重新 attach（第一次 attach 失敗、1 秒後重試成功，log 有 2 個 Traceback，和 12/07 停滯重啟時相同），12:03:34 asbs5263 寶箱 `delay=0.1s`、1.1 秒內伺服器確認。上一個執行個體被直接結束，所以啟動時有一行「Previous application session ended without an exit record」，屬預期。

12/07 檢查（12/02 14:43 部署後連續執行到 12/07 09:33，同一個 pid 20912、約 4 天 19 小時）。資料來源有兩個：`stream_monitor.log` 只留 12/05 21:29 之後（之前已輪替掉）；`watch_streak_observation.ndjson` 涵蓋整段，但只有播放狀態、點數與開關窗，沒有 #2000 的動作紀錄。
- 穩定性（整段，ndjson）：沒有超過 3 分鐘的紀錄空窗，開窗 115 次、關窗 114 次都是程式發起，受管頁面大多維持 2 個。
- log 涵蓋的 36 小時：ERROR 0 行、`IntegrityCheckFailed` 0 次；寶箱偵測 242 次、伺服器確認 240 次，2 次未確認（12/06 02:31 4lianyun、18:34 gracya_leejia）都在 80 秒內重新偵測並確認；輪詢慢於間隔 4 次，最長 17.6 秒；停滯重啟 6 次都重新 attach。
- 這次檢查開的 issue：#128（`paused_no_action` 是否納入整頁重載，待使用者決定）、#129（taiga_hikari 佔位一小時）、#130（主 log 只保留約 36 小時）、#131（gracya_leejia 播放中沒點數，觀察）、#132（Windows 關機時阻擋關機、沒寫結束紀錄）。
- **#124、#125 仍沒有實機驗證**：`action=page_reload`、`reload button unavailable`（`blocked=[...]`）在 log 裡 0 次。#2000 只有一次：12/07 00:13:55 yuuminkling `paused_no_action`（30 秒前的檢查是 `playback=paused`），90 秒後 `media_time_advanced` 自己恢復，之後點數與寶箱正常。這是第二次看到「先暫停、再 #2000」；是否納入整頁重載仍待使用者決定。12/02 14:43–12/05 21:29 有沒有 #2000 查不到。
- 12/05 23:25–12/06 00:32 taiga_hikari（標題「會員台」）：開窗後約 2 分鐘起一直 `playback=paused`、`player not ready after 60s`，不是 #2000；停滯重啟 2 次（23:52、00:12）用完後放棄順位，00:32 關窗。整場只有 1 次點數上升，佔了一個位置約 1 小時，兩次重啟也連帶重開另一台。原因推論是訂閱者限定的直播（Claude 的推論，未確認），程式照現行規則處理，未修改。
- 12/05 21:28–23:10 gracya_leejia 播放正常卻約 100 分鐘沒有點數（同時段 4lianyun 每半小時 8 次點數上升）：停滯重啟 2 次（21:48、22:08）、無點數 F5 2 次（22:39、23:09），23:10 起恢復。原因查不到。
- 12/02 15:24–15:42 hayabi_zr 與 sumitaninasi 兩台同時暫停、影片時間不動約 15–18 分鐘（ndjson）；當時的 log 已輪替掉，原因與是否為 #2000 都查不到。

12/02 02:42–14:33 檢查（部署 #116–#119 後）：ERROR 0 行、89 個寶箱全部伺服器確認、`IntegrityCheckFailed` 與 `ytInitialData` 0 次、沒有停滯重啟。11:16 與 11:22 程式各中斷約 5 分鐘，原因是 Windows 重開機兩次（第一次使用者從開始功能表、第二次 winlogon），不是崩潰；兩次都自動帶 `--silent` 啟動並在 15 秒內恢復。關機時 Windows 記錄 HelloStreamer「attempted to veto the shutdown」，程式也沒寫結束紀錄（未處理）。#2000 發生兩次，都在 yuuminkling、都在 2 分鐘門檻前自己恢復，`action=page_reload` 仍未出現（#124 續觀察）：
- 07:05:16 `reload_button_unavailable`，62 秒後 `media_time_advanced`。#118 的診斷行第一次有內容：`usable=0 labelled=1 controls=10`，「重新載入播放器」按鈕找得到但被判定不可用，當時的 log 沒記是哪個條件（停用、`pointer-events`、中心點被蓋住）。#125 補上 `blocked=[...]`，14:43 部署，下次發生看這一欄。
- 06:24:50 `paused_no_action`，90 秒後自己恢復。錯誤前 30 秒的檢查是 `playback=paused`，程式當成使用者暫停、只觀察不動作；這條路徑不啟動 2 分鐘計時，沒自己恢復的話整頁重載後備不會介入，只能等 20 分鐘停滯重啟。受管視窗沒有人會按暫停，這次的暫停較像出錯的前兆（Claude 的推論）。要不要把它也納入整頁重載，會改變「出錯前已暫停不重載」的決策，待使用者決定。
- 14:43 部署後：hayabi_zr、sumitaninasi 兩台 5 秒內 attach、播放就緒，沒有遇到 `profile_nondebug`；復原視窗重開時各有一次 `attach failed ... CDP connection closed during Page.enable`，1 秒後重試成功（12/01 的 log 也有 2 次，屬重啟時的暫時狀況）。

12/01 21:07 部署 v1.3.3 後：`runtime-session.json` 的 version 為 1.3.3；啟動時 attach 了 5 個復原視窗，之後受管視窗剩 2 個；gracya_leejia、hanasakich 兩台先遇到 `profile_nondebug`，帶埠重開後 12 秒探索逾時，21:08:22 出現 `Twitch browser has no debugging endpoint; restarting playback windows`，關窗重開後 2.5 秒內兩台 attach、播放就緒，瀏覽器主程序帶 `--remote-debugging-port=62002`。這是 #21「瀏覽器還活著、需要關窗重開」那條路徑第一次實際發生，不需手動處理。`Skipped duplicate pending action` 0 行。

11/24 14:28 程式重啟過一次（pid 2520 → 16196，父程序不同），exe 沒有更換，原因未查明：當天的 log 已輪替掉，`native-crash.log` 只有歷次啟動紀錄、沒有崩潰堆疊。之後連續執行到 12/01 21:07 部署。

12/01 檢查（log 涵蓋 11/30 03:30–12/01 15:14）：ERROR 0 行、輪詢沒有超過 2 分鐘的空窗、270 次寶箱全部伺服器確認、`IntegrityCheckFailed` 0 次、`ytInitialData` 0 次、停滯重啟 4 次都重新 attach。

11/17 14:42 部署後：hayabi_zr、jipandan 兩台 attach，另外 2 個復原視窗依上限關閉；一次 `profile_nondebug` 在 4 秒內自行恢復。前 2 分鐘 `Skipped duplicate pending action` 0 行（之前每次重啟約 170 行，PR #96），`went_live_suppressed` 每台只記 1 行（PR #97）。v1.3.2 已於 11/16 發行（tag 在 `771ab8e`）；v1.3.3 於 11/19 合併 PR #87 後打 tag（`c32e14a`）並發行（Windows、Linux x64、Linux arm64 三個建置檔）。

11/17 03:24 部署後：兩台 7 秒內 attach；觀察紀錄第一次寫入就把 56 MB 的舊檔輪替成 `.ndjson.1`（#44）。PR #39 部署後到 03:24 約 70 分鐘，log 沒有任何 `ytInitialData missing`（之前每小時 8–16 次），#28 待 24 小時後確認關閉（11/19 確認：11/17 22:22 到 11/19 10:50 的 log 出現 0 次，已關閉）。09:23 重啟時啟動補刷正常完成，沒有誤判下播；3 個復原視窗都在 8 秒內 attach。

部署版 `config.json` 的 `viewer_engagement.points_priority_channels` 在 11/16 晚間由使用者清空（11/17 確認），當時點數位置分配因此停用，開播頻道各開一個視窗（11/17 08:33 起同時 3 個），第 3 台 80 分鐘沒有點數。#91 把上限改成獨立開關（`points_allocation_enabled`），清單空白時依主清單排序；舊設定沒有這個 key 時依清單是否為空推導。10:46 部署後開啟：啟動時復原的 5 個視窗關到 2 個，之後約每 10 分鐘換一次台（10:56–11:16 共 5 次）。

11/17 00:37 程式重啟過一次，exe 沒有更換，log 只有「前一個 session 沒有結束紀錄」，原因未查明（可能是使用者手動重啟，未確認）。

#21 的經過：11/16 14:36 部署時，舊瀏覽器在重啟期間仍開著，新瀏覽器（14:36:43）沒帶 `--remote-debugging-port`，兩個視窗都是 `profile_nondebug`，要手動結束專用 profile 的 Chrome 才恢復。修正部署後 17:48 重啟又遇到同樣情況：啟動自動帶埠 64163／64164，兩台 1.5 秒內 attach，不需手動處理；瀏覽器主程序帶 `--remote-debugging-port=64163`。尚未實際觀察到「瀏覽器還活著、需要關窗重開」那條路徑（log 會出現 `Twitch browser has no debugging endpoint; restarting playback windows`）。 11/17 14:42 部署後到 11/19 10:50 仍未出現；11/18 19:56 yuuminkling 點數停滯重開走的是第一條路徑（2 秒內 attach，之後點數與寶箱正常）。

## 部署步驟（2026-11-10 整理）
1. `uv run python build.py` → `dist\HelloStreamer\`（HelloStreamer.exe + `_internal`）。11/17 起會自動移除 bundle 內的 `__pycache__`（#43），在跑過測試的工作目錄打包也和乾淨 checkout 一致。
2. 備份 `D:\Tools\HelloStreamer\HelloStreamer.exe` 與 `_internal` 到 `D:\Tools\HelloStreamer_backup_<日期>_<說明>`。
3. 停止執行中的 HelloStreamer，換掉 exe 與 `_internal`（不動 config、logs、browser_profile、db）。
4. 若 `_internal` 內 VCRUNTIME DLL 被鎖無法刪除，可直接覆蓋其餘檔案，事後以 hash 比對 dist 與部署目錄確認一致。一定要帶 `--silent` 啟動，否則不會自動開始監控：用 WMI `Win32_Process.Create` 啟動 `"D:\Tools\HelloStreamer\HelloStreamer.exe" --silent`（工作目錄設為該資料夾），讓它脫離 shell 的 job。
5. 查 `logs\stream_monitor.log` 有 `Poll complete`，且直播中的頻道 page assist 有重新 attach。重啟時受管視窗會關掉再重開，屬正常。
6. 重啟時出現 `reason=profile_nondebug` 屬正常，程式會自動帶埠重開（#21）。若之後數分鐘仍沒有 `attached via CDP`，才手動結束 `--user-data-dir=D:\Tools\HelloStreamer\browser_profile` 的所有 chrome.exe，等分配重開，確認主程序帶 `--remote-debugging-port` 且 page assist 有 `attached via CDP`。

## 本機運行環境
- 實際運行：`D:\Tools\HelloStreamer\HelloStreamer.exe`；資料與 log 在同資料夾（`logs/`、`config.json`、`browser_profile/`）。repo 內已沒有 `logs/`（12/01 清掉 10/14 的舊 log）。
- 設定：`monitor_mode=trigger`、`claim_channel_points=true`，2 個點數位置。

## 已結調查（紀錄）
- 2026-11-09「寶箱出現卻沒領」：截圖是 `asbs5263`，寶箱只存在 14:26:46–14:27:11，14:27:11 即伺服器確認領取，無漏領（輪詢 10–20 秒 + 隨機延遲 2–5 秒）。已補領取 log（`claimable bonus detected` / `claim button clicked`）。
- 2026-11-11 ramengyozaset 晚上其實沒開播；當晚中斷的是黛儚_卡索與漣韵。
- 2026-11-14 檢查：52 次領取全部伺服器確認，無 IntegrityCheck；「輪過後依排序還位」已實際觀察到。
- 2026-11-17 runrunluna 斷連續觀看（VOD 2930986222，08:34–09:38）：程式全程開窗、page assist 正常，但整場 0 點數、0 寶箱，09:05 的 30 分鐘無點數 F5 也沒用；同時段 neipuduck、sumitaninasi 各 17 次點數上升。原因：優先清單在 11/16 晚間被清空，舊版以「清單非空」當分配開關，分配整個停用（08:00–10:46 沒有任何分配動作，7 次開窗全是 `open_keep`），同時開 3 台而第 3 台不被認列。不是負載問題。同期 hayabi_zr 10:18–10:46 也是 0 點數（部署後才拿到位置）。#91 部署（10:46）後 11 個開播頻道都有點數與寶箱。
  - 補救：Twitch 首頁「保住您的連續紀錄」會帶到漏掉那場的 VOD，11/18 01:15 在使用者的 Chrome 播放約 6 分鐘（VOD 第 407 秒）後提示消失、重新載入也沒再出現；連續天數未直接確認。Twitch 沒寫需要看多久，6 分鐘只是這次的觀察。

- 2026-12-01 下午 hayabi_zr 37 分鐘、neipuduck 20 分鐘沒點數（14:36–15:16），已修正（#116–#119）：
  - 直接原因：播放器出現 #2000 且找不到重載按鈕時，`PlayerRecovery.active` 會一直是 True（`twitch_player_recovery.py` 的 `reload_button_unavailable` 分支不排重試、不扣額度，只有影片時間前進或整頁 reload 才解除），而 `active` 期間 page assist 的排程刷新、領寶箱、停格 F5、無點數 F5、periodic page check 全部停用，只能等分配的 20 分鐘停滯重啟。log 涵蓋的 36 小時內 6 次 #2000（kspksp、karlylinnea、neipuduck×2、hayabi_zr×2）全是 `attempt=0/3`，沒有一次按到按鈕，都靠停滯重啟才恢復。為什麼找不到按鈕查不到（log 沒有當時的 DOM）。
  - 拖到 37 分鐘的原因：`claim_registry.consume_stall_restart` 重啟時把所有佔位者的停滯計時歸零，hayabi_zr 本來 14:59:20 該觸發，被 14:56:31 neipuduck 的重啟延到 15:16:31。
  - 同時段輪詢變慢（最長 99 秒）：12/01 下午的型態是執行緒卡在 `poll_cycle.py` 兩個相鄰的 log 呼叫之間，不是平台查詢慢；11/30 那 190 次則全是 tier-1 查詢慢。系統層級原因查不到（同時段 Windows 有 Resource Exhaustion Detector 啟動 14:36–15:04；D 槽是機械硬碟），屬推論。#2000 有 2 次發生時輪詢並不慢，兩者不是必然相關。
  - 修正（12/02 合併並於 02:42 部署；四個合在一起本機完整測試 3.14 與 3.11 都是 1710 passed）：
    - #116（PR #121）：重載按鈕持續 2 分鐘不可用、錯誤消失卻沒進度或按鈕額度耗盡時，整頁重載並沿用 F5 驗證，每頁最多 2 次，只有通過驗證的播放進度補回次數；出錯前已暫停或確認離線不重載（暫停的部分 12/07 由 #128 改掉，見下方）。決策：放寬 `docs/twitch-player-recovery.md` 原本的「不以整頁刷新代替」（使用者要求完成 #116，Claude 選的做法與數值）。原因：按鈕路線實測 6 次全失敗，而恢復狀態會擋住其他自救；2 分鐘涵蓋整條按鈕路線（5+12+15+12+30+12 秒），上限 2 次避免壞掉的頁面無限重載。
    - #117（PR #120）：停滯重啟只把觸發的那台重新計時，其他佔位者保留已等的時間，重啟後 7 分鐘（`STALL_RESTART_GRACE_SECONDS`）內不再觸發。7 分鐘是 Claude 選的值：一次點數間隔約 5 分鐘加上重開與載入。
    - #118（PR #122，疊在 #121 上）：找不到按鈕時每次恢復記一行播放器可見按鈕與文字。
    - #119（PR #123，疊在 #122 上）：恢復期間每 30 秒記 periodic page check、狀態不變每 5 分鐘重記、播放器 60 秒未就緒記一行。
    - 12/02 02:42 部署後：hanasakich、yuuminkling 兩台先遇到 `profile_nondebug`，1 秒後 attach、播放就緒，第一輪 `Poll complete` 正常。整頁重載後備還沒被實際觸發過（12/02 的兩次 #2000 都自己恢復，見部署紀錄），只經過單元測試與模擬 DOM 驗證；下次發生時看 log 的 `action=page_reload`、`reload button unavailable` 與之後有沒有 `media_time_advanced` 或點數上升。

## 12/07 起的 issue 處理（v1.3.4，12/08 部署）
- #130 主 log 保留時間（PR #133，12/07 合併）：`stream_monitor.log` 改成單檔 5 MB、15 份備份，共 80 MB。原因：實機每天約 7.5 MB（2 MB 約 6.5 小時），舊設定 6 × 2 MB 只留約 36 小時，12/02–12/05 的 #2000 與暫停事件因此查不到；80 MB 約 10 天，每週檢查一次還有餘裕，且仍有上限（#44）。沒採用「另寫一份關鍵事件 log」：要挑選事件、多一個檔案要維護，單純加大就夠。設定集中在 `runtime_diagnostics.py` 的 `create_application_log_handler`。部署後舊的 `.log.1`–`.5`（2 MB）沿用，之後依新上限輪替。
- #132 Windows 關機（PR #134，12/07 合併）：原因是 pystray 0.19.5 的系統匣隱藏視窗對沒有處理的訊息一律回 0，`WM_QUERYENDSESSION` 回 0 就是否決關機。12/07 對執行中的部署版（pid 20912）每個頂層視窗送 `WM_QUERYENDSESSION`：只有 pystray 登記的系統匣視窗回 0，Tk 等其他視窗都回 1。修正：在系統匣的訊息表加上 `WM_QUERYENDSESSION` 回 1；`WM_ENDSESSION`（確定結束）時先寫結束紀錄 `exit_reason=system_shutdown`，再讓 UI 執行緒跑正常結束流程，最多等 3 秒（Windows 約 5 秒後會跳出「應用程式正在阻止關機」）。原因：`WM_ENDSESSION` 回傳後程序隨時會被終止，結束紀錄要先寫；`RuntimeDiagnostics.finish` 改成只寫第一次的原因。依賴 pystray 的私有欄位 `_message_handlers`，欄位不存在時只記警告。Linux 的 SIGTERM 沒有處理。
- #129 播放不起來的直播佔位（PR #135，12/07 合併；只加診斷 log，分配規則未改）：
  - 12/07 調查（`watch_streak_observation.ndjson`）：taiga_hikari 12/01、12/03、12/04 三場都連續播放 1–2 小時；只有 12/05「會員台」那場，第一個視窗播約 2 分鐘（影片時間 118 秒）後 `<video>` 被重設成 `currentTime=0`、`readyState=0`；23:29 重開後播約 5 分鐘（影片時間 298 秒），23:35 起 `readyState=1`、`paused`、時間停在 0 直到 23:52；兩次停滯重啟後的視窗 `readyState=0` 一直到 00:31 關窗。同一頻道其他場正常、只有標題寫會員台的這場這樣，加上「播一小段就被換掉」的型態，較像訂閱者限定直播的預覽結束（推論，仍未從頁面內容確認）。
  - 診斷：播放器「暫停且 `readyState < 2`」持續 1 分鐘時，記一行 `player blocked diagnostics`（播放器可見文字、按鈕、`data-a-target`、頁面上與 sub／preview／restrict 有關的元素、`<video>` 的 readyState／networkState／錯誤碼），之後同一狀態每 10 分鐘最多一行；開窗後 `player not ready after 60s` 時也記一行。只讀，不影響任何動作。原因：要先確認原因才決定分配規則怎麼改，這類直播不常遇到，log 要在下次發生時就有內容。
  - 12/07 使用者決定：等診斷 log 確認原因後再改分配規則。提出的做法（會改「停滯重啟」現行規則）：做法是「暫停且影片約 5 分鐘沒載入 → 放棄本場順位、只關這個視窗、不觸發全部重開、下播前不再開」，另一個選項是開窗前從 Twitch 查直播是否限訂閱者（未查證）。等診斷 log 確認原因後再決定。
- #128 出錯前已暫停（`paused_no_action`）也整頁重載（PR #136，12/08 合併）：12/07 使用者選 B，改變「出錯前已暫停不重載」的決策。做法：仍不按播放器按鈕，但同樣在 2 分鐘沒有播放進度後整頁重載（每頁 2 次、F5 驗證）；`_reload_page` 對 #2000 的重載不再因「重載前是暫停」而略過，重載後照常驗證播放。原因：page assist 只附加在程式專用 profile 開的視窗，沒人會按暫停；12/02、12/07 兩次都是先暫停再 #2000，暫停較像出錯前兆；兩次都 90 秒內自己恢復，2 分鐘不會打斷。代價：使用者在受管視窗手動暫停又剛好 #2000 時，2 分鐘後會被重載並恢復播放。

## 12/07 接手後的觀察與待決事項
- #131 第二次案例（12/07 09:10–09:30，sumitaninasi）：periodic page check 全程 `playback=playing`，09:10:13 之後 20 分鐘沒有點數上升，同時段 neipuduck 每 5 分鐘一次。09:30:13 停滯重啟，重開後 15 秒內領到寶箱、09:35 起每 5 分鐘恢復點數。停滯前的事件：08:59:10 排程刷新（F5 驗證通過），之後 09:00、09:05、09:10 仍有點數，看不出和刷新直接相關；沒有 raid、#2000 或換台。和 12/05 gracya_leejia 的共同點只有「播放中、另一台正常、重開後恢復」，原因仍查不到，繼續觀察（關閉條件：再一次並找出共同點就另開 bug，30 天內沒再出現就關閉）。
- #131 可能原因（12/07 傍晚，推論，未證實）：使用者確認平常會在手機或其他裝置用同一個帳號看直播，但不確定是否正好在這兩個時段。一般認為 Twitch 同一帳號最多只認列 2 個同時觀看的直播（點數位置設 2 個也是這個原因），第 3 個裝置在看時，程式的其中一台可能因此不算點數；重開視窗後重新被認列，和「重開就恢復」一致。同台在手機上看不會造成這個現象（點數記在帳號，電腦頁面的餘額也會漲）。暫不改程式：停滯重啟已能在 20 分鐘內處理。之後再發生時，請使用者回想當下是否在其他裝置看直播。
- 12/07 16:43–16:57 新的警告：gracya_leejia 與 daemoncasoul 每 30 秒 `theater failed (state=off)` 共 35 次（前 5 個輪替檔是 0 次），16:57:43 兩台同時自己恢復。期間播放與點數正常，使用者表示當時可能在受管視窗的聊天室打字：程式在按鈕點擊失敗後會送 Alt+T，焦點在輸入框時 Twitch 不處理快捷鍵，使用者補充兩台都有打字、也調整過視窗大小，可解釋兩台同時失敗；結論：使用者操作造成，不是程式問題，不開 issue。
- 寶箱改成看到就領（12/08 11:30，使用者要求）：部署版 `config.json` 的 `claim_poll_seconds` 45–90 → 5–10、`claim_delay_seconds` 2–12 → 0–1（兩者都是程式允許的下限）。原因：使用者要寶箱出現就領，原本最久約 100 秒才領。做法：備份為 `config.json.bak-20261208-claim`，結束程序（實機版沒有外部結束的方式、系統匣無法操作）、改值、以 `--silent` 重開。只改設定、沒改程式，程式預設值仍是 45–90／2–12。已驗證：重開後第一個寶箱 11:40:07 hayabi_zr 偵測到即以 `delay=0.6s` 點擊，1.5 秒內伺服器確認。
- #124：12/07 10:19 前的 log 沒有新的 #2000，`action=page_reload` 與 `blocked=[...]` 仍是 0 次，繼續觀察。
- #128：12/07 使用者選 B，已實作並以 PR #136 於 12/08 合併，v1.3.4 已部署，細節見上方「12/07 起的 issue 處理」。

## 注意事項
- 已知平台限制：11/06 的領取測試記錄過 `claim_platform_block: IntegrityCheckFailed`（原始檔在 `artifacts/`，12/01 已清掉）。
- 根目錄仍有本機產物（build、dist、config.json、seen_videos.db*、debug-reorder.log），不要當成程式碼讀。12/01 經使用者同意清掉：repo 的 artifacts、release、work、backups、舊 logs、舊 browser_profile、build 與 dist 的舊建置；部署目錄裡 9/18 的原始碼副本、`.venv`、`backups`、`browser_profile_watch_only`、`debug-reorder.log`；`D:\skymiku` 下的 `hello_streamer-backups`、`hello_streamer_consolidation`、`hello_streamer_recovery`。`D:\Tools` 的 `HelloStreamer_backup_*` 沒有動。
- 不保證 Twitch 認列觀看、點數或 Watch Streak（README／RELEASE_NOTES 已聲明）。
- 主要文件：`README.md`、`RELEASE_NOTES.md`、`docs/`（cdp-startup、twitch-player-recovery、state-machines-and-settings、watch-streak-observation 等）。
