# Survivor.io 升級規劃專案

## 語言
- 無論使用者用什麼語言提問，一律使用**繁體中文**回答。

## 遊戲背景
- 遊戲：Survivor.io（套件名 `com.dxx.firenow`）
- 主要遊玩模式：**Ender's Echo**（以打 Boss 傷害為主的模式）。所有建議以 Ender's Echo 為優先，其次才是主線/其他活動。

## 使用者偏好
- 遊戲介面平常是**繁體中文**。建議中的裝備、角色、寵物、道具一律使用遊戲內的繁中名稱；需要對照網路英文資料時，用括號附註英文名。
- **完整中英對照表在 `name-map.md`**，查到新名稱就補上去。以下只是常用的速查：
  - 名稱對照：雙絕槍／月殤護手／天啟戰衣／星辰束腰／冰霜戰靴／神罰項鍊（·創星破滅）
  - 破壞者徽記 = Voidwaker Emblem
  - 塔洛西婭 = Taloxa、楊大師 = Master Yang、維托爾 = Venato、金 = King
  - 幽暗之靈 = Umbral Soul、雪炮冰王 = King Blizzblast
  - 幽焰逐影 = Netherflame Stalker、末世戰馬 = Doomsteed
  - 末世迴響 = Ender's Echo、特工同調 = Synergy、神鑄 = Astral Forge、混沌融合 = Chaos Fusion、神器核心 = Relic Core
- **鑰匙全部留到半週年活動**，建議裡不要叫使用者開任何鑰匙（S 補給、收藏品、配件、寵物、軍團、EDF、組件寶箱鑰匙）。

## 流派研究（Meta）規則
- 遊戲版本更新頻繁，每次給建議前都要確認流派資訊是否夠新。
- 最新調查結果記錄在 `meta-research.md`，檔案最上方有 `最後調查時間` timestamp。
- 規則：
  1. 先看使用者這次提問的日期（以對話當下的系統日期為準）。
  2. 若距離 `最後調查時間` **14 天以內**，且期間沒有已知大改版／新裝備，直接沿用，不用重查。
  3. 超過 14 天、或使用者提到新版本／新裝備／新角色，就重新上網查詢（優先找近 1–2 個月內的來源），並更新 `meta-research.md` 與其 timestamp。
- 引用來源時要附連結，並註明來源日期。
- **第一手流派來源 = 遊戲內 Ender's Echo 排行榜**（Trials → Ender's Echo → Ranking → 點玩家 → Battle Record → 放大鏡看 Total Damage）。
  - 重點參考**名次與戰力相近的玩家**（例如晉級線附近），不要只看前三名，他們的數量級差太多。
  - 排行榜分數是兩場加總。
  - 網路文章常常落後好幾個月，只作為補充。
- 目前的升級建議寫在 `upgrade-plan.md`，每次更新資產或流派後一起更新。

## 資產盤點方式（adb）
- 平板透過 `adb` 連線（序號 `R52W906MJYP`，解析度 1600x2560 直向）。同時可能連著 Chromecast，所以一律先 `export ANDROID_SERIAL=R52W906MJYP`。
- 預覽特工不會改變出戰；但不要按「選擇」「上陣」「出戰」。
- **載具例外：在載具頁點載具圖示＝直接切換出戰**（綠勾會移過去；遊戲說明「出戰載具會被選中」）。要看其他載具的話，看完一定要點回原本出戰的那台，並截圖確認綠勾回來了。
- 能從截圖看到的資訊，一律用 `adb exec-out screencap -p` 截圖 + `adb shell input tap/swipe` 點擊取得，不要憑空假設。
- 截圖存放在 `screenshots/`（可隨時刪除重拍）。
- **安全規則**：
  - 只看不動：絕不點擊 Level Up、Merge、Use、Awaken、Upgrade、Start、購買等會消耗資源或改變狀態的按鈕，除非使用者明確要求。
  - 關閉彈窗前先確認是「對話框」還是「浮動提示」：背包裡的浮動提示按 Android Back 會直接關掉背包，連按兩次 Back 在主畫面會觸發「再按一次離開遊戲」。
- 資產快照記錄在 `assets.md`（含盤點日期）。下次盤點時更新並比較差異。

## 同步到 GitHub
- 這個資料夾是 git repo，遠端是私人 repo `https://github.com/kevin77688/survivor-io-progress`（branch `main`）。
- **每次更新檔案（assets.md、upgrade-plan.md、meta-research.md、name-map.md、CLAUDE.md 等）後，都要 commit 並 push**，不用另外問。commit 訊息用繁中簡述這次改了什麼。
- `screenshots/` 和 `secrets.txt` 已列在 `.gitignore`，不要加進版控。
- 推送用個人帳號 `kevin77688`（gh 目前的 active 帳號是公司帳號，SSH 也連不上）。repo 本地設定了 credential helper，會用 `gh auth token --user kevin77688` 取 token，所以直接 `git push` 即可；不要切換 gh 的 active 帳號。
