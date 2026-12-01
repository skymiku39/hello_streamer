# Watch Streak 跨場次診斷觀察

## 多開與指定點數頻道（2026-11-06 查核）

瀏覽器設定的「觀看」頁可填入最多兩個優先頻道帳號，以逗號分隔。
留空維持原本共用帳號行為。設定名單後，以所選專用 Chrome／Edge 登入
Profile 播放，同時使用的位置數由 `config.json` 的
`viewer_engagement.points_slot_count` 決定（預設 2，範圍 1–4，目前沒有介面）。
實測同一帳號 Twitch 只認列同時 2 台，多開的位置拿不到點數，還會觸發停滯重啟，
不建議調高。

位置採「領獎保底」分配，目標是每個開播頻道每場都至少輪過一次：

- **輪過**：本場已由伺服器確認領到寶箱，或點數增加 2 次；且在位置上累計滿 10 分鐘
  （Twitch 可能在剛進場時就給一個寶箱，只領到這個不算）。
- **未輪過者優先**：依指定清單、再依主頻道清單順序取得位置；未輪過的佔位者會保留到輪過，
  不會被中途擠掉。
- **其餘位置依排序**：未輪過者用不到的位置，依同樣順序給已輪過的頻道；有未輪過者在等時，
  讓出的是排序最低者。
- **停滯重啟**：任何佔位者 20 分鐘內點數沒增加、也沒領到，就關閉所有佔位視窗再重開
  （全部關閉才會讓瀏覽器重啟並重新取得除錯端點），每次最多 2 次；點數恢復後重新計次。
  重啟只把觸發的那一台重新計時；其他佔位者保留已經沒點數的時間，但重啟後 7 分鐘內不會再觸發。
  重啟用完仍無點數時，未輪過者放棄本場順位，已輪過者照排序保留位置、不再重啟。
- 輪過與重啟紀錄只存在記憶體，下播時清除；程式重啟後所有頻道都回到未輪過。

未分配直播不會以訪客模式自動開啟；重新分配時只會關閉本程式管理的未分配視窗，
不會關閉使用者自行開啟的瀏覽器。「輪過」只是本程式的判斷，不代表 Twitch 已認列
連續觀看；同帳號在其他程式／裝置上的播放仍可能競爭認列。
若專用瀏覽器開啟失敗，不會偷偷改用已登入的預設瀏覽器。

自動領取綠色觀看獎勵是獨立開關，儲存後會套用至已運作的頁內輔助。
每次只點一次，最多等待六次、每次 0.8 秒讀取頁面原生請求的回覆；只有伺服器
明確接受才列為成功，按鈕消失本身不算。觀察器不發送額外領獎請求、不保存登入
標頭或請求變數。若收到 `IntegrityCheckFailed` 等拒絕，會顯示提示並暫停該頁領取，
播放仍繼續。請先在瀏覽器確認登入、手動領取正常，再關閉並重新開啟自動領取。
若稍後收到 Twitch 原生重試或手動領取的有效成功回覆，也會解除該頁暫停；
同一輪收到的後續回覆不會因較早的拒絕而被丟棄。僅餘額增加仍不會解除暫停。
未分配頻道不會由本程式自動開啟，也不執行點數領取或點數停滯刷新。

驗收必須分別記錄：每頁影片時間是否前進、指定頻道固定點數是否增加、
綠色獎勵是否領取，以及真正下一場直播的原生 streak 是否增加。
十頁正常播放不能直接證明十台公開觀看人數都包含本帳號。
驗收器的 `--channels` 會限制整份驗收範圍；切換成指定頻道時請使用新的
輸出資料夾，保留先前多頻道紀錄，避免把未分配頻道當成尚待完成的帳號認列。

查核來源：

