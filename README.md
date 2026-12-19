# eink-daily

[中文](#中文) · [English](#english)

## 中文

每天替小型電子紙閱讀器產出一張睡眠畫面，闔上閱讀器就換成今天的圖。閱讀器端是 [Witch Reader](https://github.com/jpirnay/witchhunt-reader) 韌體的外掛。

### 系列

| 系列 | 語言 | 內容 |
|---|---|---|
| 每日得力一分鐘 | 中文 | 當月聖經植物、當天經文（直排）、掃 QR code 看當天的影片 |

每天台灣時間 06:10 更新（影片 06:00 公開之後）。預覽：<https://notoriouslab.github.io/eink-daily/>

### 安裝

1. 下載本 repo，把 `plugin/eink-daily` 資料夾拷到 SD 卡的 `/plugins/`。
2. 閱讀器：Settings > Display > Sleep Screen 設成 **Custom**（或 Cover + Custom）。
3. 用瀏覽器打開閱讀器網頁 > Settings > Eink Daily：
   - 螢幕尺寸會自動偵測。
   - 存放位置：`/sleep.bmp`（只顯示每日圖，預設）或 `/sleep/eink-daily.bmp`（加入原有輪播）。
4. 按「儲存」。之後每次闔上閱讀器都會自動下載當天的圖，不用再開設定頁。

設定頁的語言跟著瀏覽器：中文瀏覽器顯示中文，其他顯示英文。

### 支援的螢幕

| 尺寸 | 機型 | 狀態 |
|---|---|---|
| 480×800 | Xteink X4 等 | 實機測試過（Witch Reader） |
| 528×792 | Xteink X3 | 未實測 |
| 540×960 | LilyGo T5S3 | 未實測 |
| 552×768 | EEGO A4 | 未實測 |

外掛只在 Witch Reader 上測試過。原版 crosspoint-reader 使用相同的外掛格式，但沒有測試。

## English

A daily sleep screen for small e-ink readers. Each time the reader goes to sleep it downloads today's picture. The reader side is a plugin for the [Witch Reader](https://github.com/jpirnay/witchhunt-reader) firmware.

### Series

| Series | Language | Content |
|---|---|---|
| 每日得力一分鐘 (Daily Strength in One Minute) | Chinese | The month's Bible plant, the day's verse set vertically, and a QR code to the day's video |

Updated daily at 06:10 Taiwan time (after the video goes public at 06:00). Preview: <https://notoriouslab.github.io/eink-daily/>

### Install

1. Download this repository and copy the `plugin/eink-daily` folder to `/plugins/` on the SD card.
2. On the reader: set Settings > Display > Sleep Screen to **Custom** (or Cover + Custom).
3. Open the reader's web page in a browser > Settings > Eink Daily:
   - The screen size is detected automatically.
   - Save to: `/sleep.bmp` (daily picture only, the default) or `/sleep/eink-daily.bmp` (joins your existing rotation).
4. Press Save. From then on the reader fetches today's picture each time it sleeps; there is no need to open the page again.

The settings page follows the browser's language: Chinese for a Chinese browser, English otherwise.

### Screens

| Size | Device | Status |
|---|---|---|
| 480×800 | Xteink X4 and others | Tested on a device (Witch Reader) |
| 528×792 | Xteink X3 | Not tested |
| 540×960 | LilyGo T5S3 | Not tested |
| 552×768 | EEGO A4 | Not tested |

The plugin is tested on Witch Reader only. The original crosspoint-reader uses the same plugin format but has not been tested.

## 開發 / Development

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt pytest
.venv/bin/python -m pytest -q
.venv/bin/python scripts/build_today.py --out site --date 2026-12-19
```

GitHub Actions 每天產圖並部署到 GitHub Pages，圖不進 git。
GitHub Actions renders the pictures daily and deploys them to GitHub Pages; they are not committed.

## 授權 / License

- 程式 / Code：MIT
- 字型 / Font：Noto Serif TC, SIL Open Font License (`fonts/OFL.txt`)
- 經文 / Scripture：和合本 (Chinese Union Version)
- 插畫／影音 / Illustrations and videos：© 梅媽媽 每日得力一分鐘
