# 视觉上下文（VisionContext）方案

> 状态：方案定稿稿，用于和已有实现对照、评估改动量。  
> 本篇合并了同目录前几篇的结论，字段以本篇为准：  
> 讨论过程见 [`vision-context-search-edit-chain.md`](./vision-context-search-edit-chain.md)，业界对照见 [`vision-context-industry-practice.md`](./vision-context-industry-practice.md)，三仓代码对照见 [`vision-context-repo-analysis.md`](./vision-context-repo-analysis.md)。  
> 配图：[方案架构（聚合 → 编码 → 引用 → 转换 → 执行）](./assets/vision-context-architecture.png)，[端云模块改造与工作量](./assets/vision-ledger-modules.png)，[三层披露与跨轮链路（四图合一）](./assets/vision-context-layers.png)。  
> 汇报稿：[`vision_context_report.pptx`](./vision_context_report.pptx)（由 `generate_vision_context_ppt.py` 生成）。  
> 开发接入：[`tool-result-ref-dev-spec.md` §13 图片引用](../工具参数引用/tool-result-ref-dev-spec.md)（与结果引用、应用变量名共用一个执行前拦截器；含 `vision.load` 按需看图）。

---

## 1. 要解决的问题

用户在一次会话里会通过多种入口得到图片：手动上传、图库搜索、文生图、在线搜图、修图结果。后续又要说「第 3 张给我 P 个帽子」「搜索结果里有太阳的那张拿去剪视频」。

现在做不稳，原因有四个：

1. 图片来源不同，地址形态不同：obs 的 fileId、公网 url、本地 uri。
2. 有的图只出现在回复的 Markdown 里，没有进工具结果，后面的工具拿不到。
3. 只有前 30 张进模型上下文。「第 35 张」「最后两张」模型看不见；先搜猫再搜狗后说「都加进相册」，前一批已经被挤掉。
4. 端上的图云工具打不开，云上的图端工具要先下载。

方案目标：

- 所有来源的图都记进同一本会话图片账本 VisionContext。
- 模型只用编号指代图片，不抄任何地址。
- 调用修图、剪辑等工具前，由 Runtime 把编号换成该工具打得开的地址。

不在本期范围：跨会话保留、快慢系统之间传递、SubAgent 回传（见 §12）。

---

## 2. 总体结构

### 2.1 四层数据，各管各的

| 层 | 存什么 | 谁写 | 进不进模型 |
|----|--------|------|------------|
| 对话历史 | 用户原话（含 query）、模型回复、工具摘要 | 已有 | 进，只追加 |
| workmemory | 每次工具的完整返回 `resultDataList` / `dataForTool` | 已有 | 不进，按 mask 规则给引用 |
| VisionContext 全量 | 本会话所有图片的一行行记录，含地址 | Runtime，**新增** | 不进 |
| VisionContext 瘦视图 | 全量里模型做决定需要的几个字段 | Runtime 每次请求现拼，**新增** | 进，每次覆盖 |

搜索结果正文仍只在 workmemory 里存一份。VisionContext 只记「这张图是哪次结果的第几张、地址是什么」。

### 2.2 一次完整链路

```text
① 有图进来（工具返回 / 上传完成 / 文生图回调）
      → Runtime 入账：每张图写一行，分配 number
② 每次请求模型前
      → Runtime 从全量拼瘦视图，放在当前用户这句话之前
③ 模型决定用哪张
      → 序号或编号：直接写引用
      → 整批都要：写批次引用
      → 要按内容在整批里挑：先调内置 vision.select
④ 调用修图 / 剪辑前
      → Runtime 解析引用，写 picked
      → 按目标工具在端还是在云，只搬选中的几张
⑤ 工具产出新图
      → 回到 ①，新图入账并成为 picked
```

---

## 3. 数据结构

### 3.1 全量（Runtime 内部）

在你整理的结构上补了三个字段（标「补」），用来支撑「第几张」和老化；另把单个 `lastSearch` 扩成最近几批的 `searches` 列表。