- [Twitch 觀看人數說明](https://help.twitch.tv/s/article/understanding-viewer-count-vs-users-in-chat?language=en_US)：播放中的靜音、背景分頁仍符合觀看條件；聊天名單不等於觀看人數，公開總數也無法逐一歸因。
- [Twitch 觀眾點數指南](https://help.twitch.tv/s/article/viewer-channel-point-guide?lang=en_US&language=en_US)：登入後的基本觀看獎勵與點擊領取獎勵分開計算。
- [Twitch Watch Streaks](https://help.twitch.tv/s/article/recover-watch-streaks?language=en_US)：需以不同合格直播及原生 streak 增長驗證；恢復舊 streak 不會增加次數。
- [Twitch 支援的瀏覽器與排除步驟](https://help.twitch.tv/s/article/supported-browsers?language=en_US)：確認版本、擴充套件、快取與登入狀態。清除 Cookie 會需要重新登入，不應由領取失敗自動觸發。
- [第三方實作的限制說明](https://github.com/Tkd-Alex/Twitch-Channel-Points-Miner-v2#limits)：採兩台優先策略。這不是 Twitch 官方規格；本程式使用正常瀏覽器播放驗證，不採用該專案的觀看模擬方式。

診斷紀錄不改動開窗／關窗／點擊／recovery／refresh／輪詢決策，也不寫入 `config.json`、`seen_videos.db`、`browser_profile/`。當儲存的觀看輔助與頁內輔助皆啟用時，程式啟動會自動啟用診斷；其他情況仍預設關閉。

## 啟用方式

來源碼執行（`run_hello_streamer.bat` 已轉發 `%*`）：

```bat
run_hello_streamer.bat --watch-observation
```

或：

```bat
python -m stream_monitor --watch-observation
```

診斷在單一執行個體鎖取得之後才開始，第二個程式不會留下孤立的啟動事件。

## 產物

| 路徑 | 說明 |
| --- | --- |
| `logs/watch_streak_observation.ndjson` | 專用 NDJSON（與 `logs/stream_monitor.log` 分離） |
| `logs/stream_monitor.log` | 既有應用 log，不受影響 |

每筆事件含 `schema_version`、`type`、`ts_utc`（UTC）、`app_run_id`（單次行程隨機 ID）。跨重啟以 `(channel_key, stream_started_at)` 關聯；page snapshot／window open／close 若未帶 `started_at`，會重用該頻道最近一次已知的 live `StreamIdentity`；僅在尚無 live identity 時才用本機 first-seen 並標 `identity.confidence=unknown`。

### 事件類型（最小集合）

- `app.lifecycle` — 行程 open／close
- `stream.edge` — Twitch live／offline 邊界
- `window.action` — 視窗 open／close，`origin` 為 `app_requested`｜`observed`｜`unknown`
- `page.snapshot` — 診斷啟用期間約每 30 秒快照（不改 claim／refresh 期限）：`has_video`、`ready_state`、`paused`、`media_current_time`／`media_time_delta`、content-gate presence／attempt／result、`document_visibility`、`cdp`。未建立 CDP 連線時記為 unavailable；轉台或頁面歸屬改變時記為 unknown，不把目的頻道的影片或點數歸屬原頻道。
- `watch.progress` — 每頁約每 30 秒記錄本機播放驗證狀態、完整第二餘額（讀不到為 null）、點數停滯計時、重試次數及同時受管頁數；`server_watch_credit` 一律為 `unknown`。點數增加也不能證明某場連續觀看已認列。

CDP 失敗時只記錄 `cdp=unavailable|unknown` 與不可用欄位，**絕不**暗示 `paused` 或 offline。

### 禁止寫入的欄位

不記錄 title、完整 URL、聊天內容、cookies、tokens、profile 路徑。

## 保留政策（30 天）

- 使用**單一**現行 observation 檔，跨重啟追加以保留同一研究紀錄。
- **大小輪替**：現行檔達 10 MB 時，下一筆寫入前改名為 `.ndjson.1`（原 `.1` 變 `.2`），只保留 2 份舊檔、更舊的刪除，總計最多約 30 MB。啟動時若既有檔案已超過上限，第一次寫入就會輪替。輪替失敗（例如檔案被其他程式開啟）只記一次 warning，資料仍寫入原檔，下次寫入再試。
- 僅在**啟用新的 observation 行程時**檢查保留：若檔案最後活動時間距今超過 30 天，才刪除該 observation 檔（輪替出的 `.1`、`.2` 舊檔依各自最後活動時間一併處理）。
- 進行中、近期仍有寫入的研究**不會**被修剪。
- 不刪除 `stream_monitor.log`、設定、資料庫或 browser profile。

可測試入口：`stream_monitor.watch_observation.should_expire_observation_file`／`apply_observation_retention`。

## 外部對照表（人工）

空白範本：[`watch-streak-external-checklist.csv`](./watch-streak-external-checklist.csv)（一列一場直播）。以 `unknown` 表示未知值；勿填入私密頻道名稱後再公開分享。若出現恢復通知，另填通知時間、期限、官方標示的合格內容類型，以及恢復前後可見 streak 結果。

### Twitch 官方 Watch Streak 檢查清單（摘要）

依據 [Twitch Help：Watch Streaks](https://help.twitch.tv/s/article/recover-watch-streaks)／Channel Points 說明：

1. 必須已登入 Twitch 帳號
2. 該頻道必須啟用 Channel Points
3. 每一場直播長度至少 10 分鐘
4. 上一場結束與下一場開始之間至少間隔 30 分鐘
5. 需實際觀看每一場連續直播以維持 streak
6. 官方目前說明：原 streak 至少 3 場才符合 Watch Streak Recovery 資格；若提供恢復通知，依 Twitch 當下提示列出的合格內容與期限處理。官方說明的恢復期限為第一場漏看的直播結束後 24 小時，並列出符合標記的 Stories／Clips（各至少 5 秒）、VOD（至少 5 分鐘）或期限內同頻道新直播（至少 5 分鐘）。逐場表應記錄通知時間、期限、採用內容與恢復前後結果。

本工具的 NDJSON **不能**證明 Twitch 伺服器是否認列觀看；僅提供本機開／關窗、live 邊界與 page-assist 可見狀態證據。

## 唯讀現場重跑

在原始碼環境執行以下指令，指定實際 EXE 使用的專用 profile。工具會先查核端點歸屬，再對當時現有的 Twitch 頻道頁取樣；不開新直播、不刷新、不點擊獎勵，僅在完整點數需懸停提示時移動頁內游標。

```powershell
uv run python scripts/observe_managed_playback.py --profile D:\Tools\HelloStreamer\browser_profile --output artifacts/watch-check.ndjson --samples 12 --interval 30
```

三個有效影片樣本才能建立本機播放證據。多頁會各自取樣，單頁失敗記為 unknown；該次只開一頁時，不能把結果宣稱為真實 Twitch 多開驗收。跨場次 streak 結果仍需對照上方逐場檢查表。

六頁隔離 Chrome 回歸測試可用 `uv run pytest tests/test_playback_health_browser.py` 重跑。五頁採用真實 MediaStream 時鐘，另一頁刻意凍結 `currentTime` 並保留未暫停狀態；測試只證明本機能分辨停滯，並不連到 Twitch。

## 真實帳號跨場次驗收

`scripts/verify_twitch_live.py` 使用可攜版設定中的真實專用 profile 與啟用的 Twitch 頻道。它不開測試影片、不以 fixture 結果充當驗收、不發聊天、不點擊兌換或購買。它會維護一個獨立的官方彈出聊天室頁籤，只展開頻道點數面板、讀取原生「連續觀賞」元件並截取該元件；該聊天室頁籤不計作影片觀看。

先在離線時建立基準，再持續觀察程式正常開啟的直播視窗：

```powershell
uv run python scripts/verify_twitch_live.py --app-dir D:\Tools\HelloStreamer --output artifacts/twitch-live-acceptance --baseline
uv run python scripts/verify_twitch_live.py --app-dir D:\Tools\HelloStreamer --output artifacts/twitch-live-acceptance --watch --max-hours 168 --log-file artifacts/twitch-live-acceptance/collector.log
```

輸出為 `acceptance.json`、逐次 `observations.ndjson` 及 `evidence/<channel>/` 的原生 streak 截圖。紀錄可跨驗收器重啟延續；同一輸出目錄以檔案鎖避免兩個驗收器同時寫入。瀏覽器未開啟時持續等待，之後重新查核端點。這不是登入排程；Windows 重新開機後須重跑相同指令。建立輸出目錄下的 `STOP` 檔案可停止，最長七天後也會停止，未完成項目仍為 pending。

驗收期間沿用設定中的 `viewer_engagement.keep_system_awake`；使用者關閉該選項時會釋放驗收器自己的防休眠要求。加上 `--notify` 可在驗收器結束時顯示一次桌面通知，通知會明列 passed 數量與整體結果，不將期限到達當成通過。

每個可驗收頻道必須同時具備以下兩種獨立證據，才會標記 passed：

1. 相同實況場次、相鄰有效讀值之間，至少兩個不同頻道的真實直播影片時間持續前進，且該頻道完整點數數字增加。失去多開重疊或資料未知時中斷比較。點數增加的來源仍標示為無法歸因，因為原本的寶箱輔助也可能讓餘額增加，不能僅由差額認定是被動觀看點數。
2. 先前離線時讀取的原生 streak 數字，在新的實況場次增加；必須在多開的相鄰讀值中實際觀察到數字增加，而非多開前就已增加。先前場次的基準及增加前計數必須至少為 1，0→1 只證明第一場開始累計；須等後續場次 1→2 等變化才證明跨場次延續。新場次必須晚於基準、距上場結束至少 30 分鐘、開播至少 10 分鐘。保存前後數字、場次時間、同時播放頻道及原生 UI 截圖。既有 0→1 的誤判保留在 `superseded_streak_proofs`，不再列為通過。

點數增加不能替代 streak 增加；播放時間也不能替代任何一項帳號證據。沒有新場次、沒有多開重疊、沒有可見 streak 或數字未增加時一律 pending。若原生點數顯示 `∞`，明列為 not_applicable，不能宣稱該頻道點數增加；其他頻道全部通過後只會回報 completed_with_not_applicable，而非全數 passed。

驗收器會在離線時每五分鐘輪詢原生面板，記錄「連續紀錄即將中斷」及最後成功讀取的 streak；讀取失敗不會覆蓋 `last_native_streak`。新直播前會沿用最近一次實際下播時間與離線計數作比較，並保留 `initial_baseline`。恢復警示或觀看官方建議的精華／VOD 不能替代真實直播多開驗收。原生面板關閉使用面板自己的關閉按鈕；懸停點數後先移開游標，避免提示或未關閉面板阻擋後續讀取。

`playback.overlap.pages` 保存各受管頻道的實際影片時間、播放器狀態、登入 UI、文件可見性、焦點及視窗座標，供比較「影片有播放但點數不增」的情況。這些資料仍不能單獨證明 Twitch 未認列的原因。`--notify` 也會針對同一場的中斷警示發出一次桌面通知，提醒使用 Twitch 官方保持連續紀錄入口。

寶箱可領取時，Twitch 可能隱藏點數數字。驗收器改由有明確標籤的「小奇點和點數餘額」選單讀取原生紀錄，不點擊寶箱或兌換。

頁內輔助也會處理點數圖示／數字被隱藏的版型：滑過包含該點數的可見餘額按鈕，
從提示讀取完整數值，不拿小奇點、縮寫或隱藏的舊文字代替。這只是讀值修正，
不能解決伺服器的 `IntegrityCheckFailed`。已登入仍可能收到該拒絕；若一般滑鼠
點擊也被拒絕，不能將問題僅歸因於自動點擊，更不能把按鈕消失列為成功。

多開驗收另要求每個播放頁有獨立的 Chromium `windowId`，且該視窗只有一個頁面；
多個分頁不能冒充多個獨立視窗。觀測紀錄會保存 `window_id` 與 `independent_window`，
不符合的頁面不計入同時播放證據。聊天室檢查頁以獨立視窗開啟；接續舊驗收時，
若它與播放器共用視窗，會先建立獨立檢查視窗，再關閉已記錄的舊聊天室分頁，
保留播放頁。尚未啟動瀏覽器時的預留 CDP 連接埠不是可用端點，採集器會明確等待。
