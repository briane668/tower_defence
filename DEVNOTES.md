# 開發筆記：架構與測試

開發規則與文件索引在 [CLAUDE.md](CLAUDE.md)。戰鬥、內容、美術細節分別在 [docs/](docs/) 下。

## 檔案

| 檔案 | 內容 |
|---|---|
| `index.html` | 全部程式、CSS、HTML，單一檔案，沒有打包工具 |
| `sprites.png` | 角色零件、骨片、血漬圖集（512 寬），關節資料內嵌在 `index.html` 的 `SJ` |
| `castle/` | 手繪場景模組：`ground`／`floor`／`roof`、`wall1-4`、`turret1-3`、後備塔樓房間 `room_*`、裝飾 `p_*`、背景 `bg_mtn`／`bg_forest`／`bg_ground` |
| `wood.jpg`、`stone.jpg` | 木紋與石磚貼圖（選單木框也用 `wood.jpg`） |
| `*.webp` | 遊戲實際下載的版本。改了 `sprites.png` 或 `castle/` 的 PNG 後，執行 `python3 tools/webp.py` 重建。圖集用無損壓縮，命中判定不變。圖集沒載完前標題按鈕停用，失敗會重試三次 |
| `tools/atlas.py` | 重建 `sprites.png` 與關節資料 |
| `tools/bot.js`、`tools/sim.py`、`tools/fmt.py` | 自動對戰模擬（見下方「測試」） |

外部依賴：
- Matter.js 0.19.0（從 cdnjs 載入）
- Google Fonts：Noto Serif TC、Cinzel

## 執行

```bash
python3 -m http.server 8000   # 用 http 開，命中判定才能讀圖集 alpha
```
直接雙擊用 `file://` 開也能玩，只是 `getImageData` 會被擋，命中判定改用方框。

## 世界座標

- 畫面固定是 **1700 × 780 的世界座標**，畫布依螢幕寬度縮放（長寬比 85:39，`devicePixelRatio` 桌機最高 2、手機 1.25）。
- `DY = 180` 是在原本 600 高的世界上方加的天空；要再加高只改這個數字。
- 主要常數：
  - `GROUND = 520 + DY`：地面 y
  - 城堡：`TX = 1360`（左緣），`TW = 190`（寬），`BASE = 64`（一樓高），`FH = 74`（每層高）
  - 後備塔樓：`SX = TX + TW + 12`，`SW = 84`
  - 城門：`WX = 1224`（最前排怪物碰到斜面城門的位置），`WW = 54`
  - 護城河：`MOAT_L = 1000`，`MOAT_R = 1206`；拒馬 `SPK_L`～`SPK_R`
  - 重力 `G = 900`
- 圖層繪製順序：
  1. 預先畫好的背景（天空、霧、多層山與樹林、草地）
  2. 草地、道路、河與橋，城堡後層，城門，地面血漬
  3. 屍體、碎片、怪物
  4. 前排木樁
  5. 前排欄杆
  6. 壁爐的火
  7. 夥伴與玩家
  8. 暖光
  9. 城堡前層（窗台、牆垛、煙囪）
  10. 爬牆怪
  11. 箭、粒子、金幣
  12. 室外冷色調
  13. 暗角與紙紋
  14. UI

## 程式區塊（在 `index.html` 的 `<script>` 裡，依序）

1. **常數與狀態**：`TYPES`（怪物）、`fresh()`（存檔狀態 `S`）、全域陣列。
2. **背景**：`bgLayer`、`ovl`（暗角與紙紋），都用 `layer()` 預先畫在離屏畫布。
3. **貼圖**：`stone()`、`plank()` 用貼圖畫石牆和木板（隨機取一條木板、隨機起點）。
4. **城堡**：`room()`、`buildTower()`（產生前後兩層離屏畫布）、`buildWall()`、`buildSpikes()`、`drawWall()`（依損傷裁切、畫裂痕）、`drawFires()`、`drawLights()`、`coolOutside()`、`drawRester()`（坐下或走路的夥伴）。
5. **聲音**：`initAudio()`、`combatSound()`、`sfx()`。
6. **物理**：`initPhysics()`，靜態地面、城堡、城牆。
7. **骨架**：`SJ`（圖集與關節資料）、`rig()`（解出各零件的世界座標）、`archerRig()`（夥伴用兩段反向運動學，主角另算側視拉弓與取箭姿勢）、`drawSpr()`、`solid()`（alpha 命中判定）、`makeRag()`（布娃娃）、`drawShard()`、血漬函式。
8. **遊戲邏輯**：
   - 職業與裝備：`CLS`、`cstat()`（計算夥伴最終數值）。
   - 成長與掉落：`giveXp()`、`dropCoins()`。
   - 出怪：`spawn()`、`pickType()`。
   - 命中與死亡：`hitEnemy()`、`detach()`、`kill()`、`hitTest()`。
   - `update(dt)`：波次、夥伴 AI、箭、長矛、怪物、物理、粒子、金幣。
