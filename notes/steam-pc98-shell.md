# Steam 版 PC-98 模擬殼（三國志、三國志II）

Steam 版三國志（521670，`San1.exe`）與三國志II（521690，`San2.exe`）是同一個 Win32 模擬殼：PC-98 的磁片放在 EXE 的資源 `BIN/FD`，殼的設定在 `BIN/CFG`。koei-zh 2026-12-22 請求（`docs/backlog/steam-san12-fd.md`），要拿解開的磁片抽遊戲文字。2026-12-22 調查，全部是靜態分析，沒有執行 Steam 的 EXE。

讀取：`dekoei/steam_pc98.py`（`python steam_pc98.py <EXE> <OUTDIR>` 寫 `disk<n>.d88` 與 `cfg.bin`；`read_disks`、`decode_bin`、`encode_bin` 可以 import）。

本文的位址都是 `San2.exe` 的 VA（ImageBase 0x400000）；`San1.exe` 的同一段程式位置不同，例如解密在 0x42E950、LZSS 在 0x42E660、容器解碼在 0x4137A0（用 byte 比對找到）。

## 進度

| 項目 | 狀態 | 證據 | 說明 |
|------|------|------|------|
| SteamStub 脫殼 | ✅ | code | `.bind` 是 SteamStub v3.1 x86，離線解開 `.text`，見「SteamStub」 |
| `BIN` 容器與解碼 | ✅ | code+checksum | 兩款的 CFG、FD 解開後 CRC 都和檔頭相符 |
| 重新編碼 | ✅ | code | `encode_bin` 編出的資料，`decode_bin` 解回來和原本相同；沒有放回 EXE 讓殼跑過 |
| 三國志II 和 PC-98 原版比對 | ✅ | cross | B 片逐 sector 相同；A 片是較新的修訂版；見「版本比對」 |
| 三國志 和 PC-98 原版比對 | ✅ | cross | Ver.2.4，拿掉了磁碟 A 的防拷加密；見「版本比對」 |
| 解開的映像在記憶體的位置 | 🟡 | code | 只讀程式碼，沒有執行驗證；見「記憶體」 |

## 未解

- 殼把哪些磁區寫回、存檔怎麼存（`%s(ディスク#%d).DAT` 這個檔名樣板，0x43DB10）沒有追。
- 三國志的程式（`SANMAIN.EXE`、`SANGOKU.OVL`）和 v2.4 原版差的幾百 bytes 是不是只為了拿掉防拷，沒有逐處看。

## SteamStub

`.bind` 區段是 SteamStub v3.1（x86）。`.text` 的解法就是 Steamless 的做法，不必執行 EXE：

1. 進入點前 0xF0 bytes 是檔頭，以 u32 為單位做滾動 XOR（第一個 u32 是起始 key，之後每個 u32 XOR 前一個 u32 的原值）。解開後 +4 是簽章 0xC0DEC0DF，+0x20 原始進入點，+0x38 appid（521670、521690，和商店相符），+0x3C flags（0，表示 `.text` 有加密），+0x58 AES-256 key（32 bytes），+0x78 IV，+0x88 被搬走的 16 bytes。
2. IV 先用同一把 key 做 AES-ECB 解密；再把「被搬走的 16 bytes＋`.text` 原始資料」用 AES-CBC 解密，結果的前 `SizeOfRawData` bytes 就是 `.text`。
3. 原始進入點：`San1.exe` 0x31DC9、`San2.exe` 0x31C49（RVA）。

解開後的 `.text` 是正常的 x86 程式，下面的位址都能對上。這一步只在研究時用，脫殼工具沒有放進 repo。

## `BIN` 容器

資源型別是字串 `BIN`（名稱 `FD`、`CFG`）。載入資源在 0x412FA0（`FindResourceA`／`SizeofResource`／`LoadResource`，複製到新配置的記憶體）；解容器在 0x413070：

| 位移 | 大小 | 內容 |
|---|---|---|
| 0 | u32 | 1（不是 1 就失敗） |
| 4 | u32 | 解開後的大小 |
| 8 | u32 | 解開後資料的 CRC-32/BZIP2（多項式 0x04C11DB7、初值 0xFFFFFFFF、不反轉、最後取反；0x42E390） |
| 0xC | u8 | key byte |
| 0xD | | 加密過的 LZSS 資料 |

