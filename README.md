# AI 根据电影原片还原拍摄现场：电影拍摄还原类 skill 合集

只给 AI 一段成片，没有分镜，也没有现场照，让它倒推出这场戏是怎么拍出来的：机位在哪、怎么动，人怎么走，光从哪来，演员穿什么，屋里摆了哪些道具。然后在 Blender 里把现场搭回去，再用同样的机位“重拍”一遍，和原片逐帧对照。

这个仓库收录了 9 个可复用的 Claude skill，按剧组分工分成六类：拍摄现场、灯光、服装、美术道具、化妆、拉片：

| 类别 | Skill | 一句话 | 案例 |
|---|---|---|---|
| 🎥 **拍摄现场 · 长镜头** | [`film-set-longtake`](skills/film-set-longtake/SKILL.md) | 一台摄影机走完一条街，逐帧还原它的运动轨迹 | 《大事件》（2004）开场一镜到底，6′47″；《爱乐之城》（2016）开场高速路，三条素材拼成的“长镜头” |
| 🎬 **拍摄现场 · 多镜头** | [`film-set-multicam`](skills/film-set-multicam/SKILL.md) | 把剪碎的镜头拼回一个房间，画出全部机位和灯位 | 《周处除三害》（2023）灵修堂，138 个镜头；《让子弹飞》（2010）鸿门宴，308 个镜头；《奥德赛》（2026）大厅复仇，310 个镜头 → 34 个机位 |
| 🎞️ **拍摄现场 · 多镜头 + 剧组** | [`film-set-multicam-crew`](skills/film-set-multicam-crew/SKILL.md) | 在机位之外，再推出分几轮拍、每个镜头的摄影参数，搭出有演员走位和剧组的完整现场 | 《婚姻故事》（2019）公寓争吵戏，147 个镜头 → 30 个机位、14 轮拍摄 |
| 💡 **灯光组** | [`film-lighting-breakdown`](skills/film-lighting-breakdown/SKILL.md) | 单镜头从全黑开始逐层加光；或整段戏的照明方案还原，全景逐盏点灯 | 《边境杀手》（2015）开场突袭戏；需要先用上面的 skill 搭好场景和灯位 |
| 👗 **服装组** | [`film-costume-reconstruction`](skills/film-costume-reconstruction/SKILL.md) | 逐镜头核对主角穿过几件衣服，原片截图 → GPT-image-2 产品图 → Rodin 3D，出 3D 转台 + 工艺卡片的卡点视频和服装清单 | 《花样年华》（2000）苏丽珍旗袍 19 件；《爱乐之城》（2016）米娅和塞巴斯蒂安每次见面的 41 套穿搭 |
| 🪑 **美术道具组** | [`film-props-reconstruction`](skills/film-props-reconstruction/SKILL.md) | 服装、实物道具、墙地面做旧全部列出并做成 3D；每件道具出场时，从原片里的位置拉一根线连到它的 3D 卡片，定格时满屏连线 | 《布达佩斯大饭店》（2014）4 场戏，75 项道具 |
| 💄 **化妆组** | [`film-makeup-reconstruction`](skills/film-makeup-reconstruction/SKILL.md) | 查幕后资料列出假体、发套、眼镜和彩妆的分层清单，3D 头模先逐层卸妆、再逐层上妆，每一步把原片里的证据点连到头模上 | 《至暗时刻》（2017）加里·奥德曼变成丘吉尔，11 步 |
| 📋 **拉片 · 图文报告** | [`film-shot-by-shot-breakdown`](skills/film-shot-by-shot-breakdown/SKILL.md) | 整部片逐镜拉片：镜头边界检测得到真实镜头时长，逐镜写景别、运动、内容、台词和视听分析，出 HTML/PDF 报告 | 《霸王别姬》1331 镜、《爱丁顿》825 镜等 |
| 🎞️ **拉片 · 视频** | [`film-shot-by-shot-video`](skills/film-shot-by-shot-video/SKILL.md) | 一段戏做成拉片视频：景别、镜头运动、布光、色调直接标在原片画面上（人物轮廓 + 光源/主色指引线），下方是剧情、表演、声音、分析注释，另出拉片笔记 | 《可能的爱》（2026）16分28秒，56 个镜头 |

**怎么选**：想知道“机位和走位”，看拍摄现场三件套（先数剪辑点，见下文）；想知道“光”，用灯光组；想知道“穿什么、摆什么”，用服装组和美术道具组；想知道“这张脸是怎么化出来的”，用化妆组；只想先把整部片拆成镜头表，用拉片图文报告；想发一条能直接看的拉片视频，用视频拉片。拉片报告也可以当其他 skill 的第一步，用来挑要还原的段落。

<table>
<tr>
<td width="50%" align="center"><img src="docs/images/long-take/hero.gif" alt="《大事件》：上为原片，下为还原的拍摄现场，吊臂沿劫匪楼外墙升起"></td>
<td width="50%" align="center"><img src="docs/images/multishot/hero.gif" alt="《周处除三害》：成片每切一个镜头，俯视现场里对应的机位就亮起来"></td>
</tr>
<tr>
<td align="center"><b>长镜头</b>：上为原片，下为还原的拍摄现场<br>9768 帧，每一帧的机位都和原片对得上</td>
<td align="center"><b>多镜头</b>：成片切到哪个镜头，俯视图里对应的机位就亮起来<br>138 个镜头，只来自 25 个机位</td>
</tr>
</table>

这些项目全程只用了 Claude：它读片源、写代码、跑计算，再通过 Blender MCP 插件在 Blender 里建模、渲染。人只做两件事：提要求，挑毛病。

**目录**