9. **角色繪製**：`enemyPose()`（走、攻擊、舉盾、投矛、爬牆）、`drawArcher()`（弓或弩）、`drawEnemy()`。
10. **畫面**：`draw()`。
11. **輸入**：滑鼠或觸控瞄準、鍵盤快捷鍵。
12. **介面**：商店、夥伴卡片（`ui()` 依狀態簽章決定要不要重畫）、`loop()`、`start()`。

## 線上版本

- Claude artifact：https://claude.ai/artifact/JWQ7TouFZfFfRHW9mgyZHg
- GitHub：https://github.com/briane668/tower_defence

## 測試

`python3 tools/check.py` 平行執行所有檢查並各印一行。單獨執行用 `tools/sim.py`：

| 參數 | 內容 |
|---|---|
| `--reactions` | 受擊、護甲、繳械、跪倒、座狼與美術模式 |
| `--touch` | 觸控操作、吸附與準星準確率 |
| `--builds` | 專精、傳奇裝備、結算與續玩 |
| `--progression` | 整備入口、升級預覽與增援數量 |
| `--flow` | 失敗、重來、回標題、兩段勝利、榮耀結算與舊存檔 |
| `--waves 30` | 機器人打完主戰役與延長戰役，可加 `--seed 5`，超過 30 進入無盡模式 |
| `--waves 15 --guided` | 用新手引導模式打主戰役 |

`python3 tools/pace.py` 用新手模式跑十局，列出時間、受傷波數、最低耐久、首領戰秒數、選卡數與剩餘金幣。調整節奏時使用，不在 `check.py` 內。

- `tools/bot.js` 由模擬器插入記憶體中的遊戲副本，提供：
  - `botShoot(誤差)`：瞄準最靠近城牆的目標，計算提前量，依拉弓時間出手
  - `botShop()`：依固定優先順序花錢、點天賦、轉職
  - `botCards()`：選第一張卡、事件選可用的選項
  - `botNight(誤差)`：不畫圖、以 1/30 秒步進跑完一波，回傳秒數、城牆、受到的傷害、金幣、等級等
- 需要 Python Playwright、Chromium 或 Google Chrome 及本機 Matter.js 0.19.0。可用 `--matter` 指定 `matter.min.js`。模擬器以 Playwright 攔截請求提供素材，無須手動修改網頁或啟動伺服器。
- 在專案根目錄執行下列命令。瞄準誤差參數是隨機角度的總寬度（弧度），尚未用真人試玩校準。

  ```bash
  python3 tools/sim.py 0.04 --seed 17 > /tmp/tower-run.jsonl
  python3 tools/fmt.py < /tmp/tower-run.jsonl
  ```

- `--waves 7` 可限制波數。失守或勝利都會結束模擬，以最後一筆的 `victory` 判斷通關。每波 `shots` 為出手次數，`arrows` 包含多重箭，`power` 為所有主角箭矢發射威力加總（包含未命中），`blast` 為主角引爆次數，`splash` 為一般骨架敵人受波及次數（同一隻可重複計入，不含直接命中及特殊單位）。
- 機器人優先建樓，只學到 Lv 2 爆炸箭，沒有涵蓋全部武器、天賦或滿級技能。固定步進省略繪圖與手動整備時間，結果僅供比較。

模擬頁停用動畫迴圈，操作後要自己呼叫 `ui()` 或 `draw()`。`sim.py` 靠比對程式字串插入掛鉤，改到那些行時會報 `Check simulation hook`，更新字串即可。

## 待辦

統一記在 [DEVELOPMENT_ROADMAP.md](DEVELOPMENT_ROADMAP.md)。

## 已知問題

- `ctx.filter`（受傷變灰、背光變暗）在舊版 Safari 不支援，只會少了效果。
- Matter.js 和字型從外部網站載入，需要網路；分享連結時建議用無痕視窗確認一次。