順序：先解密（0x42E4B0），再 LZSS 解壓（0x42E1C0），最後比對 CRC（0x413124）。

### 解密（0x42E4B0）

種子：有 key 字串時 `a = 0xFF XOR 字串每個 byte`，沒有時 `a = 0`；`seed = NOT(a XOR key byte)`（取低 8 位）。三段：

1. LCG XOR：`s = seed`，每個 byte 先 `s = (s × 4096 + 150889) mod 714025`，再 XOR `s × 256 / 714025`（程式用乘法常數 0x77F2655B 做除法）。這是 Numerical Recipes 的那組 LCG 參數。
2. 循環左移：位移量起始 `(seed >> 2) & 7`，每個 byte 左移後，下一個的位移量是這個 byte 移位前的 `(c >> 2) & 7`。
3. 和前一個 byte XOR：`out = c XOR prev`，`prev` 起始是 `seed`，之後是這一個的輸入 byte。

三段都可逆（`steam_pc98.encrypt`）。

### LZSS（0x42E1C0）

Okumura 式 LZSS：4 KB 視窗清成 0，寫入位置從 0xFEE 開始；flag byte 從低位起，1 是原樣一個 byte，0 是兩個 byte 的配對：位置 = `b0 | (b1 & 0xF0) << 4`，長度 = `(b1 & 0xF) + 3`。解到指定大小就停。

壓縮端可以只輸出原樣 byte（每 8 個 byte 前加 0xFF），解碼程式照樣接受，大小變成 9/8（`lzss_encode`）。三國志II 的 FD 這樣編是 4,326,655 bytes，原本是 1,548,560。

### Key

- CFG：沒有 key 字串（0x41317D 傳 NULL）。
- FD：key 字串是 0x448150，就是 CFG 的 +4，也就是遊戲名（Shift-JIS，NUL 結尾）。`San1.exe` 是「三國志」，`San2.exe` 是「三國志 II」。

CFG 解開是 158 bytes：u32 1、+4 遊戲名，後面是殼的設定（沒有逐欄解讀）。

## 解開的磁片

FD 解開就是 D88 映像一片接一片，每片 1,281,968 bytes（D88 檔頭 +0x1C 的大小），2HD，77 cylinder × 2 head × 8 × 1024 bytes，沒有異常磁區（沒有 deleted、error 或非 1024 bytes 的磁區）。

| EXE | 片數 | D88 標題 |
|---|---|---|
| `San1.exe` | 2 | A ディスク、B ディスク |
| `San2.exe` | 3 | Aディスク、Bディスク、Dディスク |

## 版本比對

用 D88 依 (c, h, r) 排出的線性映像，和 `~/game-library/_original/pc98/neo-kobe-2017-11-17/Koei/` 的各片 HDM 逐 1024-byte 磁區比對，再照 FAT 逐檔比對（`games/san1-pc98`、`games/san2-pc98` 就是從這兩組其中兩片解出的）。

### 三國志II

- **B 片**：和 `Sangokushi II [FD].zip` 的 Disk B 逐 sector 相同。所以 `KAODATA1–3.DAT`、`SNDATA1–6.CIM`、`PACKDATA.DAT`、`OPENNING.DAT`、`ENDING.DAT` 都和 `games/san2-pc98` byte 相同。
- **D 片**（存檔片）：和 Data disk 只差 1 個磁區，就是目錄裡 `SANGOKU2.SAV` 的時間戳（磁區 5 的 +22–25）。這片除了目錄之外是空的。
- **A 片**（程式片，沒有 FAT，遊戲直接讀磁區）：比 neo-kobe 的每一個 Disk A 都新。
  - 磁碟 0x78800 有一段說明文字：「ＰＣ－９８０１版『三国志Ⅱ』 ver 2.01 rel 3 D type」；neo-kobe 各片在同一位置是空的。FM 音源驅動寫「Version 3.08 Copyright (C) 1989-91」。
  - `DOS.SYS`、`END.EXE`、`HEXDATA.DAT`、`MAPDATA.DAT`、`GRPDATA.DAT`、`TAIKI.DAT`、`FONT.DAT`、`KOEI.COM`、`SHELL.SYS` 和原版位置相同、byte 相同。
  - `OPEN.EXE` 差 4 bytes（+0x201）。FM 驅動是另一版（原版 `FMDRV.COM` 在 0x77000，4129 bytes）。
  - `MAIN.EXE` 同樣從 0x6800 開始，275,365 bytes（原版 274,947）：程式重新連結過，日期字串照樣是 1990.02.19。訊息大多相同，但有改字：「これ以上武器は買えません」→「これ以上、武器は買えません」，米、馬的買賣訊息合併改寫，「どこに退却しますか? 」→「どこに退却しますか」，選單少了「3. Ｄディスクを作成する」。抽文字要用 Steam 的 `MAIN.EXE`，不能直接拿 `games/san2-pc98/MAIN.EXE` 的位移。

