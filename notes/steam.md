# 用 SteamCMD 下載 Steam 上的 Windows 版遊戲

只取遊戲檔來分析，不在這台 Mac 上執行。

## 安裝

- `brew install --cask steamcmd`。SteamCMD 只有 x86_64 版，Apple Silicon 要先裝 Rosetta 2（`softwareupdate --install-rosetta --agree-to-license`）。
- 第一次執行 `steamcmd +quit` 會自我更新。程式與登入快取放在 `~/Library/Application Support/Steam/`。

## 下載

下載目錄是 `games/steam/<appid>/`。整個 `games/` 都在 `.gitignore` 裡，不會進版控。帳號、密碼、Steam Guard 碼一律自己在終端機輸入，不要寫進檔案或 commit。

```sh
steamcmd +@sSteamCmdForcePlatformType windows \
  +force_install_dir ~/works/kaodata-re/games/steam/<appid> \
  +login <steam 帳號> \
  +app_update <appid> validate +quit
```

- `+force_install_dir` 要放在 `+login` 前面，路徑要寫絕對路徑。
- 登入時會問密碼，接著問 Steam Guard 碼。成功一次之後，SteamCMD 會記住登入，下次只需要帳號名稱。
- 在 Claude Code 裡要自己輸入，例如 `! steamcmd …`（fish 也能用上面的寫法）。`!` 不能輸入密碼時，在另一個終端機登入一次，Claude 就能用快取的登入下載（要允許 steamcmd 在沙箱外執行）。
- **登入前先結束 Steam 桌面程式**：它和 SteamCMD 共用 `~/Library/Application Support/Steam/`，同帳號登入時會擠掉 SteamCMD 的連線並蓋掉登入快取（2026-12-21 遇到，紀錄裡是 `Session Replaced`，之後 `cached creds not available`）。
- 只要某一個 depot 時，可以在 SteamCMD 主控台用 `download_depot <appid> <depotid> [manifestid]`，或在 Steam 客戶端開 `steam://open/console`。`download_depot` 不管 `+force_install_dir`，一律下載到 SteamCMD 自己的 `steamapps/content/app_<appid>/depot_<depot>/`（Homebrew 版在 `/opt/homebrew/Caskroom/steamcmd/<版本>/MacOS/` 底下），下載完再搬；下載中不要搬，會把檔案拆成兩半（2026-11-10 三國志11 因此重下）。
- 三國志VII–12 的繁中版是同一個 app 的另一個 depot（`tchinese`，2026-11-10 用 `app_info_print` 查到），用 `download_depot` 取。
- appid 和 depot id 可以在商店網址（`store.steampowered.com/app/<appid>/`）或 SteamDB 查到。

## 安裝目錄的刪除（2026-11-08）

使用者 2026-11-08 決定先刪三國志 6 以後、信長 7 以後的安裝目錄（17 款：628030–628080、363150、872410、628100–628140、363090、363110、628890、1336980，約 123 GB，移到垃圾桶）；大航海時代IV、太閤立志傳V、三国志ツクール、信長 1–5、三國志III 的安裝目錄保留（約 12 GB）。刪之前只留工具會讀的檔：

- 留哪些：每款跑一次所有讀 Steam 版的指令（各款 `*-extras`、`research/face-crop/` 的 `sizes_*.py`），用 Python audit hook 記下打開過的檔；`san12_boxes.py`、`san14_boxes.py` 照程式碼列入。另留說明書 PDF（三國志13 只留日、繁中）。共 1916 個檔、26.8 GB。
- 放哪裡：照安裝目錄的相對路徑硬連結到 `games/<資料集>/`（例：`games/steam/628070/media/msg/` → `games/san11pk-win/media/msg/`）；早期作品只留說明書，信長1、全國版放 `games/archives/win/manuals/`。每款的檔名與 sha1 在 `games/<資料集>/STEAM_SHA1SUMS.txt`，重新下載後用它核對是不是同一版。
- 驗證：21 款的 `*-extras` 改用 `--game-dir ../games/<資料集>` 重跑，輸出和原本逐檔相同 ✅ emu。
- 影音不留，所以三國志12 的語音檔名改存在 `games/san12pk-win/SND/voice/Strategy.list`，信長5 的影片大小寫進 `nobu5_extras.MOVIES`。
- 要重新研究沒留的檔（影音、3D、沒解的封裝）時，照上面的指令重新下載，下表的 depot、manifest 就是當時的版本。