```json
{
  "VisionContext": {
    "imageInfo": [
      {
        "number": 15,
        "source": "search",
        "fileId": "",
        "url": "",
        "uri": "gallery://10082",
        "obsBucketName": "",
        "desc": "日落，海边，有太阳",
        "resultId": "a1b2c3d4",
        "batchIndex": 2,
        "turn": 4
      }
    ],
    "searches": [
      { "resultId": "a1b2c3d4", "query": "海边日落", "first": 13, "count": 48, "turn": 4 }
    ],
    "picked": [15],
    "nextNumber": 61
  }
}
```

**imageInfo 每一行**

| 字段 | 必填 | 说明 |
|------|------|------|
| `number` | 是 | 会话内编号，从 1 开始递增，**永不回收、永不重排**。模型和引用都用它 |
| `source` | 是 | 来源枚举，见下表。收编原 imageContext 后，靠它区分上传与其他来源 |
| `fileId` | 三选一以上 | obs 对象地址 |
| `url` | 三选一以上 | 公网链接 |
| `uri` | 三选一以上 | 本地路径：图库 uri 或 App 沙箱 uri |
| `obsBucketName` | fileId 有值时必填 | 大搜桶、视觉桶等。只给 Runtime 生成签名用 |
| `desc` | 否 | tag、caption 拼成的一句话。主要来自工具返回，没有就空 |
| `resultId`（补） | 工具来源时必填 | 来自哪一次工具返回，对应 workmemory |
| `batchIndex`（补） | 工具来源时必填 | 在那次返回里的第几张，从 0 起 |
| `turn`（补） | 是 | 入账时是第几轮对话，老化用 |

同一行的 `fileId` / `url` / `uri` 可以逐步补齐。例如图库图上传到云之后，把得到的 `fileId` 写回这一行，下次就不重复上传。

**source 枚举**

| 值 | 含义 |
|----|------|
| `upload` | 用户手动上传 |
| `search` | 本地图库搜索 |
| `web` | 在线搜图 |
| `gen` | 文生图 |
| `edit` | 修图结果 |
| `clip` | 剪辑产出的封面或帧（需要时） |

**searches**

最近 K 批搜索（建议 K = 5），每批一个对象。`resultId` 对应 workmemory 里那次的 `dataForTool`；`query` 是那次的搜索词，模型靠它分清「猫」那批和「狗」那批。同一批图入账时 number 连续，所以只记 `first` 和 `count`：用户说「搜索结果第 x 张」就是 `number = first + x - 1`。

- 新的一批追加到末尾；超过 K 批时从头移出。移出的只是批次对象，图片行仍在账本里，按编号照样能用。
- 文生图、修图、上传都不改 `searches`。
- `lastSearch` 不单独存，是 `searches` 最后一批的简写。用户说「第 x 张」需要一个默认批次，所以默认指最近一批；以前的批次没有丢，用 `search[-2]` 等写法引用。

**picked**

当前选中的 number 列表。用户说「这张」「就它」「再淡一点」时默认用它。

**nextNumber**

下一个要发的编号。

**不进全量的东西**：用户 query、图片像素、签名 url、宽高等元数据。

### 3.2 瘦视图（进模型）

```json
{
  "imageInfo": [
    { "number": 3,  "source": "upload", "desc": "自拍" },
    { "number": 15, "source": "search", "desc": "日落，有太阳" },
    { "number": 61, "source": "edit",   "desc": "第15张加了帽子" }
  ],
  "searches": [
    { "query": "海边日落", "first": 13, "count": 48 }
  ],
  "picked": [61]
}
```

只留 `number`、`source`、`desc`，外加每批搜索的 `query` / `first` / `count` 和 `picked`。`fileId`、`url`、`uri`、`obsBucketName`、`resultId` 都不进。

**搜索批次只给一个对象，不逐张列行。** 账本仍是每张一行（地址、搬运写回、`picked`、「基于 #15」都按单张记），但模型不需要看到每一行：

