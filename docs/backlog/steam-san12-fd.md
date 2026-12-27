---
status: done
created: 2026-12-22
from: koei-zh
sources:
  - koei-zh@32b0eec:docs/research/steam-san.md（「各款證據」三國志 I、II；本檔寫時該段已 commit）
---

# Steam 三國志 I、II：模擬殼 `BIN/FD` 資源的解碼

## 結論

請解開 Steam 版三國志 I（521670，`San1.exe`）與 II（521690，`San2.exe`）的 `BIN/FD` 資源，得出裡面的 PC-98 磁片映像，並寫進 `notes/san1.md`、`notes/san2.md`（或另開 `notes/steam-pc98-shell.md`，I、II 是同一個殼）。koei-zh 要靠它抽出遊戲文字、做繁中化。

要回答的問題，依重要性排：

1. **解開後的磁片和手上的 PC-98 原版是不是同一版**：逐 sector 或逐檔（FAT）比對本 repo 的 `games/san1-pc98`、`games/san2-pc98`（與 `~/game-library/_original/pc98/` 的來源映像）。如果相同，koei-zh 可以直接用 PC-98 原版抽文字，只剩「怎麼放回去」的問題。
2. **解碼方式**：是加密、自訂壓縮，還是兩者都有；能寫成 `dekoei` 的讀取函式最好。反向（重新編碼）做不做得到，也請一併記下：koei-zh 打算用代理 `ddraw.dll` 在記憶體裡換掉解開後的磁片，所以重新編碼不是必要，但能做就多一條路。
3. （有餘力再做）解開後的映像放在殼的哪段記憶體（`.data` vsz 約 3.8 MB，推測是 PC-98 主記憶體），以及殼什麼時候解開它。這是代理 DLL 換磁片的掛點。

## 為什麼由這裡做

格式研究的正本在 kaodata-re（koei-zh 的 CLAUDE.md 規定不在那邊重新研究格式）；而且 `notes/san1.md` 已經有 PC-98 磁碟 A 的加密研究（`san1.read_pc98_file`），PC-98 的檔案格式也在這裡。

## 已定與未定

已定（koei-zh 的靜態分析，沒執行任何程式）：

- 兩支 EXE 都是 PE32 i386、linker 7.0、TimeDateStamp 1058635766，區段與匯入相同；`.text` 被 SteamStub（`.bind` 區段）加密，熵 8.00，解碼程式就在裡面，靜態看不到。
- `San1.exe`（1,433,160 B）：`BIN/CFG` 56 B 在 file 0x4C298；`BIN/FD` 767,860 B 在 file 0x4C2D0。FD 檔頭是 u32 1、u32 0x271F60（2,563,936＝2 × 1,281,968，2HD D88 兩片），其後熵 7.9997；從位移 8–23 試 zlib、raw deflate 都解不開。
- `San2.exe`（2,207,304 B）：`BIN/FD` 1,548,560 B 在 file 0x4A2D8，檔頭的解開大小 0x3AAF10＝3,845,904＝3 片 D88。光聊游戏的第三方繁中補丁帶的 `san2_zh.bin` 正是三個 1,281,968 B 的 D88（大小相符；補丁只做過靜態分析，沒執行，也不能抄譯文）。這表示補丁作者有辦法拿到或餵回解開後的映像，可以參考它的 `ddraw.dll` 怎麼做。
- 同一個殼的《信長の野望・全国版》（521660，`Nobunaga2.exe`）的 `BIN/FD` 也是同樣的檔頭（解開 2,563,936 B），可以拿來交叉驗證解碼程式。
- 譯文來源：II 有 DOS 中文版（`san2-dos`，光榮台灣內碼），koei-zh 會從它取譯文；I 只有英文 DOS 版（`san1-dos`），要從日文翻。所以 II 的映像比對優先，I 次之。
- 檔案位置：`games/steam/521670`、`521690`（NAS）；NAS 不穩時，koei-zh 的 `build/cache/steam/521670`、`521690` 有本機副本（只缺音效影片，SHA1SUMS 核對過）。

未定：

- 要不要動態分析（在 Windows 或 Wine 下跑殼、從記憶體傾印解開後的磁片）。這要執行 Steam 的 EXE，開工前先問使用者。
- SteamStub 要不要先脫殼才能看 `.text`。

## 考慮過但放棄的做法

- 在 koei-zh 自己研究這個格式：違反「格式研究的正本在 kaodata-re」的分工。
- 直接用第三方補丁的 `san2_zh.bin` 當原版：那是改過的中文映像，而且補丁譯文不能用；只能拿它的大小、結構當旁證。
