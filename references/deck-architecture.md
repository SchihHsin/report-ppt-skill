# Deck 架构与多分册合并

## 🔴 Deck Runtime：必须整套继承

`assets/deck-template.html` 末尾的导航 CSS、`#navDots`、`#controls` 和 runtime JS 是一个不可拆的运行时，不是按需添加的几个按钮。新 deck 必须先复制完整模板，再只替换 / 新增 `#deck` 内的 `.slide` 内容。

- **不得重写**成常显的大号文字控制条；标准控制栏是底部居中、小而透、26px 图标按钮，鼠标进入底部区域才显示。
- **不得拆开补功能**：右侧导航点、上一页 / 页码 / 下一页、概览、全屏、键盘、URL `#页码` 必须首版同时可用；概览不是弹层文字菜单，而是按当前视窗比例缩放的三列缩略图网格，点缩略图后退出并跳至该页。
- **不得只复制 DOM**：控制栏 HTML、对应 CSS、`updateCurrent()`、`toggleOverview()`、`toggleFullscreen()`、`mousemove` 显隐与 resize / fullscreen 重锚逻辑必须一起保留。多分册合并时，删重复，只留一份完整 runtime。
- 只有用户明确要求换交互模型时才调整 runtime；仍须先从模板现有实现改，不从空白手写。

## 同一套翻页机制管理章节、步骤和设计原件

`assets/deck-template.html?example=story` 提供六页独立示例，与默认页序共用同一套翻页代码。第二页演示变化揭示，第三页用对象名称作标题，第四页展开其中一章，第五和第六页分开讲场景与回应。复制样例时使用 `#story-example` 内的样式和对应 section。完成后删除演示用 template 与读取 example 参数的代码。

### 两级胶囊导航

```html
<section class="slide s-gray" data-part="体验分析" data-topic="任务变化">
  <div class="head"><div class="head-l"><h2 class="brand"><span class="ttl">开发者任务旅程</span></h2></div></div>
  <div class="body-area">
    <p>先呈现原始旅程。</p>
    <p data-deck-step="1">下一步揭示变化发生的位置。</p>
  </div>
</section>
```

- `data-part` 是章名，`data-topic` 是可选的章内主题。按首次出现顺序生成，按钮落在对应的第一张幻灯片。相邻页面可共用同一主题。只有一个可选值时省略该级。
- `mountChapters()` 从整套正式页读取名称，在页眉生成导航。章封可写 `data-part` 作为入口，`.chapter-cover`、总封面、目录与带 `data-no-tabs` 的页面不显示导航。原有调色字段 `data-chapter` 保留独立含义。图表菜单与导航并存。
- 直接选章、选主题、点导航点或概览缩略图时跳到目标页，不逐步播放中间页。原生滚动按整页吸附。需要逐步演示时使用键盘、控制栏或受控模式滚轮。

### 页内步骤

- 让需要一起出现的元素共享正整数 `data-deck-step`，按数值从小到大累积展示。起始状态为 0。可用 `<button data-go-step="0">重看</button>` 等直接选择状态。仅在变化需要讲述时启用。
- `next()` 与 `prev()` 先走页内步骤，边界再跨页。向前进入初态，反向进入上一页末态。页码始终按幻灯片计数。键盘焦点在输入控件或组件处理过按键时不抢事件。
- 自定义动画或内嵌方案，可在初始定位前调用 `registerDeckSteps(slide, count, render)`，令 `render(step)` 能从任意状态恢复到指定步骤，包括 0。每页只用一个状态提供方。已通过 `sequenceViews` 管理的时序图保留原视图键，勿再叠一套分步控制。
- `pageView()` 与 `syncDeckHash()` 统一解析和写入页内信息。刷新 `#2-step1` 还原第一步，直接打开 `#2` 回到初始状态。时序图仍可使用 `#5-bom` 等链接。不要再加另一套全局键盘或 hash 监听器。

### 保留设计原件与更新方式

需要跟随原方案更新时，优先引用同一份可维护源文件或由构建脚本读取其稳定标识。用父页登记设计点的顺序、归属和停顿，原件负责绘制状态。用户明确要求保持原有翻页节奏时，按实际演示顺序核对每一步，不用新画的摘要替换原件。