| | 逐张列行（原方案） | 每批一个对象（采用） |
|---|---|---|
| 每轮 token | 约 1k，每轮重发、在末尾吃不到缓存 | 约 30 |
| 「第 3 张」 | 能做，用不上明细 | `first + 3 - 1` |
| 「都加进相册」 | 模型逐个抄编号，易漏 | `${vision.search[-1]}` |
| 先搜猫再搜狗 | 60 行混在一起，看不清批次 | 两个对象，按 `query` 区分 |
| 「有太阳的那张」 | 靠 desc 匹配，只覆盖前 30 张 | 调 `vision.select`，多一轮，覆盖整批 |

逐张列行只在按内容挑图时占优，而它只覆盖前 30 张、依赖 tag 质量，还要每轮付 token；语音里多是「第几张」或「都要」。上线前在混合评测集上对比两种方式的选图准确率和平均轮数，确认按内容挑图的占比。

`imageInfo` 列哪些行：

1. `picked` 里的行，一定列。
2. 上传、文生图、修图 / 融合 / 剪辑结果：最近 N 轮入账的列出（N 可配，建议 3～5 轮）。
3. 搜索图：被选中或被用过一次后才进 `imageInfo`；其余只靠批次对象表达。
4. 可选：一批不超过 5 张时，直接展开成行。

---

## 4. 放在上下文的哪里

```text
系统提示（含 VisionContext 使用约定，见 §11）
已有对话历史
VisionContext 瘦视图        ← 每次请求覆盖重写
[按需] vision.load 加载的像素（只附这一次）
当前用户这句话              ← query 在这里
```

为什么这样放：

| 位置 | 结论 | 原因 |
|------|------|------|
| 写进对话历史 | 不放 | 历史只追加；`picked` 和老化会改账本，留下的旧副本会误导模型 |
| 拼进用户这句话 | 不放 | 模型会把里面的内容当成用户说的，容易把地址抄进参数 |
| 系统提示 | 不放 | 每轮都变，会破坏系统提示缓存 |
| 当前用户句之前单独一块 | 放 | 和 query 紧挨着，模型能直接对照「第 3 张」「有太阳」 |

**像素**：默认不附缩略图（原「前 30 张进多模态」随搜索明细一起去掉）。模型需要看图时调 `vision.load` 按需加载，像素只附在下一次请求，不写历史；在整批里按内容挑图时调 `vision.select`。

三层披露（L1 文本瘦视图、L2 按需看图 `vision.load`、L3 `vision.select` 在整批里挑；图中 L2 原为默认缩略图，以本文为准）和一张图跨轮的完整链路见 [四图合一](./assets/vision-context-layers.png)。

### 4.1 消息角色

瘦视图（以及 `vision.load` 按需加载的像素）放在同一条 **developer** 消息里。它是 Runtime 每轮注入的状态，不是用户说的话；用 developer，模型会把它当成查 number 的清单，而不是用户意图。引用约定仍留在系统提示里，那段固定、可缓存。

模型协议或 prompt 拼装不认 developer，或会把 developer 消息提前到系统提示里时，退到**单独一条 user** 消息：紧挨在真实 query 前面，正文用 `<VisionContext>…</VisionContext>` 包住，并在系统提示里说明这个标签是会话图片清单。

```text
system     引用约定（固定）
…历史…
developer  VisionContext 瘦视图（+ 按需加载的像素，本次请求现拼）
user       再淡一点
```

### 4.2 固定挂载，不走场景化 prompt

现有图片上下文按场景挂：按 promptId 分发到十几个场景 builder，图片只在「有图那一轮」写进上下文，后续轮次删掉。瘦视图不跟这条路：

1. **场景列举不全**：用户会在纯聊天轮说「刚才那张再淡一点」，哪个场景漏挂，模型就看不到图。
2. **体积已在块内控制**：`picked` 必列、搜索每批只占一个对象、老化按轮次，不需要再加一层场景开关。
3. **位置固定，缓存稳定**：每轮同一位置覆盖重写，前缀缓存的切分点不变；按场景忽有忽无会打碎缓存。
4. **统一渲染**：账本非空就由 prompt 拼装统一渲染同一块，不让各场景 builder 各自决定。会话里没有图时整块不出现——这是「有没有内容」，不是「哪个场景」。

### 4.3 样例：用户说「再淡一点」时模型看到的上下文

