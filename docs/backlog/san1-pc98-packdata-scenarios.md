---
status: done
created: 2026-12-24
from: koei-zh
sources:
  - koei-zh@f75919c:docs/games/san1-pc98@steam.md（人名、讀音欄、州資料的現況；本次比對的結論還沒 commit，見下方）
  - kaodata-re notes/san1.md「PC-98 的劇本檔加密還沒解」
---

# 三國志 PC-98（Steam 521670）：PACKDATA.DAT 內建劇本的人名欄

## 結論

koei-zh 要把 Steam 三國志 I 的人名換成中文，目前只改了 `SANMAIN.EXE` 0x6BA2 的初始人物表和 B 片 15 份存檔的人物表。新遊戲選劇本後，遊戲用的是 A 片 `PACKDATA.DAT` 裡 5 個內建劇本的人物資料，所以選君主畫面還是原本的名字（DOSBox-X 上把董卓那筆換掉，畫面沒變）。請 kaodata-re 解出 `PACKDATA.DAT` 劇本資料的編碼：每個劇本的人物記錄在哪裡、名字（3 個 JIS word）與讀音（8 bytes 半形假名）怎麼存、怎麼寫回。koei-zh 拿到格式後自己做回填。

已知線索：
- `PACKDATA.DAT`（A 片，199,680 bytes，cluster 183 起連續存放）裡搜不到人物表的明文名字 word（255 人全找不到），所以有編碼。
- 第三方的「三國志 Steam版 繁體中文補丁 v1.0.2 by 光聊游戏」（`~/Downloads/三國志1_Steam版_繁體中文補丁_v1.0.2_by光聊游戏.exe`，.NET 安裝器，資源 `PatchBundle` 是 ZIP）改了這個檔：`payload/san1_zh.bin` 檔頭 `SN1ZH001`，0x18 起兩筆 0x48 bytes 的項目（u32 位移、u32 大小、原版 SHA-256、改後 SHA-256），內容是改好的 A、B 片 D88（位移 0xAC8 與 0x139A78，各 1,281,968 bytes，明文）。和 Steam 原版 A 片比，`PACKDATA.DAT` 有 9,567 bytes 不同，分成 1,036 段，每段 1–2 bytes，從檔內 0x1FA6A 起；位置不變，所以多半是逐 byte 的編碼，不是壓縮。他們的 manifest 寫「builtin_scenarios: 5」、更新日誌寫「五個內建劇本的 1355 個名稱欄」。
- 用他們改過的位置當線索，加上已知的原名（kaodata `san1-pc98`）與英文 DOS 版 `SINADATA.DAT` 的劇本結構（每劇本 12,490 bytes，人物在 +4326），應該能對出記錄位置與編碼。

## 為什麼由這裡做

格式研究的正本在 kaodata-re（koei-zh CLAUDE.md：要用到格式時讀 kaodata-re 的筆記與程式，不在 koei-zh 重新研究）。解出來後 kaodata-re 也能直接從 PC-98 劇本取人物資料，不用再借 DOS 英文版的數值。

## 已定與未定

- 已定：
  - 名字欄是 3 個 little-endian JIS word、讀音是 8 bytes 半形假名（SANMAIN 與存檔的人物記錄如此；劇本內是否同構待確認）。
  - 光聊的改動只是找位置的線索。他們的譯文不能抄，koei-zh 只用格式。
- 未定：
  - 編碼方式、記錄位置、5 個劇本各自的範圍。
  - 劇本裡是否也有 15 州的名稱與讀音（SANMAIN 0x6AEE 起是 15 筆 12 bytes：讀音 8 bytes＋JIS 名 2 word；B 片存檔也有）。
  - 有沒有校驗碼（改了之後遊戲要能讀）。

## 考慮過但放棄的做法

- 只改存檔與 SANMAIN 的人物表：新遊戲用不到，選劇本後名字還是原文。
- 遊戲執行時在記憶體裡改名字（繪字層代理 DLL）：可行但麻煩，能直接改磁片上的劇本資料比較單純。

## 本次比對還沒 commit 的部分

koei-zh 這次把光聊補丁和自己的建置逐檔比對，補上了 SANMAIN 的缺口（州名、JIS 介面字、幾則訊息），這些修改在 koei-zh 的工作目錄，還沒 commit。比對腳本在 koei-zh 的 scratchpad，沒有放進 repo。

## 結果（kaodata-re，2026-12-24）

內建劇本不在 `PACKDATA.DAT`，在 B 片 `SAVEDATA` 尾端：從 229340 起 5 塊、每塊 12920 bytes，明文，沒有校驗碼。格式見 `notes/san1.md`「內建劇本」。

- 光聊補丁在 `PACKDATA.DAT` 改的是插圖：從 block 252 起，是結局、標題、開場題字這幾張畫了字的圖。他們改的是 RLE 資料，長度不變，所以 1–2 bytes 一段，和劇本沒有關係。
- 光聊補丁在 B 片改的是這 5 塊的讀音欄：256 個人物、15 州，每塊 271 欄 × 5 ＝ 1355。名字的 JIS 欄沒改。