同源 iframe 可通过原件提供的接口跳到指定步骤，加载完成后重放当前步骤。子页获得焦点时把未消费的翻页请求交给父页，避免双重翻页。跨源须使用双方支持的消息接口并校验来源与目标窗口。若只能使用快照，标明版本与更新方式，不能承诺自动同步。源方案调整后复测首尾跨页、反向播放、Tab 归属和刷新恢复。

## 单文件 deck 机制（纵向 scroll-snap）

```
html     scroll-snap-type:y mandatory; scroll-behavior:smooth
body     滚动容器：height:100%; overflow:hidden auto; scroll-snap-type:y mandatory
#deck    position:relative; display:block   （各页竖向自然堆叠）
.slide   width:100vw; height:100vh; overflow:hidden; scroll-snap-align:start; scroll-snap-stop:always
```

- **默认翻页 = 原生纵向滚动 + scroll-snap**（`TRANSITION='slide'`）：每页满屏、强制吸附——划的过程会短暂见两页，松手自动吸附到整页。原生 snap 手感最稳，是默认值。**另有可切换的 `fade` 模式**（见下「翻页过渡模式」）——两种由作者按需选，别把 slide 写死。
- **当前页用 `IntersectionObserver` 判**（谁进视口 ≥55% 谁就是当前页）。别依赖「翻页函数被调用」——原生滚动不经过任何函数。`go(n)`/键盘/点导航点共用页面定位。相邻页平滑滚动，跨多页直接定位，减少途经页面误触发。
- **底部居中控制栏 `#controls`**：`上一页 / 页码 / 下一页 ｜ 概览 / 全屏`；**要小、要透**（背景 ~`rgba(22,25,30,.42)`、按钮 26px、别抢眼）。亮/暗随当前页用 **`body.on-dark`** 切换（封面/黑底 = on-dark）。
  - ⚠️ **显隐：底部栏与右侧 `.nav-dots` 分区独立、离开即淡出**（别绑死、别用定时器）：`mousemove` 里 `controls.classList.toggle('show', e.clientY>innerHeight-120)` + `navDots.classList.toggle('show', e.clientX>innerWidth-120)` + `mouseleave` 一并隐藏。移到底部出底部栏、移到右侧出右侧点，互不联动。（旧版用 2.5s 定时器 + 两栏同步——移开残留、且只能从底部触发，已弃用。）
- **全屏**：Fullscreen API（`requestFullscreen`/`exitFullscreen`，`F` 键）；监听 `fullscreenchange` 切换按钮图标（全屏 ⛶ ↔ 退出全屏）。
- **滚动条**：细、半透、**默认隐藏，滚动时才淡入**（`body.scrolling` 类，停 700ms 淡出），亮/暗随 `body.on-dark`。⚠️ **滚动监听挂 `body` 不是 `window`**（`html{overflow-y:visible}` 让 body 当滚动容器，scroll 事件在 body 上触发）+ `wheel` 兜底，否则 `.scrolling` 永远加不上、滚动条永不出现。
- 键盘：`↑↓←→` / 空格 / PageUp-Down / Home / End / `O` 概览 / `F` 全屏 / `Esc` 退总览。
- **地址栏 `#页码` 定位（deep-link）**：翻到第 n 页时把地址同步成 `#n`，进场读 `location.hash` 跳到该页，手动改 `#n` 也能跳——方便直接打开/分享到某一页（如 `index.html#14`）。
  - 进场先由 `hashPage()` 解析目标页并恢复该页视图，再由 `updateCurrent(i)` 高亮导航、更新控制栏并同步完整链接。手动改地址由同一处 `hashchange` 处理。
  - ⚠️ 页码 = **整个 deck 的绝对屏序**（封面=#1，其后顺延）——不是分册内的 head-r 编号。`Start-Process`/文件关联打开会**丢掉 `#fragment`**；要带锚点打开用 `cmd /c start "" "file:///…/index.html#14"`，且已开着的同 URL 旧标签可能只是聚焦不跳转（关掉旧标签再开）。
- 页面重排后检查目录、章节落点和已分享的深链接。

