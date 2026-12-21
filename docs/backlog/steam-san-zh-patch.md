---
status: todo
created: 2026-12-21
from: simagame
sources:
  - kaodata-re@8cb13ca:notes/steam.md
  - kaodata-re@8cb13ca:notes/san2.md
  - kaodata-re@8cb13ca:dekoei/san2.py   # JP_GAIJI
---

# Steam 版三國志中文化（I～VI、英傑伝、三国志ツクール）

## 目標

使用者 2026-12-21 定的：Steam 上只有日文版的光榮三國志，都要提供中文版（patch 或其他做法）。範圍是 8 款：三國志 I、II、III、IV PK、V PK、VI PK、三國志英傑伝、三国志ツクール。

遊戲檔 2026-12-21 都已下載到 `games/steam/<appid>/`：I 521670、II 521690、III 521710、IV PK 521730、V PK 521750、VI PK 628020、英傑伝 628150、ツクール 397720（`notes/steam.md`）；NAS 的 `Media/games/koei/Steam/` 有一份備份。各款要用什麼做法（換資料檔、代理 DLL、改 EXE），要先查清楚每款是原生 Windows 程式，還是 PC-98 版加模擬器。

## 結論

Steam 的三國志系列只有日文、沒有中文的共 8 款：I、II、III、IV PK、V PK、VI PK、英傑伝、三国志ツクール。VII～14 與 VIII REMAKE 有繁中。建議先做 **III（521710）**，第一步是用代理 DLL 換幾句文字的小測試。

II（521690）已經有別人做的繁中補丁（光聊游戏，v1.0，2026-12-19），不必優先。補丁在 `~/Downloads/三國志2_Steam版_繁體中文補丁_v1.0_by光聊游戏.exe`（SHA-256 `137e91d5b651268dffe51fea8f0643a49557950263b4a1c8aea5e7651bf4d3f8`）。以下只做靜態分析，沒有執行過。

### 那個補丁怎麼做

- 安裝程式是未混淆的 .NET，PatchBundle 資源是 ZIP。寫入遊戲目錄 4 個檔：`ddraw.dll`、`winspool.drv`、`san2_zh.bin`、`Readme.zh-Hant.txt`，不改原版 EXE。沒看到連網、提權或寫登錄檔；沒有數位簽章，也沒做防毒掃描。
- `san2_zh.bin`：標頭 `SN2ZH001`（0xF0 bytes），後接三個 1,281,968 bytes 的 D88 映像（A／B／D 片）。**Steam 版 II 是 PC-98 版加磁片模擬**。
- `ddraw.dll` 只匯出 `DirectDrawCreate`，轉呼叫系統的 DLL。從匯入表與字串看，它核對 EXE 與磁片的雜湊後，在記憶體裡把 A、B 片換成中文版；SteamStub 這時已解密，所以不用脫殼。
- `winspool.drv` 匯出 `OpenPrinterA`、`ClosePrinter`、`DocumentPropertiesA`，用來把啟動器按鈕換成中文。
- `FONT.DAT`：原 117 字 ×32 bytes 保留，擴成 349 字，檔尾接 349 個 2-byte（little-endian）JIS 字碼表，共 11,866 bytes。新增的 232 字用 0xEBxx 以後的外字碼。
- `MAIN.EXE` 的譯文幾乎都照原字串長度回填、補空白：1,109 組對齊字串中 1,048 組長度相同，檔案只多 418 bytes。`OPENNING.DAT` 與 `SNDATA1–6.CIM` 也有改；`SNDATA` 的片假名讀音欄改成漢字姓名。

### 那個補丁的問題

- 「呉」（8CE0）全部換成 EBA4，但那個碼是原版外字「蔡」：呉懿、呉蘭、呉班變成蔡姓，「魏・呉・蜀」變成「魏蔡蜀」。
- `TAIKI.DAT` 和 PC-98 原版逐 byte 相同，171 個不重複的人名仍是日文漢字加假名讀音。中途登場的武將可能顯示日文（推測，未實機確認）。
- manifest 自己標明 `release_v1_0_runtime_verified: false`、`old_save_roundtrip_verified: false`。

