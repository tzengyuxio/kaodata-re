---
status: done
created: 2026-12-21
from: simagame
sources:
  - kaodata-re@8cb13ca:notes/steam.md
---

# 信長の野望 Steam 版補備份到 NAS

## 完成（2026-12-21）

使用者同意後照下表備份，範圍另加三國志 I、II、IV PK、V PK、VI PK、英傑伝、三國志8 REMAKE、三国志ツクール；NAS 的資料夾同時改用資料集 id。每個資料夾都逐檔核對大小與 sha1，全部相符。紀錄在 `notes/steam.md`「信長、三國志 I～VI、三国志ツクール的 NAS 備份」，對照表在 NAS 的 `README.md`。使用者同意後，同日把本機已備份的檔移到垃圾桶，原位置改成指向 NAS 的 symlink（`notes/steam.md`）。

## 結論

NAS `/Volumes/Media/games/koei/Steam/` 只有三國志 VIII～14（2026-11-11 上傳），**信長各款都沒有備份**，目前只在本機 `games/`。建議補上，範圍如下（大小是 2026-12-21 用 `du` 量的）：

| 項目 | 來源 | 大小 |
|---|---|---|
| 初代 | `games/steam/544990/` | 13 MB |
| 全国版 | `games/steam/521660/` | 15 MB |
| 戦国群雄伝 | `games/steam/521700/` | 388 MB |
| 武将風雲録 | `games/steam/521740/` | 595 MB |
| 覇王伝 PK | `games/steam/628090/` | 599 MB |
| 創造 PK（繁中） | `games/steam/292990-tchinese/` | 5.1 GB |
| 大志 PK | `games/steam/628890/` | 35 GB |
| 新生 PK | `games/steam/1336980/` | 26 GB |
| 將星錄～天道 7 款 PK 留下的檔 | `games/nobu{7,8,9,10,11,12,13}pk-win/` | 整個資料夾共約 3.7 GB，含解析產物；只傳清單內的檔會更小 |
| 三國志III | `games/steam/521710/` | 未量 |

- 將星錄、烈風伝、嵐世記、蒼天録、天下創世、革新、天道的安裝目錄已在 2026-11-08 刪除，只留工具會讀的檔與說明書。7 款都用 `STEAM_SHA1SUMS.txt` 核對過，sha1 全部相符。影音等其他檔沒留，要完整版得重新下載，manifest 在 `notes/steam.md`。
- 天翔記 PK HD（370730）沒有安裝任何 depot，不用備份。
- NAS 剩 296 GB，放得下；本機剩 112 GB。

做法沿用三國志那次：

1. 複製到 `Media/games/koei/Steam/<同名資料夾>/`。7 款只傳 `STEAM_SHA1SUMS.txt` 列的檔、清單本身與說明書，不傳解析產物。
2. 逐檔核對檔名與大小，有 sha1 清單的再核對 sha1。
3. 更新 NAS 上的 `README.md` 對照表，以及 `notes/steam.md`。

## 為什麼由這裡做

檔案、sha1 清單、下載紀錄與三國志那次的封存流程都在 kaodata-re。

## 已定與未定

- 已定：使用者 2026-12-21 發現信長沒有備份，要求把這件工作交給這裡。
- 未定：上表的範圍是 simagame session 的提案，使用者沒有逐項確認；還沒有複製任何檔案。
- 已定：使用者 2026-12-21 同意刪本機已備份的檔（含大志、新生）。

## 考慮過但放棄的做法

- 只備份清單、需要時再從 Steam 重新下載：能省空間，但商店可能下架或更新版本，到時未必拿得到同一版。