### ⚠️ scroll-snap 的两个坑（都踩过）
1. **`html,body{overflow:hidden;height:100%}`（各分册横向版自带）会让 snap 失效** → 必须让滚动容器（body）`overflow-y:auto` 且带 `scroll-snap-type:y`，否则停在两页之间。统一层用 `body{overflow:hidden auto;scroll-snap-type:y mandatory}` 盖掉。
2. **进/出全屏、改窗口后不会自动重新吸附**，会停在两页之间 → 监听 `fullscreenchange`/`resize`，之后 `slides[idx].scrollIntoView({block:'start'})` 重新吸附当前页（`scrollRestoration='manual'` + 进场 `scrollTo(0,0)` 防刷新落在半页）。

### 翻页过渡模式（可切换：5 种）

由脚本顶部一个常量选，默认 `slide`：

```js
const TRANSITION = (new URLSearchParams(location.search).get('t')) || 'slide';  // slide|fade|cut|slide-h|magic
const CTRL = TRANSITION!=='slide';   // 非 slide 都走「受控叠层」
if(CTRL){ document.body.classList.add('ctrl'); document.body.dataset.transition=TRANSITION; }
```

- **切换方式两种**：① 改兜底值（改默认）；② 地址 `?t=fade`/`?t=cut`/`?t=slide-h`/`?t=magic`/`?t=slide` 临时切换、不改代码。
- **5 种**：
  - **`slide`（默认）**：原生纵向 scroll-snap，一切照旧（IO 判当前页、`scrollIntoView` 翻页、滚动条淡入、reanchor）。
  - **`fade`**：交叉淡入淡出。
  - **`cut`**：瞬切、无动画（PPT 式硬切）。
  - **`slide-h`**：横向滑动（按方向 `translateX(±100%)`，JS 设进/出位移）。
  - **`magic`**：Keynote 式神奇移动——相邻两页中 `data-key` 相同的元素从旧位置 FLIP 到新位置，其余底层交叉淡化。
- **架构**：除 slide 外都走「受控叠层」`body.ctrl`——所有页 `position:absolute;inset:0` 叠在一起、只 `.active` 显示、`.leaving` 是正在退出的旧页。每种模式的动画用 `body[data-transition=X]` 选择器写 CSS（fade/cut/slide-h），magic 用 JS。
  ```css
  body.ctrl{overflow:hidden;scroll-snap-type:none}
  body.ctrl #deck{position:fixed;inset:0}
  body.ctrl .slide{position:absolute;inset:0;opacity:0;visibility:hidden}
  body.ctrl .slide.active{opacity:1;visibility:visible;z-index:2}
  body.ctrl .slide.leaving{visibility:visible;z-index:1}
  body[data-transition=fade] .slide{transition:opacity .5s} body[data-transition=fade] .slide.leaving{opacity:0}
  body[data-transition=cut]  .slide{transition:none}        body[data-transition=cut]  .slide.leaving{opacity:0}
  body[data-transition=slide-h] .slide{transition:transform .56s cubic-bezier(.77,0,.175,1),opacity .4s}
  body[data-transition=magic] .slide{transition:opacity .6s} body[data-transition=magic] .slide.leaving{opacity:0}
  ```
- **JS（都用 `if(CTRL)`）**：IO 只在 slide 挂；`go(n)` 受控时 `showSlide(i,dir)+updateCurrent(i)`（dir=`i>idx?'fwd':'back'`）；受控自己拦滚轮（`{passive:false}`+`preventDefault`+~620ms 节流）；`reanchor`/进场/`exitOverview` 受控用 `setActive(idx)`。`showSlide` 按模式：slide-h 用 JS 设进出 `translateX`；fade/cut 切 `.active`/`.leaving`；magic 调 `magicMove`。
- **magic 的 FLIP 用 Web Animations API**（`el.animate([from,to])`）——⚠️ **别用「同帧设 transition + 改 transform」**（不触发动画，会瞬切到终点）；`void offsetWidth` 双 rAF 也不稳，WAA 最可靠。要 magic 出效果，**作者需在相邻两页给"同一个东西"标相同 `data-key`**（如 logo/标题/某卡），没标的页 magic 就退化成淡入。
- ⚠️ **概览盖掉受控叠层**：`body.overview.ctrl #deck{position:static}` + `body.overview.ctrl .slide{position:relative!important;opacity:1!important;visibility:visible!important;transform:none!important}` + **`body.overview.ctrl{overflow:hidden auto}`**——`body.ctrl{overflow:hidden}` 是受控叠层翻页（fade/cut/slide-h/magic）专用的锁滚动，进总览只加了 `.overview` 类没摘 `.ctrl`，若漏了这条 overflow 覆盖，缩略图网格超一屏时这几种翻页模式下的总览会滚不动（默认 `slide` 模式不受影响，容易漏测）。
- 键盘/导航点/控制栏/全屏/`#页码` deep-link 全模式通用（都走 `go()`），无需分支。