## 三國志8–14 的封存（2026-11-11）

三國志VIII–14 的成果入庫後（`~/game-library/koei/san{8..14}pk-win/`），使用者決定把本機剩下的遊戲檔上傳到 NAS 再刪：`games/san{8..14}pk-win/`（不含 `extract/`）、繁中版 depot `games/steam/628040–628080-tchinese/`、三國志14 PK depot `games/steam/872410-pk/`，共 13 個資料夾、約 37 GB。

- 放哪裡：`/Volumes/Media/games/koei/Steam/<同名資料夾>/`，資料夾與遊戲的對照在那邊的 `README.md`。檔名與大小逐檔核對一致後才刪本機（移到垃圾桶）。
- 2026-12-21 NAS 的資料夾改用資料集 id：`628040-tchinese`–`628080-tchinese` → `san8pk-win-tchinese`–`san12pk-win-tchinese`（順便刪掉裡面空的 `steamapps/`），`872410-pk` → `san14pk-win-pk-depot`；`san*pk-win/` 不變。本機 `games/steam/` 的同名 symlink 已改指新名稱，`items_export.add_zh` 與 `scripts/regress.py`（`STEAM_ON_NAS`）照新名稱找。
- sha1：`~/game-library/_original/win/san<N>pk-win/` 的 `STEAM_SHA1SUMS.txt`（日文版工具讀的檔）、`tchinese-SHA1SUMS.txt`、`pk-SHA1SUMS.txt`，另有 `steam.txt` 記 appid、depot、manifest。
- 要重跑時把資料夾複製回 `games/` 的同名位置；`--game-dir` 照舊。三國志IX 的全尺寸大地圖、X、12 的地圖讀繁中版 depot（`games/steam/<appid>-tchinese/depot`）。
- 只讀不寫時可以用 symlink 代替複製（2026-11-16 三國志12 這樣接回）：depot 整個資料夾 symlink（`games/steam/628080-tchinese`）；`games/san<N>pk-win/` 要建成真的資料夾、裡面逐項 symlink，因為程式用 `<game-dir>/../steam/...` 找繁中版，整個資料夾 symlink 時 `..` 會走到 Media 那邊。Media 沒掛載時連結失效。

## 信長、三國志 I～VI、三国志ツクール的 NAS 備份（2026-12-21）

信長各款原本只在本機，2026-12-21 補備份到 NAS 的 `/Volumes/Media/games/koei/Steam/`。核對後使用者同意刪本機：下列 `games/steam/<appid>/` 移到垃圾桶，原位置改成指向 NAS 資料夾的 symlink；nobu7–13 的 `games/nobu<N>pk-win/` 保留 `extract/` 與 `STEAM_SHA1SUMS.txt`，清單裡的檔逐一換成指向 NAS 的 symlink。NAS 沒掛載時這些連結失效；要離線用時把資料夾複製回來。資料夾用資料集 id，對照在那邊的 `README.md`（appid 一欄）。