会话里已有 12 张图（number 3 是早前上传的自拍），之后搜索 48 张，编号 13～60；把搜索第 40 张（number 52）加了帽子，得到 61。

```text
system
  本会话图片在 VisionContext 里，用 number 指代。给工具传图片只写 ${vision.…}，不写地址。
  「第 x 张」默认指最近一次搜索，写 ${vision.lastSearch[x]}；「这张 / 刚才那张」写 ${vision.picked}。
  「都要 / 这些」写整批 ${vision.search[k]}，跨批按 query 选批次。
  按内容在整批里挑时，先调 vision.select。

……已有对话历史（只追加，里面没有任何一轮的 VisionContext）……
user       帮我搜去年在海边拍的照片。
assistant  tool_call gallery.search { "query": "去年 海边" }
tool       找到 48 张，已放入会话图片。
assistant  找到 48 张，要处理哪几张？
user       把第 40 张 P 个帽子。
assistant  tool_call image.edit { "images": ["${vision.lastSearch[40]}"], "instruction": "加一顶帽子" }
tool       已生成修图结果。
assistant  加好了。

developer  （本次请求现拼，不写回历史）
  {
    "imageInfo": [
      { "number": 3,  "source": "upload", "desc": "室内自拍" },
      { "number": 52, "source": "search", "desc": "海边，戴墨镜" },
      { "number": 61, "source": "edit",   "desc": "第 52 张加了帽子" }
    ],
    "searches": [ { "query": "去年 海边", "first": 13, "count": 48 } ],
    "picked": [61]
  }

user       再淡一点。
```

模型写 `image.edit { "images": ["${vision.picked}"], "instruction": "颜色再淡一点" }`，Runtime 把 `${vision.picked}` 解析为 number 61。搜索的 48 张只占一个批次对象；#52 因为被修过才单独列出。「第 40 张」由 Runtime 按 `first + 40 - 1 = 52` 换算，模型不需要自己算。

### 4.4 样例：先搜猫、再搜狗，「把它们都加进萌宠相册」

```text
developer
  {
    "imageInfo": [],
    "searches": [
      { "query": "猫猫", "first": 13, "count": 12 },
      { "query": "狗狗", "first": 25, "count": 8 }
    ],
    "picked": []
  }
user       把它们都加进萌宠相册。
```

模型写 `album.add { "images": ["${vision.search[-2:]}"], "album": "萌宠" }`。Runtime 展开为 #13～#32 共 20 张；相册在端上、要 uri，图库图本来就是 uri，不搬运；成功后这 20 张成为 `picked`。如果中间还搜了兔子，模型按 `query` 写 `["${vision.search[-3]}", "${vision.search[-2]}"]`，不写 `search[-2:]`。

---

## 5. 写入：图片怎么入账

入账代码只有一份。下面四种入口最后都调用同一个「追加一行」函数。

### 5.1 工具返回

工具成功返回后，Runtime 按优先级判断：

1. 返回里有标准字段 `media[]` → 按标准字段入账。
2. 工具策略里有 `media` 配置 → 按配置从原字段取。
3. 都没有 → 不入账（结果照常进 workmemory）。

**新工具：按标准字段返回**

```json
{
  "summary": "生成 1 张图片",
  "media": [
    { "url": "https://cdn.example/dog.png", "source": "gen", "desc": "漫画小狗" }
  ]
}
```

`media[]` 每项字段与 §3.1 的 `fileId` / `url` / `uri` / `obsBucketName` / `desc` / `source` 同名。

**旧工具：不改返回，补工具策略**

图库搜索已经返回：

```json
{ "summary": "找到 48 张", "items": [ { "galleryId": "10082", "tags": ["日落", "太阳"] } ] }
```

接入方在该工具已有的策略里（和 mask、beforeHook 同一处）加：

```json
{
  "gallery.search": {
    "media": {
      "listPath": "items",
      "refPath": "galleryId",
      "refAs": "uri",
      "uriPrefix": "gallery://",
      "descPath": "tags",
      "source": "search",
      "isSearch": true
    }
  }
}
```