### 中文 Windows 的亂碼

使用者先前在 Win7 測過：I、II 要日文 Windows 才能正確顯示，中文 Windows 會亂碼；Win10／11 沒測過，III 也可能有同樣問題。

- **III** 是原生 Windows 版，不是 PC-98 模擬。選單、對話框是 Unicode 資源，應該正常；執行檔裡找到一個 `LOGFONTA`（ＭＳ Ｐゴシック）的 charset 是 0x80（日文）；`TextOutA`、`MessageBoxA`、`SetWindowTextA` 等 ANSI 呼叫很多，訊息框與動態標題很可能亂碼。`.text` 有 SteamStub 加密，其他字型設定看不到。
- **II 的執行檔手上沒有**。同類的《信長の野望・全国版》（521660，build 1580548；II 是 1580557）可當參考：`Nobunaga2.exe` 的 `BIN/FD` 資源標頭標示解開後 2,563,936 bytes，剛好是兩片 D88；它匯入 `CreateFontA`、`TextOutA`，字型名「ＭＳ ゴシック」以 cp932 寫死，漢字很可能用 Windows 字型畫（推測）。
- 補丁的 `ddraw.dll` 沒有匯入 GDI32，也沒看到攔截繪字，所以很可能沒解決 II 本文的亂碼（推測）。
- **初代《信長の野望》（544990）** 是用 Unicode 繪字的原生程式，所以 I 是哪一種不能類推，要拿到檔案才知道。

### III 的做法（提案，未驗證）

- `San3.exe` 匯入 `WINSPOOL.DRV` 的正是 `ClosePrinter`、`DocumentPropertiesA`、`OpenPrinterA` 三個函式，所以可以放代理 `winspool.drv`，等 SteamStub 解密後再處理記憶體。
- 攔截 ANSI 繪字，固定用 cp932 解碼後以 Unicode 輸出，並指定中文字型；cp932 沒用到的碼位對應到缺的繁體字。這樣亂碼與缺字一起解決，玩家不必改系統語系。
- 難度估「中」：譯文長度限制還在，文字量沒有量過。

## 各款靜態分析（2026-12-21）

只做靜態分析：讀 PE 標頭、匯入表、資源、非 `.text` 區段的字串，並和 repo 裡現有的中文版逐檔比對。沒有執行任何遊戲程式。8 款的 EXE 都有 `.bind` 區段（SteamStub），`.text` 的熵是 8.00（加密），所以程式碼和 `CreateFont` 的參數都看不到；`.rdata`、`.data`、`.rsrc` 沒有加密，可以讀。英傑伝（628150）的 `appmanifest` 是 StateFlags 4，`BytesDownloaded` 等於 `BytesToDownload`，已經下載完成，所以一起分析。

### 總表