- 完整安裝（整個 `games/steam/<appid>/`）：`nobu1-win`（544990）、`nobu2-win`（521660）、`nobu3-win`（521700）、`nobu4-win`（521740）、`nobu5pk-win`（628090）、`nobu14pk-win-tchinese`（292990）、`nobu15pk-win`（628890）、`nobu16pk-win`（1336980）、`san1-win`（521670）、`san2-win`（521690）、`san3-win`（521710）、`san4pk-win`（521730）、`san5pk-win`（521750）、`san6pk-win`（628020，日文 Steam 版；本 repo 的 `games/san6pk-win/` 是繁中版）、`santsukuru-win`（397720）、`san8remake-win`（2288150）、`eiketsu-win`（628150）。每個資料夾另寫 `SHA1SUMS.txt`（複製時算的本機 sha1）。
- 只有工具讀的檔：`nobu7pk-win`–`nobu13pk-win`，只傳 `games/nobu<N>pk-win/STEAM_SHA1SUMS.txt` 列的檔與清單本身（說明書也在清單裡），不傳 `extract/`。
- 驗證：逐檔核對大小，再比對本機與 NAS 兩邊的 sha1；7 款部分檔另和 `STEAM_SHA1SUMS.txt` 比對。

## 下載紀錄

每下載一款就在這裡記一筆：遊戲、appid、depot、build id／日期，以及放到哪個 `games/<dataset-id>/`。