| 配置项 | 说明 |
|--------|------|
| `listPath` | 图片数组的字段名。只有一张时留空 |
| `refPath` | 每项里图片地址或 id 的字段名 |
| `refAs` | 这个值写进 `fileId`、`url` 还是 `uri` |
| `uriPrefix` | 可选。id 需要拼成 uri 时用 |
| `obsBucketName` | 可选。`refAs` 为 `fileId` 时，这个工具固定用哪个桶 |
| `descPath` | 可选。tag / caption 字段；数组自动拼成一句 |
| `source` | 来源枚举 |
| `isSearch` | 可选。为 true 时这批追加到 `searches` |
| `queryPath` | 可选。批次搜索词，默认取工具入参 `query` |

### 5.2 用户上传

客户端上传完成后发事件，带 `fileId` 和 `obsBucketName`。Runtime 追加一行，`source = upload`，`resultId` 为空。

### 5.3 文生图异步回调

异步任务完成时，回调走 §5.1 同一条路径。**流式 Markdown 里嵌的图片链接只是展示副本，不作为入账来源。** 如果某个文生图工具只能通过 Markdown 吐图，要在拼回复之前先入账。

### 5.4 修图、剪辑产出

与 §5.1 相同，`source = edit` 或 `clip`。额外一步：把 `picked` 改成新图的 number，让「再淡一点」接着用新图。

### 5.5 每次入账做的事

1. 每张图分配 `number = nextNumber++`。
2. 写 `resultId`、`batchIndex`、`turn`。
3. `isSearch` 为 true 时，向 `searches` 追加一批；超过 K 批时移出最早一批。
4. 入账失败（地址三项都为空）时跳过该项并记日志，不阻断工具结果返回。

---

## 6. 读取：模型怎么指代图片

### 6.1 引用写法

模型在工具参数里只写引用，Runtime 在调用前换成真实地址。沿用现有 `${…}` 引用机制，新增 `vision` 命名空间：

| 用户说的 | 模型写 | Runtime 怎么取 |
|----------|--------|----------------|
| 这张、刚才那张、再淡一点 | `${vision.picked}` | `picked` 里的行 |
| 第 15 张（瘦视图里看得到的编号） | `${vision.image[15]}` | `number = 15` |
| 搜索结果第 3 张 | `${vision.lastSearch[3]}` | 最近一批 `first + 3 - 1` |
| 最后两张 | `${vision.lastSearch[-2:]}` | 最近一批末尾两张 |
| 这些都要 | `${vision.search[-1]}` | 最近一批全部 |
| 猫和狗都要（先搜猫、再搜狗） | `${vision.search[-2:]}` | 最近两批全部 |
| 猫的第 2 张（之后又搜了狗） | `${vision.search[-2][2]}` | 倒数第二批第 2 张 |
| 第 13 到 24 张 | `${vision.image[13:24]}` | 编号闭区间 |
| 我刚传的 | `${vision.lastUpload}` | 最近一次 `source = upload` 的那批 |

`lastSearch` 等同 `search[-1]`。`[x]` 的 x 是用户说的序号，从 1 开始，避免模型自己减 1 出错。工具图片参数可声明张数上限 `maxItems`，展开后超限时不调用，由模型向用户确认。

### 6.2 解析规则

1. 引用指向的 number 不存在或越界 → **不调用工具**，返回错误让模型重选。不能猜。
2. 引用解析成功并被用作工具的图片参数时，Runtime 把这些 number 写入 `picked`。
3. 引用之外，模型直接写了 url 或 id → 按现有 mask 规则拦截，不透传。

---

## 7. 选图

### 7.1 四种选法

| 选法 | 用户怎么说 | 是否调 `vision.select` | 谁决定是哪张 |
|------|------------|------------------------|--------------|
| 序号 | 第 3 张、最后两张 | 不调 | 模型写序号 |
| 整批 | 这些都要、猫和狗都加进去 | 不调 | 模型写批次引用 |
| 眼前这张 | 有太阳的那张，且在 `imageInfo` 里（上传、生成、被用过的图） | 不调 | 模型看 desc 写 number |
| 按内容在批里挑 | 有太阳的那张，在某批搜索结果里 | 调 | `vision.select` |
| 用户点选 | 在界面上勾了几张 | 不调 | 客户端直接把 number 交给 Runtime 写 `picked` |

