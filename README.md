# eink-daily

每天替小型電子紙閱讀器產出一張睡眠畫面，闔上閱讀器就換成今天的圖。

A daily sleep screen for small e-ink readers running [Witch Reader](https://github.com/jpirnay/witchhunt-reader) firmware. The reader downloads today's picture each time it goes to sleep.

## 系列

| 系列 | 語言 | 內容 |
|---|---|---|
| 每日得力一分鐘 | 中文 | 當月聖經植物、當天經文（直排）、掃 QR code 看當天的影片 |

每天台灣時間 06:10 更新（影片 06:00 公開之後）。預覽：<https://notoriouslab.github.io/eink-daily/>

## 安裝

1. 下載本 repo，把 `plugin/eink-daily` 資料夾拷到 SD 卡的 `/plugins/`。
2. 閱讀器：Settings > Display > Sleep Screen 設成 **Custom**（或 Cover + Custom）。
3. 用瀏覽器打開閱讀器網頁 > Settings > Eink Daily：
   - 螢幕尺寸會自動偵測。
   - 存放位置：`/sleep.bmp`（只顯示每日圖，預設）或 `/sleep/eink-daily.bmp`（加入原有輪播）。
4. 按「儲存」，闔上閱讀器。

## 支援的螢幕

| 尺寸 | 機型 | 狀態 |
|---|---|---|
| 480×800 | Xteink X4 等 | 實機測試過（Witch Reader） |
| 528×792 | Xteink X3 | 未實測 |
| 540×960 | LilyGo T5S3 | 未實測 |
| 552×768 | EEGO A4 | 未實測 |

外掛只在 Witch Reader 上測試過。原版 crosspoint-reader 使用相同的外掛格式，但沒有測試。

## 開發

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt pytest
.venv/bin/python -m pytest -q
.venv/bin/python scripts/build_today.py --out site --date 2026-12-19
```

GitHub Actions 每天產圖並部署到 GitHub Pages，圖不進 git。

## 授權

- 程式：MIT
- 字型：Noto Serif TC，SIL Open Font License（`fonts/OFL.txt`）
- 經文：和合本
- 插畫／影音：© 梅媽媽 每日得力一分鐘