| 遊戲 | 程式類型 | 文字位置與編碼 | 繪字方式 | 可代理的 DLL | 現有中文版能否沿用 | 建議做法 | 難度 |
|---|---|---|---|---|---|---|---|
| 三國志 I（521670） | PC-98 模擬殼（VC7.0 linker，32 位元），`BIN/FD` 資源 767,860 B，加密或壓縮，解開後 2,563,936 B，等於 2 片 D88 | 在磁碟映像裡（PC-98 的 `STRING.DAT` 8.7 KB，以及 `SANMAIN.EXE`、`SANGOKU.OVL`，後者在磁片上有加密）；Shift-JIS／JIS，外字在 `USKCG.SYS`、`KANJIF.DAT` | 模擬器用 GDI 的 `CreateFontA`（「ＭＳ ゴシック」）加 `TextOutA` 畫漢字 ROM【推】；外字是遊戲自帶的點陣 | `ddraw.dll`（只匯入 `DirectDrawCreate`）、`winmm.dll`、`dsound.dll` | 沒有：repo 只有英文 DOS 版 | 代理 `ddraw.dll`，在記憶體裡換磁片，加上攔截漢字 ROM 的繪製來對應中文字 | 中高（要從零翻譯；FD 資源要先解密，或改從記憶體擷取） |
| 三國志 II（521690） | 同 I 的模擬殼；`BIN/FD` 1,548,560 B，解開 3,845,904 B，等於 3 片 D88 | 磁碟映像裡；Shift-JIS，外字 `FONT.DAT` | 同 I | 同 I | DOS 中文版（KOEI-TW 內碼）可以當譯文來源；另有光聊游戏的第三方補丁 | 同 I；已經有人做的補丁，優先順序最低 | 中 |
| 三國志 III（521710） | 原生 Win32，VC8（2005），32 位元，MFC 系（54 個對話框） | `San3.exe` `.rdata` 約 1,700 則／27 KB Shift-JIS；`SCEDATA1–6.S3` 人名用 Shift-JIS 加 EUDC 外字（`S3GAIJI.TTE`，F040 起）；`SAN3.HLP` | GDI ANSI：`CreateFontIndirectA`（LOGFONTA 在 0xB7E24，h=-12，charset 0x80，「ＭＳ Ｐゴシック」）、`TextOutA`、`ExtTextOutA`、`DrawText(Ex)A`、`TabbedTextOutA`；`EnableEUDC`，登錄 `EUDC\932` | `winspool.drv`、遊戲自帶的 `koeicda.dll`、`koeidsnd.dll`、`winmm.dll` | 只能當譯文來源：DOS 中文版（`san3-dos`）是不同的程式與格式（字庫 `HAN.16P`，只有 1335 字） | 代理 DLL：在記憶體裡換 `.rdata` 字串，攔 GDI ANSI 繪字（cp932 加對照表轉 Unicode）；換 `SCEDATA` | 中 |
| 三國志 IV PK（521730） | 原生 Win32 移植版，VC6，32 位元 | `MESSAGE.S4`（LS11，38 段）與 `SNDATA`／`TAIKI.S4`，都是 PC-98 PK 的 Shift-JIS；EXE `.data` 約 1,185 則／18.5 KB；外字點陣 `FONT.S4` | GDI `CreateFontA`（「ＭＳ ゴシック」，`.data` 0xE28CC）加 `TextOutA`；外字推測用 `FONT.S4` 點陣【推】 | `ddraw.dll`、`winmm.dll` | 資料檔和 PC-98 PK 大多逐 byte 相同；DOS 中文 PK 的 `MESSAGE.S4` 也是 38 段，37 段的筆數相同，但用 KOEI-TW 內碼；`SNDATA` 的容器和日文版不同。要轉碼，不能直接換檔 | 把 DOS 中文 PK 的文字轉進 Shift-JIS 碼位；代理 DLL 攔 `CreateFontA`／`TextOutA`，並換 EXE 字串 | 中 |
| 三國志 V PK（521750） | 原生 Win32，VC8（2005），32 位元，用 GDI DIB，不用 DirectDraw | `MESSAGE.S5`（LS11，56 段）等，和 PC-98 PK 相同，Shift-JIS；EXE 約 570 則／7 KB；外字 `FONT.S5` | GDI `CreateFontA`（「ＭＳ ゴシック」，`.rdata` 0xAC288）、`TextOutA`、`GetTextMetricsA` | `winmm.dll`（除了核心 DLL 之外只匯入它） | DOS 中文 PK 的 `MESSAGE.S5` 也是 56 段，55 段的筆數相同，KOEI-TW 內碼。要轉碼 | 同 IV | 中 |
| 三國志 VI PK（628020） | 原生 Win32 MFC，VC6，32 位元 | `message.s6`（LS11，65 段，解開 762 KB）、`SNDATA01–23`、`SSLG*`，Shift-JIS；EXE `.data` 約 1,600 則／32 KB；資源有 152 個對話框、4 個選單、47 個字串表 | GDI ANSI（`CreateFontA`、`CreateFontIndirectA`、`TextOutA`、`ExtTextOutA`、`DrawTextA`、`TabbedTextOutA`、`GetCharWidthA`），「ＭＳ 明朝」；`EnableEUDC`，外字檔 `S6GAIJI.TTE`，登錄 `EUDC\932` | `winspool.drv`、`koeicda.dll`、`koeidsnd.dll`、`winmm.dll` | **可以，這是最有價值的發現**：repo 的 Win 繁中版（`san6pk-win`）和 Steam 版同名的檔有 132 個逐 byte 相同；`SNDATA01–23` 大小相同（557,124），不同處只在文字欄（Big5 和 Shift-JIS 放在同一個欄位）；`MESSAGE.S6` 一樣是 65 段，64 段的筆數相同；中文版 EXE 的資源 ID 一一對應 | 繁中資料逐欄從 Big5 轉成 2 byte 的 Shift-JIS 碼位，長度不變；對話框和選單照中文版 EXE 的資源；代理 DLL 攔 GDI 繪字 | 低～中 |
| 三國志英傑伝（628150） | 同 I／II 的 PC-98 模擬殼；`BIN/FD` 3,941,030 B，解開 6,409,840 B，等於 5 片 D88【推】 | 磁碟映像裡：`SNRnD/M.R3` 劇本（PC-98 編碼：0x20–0x72 是單 byte 平假名，另有 Shift-JIS 與 `EB xx` 外字，外字在 `FONT.R3`）、`BAKDATA.R3` | 同 I | 同 I | **可以**：DOS 中文版（Big5）的 `SNR` 指令和 PC-98 相同，只差訊息位移（repo 已經 cross 比對過）；`BAKDATA` 的版面也相同 | 把 DOS 中文的劇本與人名轉成 PC-98 編碼，代理 `ddraw.dll` 在記憶體裡換磁片 | 中 |
| 三国志ツクール（397720） | 原生 Win32，VC2012（linker 11.0），32 位元，D3D9 | `LINKDATA0.BIN` 第 135 項（52,684 B，3,110 行 Shift-JIS，沒有壓縮）、第 0 項的 `XL` 人名表、`Launch.exe` 約 840 則／12.5 KB | 不匯入 GDI32；用自己的點陣字型 `_N1G`（LINKDATA 第 132 項，2.48 MB，檔頭帶 16 階灰色盤）透過 D3D9 畫字【推】 | `d3d9.dll`、`dinput8.dll`、`d3dx9_43.dll`（`steam_api.dll` 不建議換） | 沒有官方中文版【推】 | 換資料檔：改寫 LINKDATA 的項目和 IDX；在 `_N1G` 加繁體字形，對應到 Shift-JIS 碼位；EXE 字串交給代理 DLL | 中（`_N1G` 的格式還沒解；如果不能擴字，就是高） |