### 总览 Overview（缩略图网格）
- 进入：把每页 children 包进 `.slide-inner`（`position:absolute; width:100vw;height:100vh`，并按基调重建内部布局 `display:flex/padding`，否则 `flex:1` 失父→内容塌成一团）；`body.overview` 把 `#deck` 变 `display:grid`（3 列），`.slide` 变缩略框（`overflow:hidden`）；JS 给 `.slide-inner` 加 `transform:scale(缩略框宽/视口宽)`。
- **缩略框比例 = 当前视窗比例**（不强制 16:9）：框高 JS 设为 `缩略框宽 × 视口高/视口宽`，inner 左上对齐按宽缩放 → 每页完整缩小、不裁不留缝（精确预览）。
  - ⚠️ **别强制 16:9**：页面用 `vw/vh`=窗口比例，窗口非 16:9 时强制 16:9 必然「裁边」或「留黑缝」二选一。且 `aspect-ratio:16/9` 在带 `height:100vh` 的 `.slide` 上会被忽略（失效）→ 想要固定比例只能用 `padding-top:%` 写法。
- 点缩略图跳到该页并退出；`body.overview #panel,#toggle{display:none!important}` 隐藏调色入口（否则它会浮在概览上）。

### 居中型页的竖向平衡（`.body-area.vc` + `balanceHeads()`）
- `.head` 在文档流里占空间，`.foot`/`.ucd` 是绝对定位不占空间——所以"居中型"页（内容是个居中块，如数据卡/甘特/2×2 矩阵/sm2 图文/竞品对照）若只靠 `justify-content:center`，净效果会偏上或偏下，且固定 `padding-bottom:Nvh` 这种猜测值在不同页眉高度/窗口宽高比下都对不上。
- **正确做法**：给这类页的 `.body-area` 加 `.vc` 修饰类，JS `balanceHeads()` **直接量两个可见空白**——「页眉下沿→内容顶」(`topGap`) 和「内容底→页脚上沿」(`botGap`)——让它们相等。⚠️ **别拿页眉高度当 padding-bottom**（直觉上"页眉占了多少空间就补多少"，试过，系统性补过头：页眉的留白已经是它自己的 `margin-bottom`，不需要重复补偿，真正缺的只是页脚 inset 那一截）。两者之差是 padding 的线性函数（斜率恰为 -1，因为 `justify-content:center` 对称分担任何 padding 变化），所以一步公式即可、不用试错：`newPad = 当前 padding-bottom + (topGap − botGap)`（`resize`、`exitOverview()`、首屏 `requestAnimationFrame` 时重算）。
- **VOC 墙作为整体垂直居中**：VOC 卡片组按内容自然定高，在页眉与页脚之间平衡上下留白；`.voc-wall` 不应使用 `flex:1` 撑满主体，否则列里的卡片仍贴顶部。卡片太多无法完整居中时，精简或拆页。其他旅程 / 画像等组件仍按实际内容是否填满主体来选择布局，不按组件名称机械分类。
- ⚠️ **`.vc` 只解决 padding，不解决 `justify-content`**：若该页内容组是 `flex:0 0 auto`（不撑满高度，如竞品卡+对策条），`.body-area` 基类本身要带 `justify-content:center` 才能整体居中——模板的 `.body-area` 基类已带，自定义页别手滑去掉。
- **容器和可见内容必须一起检查**：`.voc-wall` 按实际卡片组高度布局（如 `flex:0 1 auto`），再由 `.body-area` 居中；仅给 `.body-area` 加 `.vc` 而保留撑满主体的内容容器，无法让墙内卡片垂直居中。`column-count` 瀑布墙须在实际视口复核分列与阅读顺序；必要时用适合内容的网格布局，不能为了居中破坏排布。
- **平衡函数必须量到真实边界**：确认 `balanceHeads()` 的选择器匹配该页真实的页眉、页脚和内容组；若使用 `.report-foot` 等自定义页脚须调整选择器，并以实际可见卡片的上下边界验证，不能只看撑满容器的外框。无页脚时以实际底部安全边界作为参照。视窗缩放、字体加载完成及退出概览后重算并检查；空间不足时优先精简或拆页，避免裁切。

