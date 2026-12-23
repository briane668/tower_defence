# 守城：開發規則（每次自動載入，請保持在 100 行內）

中世紀側視守城網頁遊戲。玩家站在塔頂親手射箭，守住 15 波，通關後可續戰到第 30 波與無盡。用繁體中文回覆。
[線上版](https://briane668.github.io/tower_defence/)

## 設計原則
1. **核心是射箭的爽快感**：箭有重量，命中看得出打到哪裡，怪物依部位、材質和重量反應。
2. 城堡、夥伴、養成為輔。保留強力成長和流派搭配，不刻意追求平衡。
3. 介面簡潔。新戰術優先用「瞄準位置」或「放箭時機」觸發，不加按鈕。
4. 痛覺（表情）、衝擊（失衡）、裝備（箭先碰到什麼）分開處理。殭屍和骷髏不怕痛，但會失衡。
5. 畫面寫的要和實際發生的一致，例如準星標示的部位。
6. 美術是程式繪製的粗墨線風格。**不要新增 AI 圖片**。舊的經典 AI 美術已停用，圖檔留著，不要刪也不要用。
7. 手機和電腦都要能玩。手機瞄準有「指哪打哪」（預設）和「拉弓瞄準」。

## 節省 token
- **不要整份讀 `index.html`**（約 9 萬 token，內含一行很長的圖集資料）。用：
  ```bash
  python3 tools/peek.py --list warg          # 找函式名稱與行號
  python3 tools/peek.py hitWargs tripWarg    # 只印這些函式
  python3 tools/peek.py --grep 'e\.kneel'    # 找用到的地方，自動截短
  ```
- 下表的文件**只讀和任務有關的那一份**，不必全部讀完。
- 測試用 `tools/check.py`，每項只印一行。截圖只看必要的區域，合併成一張再看。
- 一個功能開一個新對話，做完就結束。進度靠 commit 和文件交接。

| 要改什麼 | 讀這份 |
|---|---|
| 射箭、瞄準、命中、受擊、技能、專精 | [docs/combat.md](docs/combat.md) |
| 波次、怪物、首領、城堡、夥伴、存檔 | [docs/content.md](docs/content.md) |
| 角色繪製、骨架、場景、聲音、配樂 | [docs/art-audio.md](docs/art-audio.md) |
| 2.5D 築城原型（`fortress/`，獨立頁面） | [docs/fortress.md](docs/fortress.md) |
| 產品定位、範圍、MVP 現況 | [PROJECT_SPEC.md](PROJECT_SPEC.md) |
| 開發順序、驗收條件、待辦 | [DEVELOPMENT_ROADMAP.md](DEVELOPMENT_ROADMAP.md) |
| 程式架構、座標、測試細節 | [DEVNOTES.md](DEVNOTES.md) |
| 為什麼這樣設計、下一步提案 | [DESIGN.md](DESIGN.md) |
| 玩家看到的規則 | [README.md](README.md) |
| 舊紀錄，平常不用讀 | [docs/archive.md](docs/archive.md) |

## 程式速查
- 遊戲全在 `index.html`，單一檔案、沒有打包工具。`S` 是存檔狀態，`TYPES` 是怪物數值，`WAVES` 是關卡表。
- 流程：`loop` → `update(dt)` → `draw()`。射箭 `release` → `fire` → `hitTest` → `hitEnemy` → `kill`。
- 姿勢只在 `enemyPose` 改，繪製和命中共用同一副骨架。
- 座狼、蝙蝠、攻城槌、掘地蟲不用骨架，各有自己的陣列、`hit*`、`*Update` 和 `draw*`。
- `a.owner==='p'` 是主角的箭，數字是夥伴。`a.secondary` 是箭雨、分裂等額外箭，不觸發主角專屬效果。
- 基本箭只造成傷害，不貫穿、不擊退、不讓怪物停下。擊退和打斷看 `a.punch`，滿弓貫穿看祝福 `drill`。
- `const`／`let` 有宣告順序限制：`lsGet` 在檔案後段才定義，前面不能直接呼叫。

## 每次改完
1. 依改動大小決定測試，不必每次都跑：

   | 改動 | 測試 |
   |---|---|
   | 只改文件或說明 | 不跑 |
   | 小改文字、顏色、數值 | 提交前跑一次 `python3 tools/check.py --quick`（不含整場戰役） |
   | 改到射箭、命中、怪物、波次、存檔 | 提交前跑一次 `python3 tools/check.py` |
   | 只改 `fortress/` | 提交前跑一次 `node tools/fortress_check.js` |
   | 更新線上版之前 | 跑一次完整測試，剛跑過且沒再改就不重跑 |

2. 有跑的測試要全部 PASS 才能提交。新行為要在 `tools/sim.py` 加檢查。
3. 畫面有變才用 Playwright 截圖，看一次，只截必要的區域。
4. 更新**一份**對應文件：玩家規則改 README，實作細節改 `docs/`，設計理由改 DESIGN。直接改舊段落，不要一直往上加新段落。
5. commit（中文訊息，一行說明玩家感受到什麼），再**直接**執行 `tools/deploy.sh` 推到 `main` 並等待 GitHub Pages 成功。使用者已同意每次自動更新線上版，不必再問。

首次測試需要 `pip install playwright`，並在專案根目錄執行 `npm i --no-save matter-js@0.19.0`。
沒有真機測試過的手感、聲音和效能，要直接說明沒驗證。
