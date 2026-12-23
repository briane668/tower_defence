# 美術與聲音

## 風格化戰場

預設以 Canvas 2D 前後分層、斜投影側牆和遮擋呈現景深。經典 AI 美術已停用：`ink` 固定為 `true`，選單沒有切換項，只有舊模式用的圖（城牆、主角分件、圓盾）不再載入。圖檔和 `!ink` 分支先保留。人形角色沿用骨架，inkPart 快取各部位與透明度遮罩，inkFace 只在 pain 期間回傳 `ouch`（張口），死亡為 `dead`（眼中微光熄滅），沒有紅臉、皺眉等擬人表情。怪物頭部不畫眼白、瞳孔與眉毛，夥伴不畫五官。主角在 `inkPart` 的 `main` 分支繪製，頭部是沒有五官的正圓，`inkMane` 與 `inkTails` 畫會隨放箭和風擺動的長髮與衣襬。座狼與手持武器（獸人斧頭、食人魔木棒、骷髏劍、巫師法杖與書）由 `inkBeast` 繪製，座標直接使用 `SJ` 的零件尺寸與關節，經 `inkPart` 快取。遠側的腿用 `far` 配色，頭部有平時、`ouch`、`dead` 三種表情。首領的木棒和法杖用 `boss` 配色。骷髏圓盾由 `shieldArt` 繪製，比例與原圖相同，圓形命中判定不變。其他非人形單位及室內沿用原素材。

目前畫面仍使用的舊圖有骨片與血漬、後備塔樓與背景。`--reactions` 會檢查座狼、手持武器與圓盾不取用舊圖。

keepLayer 依基地等級、招募人數與設施生成前後景。屋頂裝飾要留在屋頂上方 160 像素內，否則會超出固定鏡頭。測試時比對基地 1～5 級，並檢查拉弦與爆頭。開局草地也使用 bg_ground.png。

本文件以目前的 `index.html` 為準。舊模擬結果保留作為試玩假設。

## 骨架與圖集格式

- 圖集的每個零件鍵名：`角色_部位`，可附加 `_變體`。例如 `zombie_torso`、`archer_torso_c2`、`orc_club`、`blood3`。
- 每個零件的資料：
  - `r: [x, y, w, h]`：在圖集中的位置（已縮小）
  - `F`：縮放比例（圖集像素／原圖像素）
  - `w, h`：原圖大小
  - `pv`：旋轉軸心（接到父零件的關節）
  - `end`：子零件接點
  - 身體另外有 `neck`、`sf`（前肩）、`sb`（後肩）
- 所有關節座標都是**原圖像素**。
- 零件實例名稱：`torso, head, uF, fF, uB, fB, tF, sF, tB, sB, club`（F 是前側、B 是後側，u 上臂、f 前臂、t 大腿、s 小腿）。
- 世界縮放 `k`：弓手 0.0483 × 角色縮放（玩家 1.08、夥伴 0.85），怪物見 `TYPES` 的 `k`。
- 怪物朝右，弓手朝左。灰燼遊俠沿用主角骨架，`ranger()` 分三層畫出披風、板甲、兜帽和手臂。弓弦取 `A.H`，取箭時右手取 `R.j.wB`，讓手能離弦。披風依遊戲時間、蓄力、放箭、雨勢與整備狀態變形。
- `rangerRank()` 從現有主角等級推算外觀，無須改存檔。`castle/ash-ranger.png` 為原始概念圖，戰場與主角頁共用 AI 生成的透明分件圖集 `castle/ranger-parts.png`（1254 × 1254）。`rangerParts` 定義八個取樣範圍。頭部和兜帽改用獨立的 `castle/ranger-head.png`，繞衣領轉動，肩甲與上臂一體，雙側肢體共用素材。披風由十二段相連的布料帶驅動。載入失敗時沿用舊弓手圖集。
- 弓手的弓、弩、箭都是程式畫的，不是圖片。

## 聲音與配樂