共通做法：遊戲邏輯都按 Shift-JIS 斷字（III 到 VI 都沒有匯入 `IsDBCSLeadByte`，推測程式自己判斷 lead byte【推】）。直接塞 Big5 的話，0xA1–0xDF 會被當成半形假名，斷字就錯了。所以中文字一律編進 Shift-JIS 的雙 byte 碼位（字形相同的直接用日文漢字，其他的借用沒用到的碼位或 EUDC 的 F040–F9FC），再由繪字層查表換成 Unicode 輸出（GDI 的就攔 `*TextOutA`，模擬器的就攔漢字 ROM 產生；ツクール則改 `_N1G`）。這樣也能順便解決中文 Windows 上的亂碼。

### 各款證據

#### 三國志 I（`San1.exe`，1,433,160 B）
- PE32 i386，linker 7.0，TimeDateStamp 1058635766（2003）。區段有 `.text`（熵 8.00）、`.rdata`、`.data`（vsz 0x3A535C，約 3.8 MB，推測是 PC-98 主記憶體）、`.rsrc`，以及 `.bind`（file 0x13D000，SteamStub）。
- 資源：`BIN/CFG` 56 B（file 0x4C298）、`BIN/FD` 767,860 B（file 0x4C2D0）。FD 的檔頭是 u32 1、u32 0x271F60（2,563,936＝2×1,281,968，正好是 2HD D88 的大小），後面的熵 7.9997，zlib、raw deflate 的位移 8–23 都解不開，所以是加密或自訂壓縮；解碼程式在加密的 `.text` 裡。
- 匯入：`DDRAW.dll!DirectDrawCreate`、`DSOUND.dll` 序號 1、`WINMM.dll`（21 個）、`GDI32` 的 `CreateFontA`、`TextOutA`、`CreateDIBSection` 等 12 個；`USER32` 的 `DrawTextA`、`MessageBoxA`。
- `.rdata` 0x3FB68 有「ＭＳ ゴシック」（不是 LOGFONT，是傳給 `CreateFontA` 的字串）；0x3FBC0 有「セーブ(ディスク#%d).DAT」「設定.DAT」，以及「ドライブ1/2」「テンキー1–9」等模擬器 UI 字串。EXE 裡沒有遊戲本文（有意義的字串只有約 76 則）。
- 遊戲本文在 PC-98 原版的 `STRING.DAT`（8,704 B）與 `SANMAIN.EXE`／`SANGOKU.OVL` 裡；磁碟 A 的檔案有加密（`notes/san1.md`「磁碟 A 的加密」，`san1.read_pc98_file`）。
- repo 的 `san1-dos` 是英文版，沒有中文版。

#### 三國志 II（`San2.exe`）
- 和 I 是同一個模擬殼（linker 7.0，區段配置相同，匯入相同）。`BIN/FD` 1,548,560 B（file 0x4A2D8），解開 0x3AAF10＝3,845,904＝3 片 D88，和補丁的 `san2_zh.bin`（三個 1,281,968 B 的 D88）相符，✅ cross。
- 先前的分析見 `docs/backlog/steam-san-zh-patch.md`：DOS 中文版是 KOEI-TW 內碼，光聊游戏的補丁用代理 `ddraw.dll` 加 `winspool.drv`。注意：II 的 `San2.exe` 本身**沒有**匯入 winspool，匯入它的是 `San2_Launcher.exe`（下面「啟動器」一節）。

#### 三國志 III（`San3.exe`）
- linker 8.0，TimeDateStamp 1487308155（2017-02），32 位元。`.rsrc` 有 218 個 BITMAP、54 個 DIALOG、15 個 STRING 資源（lang 0x411），另有 delay import `OLEACC`，都是 MFC 的特徵。
- 匯入：`WINSPOOL.DRV`（`ClosePrinter`、`DocumentPropertiesA`、`OpenPrinterA`）、`koeicda.dll`（9 個）、`koeidsnd.dll`（6 個）、`GDI32` 59 個（`CreateFontIndirectA`、`TextOutA`、`ExtTextOutA`、`GetTextExtentPoint32A`、`EnableEUDC`）、`USER32` 的 `DrawTextA`、`DrawTextExA`、`TabbedTextOutA`、`SetWindowTextA`、`SetDlgItemTextA`、`MessageBoxA`。
- LOGFONTA 在 file 0xB7E24（字型名在 0xB7E40）：高 -12、粗細 400、lfCharSet 0x80，字型「ＭＳ Ｐゴシック」。0xBD98C–0xBDA20 是一份字型清單（HG丸ｺﾞｼｯｸM-PRO、ＤＦ特太ゴシック体、ＤＦPOP体、ＭＳ 明朝…），推測是選項裡讓玩家選字型用的【推】。
- EXE 裡有 `EUDC\932`、`EUDCFont` 字串，再加上 `RegSetValueExA` 與 `EnableEUDC`：推測遊戲把 `S3GAIJI.TTE`（94,932 B）登錄成 cp932 的 EUDC 字型【推】。這只在日文系統碼頁下有效，中文 Windows 上外字很可能出不來。
- 本文：`.rdata`（file 0xB4000 起）約 1,700 則、27 KB 的 Shift-JIS（「使者を送りますか？」「%sは寝返りました」「我が遁甲天書三巻を」等），沒有加密。人名在 `SCEDATA1–6.S3`（69,864 B，和 `games/san3-win` 相同）。
- `san3-dos` 和 Steam 版沒有任何同名的遊戲檔（只有 README.TXT 同名），中文文字要從 DOS 的 `MAIN.EXE` 解（字庫 `HAN.16P`）。人名可以照頭像碼一對一對應（`wiki_san3` 已經做過，✅ cross）。

#### 三國志 IV PK（`San4WPK.exe`）
- linker 6.0，TimeDateStamp 1489545097（2017-03）。匯入 `DDRAW.dll!DirectDrawCreate`、`WINMM`（9 個）、`GDI32` 14 個（`CreateFontA`、`TextOutA`、`CreateDIBSection`）、`USER32` 的 `MessageBoxA`。沒有 winspool。
- `.data` 0xE28CC 有「ＭＳ ゴシック」；`.data` 約 1,185 則、18.5 KB 的 Shift-JIS（「%sで%sが謀反を起こ%s」「顔編集」等）。
- 和 `san4pk-pc98` 同名的 35 個檔：26 個逐 byte 相同。不同的有 `MESSAGE.S4`（106,571 對 106,564）、`SNDATA.S4`（264,486 對 198,362，Steam 版比較大，原因沒查）、`TAIKI`、`NBDATA`、`KAODATA2`／`KAODATAP`、`LOGO`、`TOSHIMAP`、`SWAPFILE`。`FONT.S4` 和 PC-98、DOS 中文版都逐 byte 相同。
- 和 `san4pk-dos` 比：`MESSAGE.S4` 用 LS11 解開都是 38 段（139,020 對 136,302 B），37 段開頭的 u16 相同，只有第 10 段不同（90 對 92）；結構相同、參數不同。DOS 版的 `SNDATA`／`TAIKI` 是未壓縮容器（`notes/san4.md`），日文版是 LS11，人名是 KOEI-TW 內碼。

#### 三國志 V PK（`San5WPK.exe`）
- linker 8.0，TimeDateStamp 1490338841。匯入只有 `WINMM`（`timeGetTime`、`mciSendCommandA`）、`KERNEL32`、`USER32`、`GDI32` 25 個（`CreateFontA`、`TextOutA`、`GetTextMetricsA`、DIB 系列）、`ADVAPI32` 4 個、`SHELL32`。`San5WPK_gdf.dll` 與 `GameuxInstallHelper.dll` 都沒有被 EXE 匯入。
- `.rdata` 0xAC288 有「ＭＳ ゴシック」；約 570 則、7 KB 的 Shift-JIS。
- 和 `san5pk-pc98` 同名的 38 個檔：33 個逐 byte 相同（不同的是 `MESSAGE.S5` 240,304 對 240,269、`IMDATA`、`LOGO`、`NBDATA`、`SNDATA`、`TAIKI`、`SAVEDATA`、`SWAPFILE`、`README`）。
- 和 `san5pk-dos` 比：`MESSAGE.S5` 都是 56 段（359,897 對 352,666 B），55 段開頭的 u16 相同（第 0 段 66 對 22）。KOEI-TW 內碼；中文 3534 則、日文 3578 則（`notes/san5.md`）。

#### 三國志 VI PK（`San6WPK.exe`）
- linker 6.0，TimeDateStamp 1499910964（2017-07）。匯入 `WINSPOOL.DRV`（同 III 的 3 個函式）、`koeicda`、`koeidsnd`、`IMM32`、`GDI32` 77 個（`CreateFontA`、`CreateFontIndirectA`、`TextOutA`、`ExtTextOutA`、`GetCharWidthA`、`GetTextExtentPoint32A`、`EnableEUDC`），`USER32` 的 `DrawTextA`、`TabbedTextOutA`、`SetWindowTextA`、`CharNextA`。有 `EUDC\932`、`EUDCFont` 字串。
- `.data` 0x370088 有「ＭＳ 明朝」；約 1,600 則、32 KB 的 Shift-JIS（含除錯字串）。資源 lang 0x411：152 個 DIALOG、4 個 MENU、47 個 STRING、19 個 BITMAP。
- 繁中版 `games/san6pk-win/SAN6.EXE`：linker 5.0，TimeDateStamp 910917731（1998-11），沒有 SteamStub。資源 lang 0x404，ID 一一對應（DIALOG 121、127、128…，STRING 1、8、80…，BITMAP 125、146…）。匯入幾乎一樣（也匯入 winspool）。字型是「細明體」（file 0x348C9E），也有 `EUDC\932`。`S6GAIJI.TTE` 兩版逐 byte 相同。
- 檔案比對：同名的檔有 132 個逐 byte 相同。不同但大小相同的有 `SNDATA01–23`（557,124）、`SSLGSD00–19`（632,834）、`NBDATA`、`NIDATA`、`TOSHI`、`HEXUNIT`、`SOUND` 等。`SNDATA01` 有 10,812 byte 不同，第一處在 0x17D04：日文 `88 a2 89 ef 00 00 9a 66`（阿会喃）對中文 `aa fc b7 7c 00 00 b3 e4`（阿會喃），欄位位置相同，中文版把讀音欄的 `ｱｶｲﾅﾝ` 換成空白。`SSLGSD00` +0x11：「ｼﾅﾘｵ３　195年4月」對「劇本３　195年4月」。
- `MESSAGE.S6` 兩版都是 65 段（762,420 對 727,011 B），64 段的筆數相同，只有第 0 段（自稱）不同（171 對 28）。
- Steam 版多了 `*.S6D`（約 300 個）、`AUTOSA02/03`、`SAVEDA11`，以及「35th」目錄字串等新內容，中文版沒有這些，要另外翻。

#### 三國志英傑伝（`Eiketsuden1.EXE`）
- linker 7.0，和 I、II 是同一個模擬殼，匯入完全相同。`BIN/FD` 3,941,030 B（file 0x4A30C），解開 0x61CE70＝6,409,840＝5×1,281,968【推：5 片 D88】。
- 另有 `BIN/101`（1,059 B，file 0x40C5B4）：是一份 `.rc` 原始碼片段，內容竟是「三國志Ⅵ with パワーアップキット」的 VERSIONINFO，推測是建置時誤放的，沒有作用【推】。
- 劇本在 PC-98 原版的 `SNR0–4D/M.R3`，編碼規則已在 `notes/eiketsu.md` 讀過程式碼確認（✅ code）；DOS 中文版 `SNR*` 共 276,842 B，Big5。

#### 三国志ツクール（`Launch.exe`）
- linker 11.0（VS2012），`.data` vsz 0x114DC318（約 290 MB 的 bss），有 `.bind`。匯入 `steam_api.dll`、`d3d9.dll!Direct3DCreate9`、`d3dx9_43.dll`、`DINPUT8.dll!DirectInput8Create`、`IMM32`、`dwmapi`；**沒有匯入 GDI32**，只有 `USER32` 的 `MessageBoxA/W`。
- LINKDATA 第 135 項：52,684 B，儲存大小等於原大小，沒有壓縮，3,110 行 CRLF 分隔的 Shift-JIS，含 `^01~17~` 之類的控制碼。第 132 項是 `_N1G0000`，2,481,479 B，檔頭有 0x7E8、0x6D128、0x36C88 等欄位，接著是 16 組 `ff ff ff XX` 的灰階表，推測是 4bpp 點陣字型【推】。
- `Launch.exe` 的 `.rdata` 約 840 則、12.5 KB 的 Shift-JIS（含雜訊，估計偏高）。

#### 啟動器（各款的 `*_Launcher.exe`）
- I、II 的大小相同（1,973,832 B），但雜湊值不同；III–VI 是 1,974,856 B，英傑伝 1,974,880 B。都是 VC8 的 MFC 程式，匯入 `WINSPOOL.DRV`（同樣 3 個函式），資源有 35 個 BITMAP（`EXITD`、`GAMED`…，按鈕圖上的日文字）、20 個 STRING、3 個 DIALOG。放在遊戲目錄的 `winspool.drv` 會被啟動器載入（III、VI 的遊戲本體也會載入）；按鈕要換中文的話得換點陣圖。

### 待解問題

1. 模擬殼（I、II、英傑伝）的 `BIN/FD` 加密或壓縮方式，以及漢字 ROM 是不是在啟動時用 `CreateFontA`／`TextOutA` 畫的。要嘛在 SteamStub 解密後的記憶體裡讀程式碼，要嘛參考光聊補丁 `ddraw.dll` 找到的緩衝區位置。
2. III–VI 的 `CreateFontA` 參數（charset、字型名）在加密的 `.text` 裡，要解密後才看得到。III 只看到一個 charset 0x80 的 LOGFONTA。
3. III–VI 判斷 lead byte 的寫法（固定 0x81–0x9F／0xE0–0xFC，或查 ACP）：決定 EUDC 碼位 F040–F9FC 能不能放中文字。
4. SteamStub 會不會檢查檔案的 CRC，也就是能不能直接改 `.rdata`／`.rsrc`，還是只能改記憶體。
5. IV 的 Steam 版 `SNDATA.S4` 為什麼比 PC-98 PK 大（264,486 對 198,362），劇本數量是否不同。
6. VI 的 Steam 版新增的 `*.S6D`、`AUTOSA`、選單（35th）要另外翻多少。
7. ツクール的 `_N1G` 格式：字數、字形大小、碼表，以及能不能加字。
8. 三國志 I 有沒有官方或民間的中文版可以參考（repo 沒有）。
9. 英傑伝 FD 解開後是不是真的 5 片 D88，和 `eiketsu-pc98` 的原版磁片是否相同。

## 為什麼由這裡做

Steam 檔、PC-98 原版、解碼程式與 III 的筆記都在 kaodata-re；simagame 只做貼文。若確定要做成中文化成品，放這裡還是另開 `*-zh` repo，由使用者決定。

## 已定與未定

- 已定：III 不是 PC-98 模擬（使用者指正，執行檔也相符）。
- 已定：`san2_zh.bin` 含整套遊戲資料，不轉傳，也不進版控；自己做的話只發布差異檔（比照 `.kzp`）。
- 未定：要不要開始做 III。提案已向使用者提出，還沒有答覆。
- 未定：要不要把「蔡」與 `TAIKI.DAT` 兩個問題回報給補丁作者。
- 待使用者：在繁中 Windows 10／11 測 III 與全国版（手上就有），各截啟動器、主畫面、有人名與對話的畫面。
- 2026-12-21 已下載 I（521670，build 1500368）與 II（521690，build 1580557）到 `games/steam/521670/`、`521690/`（`notes/steam.md`）。還沒做：確認 I 是哪一種程式、II 的 `FD` 資源與繪字方式。

第一步：使用者同意後，做 III 的代理 `winspool.drv`，先只換幾句，請使用者在 Windows 上看顯示是否正常。

分析用的腳本與中間檔在 simagame session 的暫存區 `/private/tmp/claude-502/s/629355921594/scratchpad/patch2/`，隨時可能被清掉；`rd.py` 有 232 個新字的對照，`p2.json` 是日中對照字串。下載檔與解出的內容視為不可信資料，不要執行。

## 考慮過但放棄的做法

- 照搬 II 補丁的「換磁片映像」到 III：III 是原生 Windows 程式，沒有磁片可換。
- 在 manifest 用 `activeCodePage` 指定日文編碼：非 UTF-8 的值要 Windows 11 才支援，Win10 只支援 UTF-8，而且得改原版 EXE。
- 請玩家改系統語系或用 Locale Emulator：能避開亂碼，但門檻高，也沒解決缺繁體字的問題。