### 7.2 内置工具 vision.select

Runtime 内置，不由业务各自实现。

```json
// 入参
{ "scope": "search[-1]", "query": "有太阳", "limit": 1 }
// 返回
{ "numbers": [15], "reason": "海边日落，太阳在画面中央" }
```

| 项 | 规则 |
|----|------|
| `scope` | `search[-1]`（默认）、`search[k]`、`all`、或 number 列表 |
| 怎么选 | 先用 `desc` 里的 tag 文本过滤；不够再把候选缩略图交给视觉模型 |
| 返回 | 只返回已有 number，Runtime 写入 `picked` |
| 不做 | 不上传、不下载、不改格式、不生成新地址 |
| 没选中 | 返回空，`picked` 不变，由模型追问用户 |

### 7.3 内置工具 vision.load

模型需要看像素时调用（例如「哪张更亮」，或上传图 desc 为空）：`{ "numbers": [15, 62], "detail": "low" }`。Runtime 把这几张的像素附在**下一次**请求里，每张标 number；像素不写历史，工具结果只记「已加载 #15、#62」。占一轮，单次建议不超过 4 张；序号已经明确时不先 load。详见 [`tool-result-ref-dev-spec.md` §13.8](../工具参数引用/tool-result-ref-dev-spec.md)。

---

## 8. 调用工具前：地址适配与端云搬运

### 8.1 工具策略声明

需要图片的工具（修图、剪辑、融合、发布）在策略里声明在哪跑、认什么地址：

```json
{
  "image.edit": { "runsOn": "cloud",  "accepts": ["fileId", "url"] },
  "video.clip": { "runsOn": "device", "accepts": ["uri"] }
}
```

开发接入时写在图片参数上：`refKind: "vision"` + `accept.valueTypes`，与结果引用的 `accept` 同一套字段，见 [`tool-result-ref-dev-spec.md` §13.7](../工具参数引用/tool-result-ref-dev-spec.md)。

### 8.2 搬运规则

只搬引用解析出的那几张，不搬整批搜索结果。

| 这一行已有的地址 | 目标工具 | Runtime 做什么 |
|------------------|----------|----------------|
| `uri`（图库 / 沙箱） | 端上工具 | 直接给 uri |
| 只有 `url` 或 `fileId` | 端上工具 | 下载到沙箱，把新 `uri` 写回这一行，再给 uri |
| `fileId` | 云上工具 | 用 `obsBucketName` 生成签名 url，或直接给 fileId |
| `url` | 云上工具 | 直接给 url（外链不稳定时转存 obs，写回 `fileId`） |
| 只有 `uri` | 云上工具 | 上传到 obs，把 `fileId` 和桶名写回这一行，再给云地址 |

规则：

1. 签名 url 每次调用现生成，不写进账本。
2. 搬运结果写回同一行，同一张图只搬一次。
3. 搬运失败 → 不调用工具，提示用户；不把端上 uri 丢给云工具。
4. 地址形态还要再转（例如 `[{file_id}]` 格式），继续用现有 beforeHook。

---

## 9. 老化

按轮次老化，**只影响瘦视图，不删全量**。

| 规则 | 说明 |
|------|------|
| 超过 N 轮入账的行 | 不再列进瘦视图 |
| `picked` 里的行 | 始终列 |
| `searches` | 保留最近 K 批的批次对象；更早的批次移出列表，图片行不删 |
| `number` | 永不回收。老化后用户再说「第 15 张」，Runtime 仍能取到 |
| 全量上限 | 可选：会话结束清空，或超过 M 行时淘汰最早且不在 `picked` 的行；被淘汰的行再被引用时按 §6.2 报错 |

---

## 10. 和已有机制的关系

