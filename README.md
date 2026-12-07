# Hello Streamer

[![CI](https://github.com/skymiku39/hello_streamer/actions/workflows/ci.yml/badge.svg)](https://github.com/skymiku39/hello_streamer/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/skymiku39/hello_streamer?label=release)](https://github.com/skymiku39/hello_streamer/releases)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Hello Streamer 是一個桌面實況監控工具，用來追蹤 Twitch 與 YouTube 頻道的開播狀態。當追蹤的頻道開播時，它可以通知你、打開直播頁、保持監控其他頻道，或在直播結束後自動關閉由程式開啟的播放視窗。

支援 Windows、Linux 與 Raspberry Pi 64-bit。主要介面使用 CustomTkinter，通知支援 Windows Toast 與 Linux `notify-send`。

本專案只提供可攜版：所有程式資料都放在執行檔同層，不寫入作業系統的 AppData、XDG 或其他使用者資料目錄。請確保該資料夾可寫入；搬移整個資料夾即可搬移設定、資料庫、log 與瀏覽器 Profile。若使用「開機自動啟動」，那是使用者主動啟用的作業系統整合，Windows 會寫入 Run Registry、Linux 會寫入 XDG Autostart；搬移資料夾後，開機自動啟動會在下次手動啟動程式時自動指向新位置，不需重新設定。

## 功能特色

- 監控 Twitch 與 YouTube 頻道，不需要使用者提供 API Token。
- 支援 YouTube 直播、預定直播與一般影片狀態判斷。
- 支援 Twitch 開播狀態、直播標題、頻道顯示名稱與直播網址。
- 可透過 URL 貼上新增頻道，支援 Twitch channel、YouTube handle 與 YouTube channel ID。
- 可停用單一頻道、調整頻道順序、移除頻道。
- 支援繁體中文、簡體中文、英文、日文、韓文介面，語言可在執行中切換。
- 內建開播 / 離線防抖機制，降低平台短暫查詢異常造成的重複通知或誤關閉視窗。
- 支援全域四種監控模式：監聽＋觸發、只監測（觀察，不通知、不開瀏覽器）、監聽＋觸發一次、僅監聽一次；單一頻道眼睛按鈕另有三態副作用設定。
- 瀏覽器設定分為基本、視窗、帳號、整理、觀看、其他六個頁籤，各區塊依選項自動顯示或隱藏，減少術語與無效勾選。
- 程式專用帳號提供登入輔助工具，可先登入 Twitch / YouTube，讓後續自動開啟的播放器沿用 cookies。
- 自動整理（下播關窗、停止時關閉等）僅在程式專用帳號搭配獨立視窗時可用，避免誤關使用者原本的瀏覽器。
- 支援系統匣最小化、單一實例、防止重複啟動。
- 支援開機自動啟動。
- 使用 SQLite 記錄已看過的 YouTube video ID，避免重複通知。

## 下載

**請只下載最新版（Latest）**。部分較舊 Release 的可執行檔已自 GitHub 移除，僅保留版本說明與 tag 供查閱；其他舊版仍可能保有下載檔，請以各版本 Release 頁面實際列出的檔案為準。過去版本有已知問題（例如下播關窗、離線 VOD 顯示、啟動開窗等），不建議繼續使用。

請到 [GitHub Releases · Latest](https://github.com/skymiku39/hello_streamer/releases/latest) 下載：

| 平台 | 檔案 |
| --- | --- |
| Windows x64 | `HelloStreamer-v1.3.3-windows-x64.zip`（解壓後執行資料夾內的 `HelloStreamer.exe`） |
| Linux x64 | `HelloStreamer-v1.3.3-linux-x64.tar.gz` |
| Linux ARM64 / Raspberry Pi 64-bit | `HelloStreamer-v1.3.3-linux-arm64.tar.gz` |

發佈檔名由 tag 驅動：`HelloStreamer-${tag}-windows-x64.zip`、`HelloStreamer-${tag}-linux-x64.tar.gz`、`HelloStreamer-${tag}-linux-arm64.tar.gz`（`${tag}` 為推送的 `v*` tag，例如 `v1.3.3`）。

Windows 請**整包解壓後再執行**，不要只抽出單一 `.exe`（同層還有 `_internal` 等相依檔）。第一次執行時 SmartScreen 仍可能顯示安全提示，請確認來源是本專案的 GitHub Release。v1.2.1 起改為資料夾版（onedir）打包，以降低 Windows Defender 對「單檔自解」的誤判。

瀏覽器設定中的「觀看認定」僅為 best-effort 嘗試維持本程式開啟的直播持續播放，不保證 Twitch 會將觀看計入。依 [Twitch 官方觀看人數 FAQ](https://help.twitch.tv/s/article/understanding-viewer-count-vs-users-in-chat)：靜音的播放器／分頁只要直播影片持續播放仍會計入；觀看人數更新可能需要數分鐘。另見 [Twitch：處理觀看與追蹤機器人](https://help.twitch.tv/s/article/how-to-handle-view-follow-bots)。

## 快速開始

1. 下載並解壓 `HelloStreamer`（Windows 為 zip；Linux 為 tar.gz）。
2. 啟動資料夾內的 `HelloStreamer`（Windows 為 `HelloStreamer.exe`）。
3. 按「新增頻道」。
4. 貼上 Twitch 或 YouTube 頻道網址。
5. 設定開播時是否通知、是否開啟直播頁，以及開啟成功後要不要停止監聽。
6. 按「開始監聽」。

若要從原始碼啟動，Windows 可執行專案根目錄的 `run_hello_streamer.bat`。它會優先使用 `uv`，找不到時才建立或使用 `.venv`；這是開發用啟動器，不是 Release 內的可攜版啟動檔。啟動前會以程序名稱阻止它與 `HelloStreamer.exe` 同時執行；若兩者都沒有啟動，請改用解壓後資料夾內的 `HelloStreamer.exe`。

若從開發工具的終端部署並啟動可攜版，可使用 `powershell -File scripts/start_portable.ps1 -AppDirectory "D:\Tools\HelloStreamer" -ResumeMonitoring`。此腳本透過本機 WMI 啟動，讓監控程序獨立於終端的 Windows Job，避免開發工具結束或更新時連帶終止；不新增排程或服務。省略 `-ResumeMonitoring` 則只開啟程式，是否監控仍由使用者操作。

程式會在 `logs/runtime-session.json` 記錄 PID、父程序、Windows Job 狀態與退出原因。未留下結束紀錄的前一次工作階段會保存在 `logs/runtime-session.previous.json`，原生崩潰堆疊則寫入 `logs/native-crash.log`；外部強制終止不保證能留下堆疊。

支援的網址範例：

| 平台 | 範例 |
| --- | --- |
| Twitch | `https://www.twitch.tv/channel_name` |
| YouTube handle | `https://www.youtube.com/@handle` |
| YouTube channel ID | `https://www.youtube.com/channel/UCxxxxxxxx` |
| YouTube handle 簡寫 | `@handle` |

## 開播觸發設定

主視窗的「開播觸發」將三個概念分開設定：

| 設定 | 說明 |
| --- | --- |
| 通知 | 開播時是否顯示系統通知。 |
| 開啟直播頁 | 開播時是否自動開啟直播頁。 |
| 開啟後 | 直播頁成功開啟後繼續監聽、停止監聽，或結束程式；只有開啟直播頁時才生效。 |
| 預定通知 | 偵測到 YouTube 預定直播時是否通知。 |
| 開啟待機室 | 偵測到預定直播時是否開啟待機室；不會停止或結束監聽。 |
| 開啟失敗通知 | 自動開啟直播頁失敗時是否顯示可手動開啟的通知。 |

YouTube 預定直播目前預設只通知、不自動開啟播放器，避免尚未開播時就開啟無法觀看的頁面；全域「只監測」與單頻道的「僅監聽」設定完全不通知、不開窗。單頻道的「僅監聽含通知」只保留通知，不會開啟瀏覽器或執行開啟後生命週期。全域的兩個「一次」按鈕會完成下一個完整輪詢週期後停止；前者仍依全域通知／開啟開關執行觸發，後者完全不產生副作用。狀態欄的 `unknown` 代表尚未確認，不會被當成已離線。

若同一輪有多個頻道同時開播，停止監聽與結束程式只允許同一監控世代的第一個成功動作執行終止效果；其餘頻道仍會照常通知與開啟，只是不會再次停止或結束程式。停止監控或結束程式時，尚未完成的背景觸發也會被取消。

## 監控模式

主視窗最下方提供四種啟動方式：

| 模式 | 說明 |
| --- | --- |
| 監聽+觸發 | 依照「觸發行為」設定通知、開啟直播頁、停止監聽或結束程式。 |
| 只監測 | 只輪詢 Twitch / YouTube 狀態並更新畫面，不送通知、不自動開啟瀏覽器，也不執行離線關閉。 |
| 監聽+觸發一次 | 從按下按鈕後的下一個完整輪詢開始，完成一輪後停止；本輪依照「觸發行為」設定執行。 |
| 僅監聽一次 | 從按下按鈕後的下一個完整輪詢開始，完成一輪後停止；本輪只更新狀態，不通知、不開啟瀏覽器。 |

每個頻道列的眼睛按鈕維持三態循環：監聽＋觸發 → 僅監聽 → 僅監聽含通知 → 監聽＋觸發。它只控制該頻道是否通知／開啟，不會改變全域輪詢是否只執行一次；按鈕顏色與懸停提示會說明目前模式。

從停止啟動觸發，或由只監測切換到觸發時，程式會在新一輪查詢確認仍在直播後補開播放器，不必重置記錄。Windows 上仍開著的受管視窗會保留，不重複開啟；已關閉或未開過的視窗依目前觸發設定開啟。僅監聽的頻道與已下播頻道不會因此開窗。

Windows 受管視窗會另外保存於 `logs/managed-windows.json`。重啟後，必須同時符合視窗專屬標記、程序 ID 與瀏覽器視窗類別才會恢復追蹤；不單靠視窗標題或舊視窗編號接管。轉台後仍歸屬原頻道，原頻道確認下播時依設定關閉。舊版未寫入追蹤標記的殘留視窗無法自動認領；移動可攜資料夾或重新開機後，也不會把無法驗證的舊紀錄當成現有視窗。

## 監控穩定性

直播平台偶爾會出現短暫查詢異常，例如 Twitch 暫時回傳未開播，或 YouTube 的直播清單在單次輪詢中漏掉仍在直播的影片。Hello Streamer 會要求連續兩次確認離線，才會真的觸發離線事件。

這個保護可以避免：

- 單次 API 抖動造成重複「已開播」通知。
- 已開啟的播放器因短暫誤判離線而被自動關閉。
- YouTube LIVE 影片短暫消失時，畫面閃回 UPCOMING 或 OFFLINE。
- YouTube fallback 監控與 TIDUS 清單恢復時產生錯誤離線事件。

v0.9.13 起，程式會在啟動、監控執行緒重啟與每 24 小時自動清理 `seen_videos.db` 舊紀錄，並修剪 YouTube watch 頁快取，適合長期常駐監聽。

### 檢查間隔與單輪耗時

主視窗的「檢查間隔」（預設 60 秒、最低 10 秒）決定**多久輪詢一次**；從主播開播到你看到 LIVE，通常約 **1 個檢查間隔 + 單輪 HTTP 耗時**。離線事件需連續兩次確認，最慢約 **2 × 檢查間隔**。

每輪採兩梯次：先並行探測開播（Tier 1），再並行更新離線／待機室細節（Tier 2）。多頻道預設最多 4 路並行，N 個頻道的牆鐘時間約為 `ceil(N/4) × 單頻道耗時`（兩個 tier 相加）。

| 平台 | 單頻道典型 HTTP（每輪） | 主要請求 |
| --- | --- | --- |
| Twitch | 約 0.5–2 秒（通常 1 次 GQL） | `StreamStatus`；冷啟動離線時可能再查 ARCHIVE 錄播 |
| YouTube | 約 1–4 秒（1 次 streams 頁 + 0–1 watch 頁） | `/@channel/streams`；Tier 2 可能補抓 watch 頁取得開播／待機時間 |

Twitch 建議檢查間隔 ≥30 秒，以降低 rate limit 風險。若單輪耗時超過檢查間隔，log 會出現 `Poll slower than interval` 警告。

## 介面語言

Hello Streamer 內建多國語言介面，可透過主視窗左上方的語言按鈕切換。

| 語言 | 代碼 |
| --- | --- |
| 繁體中文 | `zh_TW` |
| 简体中文 | `zh_CN` |
| English | `en` |
| 日本語 | `ja` |
| 한국어 | `ko` |

語言設定會寫入 `config.json`，下次啟動時會自動套用。切換語言後，主視窗、設定對話框、工具提示、通知文字與系統匣選單會同步更新。

## 瀏覽器設定

主視窗的「瀏覽器設定」分為基本、視窗、帳號、整理、觀看與其他六個頁籤，每頁可獨立捲動，說明文字會隨視窗寬度換行。「**使用自訂設定開啟直播頁**」勾選後，由 Hello Streamer 啟動 Chrome / Edge 並套用選項；取消勾選則改用 Windows 預設瀏覽器。

### 如何開啟直播頁

| 選項 | 說明 |
| --- | --- |
| 開在現有視窗（預設） | 在目前瀏覽器視窗新增分頁；最輕量，但無法設定視窗大小，也無法自動整理。 |
| 單獨新視窗 | 另開一扇瀏覽器視窗，通常只有這一個分頁；可設定視窗位置與大小。 |
| 獨占視窗（無分頁列） | 類似命名視窗，無法再開其他分頁；搭配程式專用帳號時較穩定。 |

### 視窗位置與大小

僅在「單獨新視窗」或「獨占視窗」時顯示。可設定 X、Y、寬、高；Windows 上會透過 Win32 API 補強。使用平常 Chrome 帳號時，若瀏覽器已在執行，座標參數可能被既有程序忽略。

### 使用哪個帳號

| 選項 | 說明 |
| --- | --- |
| 平常使用的 Chrome 帳號 | 沿用目前已登入的 Twitch / YouTube；無法使用自動整理。 |
| 程式專用帳號 | 登入資料存在專案資料夾（預設 `browser_profile/`），需另行登入一次；可啟用自動整理。可用「登入此帳號」先完成 cookies 初始化。 |

### 自動整理

僅在「程式專用帳號」且選擇「單獨新視窗」或「獨占視窗」時顯示。若仍選「開在現有視窗」，介面會提示需改為獨立視窗才能啟用。

| 選項 | 說明 |
| --- | --- |
| 直播結束時關閉播放器視窗 | 頻道從 LIVE 轉回 OFFLINE 時，關閉由程式開啟的對應視窗。 |
| 停止監聽時關閉所有播放器 | 按下主視窗「停止」時，關閉程式追蹤到的播放器視窗。 |
| 自動關閉空白分頁 | 僅關閉已變成新分頁／瀏覽器空殼的追蹤視窗；直播是否結束由監控狀態決定，不靠標題關鍵字判斷。 |
| 開啟後先最小化 | 視窗開啟後最小化。 |
| 從工作列與 Alt+Tab 隱藏 | Windows 上將播放視窗設為 tool window。 |

### 觀看認定與頁內輔助（Twitch）

瀏覽器設定中的「觀看認定」僅為 best-effort 嘗試維持本程式開啟的直播持續播放（強制可見、防休眠、Chrome 省電白名單、短暫前景），不保證 Twitch 會將觀看計入。依 [Twitch 官方觀看人數 FAQ](https://help.twitch.tv/s/article/understanding-viewer-count-vs-users-in-chat)：背景或未聚焦的分頁只要直播影片持續播放仍會計入；觀看人數更新可能需要數分鐘。

另有可選的 **頁內輔助（CDP）**：內容分級確認、Channel Points 寶箱、劇院模式（Alt+T）、定時刷新。此功能：

- 原始碼版與打包的 `HelloStreamer.exe` 均可使用；打包自檢會確認 CDP 傳輸元件已包含。
- 需自訂 Chromium、程式專用 Profile、受管獨立視窗。
- 在任一啟用頁內輔助的受管 Twitch 頁面按未加修飾鍵的 F5，會讓所有同樣啟用頁內輔助的受管頁面依序錯開約 1 秒檢查第二個點數餘額，只刷新達到 30 分鐘有效觀看停滯門檻的頁面。讀值不明、播放器暫停、載入、離線或 CDP 斷線時不會因點數停滯而刷新。刷新後會確認本機影片時間是否連續前進；若 45 秒內未確認，最多再刷新 2 次，兩次重試分別等待 8 秒與 20 秒。這只確認本機播放，不代表 Twitch 伺服器已認列觀看。
- 頁內輔助會每 30 秒唯讀觀察 `community-points-summary` 中第二個 `copo-balance-string` 餘額；若畫面使用縮寫，會讀取該餘額圖示的完整懸停提示。停滯自動刷新另有獨立開關，預設關閉；開啟後只在影片時間持續前進且 30 分鐘有效觀看沒有餘額增加時刷新該頁，同一停滯週期最多兩次。餘額增加會重設計時與額度；第二次刷新後停滯重試停止，按 F5 可重新武裝。此模式可和既有 45–75 分鐘定時刷新同時啟用。
- 開啟方式或帳號不符合條件時，設定頁會提示原因並停用頁內輔助控制項，既有偏好仍保留。
- 若專用 Profile 已由沒有 remote debugging 的瀏覽器使用，輔助會略過，主視窗會提示先關閉該瀏覽器並由本程式重開直播。連線失敗或工作中斷也會顯示提示；直播頁可能仍開啟。
- 寶箱輔助只領取頻道點數的額外獎勵，不支援 Drops、使用點數兌換獎勵或確認 Twitch 連續觀看獎勵入帳。按鈕消失的驗證也不等於伺服器入帳證明。
- 同時開啟劇院模式與寶箱時，需要讓聊天室保持可見。實測 350×400 小視窗會在劇院模式中強制收合聊天室，無法領取寶箱；請放大視窗或關閉劇院模式。1280×720 頁面尺寸已實測劇院模式、聊天室與重新整理恢復流程；這是當次頁面驗證，並非所有 Twitch 版面的最低尺寸保證。
- 每個受管 Twitch 頁面每 30 秒重新確認內容提示、播放狀態、劇院模式與聊天室，依已啟用的選項展開聊天室；寶箱依其設定間隔另行檢查。劇院模式首次確認開啟後只讀取狀態；刷新或重連前若確認為開啟，頁面恢復後會重跑內容確認與劇院模式，已確認關閉或狀態不明時不會強制切換。播放暫停只記錄狀態，頁面檢查不會強制播放或重新整理。CDP 連線中斷時會重新查核該專用 Profile 的除錯連接埠，並以遞增間隔持續重試，直到連回或頁面輔助停止；重試期間會顯示「重新連線中」。
- 日常檢查也會比對同一影片的連續時間樣本；至少兩次合理前進才記為 `playing`。未暫停的影片連續 90 秒不前進時，只刷新該頁並驗證恢復；最多兩輪，必須持續正常前進 60 秒才重新取得額度。影片替換、時間倒退、超過 65 秒的取樣間隔、離線、內容提示或未知資料會中斷停滯證據，#2000 仍由既有播放器按鈕恢復處理。
- 播放器內可見的 **錯誤 #2000** 會觸發有限恢復，即使定時刷新已關閉也適用。每頁最多嘗試 3 次播放器自己的重新載入按鈕；首次等待 5 秒，之後失敗分別等待 15、30 秒，重試前重新確認錯誤及按鈕。每次操作後最多觀察 12 秒，必須錯誤消失、影片可播放且至少 3 次相隔 1 秒的取樣有連續時間前進，才清除錯誤並重設重試額度。其他正常頁面不受影響，也不會用整頁重新整理或強制播放作為恢復手段。
- 找不到按鈕、連線中斷、暫停、已確認離線或影片沒有前進時，不會宣稱恢復；額度耗盡後停止自動重試並顯示提示。可先手動重載播放器，再檢查網路、VPN／代理或擴充套件及 log；這不代表已確認 #2000 的網路根因。手動恢復後仍須通過播放驗證。關閉受管視窗或停用頁內輔助會取消待執行操作，已確認的手動劇院模式選擇會保留。詳見 [恢復流程與驗證紀錄](docs/twitch-player-recovery.md)。
- 重新載入按鈕持續 2 分鐘不可用，或按鈕額度耗盡後仍未恢復時，改為整頁重載該頁並驗證播放，每頁最多 2 次。出錯前已暫停的影片同樣適用（程式開的播放視窗不會有人按暫停，這種暫停視為出錯的一部分），但不會去按播放器的按鈕。
- 領取 Channel Points 為 best-effort，可能牴觸 Twitch 服務條款，請自行承擔風險。

### 更多選項

| 設定 | 說明 |
| --- | --- |
| 使用的瀏覽器 | 可填 `chrome`、`msedge`、`firefox`，或完整 `.exe` 路徑。 |
| 每頻道隔離 | 在 Profile 目錄下依平台與頻道建立子資料夾；需程式專用帳號。 |

### Chrome / Edge 注意事項

Chrome 與 Edge 會共用長駐的 master process。若瀏覽器已經開著，再次執行帶 `--app`、座標或大小參數的啟動指令時，這些參數可能被既有程序忽略。

精準的視窗追蹤與自動關閉，建議使用「程式專用帳號」搭配「單獨新視窗」或「獨占視窗」。使用平常帳號時，程式仍會開啟直播頁，但會保守停用不可靠的視窗追蹤，避免誤關使用者原本的瀏覽器視窗。

### 測試工具

對話框底部的「測試開啟」使用本機 HTML 測試頁。「測試關閉」可確認視窗追蹤與自動關閉是否正常。

## 設定檔與資料

執行時會在程式所在目錄使用以下檔案：

| 檔案 / 資料夾 | 說明 |
| --- | --- |
| `config.json` | 使用者設定、頻道清單、瀏覽器設定與語言偏好。 |
| `seen_videos.db` | SQLite 資料庫，記錄已看過的 YouTube 影片與直播。 |
| `logs/stream_monitor.log` | 執行 log；單檔上限 5 MB、保留 15 份備份，總計約 80 MB（以常駐約每天 7.5 MB 估計可保留約 10 天）後自動輪替。 |
| `logs/watch_streak_observation.ndjson` | Watch Streak 跨場次診斷；觀看輔助與頁內輔助都啟用時自動記錄，也可用 `--watch-observation` 單獨啟用；單檔上限 10 MB、保留 2 份舊檔（`.ndjson.1`、`.ndjson.2`），總計最多約 30 MB 後自動輪替。 |
| `browser_profile/` | 預設獨立瀏覽器 Profile 位置。 |

### Watch Streak 診斷觀察

已啟用觀看輔助及頁內輔助時，啟動程式會自動記錄，不必另外帶參數。其他模式可加上 `--watch-observation`（`run_hello_streamer.bat` 會轉發 `%*`）：

```bat
run_hello_streamer.bat --watch-observation
python -m stream_monitor --watch-observation
```

僅追加診斷 NDJSON，不改動監控／開窗決策，也不寫入設定、資料庫或 browser profile。詳見 [`docs/watch-streak-observation.md`](docs/watch-streak-observation.md) 與空白對照表 [`docs/watch-streak-external-checklist.csv`](docs/watch-streak-external-checklist.csv)。

可攜版的路徑由 `portable_storage.py` 統一管理；原始碼執行時的根目錄是專案根目錄，打包後則是執行檔所在目錄（與 `_internal` 同層）。請不要只複製 `.exe` 或單一執行檔，需連同 `_internal`、`config.json`、`seen_videos.db` 與需要的資料夾一起搬移。

### 疑難排解（漏檢開播）

若開播時沒有通知或沒自動開啟播放器，請先開啟 `logs/stream_monitor.log` 並搜尋下列關鍵字：

| log 關鍵字 | 意義 |
| --- | --- |
| `went_live_suppressed` | 程式仍認為該頻道已在 LIVE，因此不會重複觸發開播動作。每段開播只記第一次，之後的重複輪詢不寫入 log。若實際已下播，請查看後續輪詢是否取得有效的 offline 回應。 |
| `fetch returned None` | 查詢未取得有效結果。Twitch 保留先前狀態且不累計下播次數；YouTube 依 fallback／暫時不可用的判定處理，不能只憑這一行判斷已下播。 |
| `ignoring transient offline reading` | 單次 API 回報 offline，防抖中尚未確認下播（`(1/2)` 表示還需再 1 次）。 |
| `Poll complete` | 每輪輪詢摘要；含 `tier1=`（觸發梯次耗時）與 `total=`（整輪耗時）。 |

另請確認：已按「監聽+觸發」（非「只監測」）、檢查間隔不要過長、觸發「開啟並停止監聽」後 monitor 會停止直到再次啟動。

### 休眠／喚醒後狀態異常

電腦睡眠或休眠後喚醒，網路可能尚未就緒；若頻道列凍結、誤判下播或仍顯示 LIVE，請先查看 log：

| log 關鍵字 | 意義 |
| --- | --- |
| `wake_verify_scheduled` | 偵測到長時間暫停（如睡眠）；將先執行喚醒驗證輪詢（無視檢查間隔）。 |
| `wake_verify_confirmed` | 驗證結果與目前快取狀態一致，已刷新 UI，**不觸發**開播／下播動作。 |
| `wake_verify_deferred` | 驗證結果不同或無回應；保留現狀，等下一輪正式輪詢再判斷。 |
| `Monitor thread died unexpectedly` | 背景監控執行緒異常結束；程式會保留狀態並自動重啟，底部狀態短暫顯示「監控已自動恢復…」。 |
| `Poll cycle failed unexpectedly` | 單輪輪詢發生未預期錯誤，但執行緒會繼續下一輪（不會整體停擺）。 |
| `fetch exception` | API 查詢拋出例外；若先前為 LIVE 會計入離線防抖（與 `fetch returned None` 相同），不再永久凍結在 LIVE。 |

喚醒後流程：先驗證輪詢 → 等待檢查間隔 → 正式輪詢（含 2-strike 防抖）。驗證輪期間不會觸發 `close_on_offline`。

若 Twitch 轉台後視窗未關閉，請比對開窗時的追蹤紀錄與下播時的關窗紀錄。慢載入曾造成 8 秒視窗探索逾時，之後原頻道下播時找不到視窗；轉台改標題後，標題備援也無法辨識。修正後，受管理視窗會持續探索最多 90 秒，驗證專用瀏覽器 profile，並保留等待中的開窗／關窗狀態。載入期間不會誤判為手動關閉或重複開窗；已登記的視窗則以原 HWND 關閉，不依賴轉台後的標題。超過期限仍無法確認歸屬時會記錄原網址並保留視窗，不會關閉無法確認的瀏覽器。

**限制：** 若直播在睡眠期間開始又結束，醒來時已下播，程式無法事後補發開播通知（平台 API 限制）。

### 離線列與錄播連結（v0.9.4+）

v0.9.10 起：輪詢採**兩梯次**——先確認直播並觸發動作，再更新離線／待機室／錄播等細節。YouTube / Twitch 離線狀態與連結各自獨立處理。下播時間採**混合模式**（有錄播結束時間則優先採用，不設 48 小時上限）；左側平台徽章開**頻道首頁**。

**YouTube 待機室**（7 日內、未來排程）一律顯示為 `OFFLINE` 列：左側顯示開播倒數，右側 🔗 連待機直播間。僅在 fallback 偵測到 active premiere（`/live` 待機畫面）時才顯示橘色 `UPCOMING`。無排程、已過期或週表排程不會誤判為待機室。若 `/streams` 頁沒有排程時間，會在梯次 2 補抓 watch 頁。

離線時右側 🔗 優先順序：

- **YouTube**：待機直播間（合法 `UPCOMING` 排程）> 上一場錄播 > 頻道首頁
- **Twitch**：上一場錄播 > 頻道首頁

頻道下播後，列表會顯示 `OFFLINE` 與「已下播多久」；有待機室時左側改顯示開播倒數。

打包後的版本會將設定放在執行檔旁邊。原始碼執行時會使用專案根目錄。

載入舊版 `config.json` 時，Hello Streamer 會自動補齊缺漏欄位，並將舊版瀏覽器設定對應到新介面（開啟方式、帳號、視窗大小、自動整理）。若「每頻道隔離」已啟用但 `user_data_dir` 為空，程式會改用 `browser_profile/` 作為預設登入資料目錄。另外，只有在載入 `config_format_version` 低於 4 的舊版設定檔時（遷移完成後版本號即更新，僅執行一次），若已啟用自訂瀏覽器且勾選隱藏工作列、最小化、下播關窗、停止時關閉或關閉無關分頁等需要隔離的功能，但登入資料路徑仍為空，才會自動補上 `browser_profile/`，避免 Chrome / Edge 共用主程序而導致視窗追蹤或自動關閉不穩定。獨占視窗（app mode）不在此列：它可搭配本機帳號使用，勾選後不會被自動改成程式專用帳號。

## 從原始碼執行

需求：

- Python 3.11 或更新版本
- [uv](https://github.com/astral-sh/uv)

安裝依賴並啟動：

```bash
uv sync --extra dev
uv run python -m stream_monitor
```

也可以使用 project script：

```bash
uv run stream-monitor
```

靜默啟動：

```bash
uv run python -m stream_monitor --silent
```

`--silent` 會依照上次保存的監控模式自動啟動，適合搭配開機自動啟動。

## 開發與測試

常用檢查指令：

```bash
uv run ruff check .
uv run python -m compileall -f stream_monitor build.py
uv run pytest -q
```

單元／回歸選取可用測試 CLI（預設 `all`；可從 checkout 內任意工作目錄執行）。

先決條件：Python ≥3.11、[uv](https://github.com/astral-sh/uv)，並安裝 dev extras：

```bash
uv sync --extra dev
```

可直接複製執行的範例：

```bash
# unit：排除 integration / e2e / smoke 具名檔
uv run --extra dev stream-monitor-test unit -- -q

# regression：完整 tests/
uv run --extra dev stream-monitor-test regression -- -q

# all（預設）：完整 tests/，可加 pytest 篩選
uv run --extra dev stream-monitor-test all -- -k notifier -q

# 省略模式時預設 all；下列兩種等價
uv run --extra dev stream-monitor-test -- -q
uv run --extra dev stream-monitor-test -q

# 模組入口（未安裝 script 時的後備）
uv run --extra dev python -m stream_monitor.test_cli unit -- -q

# 其他工作目錄：以 --project 指向專案根（將 ABS_PATH 換成絕對路徑）
uv run --project ABS_PATH --extra dev stream-monitor-test unit -- -q
```

| 模式 | 行為 |
| --- | --- |
| `unit` | 跑 `tests/`，但排除僅依檔名清楚標示的套件：`test_channel_reorder_integration.py`、`test_channel_reorder_pack_e2e.py`、`test_smoke.py` |
| `regression` / `all` | 跑完整既有 `tests/` |

檔名約定採保守策略：只排除明確含 integration／e2e／smoke 的檔案；名稱像 boundary 的回歸測試仍留在 `unit`。CLI 以 `sys.executable -m pytest` 子行程、專案根為 cwd，不載入 GUI。結束碼沿用 pytest：`0` 全過、`1` 測試失敗、`2` 中斷或 CLI 誤用（含無效 mode）、`3` 內部錯誤、`4` pytest 用法錯誤、`5` 沒有收集到測試。

目前 CI 也會在 GitHub Actions 中執行檢查。

## 打包

本專案使用 PyInstaller 打包：

```bash
uv sync --extra dev
uv run python build.py
```

輸出位置：

| 平台 | 輸出 |
| --- | --- |
| Windows | `dist/HelloStreamer/HelloStreamer.exe`（整包 onedir） |
| Linux | `dist/HelloStreamer/HelloStreamer`（整包 onedir） |

推送 `v*` tag 後，release workflow 會建立 GitHub Release，並依 tag 產生：`HelloStreamer-${tag}-windows-x64.zip`、`HelloStreamer-${tag}-linux-x64.tar.gz`、`HelloStreamer-${tag}-linux-arm64.tar.gz`。

若需修正發行流程後重建既有版本，可從 Actions 手動執行 release workflow，將 `release_tag` 設為已存在的版本標籤。程式碼、版本檢查、下載檔名與發行說明都取自該標籤，無須移動既有 tag。

## Linux / Raspberry Pi

Linux 桌面環境建議安裝以下套件：

```bash
sudo apt update
sudo apt install -y \
    python3-tk \
    python3-gi \
    python3-gi-cairo \
    libgirepository1.0-dev \
    gir1.2-gtk-3.0 \
    gir1.2-ayatanaappindicator3-0.1 \
    libnotify-bin \
    fonts-dejavu-core
```

說明：

- `libnotify-bin` 提供 `notify-send`。
- `python3-gi` 與 `gir1.2-ayatanaappindicator3-0.1` 可改善系統匣支援。
- Raspberry Pi 請使用 64-bit Raspberry Pi OS，並下載 `linux-arm64` 版本。

檢查 Raspberry Pi 架構：

```bash
uname -m
getconf LONG_BIT
```

結果是 `aarch64` 且 `64` 時，可以使用 ARM64 release。若是 32-bit OS，請改用 64-bit Raspberry Pi OS 或從原始碼自行調整環境。

## 專案結構

開播事件採用「偵測 → 純規則決策 → 動作協調 → 平台效果」的分層：

```text
Monitor → EventBus/EventBridge → ActionPlan → ActionCoordinator
                                      ├─ ActionExecutor
                                      └─ ActionResult
                                           ↓
                                      Platform Ports
                                      ├─ Desktop notification
                                      └─ Browser / lifecycle effects
```

`ActionPlan` 只描述要通知、是否開瀏覽器，以及成功後的生命週期效果；
`ActionCoordinator` 負責背景執行、generation 防舊事件、重複動作去重、待處理數量上限與同一輪終止型動作的互斥。
`ActionExecutor` 只依賴 `platform_ports.py` 的小介面，並回傳包含通知／瀏覽器結果的 `ActionResult`；`notifier.py` 是組合平台 adapter 的邊界，`browser_win32.py` 則只處理 Win32 視窗能力。

```text
stream_monitor/
  app.py                 CustomTkinter 主視窗、監控生命週期
  monitor_controller.py  背景監控生命週期與 monitor 到 UI 的事件路徑
  action_plan.py         動作計畫與狀態規則的純資料模型
  action_coordinator.py  背景動作、舊事件隔離與生命週期協調
  action_executor.py     以 ActionPorts 執行動作並回傳 ActionResult
  channel_policy.py      全域模式 × 頻道模式 × 動作的純決策規則
  platform_ports.py      動作層使用的通知／瀏覽器能力介面
  platform_adapters.py   將既有桌面實作接到 platform ports 的 adapter
  portable_storage.py    可攜版的統一路徑模型
  channel_row.py         頻道列表單列 UI
  canvas_channel_list.py Canvas 繪製的頻道列表（捲動時降低重繪成本）
  channel_reorder.py     頻道拖曳排序的純邏輯與格位幾何
  channel_reorder_ui.py  頻道列表拖曳排序模式 UI
  scroll_guard.py        捲動中延後繁重的列重繪
  domain/                monitor / events / UI 共用的頻道值物件
  events/                監控 Pub/Sub 事件型別與 EventBus
  event_sink.py          EventBridge 窄介面 Protocol（ISP）
  event_bridge.py        EventBus 訂閱者 → ActionPlan 派發
  app_dialogs.py         頻道 / 語言 / 瀏覽器設定對話框
  app_ui.py              UI 共用工具（字型、按鈕、tooltip、時間格式化）
  browser_settings_model.py  瀏覽器設定 UI 維度與能力判斷
  browser_win32.py       Win32 視窗追蹤、幾何、關閉、工作列隱藏
  window_layout.py       讓受管播放視窗分散在顯示器上的座標配置
  window_recovery.py     只認領帶有本可攜版擁有標記的視窗
  chrome_prefs.py        啟動前把 Memory Saver 例外寫入專用 Profile
  cdp_client.py          Twitch 頁面輔助使用的最小 Chromium DevTools Protocol 客戶端
  twitch_page_assist.py  由 CDP 驅動的 Twitch 頁面內輔助協調器
  twitch_claim_ack.py    讀取頁面原生領取的確認訊號（不送出獎勵請求）
  twitch_player_recovery.py  Twitch 播放器可見失敗時的有界復原
  twitch_watch_policy.py Twitch 多視窗的登入帳號配置
  twitch_acceptance.py   真實帳號 Twitch 驗收的證據規則
  claim_registry.py      記錄單場直播中哪些 Twitch 頻道已確認領取
  viewer_engagement_model.py  Twitch 觀看輔助功能的型別化設定
  playback_health.py     以媒體播放進度判斷頁面是否真的在播放
  page_assist_status.py  將頁面輔助結果安全送回 Tk 執行緒
  watch_observation.py   跨工作階段的 Watch Streak 觀察紀錄（僅診斷）
  runtime_diagnostics.py 持久化的結束證據與打包版原生崩潰記錄
  launch_records.py      安全重設已見影片與狀態快取
  status_cache.py        保存並還原上次頻道狀態，避免啟動時畫面空白
  player_recovery_check.py  針對本機測試頁的播放器復原煙霧測試
  test_cli.py            不載入 GUI 的 pytest 選擇執行 CLI
  config_manager.py      config.json 載入、驗證、atomic save
  db.py                  SQLite seen video database
  i18n.py                多國語言字串表、語言切換與訂閱機制
  monitor/               背景輪詢（types、core、probes/ 平台策略）
  notifier.py            平台 adapter 組合、通知與瀏覽器啟動 facade
  single_instance.py     單一實例保護
  startup.py             Windows Registry / Linux XDG Autostart
  tray.py                系統匣圖示與選單
  url_parser.py          Twitch / YouTube URL 解析
  util.py                頻道 key、頻道頁 URL、ISO 時間解析
  fetcher/
    base.py              Fetcher 抽象類別與資料模型
    twitch.py            Twitch 狀態擷取
    youtube.py           YouTube 頻道頁解析
tests/                   pytest 測試
build.py                 PyInstaller 打包腳本
```

## 疑難排解

### 獨占視窗沒有變成無網址列視窗

請改用「程式專用帳號」並選擇「獨占視窗」。如果 Chrome / Edge 已經開著，瀏覽器可能會把 `--app=URL` 交給既有程序處理，導致獨占視窗被降級成一般分頁。

### 視窗座標或大小沒有生效

請確認：

- 已勾選「使用自訂設定開啟直播頁」。
- 已選擇「單獨新視窗」或「獨占視窗」（「開在現有視窗」不會顯示視窗大小區塊）。
- 已在「視窗位置與大小」區塊啟用並填入座標。
- 使用平常 Chrome 帳號時，若瀏覽器已在執行，座標可能被既有程序忽略；建議改用程式專用帳號。

Windows 上程式會在視窗出現後用 Win32 API 再補一次座標與大小，但如果瀏覽器沒有真的開出新視窗，仍然無法移動既有分頁。

### 直播結束後沒有自動關閉視窗

請確認：

- 已勾選「使用自訂設定開啟直播頁」。
- 已選擇「程式專用帳號」與「單獨新視窗」或「獨占視窗」（自動整理區塊才會出現）。
- 已勾選「直播結束時關閉播放器視窗」。
- 該視窗是由 Hello Streamer 自動開啟，而不是手動從瀏覽器開啟。
- 監控模式是「監聽+觸發」（非「只監測」）。

### Linux 沒有通知

請確認已安裝 `notify-send`：

```bash
which notify-send
```

若沒有，請安裝 `libnotify-bin`。

### `Exec format error`

通常代表下載到錯誤架構的 binary。Raspberry Pi 64-bit 請使用 `linux-arm64`，一般 x64 Linux 請使用 `linux-x64`。

### `GLIBC_x.xx not found`

代表系統版本太舊或 binary 建置環境較新。建議使用較新的 Debian / Ubuntu / Raspberry Pi OS Bookworm，或從原始碼執行。

## 隱私與安全

Hello Streamer 不需要 Twitch 或 YouTube API Token。它會在本機保存：

- 追蹤頻道清單與設定。
- 已看過的 YouTube video ID。
- 瀏覽器登入資料資料夾，僅在使用者啟用程式專用帳號時建立。

所有資料都保存在本機，不會上傳到第三方服務。

## 授權

本專案採用 MIT License，詳見 [LICENSE](LICENSE)。

## 致謝

本專案以 Vibe Coding 方式與 AI 工具共同開發，並感謝社群測試與回饋。
