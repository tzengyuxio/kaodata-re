---
status: new
created: 2026-12-27
from: koei-zh
sources:
  - koei-zh@6791612:docs/backlog/v0.1.1.md（「其他」的音效模式、標題選單按鈕兩條）
  - kaodata-re notes/san5.md「UI：BTNGRP…只出 fragments/ui.png」
---

# Steam 三國志IV／V 威力加強版：音效模式與按鈕圖檔的格式（要能解也要能寫回）

## 結論

koei-zh 的中文化補丁在實機上找到三處畫在圖上的日文或排版問題。圖檔格式在 kaodata-re 還沒解，請先解出格式並提供「解成圖 → 改圖 → 寫回原格式」的程式（寫回後大小可以不變最好）。koei-zh 拿到後自己畫中文字、做回填。

1. **V 音效模式（SOUND CHECK MODE）**：`SOUNDGRP.S5`（Steam 521750，607,136 bytes）。右邊四顆按鈕「選曲」「演奏」「中断」「サウンドモード終了」是圖。只有 Windows 版有這個畫面，DOS 中文 PK 沒有可借的圖。檔頭 `ff00ff00…fe00fe00 4000 7f00`，看起來不是 LS11。
2. **IV 音效模式**：同一個畫面，推定是 `SMODE1.S4`（128,000 bytes ＝ 640×400 的 4 bit，可能是背景）與 `SMODE2.S4`（6,768 bytes，可能是按鈕零件）【推，只看檔名與大小】。按鈕字同上四個。
3. **V 標題選單按鈕**：`BTNGRP.S5`（45,632 bytes）。koei-zh 目前直接換成 DOS 中文 PK 的同名檔（同大小），中文版圖上的字是「開 始 新 遊 戲」這樣字字間有空格，想重畫成沒有空格的。notes/san5.md 已記 BTNGRP 是 UI 零件、「只出 fragments/ui.png」，缺的是每塊的位置、大小、色盤與寫回。

實機截圖在 koei-zh 的測試機上（不進版控）；需要時請使用者轉交。

## 為什麼由這裡做

格式研究的正本在 kaodata-re（koei-zh CLAUDE.md：要用到格式時讀 kaodata-re 的筆記與程式，不在 koei-zh 重新研究）。解出後 kaodata-re 也能把這些 UI 零件收進 fragments。

## 已定與未定

- 已定：
  - 三個都是 Steam 版的檔（IV 521730、V 521750）；IV、V 的音效模式畫面版面相同。
  - 標題「SOUND CHECK MODE」是英文，koei-zh 不打算改；只改按鈕字。
- 未定：
  - 三個檔的格式、色盤來源（自帶或用主程式的色盤）。
  - 按鈕字是整顆按鈕一張圖，還是字另外一張疊上去。
  - 寫回時能不能改變大小（遊戲是不是按固定位移讀）。

## 考慮過但放棄的做法

- 在 game.dll 裡攔繪圖、執行時蓋上中文字：要找出畫按鈕的程式位址，比直接改圖麻煩，而且只能在 koei-zh 的繪字層用。
- 標題選單的空格保持原樣：使用者覺得和沒有空格的「音效模式」按鈕不一致，希望去掉。