| 已有机制 | 关系 |
|----------|------|
| workmemory `resultDataList` / `dataForTool` | 保留。`searches[].resultId` 和每行的 `resultId` 指向它，不复制搜索结果 |
| `${resultId.path}` 引用 + Pre-call 拦截 | 复用。新增 `vision` 命名空间 |
| mask policy | 复用。`fileId` / `url` / `uri` 字段默认 mask |
| beforeHook | 复用。地址到工具入参格式的最后一步转换 |
| 前 30 张进多模态 | 下线。改为 `vision.load` 按需看图、`vision.select` 按内容挑图 |
| imageContext（现有用户上传图片上下文） | 收编进 `imageInfo`，`source = upload`。迁移期可双写 |

---

## 11. 系统提示约定（模型侧）

放进系统提示的固定说明，大意如下：

1. 「VisionContext」块列出本会话可用的图片，用 `number` 指代。
2. 给工具传图片时，只写 `${vision.…}` 引用，不写任何地址。
3. 用户说「第 x 张」默认指最近一次搜索结果，写 `${vision.lastSearch[x]}`。
4. 用户说「这张 / 刚才那张」写 `${vision.picked}`。
5. 用户说「都要 / 这些 / 猫和狗都加进去」时写整批 `${vision.search[k]}`，按 `query` 选批次，不逐个抄编号。
6. 用户描述了内容（有太阳、穿红衣服），而要从搜索批次里挑时，先调 `vision.select`。

---

## 12. 不在本期

- 跨会话保留图片账本。
- 快慢系统之间、SubAgent 之间传递 VisionContext。
- 同一张图从不同来源重复入账时去重（例如同一图库图被搜到两次）。
- 视频片段作为一等条目入账（本期只覆盖图片和剪辑封面）。

---

## 13. 改动清单（对照已有实现用）

### 13.1 模块清单

| 编号 | 模块 | 改动内容 | 类型 | 依赖 |
|------|------|----------|------|------|
| M1 | VisionContext 存储 | 会话级结构：`imageInfo`、`searches`、`picked`、`nextNumber`；随会话生命周期创建、销毁 | 新增 | 会话存储 |
| M2 | 入账：工具返回 | 工具成功返回后的钩子：识别 `media[]` 或读取工具策略 `media` 配置，追加行 | 新增 | M1、M5 |
| M3 | 入账：上传完成 | 客户端上传完成事件接入，追加 `source = upload` 的行 | 新增或改造 | M1 |
| M4 | 入账：异步文生图 | 异步回调走 M2 同一入口；确认 Markdown 吐图前已入账 | 改造 | M2 |
| M5 | 工具策略扩展 | 新增 `media`（入账）、`runsOn`、`accepts`（调用前适配）配置项及加载 | 改造 | 现有工具策略 |
| M6 | 瘦视图拼装 | 每次请求从全量生成瘦视图，插在当前用户句之前；搜索每批一个对象 | 新增 | M1、上下文拼装 |
| M7 | 引用解析扩展 | `${vision.*}` 语法解析，含批次 `search[k]` 与区间 `image[a:b]`；越界、超 `maxItems` 报错；成功后写 `picked` | 改造 | 现有 Pre-call 拦截、M1 |
| M8 | vision.select | 内置选图工具：tag 过滤 + 视觉模型；返回 number | 新增 | M1、视觉模型能力 |
| M9 | 端云搬运 | 按 `runsOn` / `accepts` 上传、下载、签名；结果写回行 | 新增 | M5、M7、obs / 下载能力 |
| M10 | 老化 | 瘦视图按轮次筛选；可选全量上限淘汰 | 新增 | M6 |
| M11 | 系统提示与 Skill | 加入 §11 约定；修图、剪辑 Skill 改为只写引用 | 改造 | M7 |
| M12 | imageContext 收编 | 现有上传图片上下文迁入 `imageInfo`；迁移期双写、下线旧读点 | 改造 | M1、M3 |
| M13 | 工具接入配置 | 图库搜索、文生图、网搜、修图、剪辑逐个补 `media` / `runsOn` / `accepts` | 配置 | M5 |
| M14 | 观测 | 入账数、引用失败原因、搬运耗时与失败率、vision.select 命中率 | 新增 | — |

### 13.2 对照已有代码时先查这几点