| 遊戲 | appid | depot | build／日期 | 備註 |
| ---- | ----: | ----: | ----------- | ---- |
| 三國志III | 521710 | 521711（manifest 7000839481615475769） | build 1637863／Readme 2017年2月 | 日文 Windows 版，`games/steam/521710/` |
| 三國志VII with パワーアップキット | 628030 | 628031（manifest 4009306806308534811） | build 2278666／Readme 2017年7月 | 日文版，`games/steam/628030/` |
| 三國志VIII with パワーアップキット | 628040 | 628041（manifest 8731655521113835098） | build 6784390／Readme 2017年8月 | 日文版，`games/steam/628040/` |
| 三國志IX with パワーアップキット | 628050 | 628051（manifest 8109141869183570646） | build 3717947／Readme 2017年10月 | 日文版，`games/steam/628050/` |
| 三國志X with パワーアップキット | 628060 | 628061（manifest 5959563703464050790） | build 2456531／Readme 2017年11月 | 日文版，`games/steam/628060/` |
| 三國志11 with パワーアップキット | 628070 | 628071（manifest 1454871840120194639） | build 2520441 | 日文版，`games/steam/628070/` |
| 信長の野望・革新 with パワーアップキット | 363090 | 363091（manifest 8372108210806459325） | build 1345322 | 日文版，`games/steam/363090/`；匯出用的檔案在 `games/nobu12pk-win/` |
| 信長の野望・天道 with パワーアップキット | 363110 | 363111（manifest 892070077066238385） | build 2338456 | 日文版，`games/steam/363110/`；匯出用的檔案在 `games/nobu13pk-win/` |
| 大航海時代IV with パワーアップキット HD Version | 1424800 | 1424801（manifest 3835565721977098930）、1424802（manifest 2363000941244658290） | build 7195847 | 日、繁中、簡中、韓四語，`games/steam/1424800/`；匯出用的檔案在 `games/koukai4pk-win/` |
| 太閤立志伝V DX | 1842810 | 1842811（manifest 2345313088801476794） | build 9163702 | 日、簡中、繁中三語，`games/steam/1842810/`；匯出用的檔案在 `games/taikoh5dx-win/` |
| 三國志12 with パワーアップキット | 628080 | 628081（manifest 7158590995384440669） | build 4476690 | 日文版，`games/steam/628080/`；只分析，見 `notes/san12.md` |
| 三國志13 with パワーアップキット | 363150 | 363151（manifest 9060727473611169245）等 16 個 depot | build 4670615 | 多語，PK 在 `pk/`，`games/steam/363150/`；只分析，見 `notes/san13.md` |
| 三國志14 with パワーアップキット | 872410 | 872411（manifest 247060224827963761）等 24 個 depot | build 25094285 | 多語，`games/steam/872410/`；`ScreenLayout.rdb.bin12` 不在下載裡；只分析，見 `notes/san14.md` |
| 信長の野望・大志 with パワーアップキット | 628890 | 628891（manifest 7841214841290072598）等 14 個 depot | build 3876132 | 日、英、繁中，PK 在 `RES_PK/` 等，`games/steam/628890/`；只分析，見 `notes/nobu15.md`；2026-11-08 刪除後 2026-11-11 重新下載，build 與 manifest 都和上次相同 |
| 信長の野望・新生 with パワーアップキット | 1336980 | 1336981（manifest 7766985603044333289）等 3 個 depot | build 18823764／版本 1.1.7 | 日、英、繁中、簡中，PK 在 `RES_PK/` 等，`games/steam/1336980/`；只分析，見 `notes/nobu16.md`；2026-11-08 刪除後 2026-11-11 重新下載，build 與 manifest 都和上次相同 |
| 三国志ツクール | 397720 | 397721（manifest 569112156222337293）、413590（manifest 626678814843644848） | build 1022864 | 免費；RES 裡有顏CG「コーエーSLG」DLC 426740 的 `426740J.bin`（5 包 DLC 的清單），`games/steam/397720/`；只分析，見 `notes/santsukuru.md` |
| 信長の野望・武将風雲録 | 521740 | 521741（manifest 4318626338706197183） | build 1691564／Readme 2017年3月 | 日文 Windows 版，`games/steam/521740/` |
| 信長の野望 | 544990 | 544991（manifest 2677895693165515782） | build 1500360 | `games/steam/544990/` |
| 信長の野望･全国版 | 521660 | 521661（manifest 2989037137317738632） | build 1580548 | `games/steam/521660/` |
| 信長の野望・戦国群雄伝 | 521700 | 521701（manifest 6101076817046192910） | build 1634932／Readme 2017年2月 | 日文 Windows 版，`games/steam/521700/` |
| 信長の野望・覇王伝 with パワーアップキット | 628090 | 628091（manifest 200612931628158698） | build 4567847／Readme 2017年6月 | 日文版，`games/steam/628090/`；匯出用的檔案在 `games/nobu5pk-win/` |
| 信長の野望・将星録 with パワーアップキット | 628100 | 628101（manifest 7230281957580437517） | build 2282008 | 日文版，`games/steam/628100/`；匯出用的檔案在 `games/nobu7pk-win/` |
| 信長の野望・烈風伝 with パワーアップキット | 628110 | 628111（manifest 5760261918083599286） | build 2056798 | 日文版，`games/steam/628110/`；匯出用的檔案在 `games/nobu8pk-win/` |
| 信長の野望・嵐世記 with パワーアップキット | 628120 | 628121（manifest 4732022678497012738） | build 5042351 | 日文版，`games/steam/628120/`；匯出用的檔案在 `games/nobu9pk-win/` |
| 信長の野望・蒼天録 with パワーアップキット | 628130 | 628131（manifest 7451064036601565840） | build 2476690 | 日文版，`games/steam/628130/`；匯出用的檔案在 `games/nobu10pk-win/` |
| 信長の野望・天下創世 with パワーアップキット | 628140 | 628141（manifest 6058273930614473722） | build 2431466 | 日文版，`games/steam/628140/`；匯出用的檔案在 `games/nobu11pk-win/` |
| 信長の野望・天翔記 with パワーアップキット HD Version | 370730 | — | — | 沒有安裝任何 depot（帳號應該沒有這款），`games/steam/370730/` 只有 manifest |
| 三國志VII with 威力加強版 繁中版 | 628030 | 628032（manifest 4248938368459573586） | 2026-11-10 | `games/steam/628030-tchinese/depot/`；列傳用（`notes/san-biographies.md`） |
| 三國志VIII with 威力加強版 繁中版 | 628040 | 628042（manifest 4089676707756992132） | 2026-11-10 | `games/steam/628040-tchinese/depot/`；列傳用（`notes/san-biographies.md`） |
| 三國志IX with 威力加強版 繁中版 | 628050 | 628052（manifest 4620203723096695661） | 2026-11-10 | `games/steam/628050-tchinese/depot/`；列傳用（`notes/san-biographies.md`） |
| 三國志X with 威力加強版 繁中版 | 628060 | 628062（manifest 2296353219613693479） | 2026-11-10 | `games/steam/628060-tchinese/depot/`；列傳用（`notes/san-biographies.md`） |
| 三國志11 with 威力加強版 繁中版 | 628070 | 628072（manifest 3611590611992064954） | 2026-11-10 | `games/steam/628070-tchinese/depot/`；列傳用（`notes/san-biographies.md`） |
| 三國志12 with 威力加強版 繁中版 | 628080 | 628082（manifest 1876821799476983415） | 2026-11-10 | `games/steam/628080-tchinese/depot/`；列傳用（`notes/san-biographies.md`） |
| 信長之野望・創造 with 威力加強版（繁中） | 292990 | 292991（manifest 4969244404066898063）、PK 344120（manifest 1832745740303720361）、292992（manifest 140456814765181818） | build 1366312，2026-11-11 | Steam 只有繁中版；三個 depot 合併到 `games/steam/292990-tchinese/depot/`（910 檔，重疊的 2 個 dll byte 相同）；PK 是 DLC 344120，不是另一個 app |
| 三國志14 with パワーアップキット（PK depot 重新下載） | 872410 | 1427650（manifest 6260143535053874155，5.0 GB） | 2026-11-11 | 11-08 刪安裝目錄時只留了劇本 1，人物匯出要全部劇本，重新下載 PK depot：`games/steam/872410-pk/depot/`；`0010_JP`、`0010_TC` 的 27 個 `scedaex*.s14` 硬連結到 `games/san14pk-win/`，本機原有的 `scedaex01.s14` 和下載的 byte 相同 |
| 三國志14 本體 depot（只看劇本檔清單） | 872410 | 872411（manifest 247060224827963761，filelist 沒生效，下了 103 檔、102 MB） | 2026-11-26 | 分辨本體與 PK 劇本：`0010_*` 只有 `sceda` 01–08、55–57、71（`notes/koei-scenarios.md`「koei-wiki 匯出」）；放在 session scratch，沒留 |
| 三國志 | 521670 | 521671（manifest 1637663536415192121） | build 1500368，2026-12-21 | `games/steam/521670/`（18 MB）；10 月那次資料夾是空的，這次下載成功 |
| 三國志II | 521690 | 521691（manifest 285711096196313878） | build 1580557，2026-12-21 | `games/steam/521690/`（32 MB）；10 月那次資料夾是空的，這次下載成功 |
| 三國志IV with パワーアップキット | 521730 | 521731（manifest 3695718715521570237） | build 1691562，2026-12-21 | 日文 Windows 版，`games/steam/521730/`（619 MB） |
| 三國志V with パワーアップキット | 521750 | 521751（manifest 4809417815162595371） | build 1754455，2026-12-21 | 日文 Windows 版，`games/steam/521750/`（725 MB） |
| 三國志VI with パワーアップキット | 628020 | 628021（manifest 6283673938439007013） | build 2072289，2026-12-21 | 日文版，`games/steam/628020/`（674 MB）；第一次下載（`games/san6pk-win/` 是繁中版，來源見 `notes/san6.md`；和這版同名的 193 個檔有 134 個 byte 相同，劇本、訊息等不同） |
| 三國志8 REMAKE（含 PK） | 2288150 | 2288151（manifest 5405076231570458935）、2288153（manifest 7888573822695854256）、PK DLC 3652820（manifest 8606998910547063986）與 DLC 2656290、3375860、4009860、4009870、4009880、4123980 | build 22227363，2026-12-21 | 日、英、韓、簡中、繁中，`games/steam/2288150/`（26 GB）；NAS `san8remake-win/` |
| 三國志英傑伝 | 628150 | 628151（manifest 2741762436014021524） | build 2056793，2026-12-21 | 日文 Windows 版，`games/steam/628150/`（50 MB）；NAS `eiketsu-win/` |