- 第六階段加入 `music/` 下的三首循環曲。整備用 hearth.mp3，一般戰鬥用 watch.mp3，首領戰用 siege.mp3。Web Audio 解碼後切換，載入失敗時沿用合成配樂。配樂音量存在 `shoucheng_volume`，預設 50%。
- 移除風聲與壁爐底噪。主角箭矢命中時疊加箭尖撞擊、低頻重擊和箭桿餘振，爆頭另有清脆尾音。
- **射擊**：`drawSound()` 處理拉弓，`release()` 依武器選弓弦或弩機聲。弓聲隨蓄力增強，放箭時帶一段短破風聲。
- **命中**：`arrowContact()` 依同一箭的接觸次數衰減音量，玩家命中另有短暫亮點。`hitShield()` 區分木盾格擋與破裂，死亡掉盾不播放破裂音。`hitEnemy()` 區分骨骼、軀幹和爆頭。爆頭擊殺省略一般擊殺尾音。
- **混音**：`combatSound()` 使用濾波噪音和變調振盪器，經 `combatBus` 壓縮後進入總音量。玩家和其他來源分開計算同類音效的最短間隔（24／75 毫秒），夥伴音量係數 0.46、攻城兵器 0.72。沒有外部音檔。
- 瀏覽器規定要先點一下畫面才會出聲。右上角有開關。

# 舊的 AI 素材流程

目前不新增 AI 圖片，經典模式也已停用。以下僅供日後參考。

## 風格段落（每次都放，不要改）

```
2D game character cutout parts sheet, side view facing right,
hand-painted watercolor with loose dark ink outlines, chunky stylized proportions
with a slightly large head, simple readable shapes, muted earthy palette,
flat even lighting, no cast shadows, plain white background, no text.
Each body part separated with clear space between them:
head, torso, upper arm, forearm with hand, thigh, lower leg with foot.
```
再加上角色描述，例如：
- `Character: shambling zombie peasant, grey-green skin, torn brown tunic, rope belt, sunken eyes.`
- 武器要另外寫 `as a separate part`。
- 訣竅：先生出一張滿意的，之後每次都附上那張圖並說 `same style as this image`。

## 貼圖

```
seamless tileable texture, old castle stone bricks, hand-painted, muted grey-beige
```

## 組裝步驟（Python + PIL + scipy）

1. 白底轉透明：`alpha = clip((255 − min(R,G,B) − 8) / 28)`，外框內部填滿。用連通元件切出每個零件。
2. 每個零件畫格線，人工標出 `pv`、`end`（身體另外標 `neck`、`sf`、`sb`）。
3. 弓手要水平鏡像成朝左，關節 x 也要換算成 `w − 1 − x`。
4. 夥伴換色：只改紅色系像素（色相 < 18 或 > 338、飽和度 > 0.3）的色相與飽和度。
   - p（玩家）：藍，色相 +215，飽和度 0.6
   - c0：紅，不變
   - c1：綠，+95，0.45
   - c2：土黃，+36，0.62
   - c3：紫，+285，0.45
   - c4：青綠，+180，0.5
5. 縮小並打包成 `sprites.png`，輸出 JSON 貼進 `index.html` 的 `SJ`。
   - 縮小比例：人類與殭屍 0.12、獸人 0.15、血漬 0.22。

## 場景素材（已換成手繪）

- 城堡以「一層樓一張圖」組合：一樓、中間樓層（可疊）、屋頂。比例約 2.5:1，對應 `TW=190`、`FH=74`。
- 城堡升級：每 5 級換角樓（紅瓦／藍瓦金邊／金冠），每級加一個裝飾道具（`p_*`）。
- 夥伴站在程式畫的陽台上。
- 背景三層：遠山、森林（左半張＋鏡像以免接縫）、地面（兩張鏡像拼接）。

## 戰場圖集

- `castle/siege.svg` 是分件向量圖集，載入後預繪到 Canvas，再分別驅動弩炮、投石車、攻城槌與蝙蝠的動畫。載入失敗時保留原有繪製方式。
- 骷髏圓盾由 `shieldArt` 繪製，使用圓形命中判定。舊圖 `castle/roundshield.png`（來源 `tools/parts/skel_shield.png`）已停用。陽台、弓與弩仍由程式繪製。