### 三國志

- A 片的版號字串是「Ver.2.4(87/4/20)」。和 v2.4 的兩組比，最接近 `Sangokushi (v2.4) [FD] [Set 1].zip`（`games/san1-pc98` 用的是不帶 Set 的那組）。
- **防拷加密拿掉了**：Set 1 的 Disk A 照「磁碟 A 的加密」（`notes/san1.md`）解開第 5–14 cylinder head 0 的 80 個磁區之後，`PACKDATA.DAT`、`STRING.DAT`、`KANJIF.DAT`、`IO.SYS`、`MSDOS.SYS` 等和 Steam 版 byte 相同。Steam 版磁碟上這些磁區是明文。
- 還有差的：`COMMAND.COM`（防拷的 int 1Bh 處理程式就在這裡，差 1068 bytes）、`SANMAIN.EXE`（大小相同，差 477 bytes）、`SANGOKU.OVL`（65,104 bytes，Set 1 是 65,120，差 785 bytes）、`RAMCOPY.EXE`（差 24 bytes，少了「しばらくお待下さい」）、`OPN.COM`（差 5 bytes）。`SANMAIN.EXE` 的 Shift-JIS 字串和 Set 1 相同（867 筆，只有一筆換了位置），`SANGOKU.OVL` 的差異也都在程式碼，沒看到訊息改字。
- B 片：`PICDATA.DAT` 和原版相同；`SAVEDATA` 不同（存檔，各組本來就不同）。

## 記憶體

FD 在 0x413430 載入（呼叫點 0x40F7B9）：

1. 0x413070 把整份 FD 解到一塊 `malloc` 的記憶體，位址不固定。
2. 依 D88 檔頭 +0x1C 切片，每片呼叫 0x413280 登記到磁片表：表的指標在 0x83B748、片數在 0x83B74C，每項 0x110 bytes（+0 指向該片 D88 的指標，+4 大小，+8 該片的 CRC-32/BZIP2，+0xC 名稱「三國志 II(ディスク#n).DAT」，0x5467F8 的遊戲名加 0x43DB10 的樣板）。
3. 最後對磁碟機 0、1 各呼叫一次 0x413370（推測是插入片）。

所以殼讀磁片時讀的是那塊 heap，D88 原樣放著。在記憶體裡換片，換 0x83B748 那張表指向的 D88 就好；每項 +8 的 CRC 有沒有拿來檢查沒有追。

## 下一輪候選

- 存檔：追 0x43DB10 樣板的使用處，看殼什麼時候把 D88 寫成 `…(ディスク#n).DAT`、讀檔時是否優先讀它。前置：無；做法：從 0x413280 之後的程式往下讀。
- 確認換片的掛點：在 Windows 或 Wine 下執行殼，傾印 0x83B748 指向的記憶體。要執行 Steam 的 EXE，先問使用者。

## 負面結論

- 從 FD +8 起試 zlib／raw deflate（koei-zh）→ 失敗，因為 +8 是 CRC、+0xC 是 key byte，資料從 +0xD 開始，而且是加密過的 LZSS，不是 deflate。
- 用同一支工具讀 Steam 版信長の野望（`nobu1-win`，`Nobunaga1.exe`）交叉驗證 → 這支沒有 `BIN` 資源（只有 WAVE 與一般圖示、字串資源），是另一種殼。koei-zh 提到的信長の野望・全国版（521660，`Nobunaga2.exe`）本機與 NAS 都沒有，沒有驗證。
