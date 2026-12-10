---
status: todo
created: 2026-12-11
from: simagame-site
sources:
  - kaodata-re@44c1472:dekoei/kaodata_export.py   # build_taikoh_dos
  - kaodata-re@44c1472:notes/taikoh.md
  - kaodata@a5f3ba5:data/taikoh-dos/
---

# taikoh-dos：頭像色號的 plane 順序反了

## 結論

`taikoh-dos` 資料集的色號和色盤對不上：色號 1↔4、3↔6 對調，畫出來藍綠互換、粉紅與黃互換（0、2、5、7 不受影響）。頭像（KAO.PUT、HIME.PUT）和組合臉零件（MONTA.PUT）都一樣。

原因在 `build_taikoh_dos` 開頭的 `pixels`：DOS 分支用 `utils.to_3bpp_indexes`（byte 0＝bit 2），色盤卻照 MAIN.EXE DGROUP 0x8468 的原順序（byte k＝bit k 才對得上）。PC-98、X68000 分支用 `decode_planar`，是對的。

要改的：

- `build_taikoh_dos`：DOS 也用 `decode_planar`，`pixels` 不必再分支。色盤不動。
- `notes/taikoh.md`：「色盤」「頭像」兩節寫的 `to_3bpp_indexes`，以及 PC-98 一節「所以用 `genpei.decode_planar`，不是 `to_3bpp_indexes`」的對比，都要改。
- 重出 `taikoh-dos`，照常跑 verify。像素會變，依像素算的雜湊會跟著變；人物、頭像碼、色盤不變。

證據：

- ✅ 遊戲畫面：在 DOSBox-X 執行 `games/taikoh-dos`，把主角（KAO.PUT 第 0 張）換成已知色號的圖，截圖逐點比對 64×80＝5120 點，差異全部是 1↔4、3↔6 對調；改成 byte k＝bit k 對應原色盤後顏色正確。
- ✅ 和 PC-98 比：kaodata 現有的兩個資料集，`taikoh-dos` 的色號做 1↔4、3↔6 對調後，和 `taikoh-pc98` 逐點相同（`pixels.bin` 247296／247296，`portraits.bin` 1300480／1300480）。兩版原始檔逐 byte 相同、色盤是同一張表，所以色號本來就該一樣。
- 🟡 HIME.PUT、MONTA.PUT 沒有在 DOS 版畫面上看過，是由上一點推得。

## 為什麼由這裡做

`dataset.json` 與 blob 由 kaodata-re 匯出，kaodata 不手改提供者的資料。simagame-site 的顏ＣＧ編輯器原本照這個資料集實作，換臉進遊戲後金髮變粉紅才發現，編輯器那邊已自行修正。

## 已定與未定

- 已定：PC-98、X68000 的匯出不用改。
- 已定：舊指令 `dekoei.py taikoh face` 不用改。它用 `to_3bpp_indexes`，但色盤已照那個順序重排，畫出來是對的。
- 未定：其他 DOS 資料集有沒有同樣的問題。simagame-site 只另外在遊戲畫面比過三國志III、IV 威力加強版的色號，都正確；要不要全面檢查由這裡決定。
- 重出後請通知 kaodata 更新（A 類，附 revision 與 verify 結果）。

## 考慮過但放棄的做法

- 保留 `to_3bpp_indexes`、改成重排色盤：畫面也會對，但色號會和 `taikoh-pc98`、`taikoh-x68` 不一致，跨版本比對像素時會誤判成不同的圖。