## 多分册 → 单 index.html（推荐工作流）

一份完整汇报常拆成几个源文件各自维护（如 `cover.html` / `gray.html` / `glow.html`），最后用一个 **`build_index.py`** 合成单 `index.html`。这样每册可单独预览，合并版统一翻页/字体/字号。

### 合并的三个关键

1. **按标记抽取，别用硬编码行号**（源文件会增删行）：
   ```python
   def style_of(t): return t.split('<style>',1)[1].split('</style>',1)[0]
   # 用 HTML 解析器按 #deck > .slide 选正式页，排除可选示例与控制栏
   from bs4 import BeautifulSoup
   slides = ''.join(map(str, BeautifulSoup(t, 'html.parser').select('#deck > .slide')))
   ```
2. **作用域化每册的 `.slide` 规则**，避免各册底色/内边距互相覆盖：
   - A 册：把 `.slide{...}` 改成 `.slide.s-gray{...}`，section 加 `class="slide s-gray"`。
   - B 册：把该册 CSS 里**所有** `.slide` 替换成 `.slide.s-glow`（连 `.slide .x` 后代选择器一起），section 加 `s-glow`。
   - 然后提供一个**统一层**（拼在所有分册 CSS 之后，靠"置后 + 必要时 !important"取胜）：统一的 `*` / `html,body`（鸿蒙字体 + body 作 scroll-snap 滚动容器）/ `#deck`（竖向块流）/ `.slide`（snap 几何）/ `#controls`·`.nav-dots`（含 `body.on-dark` 变体）/ 总览 CSS / 字号 ramp 落地。⚠️ 各分册自带的横向 `#deck{display:flex}` 和 `html,body{overflow:hidden;height:100%}` 必须被统一层显式盖掉（`#deck{display:block}` + `body{overflow:hidden auto}`），否则会横排/snap 失效。
3. **脚本合一**：各册都有 `deck/slides/idx` 等会重复声明 → 只保留**一份**当前页机制（IntersectionObserver）+ `go()`(scrollIntoView) + 控制栏/键盘/总览/全屏；各册专属逻辑（图表 init、黑底调色面板）保留但**对不属于它的页面惰性**（用 `data-chapter` 判空跳过）。

### 字号 token 的坑

字号 ramp `:root` token **要写进每个会用到它的源文件**（否则单开该分册时 `var(--fs-*)` 失效）。合并版的统一层再定义一遍同值即可（重复无害）。

### 黑底光晕调色面板 + 持久记忆

黑底设计点基调可挂一个调色面板（仅**章节封面页**显示；翻页时 `go()` 用 `appendChild` 把 `#panel`/`#toggle` 挂进当前章节封面 slide）。每章一组色值存在 JS 对象 `chapters`，写到每页 inline `--glow-*` 变量（各章互不串色）。

**持久记忆**：用 `localStorage`——
```js
const GLOW_KEY='deck-glow-chapters';
try{const sv=localStorage.getItem(GLOW_KEY);if(sv){const o=JSON.parse(sv);
  Object.keys(o).forEach(k=>{if(chapters[k])Object.assign(chapters[k],o[k]);});}}catch(e){}  // 加载时恢复
function saveChapters(){try{localStorage.setItem(GLOW_KEY,JSON.stringify(chapters));}catch(e){}}
// 在 apply()（每次调色变更都会调用）里调 saveChapters() → 这次调好下次打开自动恢复
```
模板 `assets/deck-template.html` 与合并版 `build_index.py` 都已内置。注意 `localStorage` 按 origin 存：`file://` 本地可用、GitHub Pages 同域可用。

### 字体加载

鸿蒙黑体走 jsDelivr CDN 的 @font-face（其 CSS 内部用相对路径 `../fonts/`，会自动从同一 CDN 取 woff2）。需要离线就把 woff2 下载到本地 `lib/fonts/` 并改 @font-face 的 url。