| 要确认的点 | 已有则 | 没有则 |
|------------|--------|--------|
| workmemory 是否缓存 `resultDataList` / `dataForTool`，并有 `resultId` | M2 直接引用 | 先补 workmemory |
| 是否有统一的工具调用前拦截（解析 `${…}`） | M7 只加命名空间 | M7 工作量最大，需新建拦截点 |
| 工具策略（mask、beforeHook）是否按工具可配 | M5 加字段即可 | 需要先建工具级配置 |
| 上下文拼装是否有可插入的固定位置 | M6 加一块 | 需改拼装流程 |
| imageContext 现在存哪、谁在读 | M12 列出读点逐个替换 | — |
| 上传完成是否已有服务端事件 | M3 订阅即可 | 需客户端新增上报 |
| 文生图是同步还是异步回调、图片是否只在 Markdown | 决定 M4 改造量 | — |
| 是否已有上传 obs、下载到沙箱、生成签名的能力 | M9 只做编排 | M9 需补底层能力 |
| 前 30 张进多模态在哪一层截断 | 在该处下线，改接 `vision.load` | — |

### 13.3 建议落地顺序

1. **P0 主链路**：M1、M2、M5、M7、M6、M11，加上图库搜索和修图两个工具的 M13 配置。完成后可跑通「搜索 → 第 3 张 → 修图」。
2. **P0 端云**：M9。完成后云修图可以用端上图库图。
3. **P1 补全来源**：M3、M4、M12，以及网搜、文生图的 M13。
4. **P0 语义选图**：M8。搜索不再逐张列行后，「有 xx 的那张」依赖它，随 P0 上线。
5. **P2**：M10 的全量上限、M14。

---

## 14. 验收用例

| # | 操作 | 期望 |
|---|------|------|
| 1 | 搜「去年拍的照片」，返回 48 张 | 入账 48 行，number 连续；`searches` 追加 `{first, count: 48}`；瘦视图只有一个批次对象 |
| 2 | 「第 3 张 P 个帽子」 | 模型写 `${vision.lastSearch[3]}`；云修图拿到可访问地址；新图入账为 `edit` 并成为 `picked` |
| 3 | 「再淡一点」 | 用 `picked`，即上一步的新图 |
| 4 | 「第 40 张」 | 按 `first + 40 - 1` 取到 |
| 5 | 「有太阳的那张」，该图在第 42 张 | 调 `vision.select`，返回对应 number |
| 6 | 搜索后文生图，再说「搜索结果第 2 张」 | `lastSearch` 未被文生图覆盖，取到正确的图 |
| 7 | 上传自拍后说「和刚才搜的第 5 张融合」 | `lastUpload` 与 `lastSearch[5]` 同时解析成功 |
| 8 | 云修图结果拿去端上剪辑 | 下载到沙箱，`uri` 写回该行，剪辑工具拿到 uri |
| 9 | 同一张图库图连续两次给云工具 | 只上传一次 |
| 10 | 「第 60 张」，本次只搜到 48 张 | 不调用工具，提示越界 |
| 11 | 10 轮后说「第 15 张」 | 该行已不在瘦视图，仍能取到 |
| 12 | 先搜猫（12 张）再搜狗（8 张），「都加进萌宠相册」 | 模型写 `${vision.search[-2:]}`，相册收到 20 张 |
| 13 | 先搜猫、狗、兔子，「猫和狗都要」 | 解析为猫、狗两批，不含兔子 |
| 14 | 引用展开超过参数 `maxItems` | 不调用工具，模型向用户确认 |

---

## 15. 待决定

| 问题 | 建议默认值 |
|------|------------|
| 瘦视图老化轮数 N | 3～5 轮 |
| 全量上限 M | 先不设，会话结束清空 |
| 「第 x 张」在没有搜索时指什么 | 指最近一次入账的那批 |
| 同一张图重复入账是否合并 number | 本期不合并 |
| 搜索批次保留几批 K | 5 |
| 小批次展开成行的阈值 | 5 张 |
| 默认缩略图 | 不附，靠 `vision.load` / `vision.select` |