- [两种思路，分别适合什么样的片段](#两种思路分别适合什么样的片段)
- [长镜头还原：一台摄影机，走完一条街](#长镜头还原一台摄影机走完一条街)
- [多镜头还原：138 个镜头，拼回一个房间](#多镜头还原138-个镜头拼回一个房间)
- [一组图看懂：服装、道具、灯光怎么还原](#一组图看懂服装道具灯光怎么还原)
- [其他几个 skill：灯光、服装、道具、化妆、拉片](#其他几个-skill灯光服装道具化妆拉片)
- [怎么使用这些 skill](#怎么使用这些-skill)
- [仓库结构](#仓库结构)
- [几点体会](#几点体会)
- [English summary](#english-summary)

---

## 两种思路，分别适合什么样的片段

两种思路要回答的问题不一样。

- **长镜头**问的是：**摄影机每一帧在哪，怎么走？** 还原的是一条连续的机位轨迹，人物也要逐个按原片走位摆回去。
- **多镜头**问的是：**每个镜头是哪台机拍的，机位和灯怎么布？** 还原的是一张固定的俯视现场图，成片放到哪个镜头，图上就亮哪台机。

### 怎么选

**先数剪辑点。**

- 一个镜头持续一两分钟以上，摄影机一直在动 → 长镜头还原。
- 很多短镜头切来切去，但空间一直是同一个 → 多镜头还原。
- 一场戏两者都有，比如群戏中间夹着一段长镜头 → 用多镜头还原画出整场戏的俯视图，再对其中那段长镜头单独跑长镜头流程。

### 对比

| | 长镜头还原 | 多镜头群戏还原 |
|---|---|---|
| **适合的片段** | 一镜到底、剪辑很少；摄影机连续运动（吊臂、轨道、斯坦尼康、手持跟拍、车拍）；空间是摄影机一路“走”出来的：街道、楼道、穿过好几个房间、室内外来回 | 多机位剪辑的一场戏；空间相对固定：房间、礼堂、餐厅、法庭、审讯室、车厢、天台；镜头多也没关系，几十到上百个都行 |
| **典型场景** | 街头调度、跟着人物穿行的长镜头、“伪一镜到底”（隐藏剪辑点分段处理） | 对峙、群戏、饭局、审讯、会议、枪战、舞台演出 |
| **画面里需要有** | 足够多不动的结构（楼面、门窗、车、家具）给 SfM 抓特征点；站着的人或停着的车，用来定比例 | 能当尺子的固定物（门框、窗、空调、舞台、桌椅、画像）；最好有全景或大全景交代空间 |
| **还原单位** | 一条连续的机位轨迹 `cam(f)`，单位米 | 机位方案（setup），A、B、C… 编号 |
| **核心方法** | 全片 SfM + 消失点定焦距和重力 + 人和车的尺寸定比例 + 手工关键帧补洞 | 剪辑点检测 + 按构图归并机位 + 房间参数化联合 BA + 逐机位 PnP |
| **人物** | 逐个识别、追踪、定身份，按原片走位摆放 | 群演按座位批量摆，只给主角走位 |
| **灯光** | 不是重点（外景用阴天 HDRI） | 输出灯光表，每盏灯写明证据和可信度 |
| **成片版式** | 上：摄影机身后视角（带吊臂、取景框）｜中：原片｜下：剧情和镜头说明 | 上：原片｜中：滚动的机位时间轴｜下：俯视现场 + 机位说明 |
| **工作量** | 大：SfM 会断成好几段，人物要逐个摆，通常审片 2–3 轮，整片渲染约 3 小时 | 中：机位归并和读标定点主要靠人眼，1–2 小时；从丢进片源到第一版视频约两个小时 |

### 不太适合，或者要打折扣的片段

- **大面积暗部、烟雾、水面、纯色背景**：SfM 抓不到特征点，长镜头流程会大量依赖手工关键帧。
- **只有特写、看不到环境**：空间信息太少，机位只能按“离人多远、多高、朝哪”推断，可信度低。
- **大量 CG 或绿幕合成**：画面里的空间本身是合成的，倒推出的“现场”并不存在。
- **空间不停切换的段落**（追逐、蒙太奇）：画不出一张固定的俯视图，多镜头流程不适用；只能拆成几个空间分别做。
- **频繁变焦的长镜头**：焦距不再固定，要逐段求焦距，工作量明显增加。
- **方案是边拍边“长”出来的导演**（比如王家卫）：机位和光能倒推出来，但那是替他事后整理的结果，不是当时的“方案”。拿来当教材时要说清楚。

### 两种思路共用的三个关键

1. **先找尺子。** 成片里没有尺寸，比例全靠已知大小的东西：人的身高（约 1.70–1.80 m）、车身（约 4.3 × 1.7 × 1.45 m）、门框、空调柜。
2. **线框投回原片，几秒验收一轮。** 不用等 Blender 渲染：把楼面、车、门框的线框直接投到原片帧上，对不上就改机位，重跑。
3. **同机位渲染，并排对照。** 在 3D 场景里放一台和原片同位置、同焦距的“验收摄影机”，渲染出来和原片并排看。看不到证据的地方标“推断”或“推测”，不把推断说成事实。

---

## 长镜头还原：一台摄影机，走完一条街

> 案例：杜琪峰《大事件》（2004）开场，原片 01:20.8–08:07.7，一镜到底，407 秒、9768 帧。
> 完整方法见 [`skills/film-set-longtake/SKILL.md`](skills/film-set-longtake/SKILL.md)，每一步的命令和参数见 [`references/pipeline.md`](skills/film-set-longtake/references/pipeline.md)。

### Step 1 · 认出每一个人、每一辆车

先切出镜头、去黑边，每 3 帧抽一张图。用 YOLOX 逐帧框出人和车（整帧跑一遍，再切成 3 块瓦片跑一遍，远处的小人物也能框到），再用 MediaPipe 标出骨骼关节。

然后在图像里把框连成短轨迹，原则是**宁可断开，也不要把两个人串成一个**。最后由 Claude 看截图，给每条轨迹标身份：劫匪、便衣、巡警、路人。自动重识别在换角度、被遮挡时很容易串错，所以这一步交给“看图”。

![目标检测 + 人体姿态，给画面里的每个人和车打上标签](docs/images/long-take/01-detect.jpg)

### Step 2 · 算出摄影机每一帧在哪

这是最难、也最有意思的一步。

一开始 AI 是凭画面“目测”机位，误差好几米。后来改用 **SfM（运动恢复结构）**：从 3000 多张画面里，反算出约 25 万个三维点，以及每一帧摄影机的位置和朝向。

- **焦距**：用两个互相垂直的消失点求，长镜头通常是定焦，《大事件》算出水平视角约 42°。
- **重力方向**：用每帧的竖直消失点，把模型“扶正”。
- **比例**：用站着的人（脚在地上，头顶在脚正上方 1.70 m）和停着的车，把 SfM 的单位校成米。
- **断段**：暗处、快速甩镜、穿窗进屋的地方 SfM 一定会断。每一段单独对齐到世界坐标，中间断掉的部分用门框、窗台、车身角点手工解出关键帧，再插值连起来。

![摄影机完整运动轨迹，颜色从青到橙表示时间先后](docs/images/long-take/02-camera-path.jpg)

### Step 3 · 搭街

先用接触印样（每 2 秒一张）把摄影机经过的东西按顺序列成**勘景清单**：每栋楼、门洞、窗口、楼梯、店铺、修路区、车辆、路口形状。然后用一个 Python 脚本在 Blender 里生成整条街，改完重跑就行。

摄影机会钻进去的地方（车内、劫匪的房间、楼梯间）要建出内部。

![按透视搭出楼房、店铺、修路区、电车轨道和丁字路口](docs/images/long-take/03-street.jpg)

### Step 4 · 把每个人摆回地面

从机位沿着脚点像素打一条射线，求它和地面的交点，就是这个人此刻站的位置。脚被画面切掉时改用头顶高度反推距离；算到墙里或车里的点，沿视线滑回墙面或车身边上。朝向优先用 3D 骨骼的肩、髋方向，没有就用运动方向。

![左上是俯视走位，右侧是原片与 3D 还原，下方是吊臂摄影机在街上的样子](docs/images/long-take/04-people.jpg)

### Step 5 · 同机位对照，逐页审片

在 Blender 里放一台和原片同位置、同焦距的验收摄影机，每 3 秒抽一帧，和原片并排排成 PDF，一共 136 组。人逐页挑错，按“第几页第几帧”反馈，AI 逐条落实到改机位、补道具、改走位或改朝向。

![左原片，右为同一机位的 3D 渲染](docs/images/long-take/05-compare.jpg)

### Step 6 · 按反馈迭代

三轮审片里，大半问题是“漏了东西”：门、楼梯、身后的门、窗口里要探出的人、整个丁字路口。

还有个好笑的 bug：镜头钻进车里时，AI 把整辆车藏了起来，车里坐着的两个便衣也跟着“消失”。后来它给车补上了内饰：机位在车里时隐藏车壳、只显示车内。

![三处改动：左原片、中第一版、右修正后](docs/images/long-take/06-iterate.jpg)

### Step 7 · 从摄影机身后看，渲染成片

最后换一个视角，站在摄影机身后看：吊臂、轨道车、取景框都在画面里。EEVEE 渲染 9768 帧约 3 小时，再和原片、字幕条分段合成。

<table>
<tr>
<td width="58%"><img src="docs/images/long-take/07-behind-camera.jpg" alt="吊臂沿劫匪楼外墙升起、贴车窗、越过车顶、丁字路口"></td>
<td width="42%"><img src="docs/images/long-take/07-behind-camera.gif" alt="吊臂带着摄影机越过车顶"></td>
</tr>
</table>

成片：1080×1488，上层是拍摄现场，中层是原片，底部每个段落一句剧情、一句镜头运动。

<img src="docs/images/long-take/08-final.jpg" width="600" alt="《大事件》开场长镜头拍摄现场还原：成片版式和整个流程">

### 第二个案例：《爱乐之城》开场高速路

《爱乐之城》（2016）开场的高速路歌舞（原片 00:25–04:47，约 262 秒）看起来一镜到底，实际是三条素材拼起来的，画面里有几十辆车、上百个人。这次 skill 补上了几块：先查幕后资料确认接缝和器材，再动手；每条素材单独算一段机位曲线，接缝处不做平滑；车和人逐个编号排走位表；把摇臂、平台车和摄影师也建出来。成片是 1080×1440：上面是原片，下面是拍摄现场，左侧小图是车道俯视，标出当前是第几条素材、用的什么器材和镜头。

<table>
<tr>
<td width="36%"><img src="docs/images/long-take/09-lalaland.gif" alt="《爱乐之城》开场：摇臂越过车顶，跟着跳舞的人移动"></td>
<td width="32%"><img src="docs/images/long-take/09-lalaland-crane.jpg" alt="第二条素材：摇臂从中央护栏上方甩下来，回看红车"></td>
<td width="32%"><img src="docs/images/long-take/10-lalaland-crowd.jpg" alt="后门拉开，车厢里是一支乐队，人群涌进画面"></td>
</tr>
</table>

---

## 多镜头还原：138 个镜头，拼回一个房间

> 案例：《周处除三害》（2023）灵修堂，原片 1:45:06.6–1:52:50.1，7′43″，138 个镜头 → 25 个机位方案、9 组光源。
> 完整方法见 [`skills/film-set-multicam/SKILL.md`](skills/film-set-multicam/SKILL.md)。

长镜头是跟着一台机走，多镜头反过来：要把一堆碎片拼回同一个空间。

先说清楚一个上限：**成片里分不出“几台机同时拍”和“一台机换位置分几次拍”**。所以还原的单位是“机位方案”，只有在有证据时才注明“推断为双机同拍”。

### Step 1 · 拆镜头

前后两帧突然变化的地方就是剪辑点。但枪口闪光也会让画面突变，所以 AI 会看几帧之后画面会不会“弹回来”：弹回来的是闪光，不是剪辑。这场屠杀戏一共排除了 22 处枪口闪光，逐页看过镜头表后又合并了 12 处误切，最后得到 138 个镜头。

再用光流统计每个镜头的运动：变焦、手持抖动、视差，分辨出推拉、手持、轨道和固定机位。

![橙点是剪辑点，黄叉是被排除的枪口闪光；下方是全部 138 个镜头](docs/images/multishot/01-cuts.jpg)

### Step 2 · 归机位

背景构图一样（同一面墙、同一组物体的相对位置）、景别接近，就是同一个机位；同一机位换焦段也还算一个。138 个镜头归成 25 个机位。

SfM 也提供了硬证据：同机位的镜头，反算出的摄影机中心几乎重合。

结论很有意思：近一半的出画时长，来自两台背靠背架在人群中间的长焦摄影机，一台朝门，一台朝台。

![同一机位的镜头排成一行；下方是 25 个机位在现场的位置](docs/images/multishot/02-setups.jpg)

### Step 3 · 拿画面当尺子

没有图纸，就拿不会动的东西当尺子：门框四角、空调柜、画像、舞台边、侧门，再加上主角约 1.8 米的身高。给每个点起名字，坐标写成房间尺寸的函数，在多个镜头里一起解，解出礼堂约 10.4 × 22.6 米。

AI 还查到了协拍资料：这里是台北旧士林分局的礼堂实景，剧组在地上铺了轨道。

![门框、空调柜和人的身高，就是尺子](docs/images/multishot/03-ruler.jpg)

### Step 4 · 把房间“套”回每个镜头

房间尺寸定下来后，逐个机位解出位置、高度、朝向和焦距。几个要点：

- 长焦和厅深是耦合的，单一起点很容易解到“摄影机跑到房间外面”，所以要多起点求解，再挑残差小、并且物理上合理的解。
- 没有标定点的手持近景，按画面内容推断位置，可信度标“低”。

验收的办法是把礼堂线框投回原片，严丝合缝就说明算对了。

![原片与线框来回切换](docs/images/multishot/04-wireframe.gif)

意外的发现：门口那组主角的镜头，是从舞台上用长焦隔着整个大厅拍的，所以人群被压得很扁。

### Step 5 · 推灯光

逐类写证据：

- 两侧大窗加纱帘，就是两只巨大的柔光箱，礼堂因此又亮又“圣洁”；
- 天花灯盘、壁灯、画像背光、发光的石雕，这些画内能看到的实用光，可信度高；
- 门洞后挂着黑幕，让主角从背景里“跳”出来。

看不到证据的灯，一律标“推测”。

![画面里能找到的光源：窗光、壁灯、画像背光、发光石雕、门洞黑幕](docs/images/multishot/05-light.jpg)

### Step 6 · 在 Blender 里搭现场

所有数据放在一个 `plan_data.json` 里：机位、镜头、主角走位、灯、人。Blender 构建脚本据此 1:1 搭出礼堂，摆进 25 台机（机身、视锥、三脚架或手持操作员）和 162 个群演。群演按座位批量生成，中间留出主角通道。

![处决段落用到的 10 台机和取景范围；对峙段落的机位集中在人群中和舞台上](docs/images/multishot/06-build.jpg)

### Step 7 · 同机位“重拍”一遍

用算出的机位在 3D 里重新“拍”一遍，和原片并排对比。低可信度的手持近景对不上是正常的，交付时会写明。

![左原片，右为同机位重新渲染](docs/images/multishot/07-verify.jpg)

### Step 8 · 合成教学视频和方案图

每个镜头渲染一张俯视图，记下每台机、每个人物、每盏灯在画面上的锚点，再合成 1080×1560 的面板：上面是原片，中间是滚动的机位时间轴，下面是俯视现场和机位说明。

<table>
<tr>
<td width="45%"><img src="docs/images/multishot/08-final-frame.jpg" alt="成片的一帧：原片、机位时间轴、俯视现场、机位说明"></td>
<td width="55%"><img src="docs/images/multishot/08-execution.gif" alt="处决段落的对称大全：N 机离地只有 1 米"></td>
</tr>
</table>

另外还会出一张总图：全部机位和灯光的俯视渲染，加上摄影机方案表和灯光方案表。

<img src="docs/images/multishot/09-overview.jpg" width="700" alt="《周处除三害》灵修堂拍摄现场还原总图：25 个机位方案、9 组光源">

### 另一个案例：《奥德赛》大厅复仇

诺兰《奥德赛》（2026）结尾的比弓和大厅复仇（原片 2:30:04–2:41:44），310 个镜头归成 34 个机位。每个镜头都列出景别、IMAX 焦距（附 S35 等效焦距）、推测光圈、机高、支架和运动，下方俯视现场里当前机位的取景范围会亮起来，右上角小图画出人物动线。另交镜头对照表 CSV 和同机位验收 PDF。

<table>
<tr>
<td width="36%"><img src="docs/images/multishot/10-odyssey.gif" alt="《奥德赛》大厅复仇：成片切到哪个镜头，俯视现场里对应机位的取景范围就亮起来"></td>
<td width="32%"><img src="docs/images/multishot/10-odyssey-closeup.jpg" alt="镜头 #49：中景，约 50mm，T2，IMAX 肩扛"></td>
<td width="32%"><img src="docs/images/multishot/11-odyssey-handheld.jpg" alt="镜头 #302：特写，约 80mm，T1.4，手持跟拍"></td>
</tr>
</table>

## 一组图看懂：服装、道具、灯光怎么还原

服装、美术道具、灯光三个 skill 的流程和成果，做成了 18 张竖图（1080×1440）：《花样年华》的旗袍、《布达佩斯大饭店》的道具、《边境杀手》的照明方案，每个部门 5 张，前面是总流程，最后是复盘。图里的检测框、尺寸、测光档数和表格都来自项目的实际数据。点开可以看大图。

<table>
<tr>
<td width="33%"><a href="docs/images/departments/01-cover.jpg"><img src="docs/images/departments/01-cover.jpg" alt="封面：三部电影，三个部门"></a></td>
<td width="33%"><a href="docs/images/departments/02-pipeline.jpg"><img src="docs/images/departments/02-pipeline.jpg" alt="总流程：看片 → 识别 → 考据 → 生成 3D → Blender → 交付"></a></td>
<td width="33%"><a href="docs/images/departments/03-costume-shots.jpg"><img src="docs/images/departments/03-costume-shots.jpg" alt="服装 ①：505 个镜头逐格过，只认苏丽珍本人"></a></td>
</tr>
<tr>
<td align="center"><b>封面</b><br>三部电影，三个部门</td>
<td align="center"><b>总流程</b><br>看片 → 识别 → 考据 → 生成 3D → Blender → 交付</td>
<td align="center"><b>服装 ①</b><br>505 个镜头逐格过，只认苏丽珍本人</td>
</tr>
<tr>
<td width="33%"><a href="docs/images/departments/04-costume-detail.jpg"><img src="docs/images/departments/04-costume-detail.jpg" alt="服装 ②：一帧画面拆成 12 个部位，标实测 / 推断"></a></td>
<td width="33%"><a href="docs/images/departments/05-costume-3d.jpg"><img src="docs/images/departments/05-costume-3d.jpg" alt="服装 ③：截图 → GPT-image-2 产品图 → Rodin 3D"></a></td>
<td width="33%"><a href="docs/images/departments/06-costume-qa.jpg"><img src="docs/images/departments/06-costume-qa.jpg" alt="服装 ④：逐件对照原片，丢了细节就改提示词重跑"></a></td>
</tr>
<tr>
<td align="center"><b>服装 ②</b><br>一帧画面拆成 12 个部位，标实测 / 推断</td>
<td align="center"><b>服装 ③</b><br>截图 → GPT-image-2 产品图 → Rodin 3D</td>
<td align="center"><b>服装 ④</b><br>逐件对照原片，丢了细节就改提示词重跑</td>
</tr>
<tr>
<td width="33%"><a href="docs/images/departments/07-costume-output.jpg"><img src="docs/images/departments/07-costume-output.jpg" alt="服装 ⑤：19 件旗袍的 3D、工艺卡和交付物"></a></td>
<td width="33%"><a href="docs/images/departments/08-props-detect.jpg"><img src="docs/images/departments/08-props-detect.jpg" alt="道具 ①：49 秒里圈出 75 项，按场编号"></a></td>
<td width="33%"><a href="docs/images/departments/09-props-era.jpg"><img src="docs/images/departments/09-props-era.jpg" alt="道具 ②：每件写清年代、材质和形制"></a></td>
</tr>
<tr>
<td align="center"><b>服装 ⑤</b><br>19 件旗袍的 3D、工艺卡和交付物</td>
<td align="center"><b>道具 ①</b><br>49 秒里圈出 75 项，按场编号</td>
<td align="center"><b>道具 ②</b><br>每件写清年代、材质和形制</td>
</tr>
<tr>
<td width="33%"><a href="docs/images/departments/10-props-3d.jpg"><img src="docs/images/departments/10-props-3d.jpg" alt="道具 ③：截图 → 产品图 → 3D，以及两次翻车"></a></td>
<td width="33%"><a href="docs/images/departments/11-props-ageing.jpg"><img src="docs/images/departments/11-props-ageing.jpg" alt="道具 ④：墙地面做旧拆成 4 道工序的样板"></a></td>
<td width="33%"><a href="docs/images/departments/12-props-output.jpg"><img src="docs/images/departments/12-props-output.jpg" alt="道具 ⑤：75 项总览、标注图和清单"></a></td>
</tr>
<tr>
<td align="center"><b>道具 ③</b><br>截图 → 产品图 → 3D，以及两次翻车</td>
<td align="center"><b>道具 ④</b><br>墙地面做旧拆成 4 道工序的样板</td>
<td align="center"><b>道具 ⑤</b><br>75 项总览、标注图和清单</td>
</tr>
<tr>
<td width="33%"><a href="docs/images/departments/13-light-question.jpg"><img src="docs/images/departments/13-light-question.jpg" alt="灯光 ①：「正午阳光」其实是窗外的 12K 灯"></a></td>
<td width="33%"><a href="docs/images/departments/14-light-cameras.jpg"><img src="docs/images/departments/14-light-cameras.jpg" alt="灯光 ②：69 个镜头 → 29 个机位方案"></a></td>
<td width="33%"><a href="docs/images/departments/15-light-stage.jpg"><img src="docs/images/departments/15-light-stage.jpg" alt="灯光 ③：按 Deakins 布光图重建整个棚"></a></td>
</tr>
<tr>
<td align="center"><b>灯光 ①</b><br>「正午阳光」其实是窗外的 12K 灯</td>
<td align="center"><b>灯光 ②</b><br>69 个镜头 → 29 个机位方案</td>
<td align="center"><b>灯光 ③</b><br>按 Deakins 布光图重建整个棚</td>
</tr>
<tr>
<td width="33%"><a href="docs/images/departments/16-light-layers.jpg"><img src="docs/images/departments/16-light-layers.jpg" alt="灯光 ④：从全黑开始逐层点灯，和原片对照"></a></td>
<td width="33%"><a href="docs/images/departments/17-light-output.jpg"><img src="docs/images/departments/17-light-output.jpg" alt="灯光 ⑤：教学视频、灯光表和同机位验收"></a></td>
<td width="33%"><a href="docs/images/departments/18-recap.jpg"><img src="docs/images/departments/18-recap.jpg" alt="复盘：AI 做了什么，人做了什么，6 条经验"></a></td>
</tr>
<tr>
<td align="center"><b>灯光 ④</b><br>从全黑开始逐层点灯，和原片对照</td>
<td align="center"><b>灯光 ⑤</b><br>教学视频、灯光表和同机位验收</td>
<td align="center"><b>复盘</b><br>AI 做了什么，人做了什么，6 条经验</td>
</tr>
</table>

## 其他几个 skill：灯光、服装、道具、化妆、拉片

下面几个 skill（视频拉片除外）目前只有 `SKILL.md`，方法、参数和踩过的坑都写在正文里。

### 💡 灯光组：`film-lighting-breakdown`

两种形式：

- **单镜头布光拆解**：竖版 25–30 秒，从上到下四层：原片、同机位同景别的 3D、带灯具的拍摄现场、技术参数。从全黑开始，一道光一道光加上去，每层先“单独看这一层”，再前后划屏对比，最后和原片对照。
- **整段戏照明方案还原**：整段原片 + 每个镜头一张 3D 静帧 + 整个棚的全景逐盏点灯，看清“整体方案怎么落到每个房间”。

前提是已经有这场戏的 3D 场景和灯位，通常先用拍摄现场三件套搭好，灯位尽量来自摄影师公开的布光图或访谈。

### 👗 服装组：`film-costume-reconstruction`

以《花样年华》苏丽珍的旗袍为例，前后九版，最终 19 件：

1. **逐镜头数件数**：只认主角本人，配角的相近花色、同一件的不同角度都要排除或合并。网上清单只作参考，以原片为准。
2. **原片截图 → GPT-image-2 产品图 → Rodin 图生 3D**：先把剧照变成棚拍产品图（无头人台、正面和背面），再生成 3D。印花、配色的还原度比直接文生 3D 高得多。
3. **Blender 校色**：Rodin 会冲淡颜色，按件调色；补回被抹掉的细微肌理。
4. **成片**：竖版卡点视频，上面是原片，下面是 3D 转台，四周的工艺卡片（领、盘扣、襟、袖、滚边、开衩、用料、尺寸）用引线跟着转台指到对应部位；另交服装组 CSV。

第二个案例换了个讲法，不讲工艺，讲服装怎么跟着人物关系走：《爱乐之城》（2016）按片中顺序剪出米娅和塞巴斯蒂安每一次见面，一共 41 套造型。下方是两人的 3D 全身像，配剧情标签（相遇、争吵、分手……）、简单的服装卡（颜色和款式）、服装设计师 Mary Zophres 的说法和 AI 的解读，上方一条色带记录两人主色的变化。结尾把 41 套排成一排。

<table>
<tr>
<td width="36%"><img src="docs/images/costume/lalaland.gif" alt="《爱乐之城》：每次见面换一套，下方是两人的 3D 全身像和服装卡"></td>
<td width="32%"><img src="docs/images/costume/01-lalaland-look.jpg" alt="第 5 次见面：剧情标签、AI 解读、两人的服装卡和设计师说法"></td>
<td width="32%"><img src="docs/images/costume/02-lalaland-lineup.jpg" alt="结尾：41 套造型排成一排"></td>
</tr>
</table>

### 🪑 美术道具组：`film-props-reconstruction`

以《布达佩斯大饭店》Zero 与 Gustave 的房间、员工食堂等 4 场戏为例（原片 49 秒），列出 75 项：服装 11、实物道具 59、墙地面做旧 5。3D 流程和服装组相同。成片是 1080×1452 竖版：下方是本场道具的卡位网格，开场时全是空格；道具在原片里一出场，就从它的位置拉一根线连到对应的 3D 卡片，卡片留到本场结束。每个标注点逐帧跟踪，镜头推拉横移时连线始终指着道具；卡位按道具在画面里的左右顺序排，连线基本不交叉。每场末尾定格，全部连线同时亮起，结尾是 75 项分类总览；另交带分类和年代的道具清单。（早先的版式是三行道具卡随原片滚动，看不清是哪一件，已经换掉。）

### 💄 化妆组：`film-makeup-reconstruction`

以《至暗时刻》（2017）为例：加里·奥德曼每天要在化妆椅上坐三个多小时，才变成丘吉尔。先查化妆师本人的文章和行业媒体，列出分层清单（开拍前的翻模、雕塑，和每天按顺序的上妆），每一项标证据等级：访谈证实、原片可见或推断。再合并成 11 步：剃头洁肤 → 颈片 → 两片脸颊 → 鼻尖和下巴 → 耳后撑片 → 接缝 → 打底 → 手绘细节 → 定妆眉睫 → 发套 → 戴眼镜。

成片是 1080×1452 竖版：上面是原片，左下是中性 3D 头模（写明不是演员本人），先一步步卸妆，再一步步上妆；右下是这一步用到的道具和产品卡片；每一步在原片上定格，用细线把证据点连到头模上。眼镜是“灵魂”道具：卸妆第一步先摘，上妆最后一步戴上。假体片由两尊头模的差值在 Blender 里切出来，其余道具照旧走截图 → GPT-image-2 → Rodin。另交分层清单 CSV 和证据点标注图。

<table>
<tr>
<td width="36%"><img src="docs/images/makeup/hero.gif" alt="《至暗时刻》：3D 头模逐层卸妆，右侧清单一项项打勾"></td>
<td width="32%"><img src="docs/images/makeup/01-step.jpg" alt="第 6 步：处理接缝，原片定格，证据点连到头模"></td>
<td width="32%"><img src="docs/images/makeup/02-kit.jpg" alt="化妆箱总览：每天上妆要用到的全部道具和产品"></td>
</tr>
</table>

### 📋 拉片：`film-shot-by-shot-breakdown`

把整部电影或剧集拆成逐镜拉片报告：逐秒截帧 → 镜头边界检测（得到每个镜头的真实时长，而不是按固定 10 秒切块）→ 视觉抽检 → 多个 agent 并行逐镜读帧、读硬字幕 → 组装成带首帧图的 HTML/PDF。已经跑过《安李的遗嘱》《爱丁顿》《阿尔及尔之战》《霸王别姬》等长片。

### 🎞️ 视频拉片：`film-shot-by-shot-video`

<p align="center"><img src="docs/images/shot-video/hero.gif" width="480" alt="《可能的爱》视频拉片：人物轮廓逐帧跟随，布光、色调用圆圈和细线指到光源与主色"></p>

在图文拉片的基础上，把一段戏做成可以直接发出去的拉片视频。以《可能的爱》1:39:24–1:55:52 为例：4K 片源在用户电脑上分块转码，云端做三路镜头检测并逐个核验分歧点（56 个镜头），硬字幕分段 OCR 后人工校对，用声音事件分类判断哪里有配乐、哪里只是虫鸣和海浪。每个镜头写 8 项：景别、镜头运动、布光、色调直接标在原片画面上，剧情、表演、声音、分析注释放在下方面板。

画面标注是这个 skill 的重点：YOLOv8 逐帧分割人物，用细白线勾出轮廓来表示景别；布光在光源上画小圆圈，用细线连到说明；色调指向主色区域，标题旁是三个自动取出的主色色块。所有标签按「人物 + 脸 + 亮区 + 硬字幕」的占用图自动找空位，不挡脸。另出一份 Markdown 拉片笔记，含场景结构、镜头总表和逐镜笔记。

<table>
<tr>
<td width="50%"><img src="docs/images/shot-video/01-study.jpg" alt="书房群像长镜头：五个人物轮廓，布光指向窗户"></td>
<td width="50%"><img src="docs/images/shot-video/03-moon.jpg" alt="40 秒的满月空镜：布光圆圈落在月亮上"></td>
</tr>
</table>

---

## 怎么使用这些 skill

### 需要准备

- **Claude**：原项目是在 Claude 桌面 app 里做的。Claude 在云端跑计算，通过关联的电脑读片源、跑 ffmpeg，用 Blender MCP 操作本机的 Blender。
- **Blender** + **Blender MCP 插件**（例如开源的 [blender-mcp](https://github.com/ahujasid/blender-mcp)）：建模和渲染全部通过插件的 `execute_blender_code` 完成。人物网格可以选用插件的 Hyper3D Rodin 生成，素材可以选用 Poly Haven。
- **GPT-image-2**（服装组、美术道具组、化妆组用）：原项目通过 MuleRouter 的接口调用，密钥只用环境变量传，不写进文件。
- **Python 库**：`opencv-python`、`numpy`、`scipy`、`Pillow`、`pycolmap`（SfM），长镜头还要 `onnxruntime`（YOLOX）、`mediapipe`，字幕识别用 `rapidocr-onnxruntime`。
- **ffmpeg**：要烧字幕的话需要带 libass。
- **片源**：你自己合法获得的影片文件。本仓库不提供任何片源。

### 安装

**在 Claude app 里**：把 skill 文件夹打成 zip（zip 的根目录就是这个文件夹），在 Customize → Skills 里上传并启用。详见官方说明：[Use custom skills](https://support.claude.com/en/articles/12512198-use-custom-skills)。

```bash
cd skills
for s in film-*; do zip -r "$s.zip" "$s"; done
```

**在 Claude Code 里**：把文件夹复制到 `~/.claude/skills/`（个人）或项目里的 `.claude/skills/`（项目）。详见 [Claude Code 文档](https://code.claude.com/docs/en/skills)。

```bash
cp -r skills/film-* ~/.claude/skills/
```

### 怎么开口

给够上下文：片源在哪、精确到秒的起止时间码、想要什么样的呈现形式。比如：

```text
/film-set-longtake 还原《大事件》01:20.8–08:07.7 的开场长镜头。
片源在「电影资源」文件夹里。做成上面是拍摄现场（从摄影机身后看）、下面是原片的对照视频。
```

```text
/film-set-multicam 还原《周处除三害》1:45:06–1:52:49 灵修堂这场戏。
把所有机位和灯光都还原出来，做成俯视图；成片切到哪个镜头，就亮哪台机。
```

接下来，AI 会先和你确认范围、版式和精度，重活开工前会先给计划和预计耗时。你要做的主要是审片：看同机位对照 PDF，按“第几页第几帧”指出不对的地方。

### 关于脚本

`scripts/` 里是长镜头、多镜头两个项目实际跑过的代码。路径、时间码、房间尺寸、机位参数都是那部片子的，换片时要逐项改。建议先读 `SKILL.md`，做到某一步时再看对应的脚本。脚本索引：

- 长镜头：[`skills/film-set-longtake/scripts/README.md`](skills/film-set-longtake/scripts/README.md)
- 多镜头：[`skills/film-set-multicam/README.md`](skills/film-set-multicam/README.md)
- 视频拉片：[`skills/film-shot-by-shot-video/README.md`](skills/film-shot-by-shot-video/README.md)

其余 6 个 skill 目前只有 `SKILL.md`，算法和参数都写在正文里。

---

## 仓库结构

```text
.
├── README.md
├── docs/images/                       # 本页配图
│   ├── departments/                   #   服装、道具、灯光图解（18 张竖图）
│   ├── costume/                       #   《爱乐之城》服装
│   ├── makeup/                        #   《至暗时刻》化妆
│   ├── long-take/
│   ├── multishot/
│   └── shot-video/
└── skills/
    ├── film-set-longtake/             # 拍摄现场 · 长镜头
    │   ├── SKILL.md                   #   skill 正文
    │   ├── references/                #   每一步的命令与参数、运行环境、踩过的坑
    │   └── scripts/                   #   可以改着用的脚本 + reference/（《大事件》原样代码）
    ├── film-set-multicam/             # 拍摄现场 · 多镜头
    │   ├── SKILL.md
    │   ├── README.md                  #   脚本索引
    │   └── scripts/                   #   02_geometry … 07_showcase，按流程分组
    ├── film-set-multicam-crew/        # 拍摄现场 · 多镜头 + 剧组（轮次、参数、剧组走位）
    │   └── SKILL.md
    ├── film-lighting-breakdown/       # 灯光组：布光拆解、照明方案还原
    │   └── SKILL.md
    ├── film-costume-reconstruction/   # 服装组：主角服装 3D 还原
    │   └── SKILL.md
    ├── film-props-reconstruction/     # 美术道具组：服装、道具、做旧
    │   └── SKILL.md
    ├── film-makeup-reconstruction/    # 化妆组：假体、发套、彩妆，逐层卸妆/上妆
    │   └── SKILL.md
    ├── film-shot-by-shot-breakdown/   # 拉片：逐镜拉片报告（HTML/PDF）
    │   └── SKILL.md
    └── film-shot-by-shot-video/       # 拉片：拉片视频 + 拉片笔记
        ├── SKILL.md
        ├── README.md                  #   脚本索引
        ├── scripts/                   #   01_device_encode … 08_export_notes + templates/
        └── examples/possible-love/    #   《可能的爱》的逐镜分析、锚点和公开版笔记
```

---

## 几点体会

- **给 AI 足够的上下文，它就能做出很有意思的东西。** 上下文 = 素材 + 目标 + 反馈：片源、精确到秒的时间码、想要的呈现形式，以及具体到“第几页第几帧”的意见。
- **它不只是听话。** 一开始想拆《花样年华》，它先泼了冷水：王家卫的方案是边拍边“长”出来的，倒推出来的东西其实是替他整理的，不适合当教材。算不准的地方，它会主动标“推测”。
- **经验可以沉淀。** 每个项目做完，都让它把方法和踩过的坑写成 skill，下次换一部电影，不用从头摸索。这个仓库里的 7 个 skill 都是这么来的。

看它从一堆像素里抠出尺寸、机位和光，很像看侦探破案。拉片以前只能靠经验和想象，现在可以“走进去看”。

如果你也有一场一直好奇“到底是怎么拍的”戏，不妨挑出来试试。

---

## 声明

- 文中电影画面的版权归原片方所有，仅作学习交流和评论使用。仓库里不包含任何片源或完整片段。
- 机位、走位、灯光、服装与道具均为根据成片做的推断，不代表剧组的真实方案；可信度在各自的方案表里有标注。
- 字幕相关脚本不包含影片对白的译文，也不转写歌词。

---

## English summary

**Reconstructing a film's shooting set from the finished film alone, with AI.** No storyboards, no set photos: just the footage. Claude works out where every camera stood, how it moved, where the actors walked and where the light came from, rebuilds the set in Blender (through a Blender MCP add-on), and re-shoots it from the same camera positions to check against the original frame by frame.

This repo collects nine reusable Claude skills for reconstructing how a film was made (documentation in Chinese), grouped by crew department:

- **[`film-set-longtake`](skills/film-set-longtake/SKILL.md): for long takes.** One continuous camera move, reconstructed as a per-frame camera path. Uses SfM, vanishing points and known object sizes for scale, plus hand-solved keyframes where SfM breaks. People are detected, tracked, identified and placed on the ground. Example: the opening long take of *Breaking News* (Johnnie To, 2004), 6′47″, 9,768 frames; also the freeway opening of *La La Land* (2016), which looks like one take but is stitched from three, with each take solved as its own camera path and the crane, platform truck and operators modelled.
- **[`film-set-multicam`](skills/film-set-multicam/SKILL.md): for edited multi-camera scenes in one space.** Detect the cuts (muzzle flashes filtered out), group shots into camera setups, solve the room and every camera with a parametric bundle adjustment plus per-setup PnP, and infer the lighting with stated evidence and confidence. Output is a top-down set plan synced to the film's timeline. Example: the cult-hall scene in *The Pig, the Snake and the Pigeon* (2023): 138 shots, 25 camera setups, 9 light sources. Also covers ring-track multi-camera setups with cameras moving within a shot, as in the banquet scene of *Let the Bullets Fly* (2010): 308 shots; and the hall-massacre climax of Nolan's *The Odyssey* (2026): 310 shots, 34 setups, with IMAX focal length, stop, height and support listed per shot.
- **[`film-set-multicam-crew`](skills/film-set-multicam-crew/SKILL.md): shooting passes and the full crew.** Builds on the multishot skill: infers which setups were shot together in each pass, measures per-shot camera parameters (shot size, focal length, focus and depth of field), and rebuilds the set with continuous actor blocking, camera operator, boom operator and inferred lighting, rendered as a vertical teaching video. Example: the apartment argument in *Marriage Story* (2019): 147 shots, 30 setups, 14 passes.
- **[`film-lighting-breakdown`](skills/film-lighting-breakdown/SKILL.md): lighting department.** Either a single-shot breakdown (lights switched on one layer at a time from full black, in four stacked views, ending with a comparison against the original) or a whole-scene lighting plan (the original sequence, a 3D still per shot, and the full stage lit fixture by fixture).
- **[`film-costume-reconstruction`](skills/film-costume-reconstruction/SKILL.md): costume department.** Counts every outfit the lead wears shot by shot, turns film stills into product photos with GPT-image-2 and then into 3D with Rodin, colour-corrects in Blender, and renders a beat-synced vertical video with turntables and annotated construction cards, plus a costume list. Example: Maggie Cheung's 19 cheongsams in *In the Mood for Love* (2000); also the 41 outfits Mia and Sebastian wear across every meeting in *La La Land* (2016), shown as a story of their relationship rather than of tailoring.
- **[`film-props-reconstruction`](skills/film-props-reconstruction/SKILL.md): art and props department.** Lists every costume, prop and set-ageing treatment in a scene, rebuilds them in 3D with the same pipeline, and renders a vertical video in which each prop, as it appears, gets a tracked leader line from its position in the footage to its 3D card below; at each freeze frame every line lights up at once. Example: four scenes of *The Grand Budapest Hotel* (2014), 75 items.
- **[`film-makeup-reconstruction`](skills/film-makeup-reconstruction/SKILL.md): makeup department.** Researches the makeup artists' own accounts to build a layered list of prosthetics, wig, glasses and products, each tagged with its level of evidence, then strips a neutral 3D head layer by layer and makes it up again step by step, linking evidence points in the original footage to the head. Example: Gary Oldman becoming Churchill in *Darkest Hour* (2017), 11 steps.
- **[`film-shot-by-shot-breakdown`](skills/film-shot-by-shot-breakdown/SKILL.md): shot-by-shot analysis.** Detects real shot boundaries for a whole feature, has parallel agents read each shot's frames and burned-in subtitles, and assembles an HTML/PDF report with shot size, movement, content, dialogue and analysis. Example: *Farewell My Concubine*, 1,331 shots.
- **[`film-shot-by-shot-video`](skills/film-shot-by-shot-video/SKILL.md): shot-by-shot analysis as a video.** Turns a scene into a breakdown video plus Markdown notes. Shot size, camera movement, lighting and colour are annotated directly on the footage: per-frame person outlines from YOLOv8 segmentation, rings with leader lines on light sources and dominant colours, and labels placed automatically where they avoid faces, bright areas and burned-in subtitles. Below the footage: action, performance, sound and an analysis note for each shot. Example: Lee Chang-dong's *Possible Love* (2026), a 16-minute scene, 56 shots.

**Costume, props and lighting at a glance:** 18 vertical cards in [`docs/images/departments/`](docs/images/departments/) walk through the three department skills step by step, using the actual detection boxes, measurements and tables from each project.

**Which set-reconstruction skill to use:** count the cuts. A single long, moving shot calls for the long-take skill. Many cuts within one fixed space call for the multishot skill.

Film stills are copyright of their owners and are used here for study and commentary. All camera and lighting plans are inferences from the finished film, not the productions' actual plans.
