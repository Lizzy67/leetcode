# 业界怎么处理「先搜图，再选一张去修」

> 调研结论，用来对照 [`vision-context-design.md`](./vision-context-design.md)（字段以它为准）和讨论过程 [`vision-context-search-edit-chain.md`](./vision-context-search-edit-chain.md)。  
> 初稿 2026-11-17；2026-12-24 按现方案更新，并重新核对了 ADK、MCP、OpenAI、Gemini、Anthropic Files API 的官方文档。

## 结论

业界把这件事拆成两层，和我们的分法一致：

- **给模型看的**：一段说明，外加按需加载的少量图片。图片用 `file_id`、URL 或资源链接，不把原图字节反复塞进每一轮。
- **给程序留的**：原图放在会话旁边的文件库里。后面的工具拿短号去取，不从对话原文里抠 URL。

没有一家把「图库 id、沙箱路径、公网 URL、云对象」合成一本会话图片账本，再支持「第 3 张」「有太阳的那张」「猫和狗都要」。这一层是产品自己做的。模型厂商只保证「这张图有一个稳定 id，后面还能再交给模型或工具」。

## 按两种情况看

下面各家的做法混在一起容易看不清，先按模型要不要看像素分开。

### 情况一：模型不看图，只靠文字

适用于单模（纯文本）模型，或多模模型这一轮没必要看图：「第 3 张」「这张再淡一点」「都加进相册」。

| 要解决的 | 业界做法 | 我们的做法 |
|----------|----------|------------|
| 模型怎么知道有哪些图 | LangChain 在 `content` 里只写一句描述；MCP 用 `resource_link` 给名字和说明；ADK 每轮在指令里列出 artifact 名单 | 每轮瘦视图：编号、来源、描述；搜索每批一个对象 |
| 图的地址放哪 | LangChain 放 `artifact`；Deep Agents 存后端，消息里只留路径；OpenAI / Anthropic 用 `file_id` | 视觉账本，模型看不到 |
| 描述从哪来 | 工具自己写一句；或交给子 agent 看图，主 agent 只拿回文字（Deep Agents 的建议） | 优先用工具返回的 tag / caption；上传图默认不预先生成描述 |
| 文字认不出是哪张 | 没有统一做法 | `vision.select` 交给视觉模型挑，只回编号；端侧主模型是纯文本时同样可用 |

这种情况下模型从头到尾只读文字，「选哪张」靠编号和描述；地址由运行时换。按序号、按当前选中、按整批指代，都不需要看像素。

#### 展开：同一次搜图（返回 3 张）在各家长什么样

**LangChain：工具作者自己写 `content` 和 `artifact`**

```python
ToolMessage(
    tool_call_id="call_1",
    content="找到 3 张：1. 海边日落  2. 沙滩阴天  3. 戴墨镜自拍",
    artifact={"photos": [
        {"path": "file://media/Photo/10082"},
        {"path": "file://media/Photo/10090"},
        {"path": "file://media/Photo/10131"},
    ]},
)
```

- 下一轮模型只看到 `content` 那一行字；三条路径只有代码能读。
- 「1、2、3」是这个工具这一次自己写的序号，下一次搜索又从 1 开始，框架不保证跨次不重。
- 模型要把「第 2 张」交给修图工具时，LangChain 给的是通用管道，没有图片专用的编号和解析：工具签名里加 `runtime: ToolRuntime`，就能读 `runtime.state["messages"]`（含之前 `ToolMessage` 的 `artifact`），也能用 `Command(update=...)` 把数据写进自定义 state 字段。「第 2 张」怎么对到路径，要开发者自己写；不写的话，常见做法是把路径放进 `content` 让模型抄。

**MCP：工具返回一组 `resource_link`**

```json
[
  { "type": "resource_link", "uri": "file:///media/Photo/10082", "name": "海边日落", "description": "2025-07 拍摄，有太阳", "mimeType": "image/jpeg" },
  { "type": "resource_link", "uri": "file:///media/Photo/10090", "name": "沙滩阴天", "mimeType": "image/jpeg" },
  { "type": "resource_link", "uri": "file:///media/Photo/10131", "name": "戴墨镜自拍", "mimeType": "image/jpeg" }
]
```

- 每张图一个链接，带名字和说明，像素不在结果里。
- 规范没规定客户端怎么把它呈现给模型；常见做法是原样给，所以 `uri` 模型也看得到，下一步传图时多半由模型抄 `uri`。
- `uri` 只要符合 RFC 3986 即可。规范列了 `https://`（仅当客户端能自己直接下载时用）、`file://`（像文件系统的资源，不必真有物理文件）、`git://`，并允许自定义 scheme，如 `photo://album/10082`。

**ADK：`LoadArtifactsTool` 每次请求都往指令里加一段名单**（源码原文）

```text
You have a list of artifacts:
  ["sunset.png", "beach.png", "user:selfie.png"]

  When the user asks questions about any of the artifacts, you should call the
  `load_artifacts` function to load the artifact. Always call load_artifacts
  before answering questions related to the artifacts, regardless of whether the
  artifacts have been loaded before. Do not depend on prior answers about the
  artifacts.
```

- 名单只有文件名，是谁 `save_artifact` 时起的名；没有来源、没有描述，除非文件名本身起得有意义（可以继承这个工具改写这段说明）。
- 这段每次请求现加，不进会话历史，和我们的瘦视图同一思路。
- 它默认的指令是「问到就先加载再回答」，即假定模型要看图，偏向情况二。

**我们：每轮瘦视图**

```json5
{ imageInfo: [], searches: [ { query: "海边", first: 13, count: 3 } ], picked: [] }
```

历史里留「图库搜索：找到 3 张 → #13～#15」。「第 2 张」写 `${vision.lastSearch[2]}`，Runtime 换成 #14 的地址；编号会话内唯一，下一次搜索从 #16 起。

#### 展开：地址放哪、描述从哪来、文字认不出时

| 问题 | 业界具体怎么做 | 我们 |
|------|----------------|------|
| 地址放哪 | LangChain：放进 `artifact`，模型看不到，代码自己取。Deep Agents：图存到虚拟文件系统，`content` 里写 `已保存到 /images/sunset.png`，模型看得到路径。OpenAI / Anthropic：`file_id` 写在请求结构里，模型看不到 | 账本里，模型只见编号 |
| 描述从哪来 | 工具返回里本来就有的标题、tag；或 Deep Agents 建议的子 agent：主 agent 派一个任务「看这 3 张，各写一句」，子 agent 用多模模型看图，只把文字交回主 agent | 工具返回的 tag / caption 进 `desc`；上传图默认空，要认内容时再看 |
| 文字认不出是哪张 | 没有统一做法：要么让用户点选，要么换多模模型看图 | `vision.select({scope, query})`：先用 desc 过滤，不够再由视觉模型看候选，只回 `{numbers: [14]}`，主模型可以是纯文本 |

### 情况二：多模模型，需要判断要不要看图

适用于「哪张更亮」「有太阳的那张」、上传图没有描述、要按图内容回答问题。

| 做法 | 谁在用 | 代价 |
|------|--------|------|
| 工具每次都把图片块放进结果 | LangChain `content` 放图片块、MCP `image`、OpenAI 工具结果的图片数组 | 每张图每轮都占 token；历史一压缩，旧图就丢 |
| 先给名单，模型决定再加载 | ADK `LoadArtifactsTool`、MCP 先给 `resource_link` 再读 | 多一轮；加载的内容只附这一次，不进历史 |
| 控制每张图的清晰度 | OpenAI `detail`、Gemini 单张 `resolution` | 档位越高 token 越多 |

「要不要看」没有哪家在运行时自动判断，都是给模型一个加载工具，由模型按指令自己决定调不调。我们同样：默认不附像素；序号已明确时直接调业务工具；需要看像素时调 `vision.load`；要在整批里按内容挑时调 `vision.select`。

#### 展开：三种做法各走一遍

**做法 1：工具每次都把图放进结果**

```python
# LangChain：content 里放图片块
ToolMessage(tool_call_id="call_1", content=[
    {"type": "text", "text": "找到 3 张："},
    {"type": "image", "url": "https://cdn.example/10082.jpg"},
    {"type": "image", "url": "https://cdn.example/10090.jpg"},
    {"type": "image", "url": "https://cdn.example/10131.jpg"},
])
```

MCP 是 `{"type": "image", "data": "<base64>", "mimeType": "image/png"}`；OpenAI 是工具结果里放 `input_image` 数组。效果一样：这几张图进了历史，之后每一轮都随历史重发。按 Gemini `high` 一张约 1120 token 估，48 张就是每轮约 5 万 token。历史被压缩成摘要时，Deep Agents 文档写明旧轮次的图片块会丢掉，只剩摘要里的文字。

**做法 2：先给名单，模型决定再加载**（ADK 源码里的实际流程）

1. 第 N 次请求：指令里带上面那段名单。用户问「哪张最亮」。
2. 模型调用 `load_artifacts({"artifact_names": ["sunset.png", "beach.png"]})`。
3. 工具结果写进历史的只有一句：`artifact contents temporarily inserted and removed. to access these artifacts, call load_artifacts tool again.`
4. 第 N+1 次请求：ADK 在这一次请求里临时追加一条 user 内容「`Artifact sunset.png is:` + 图片」，模型看着图回答。
5. 第 N+2 次请求：图不在了，要看得再调一次。

MCP 的对应做法是先给 `resource_link`，要看时再 `resources/read`；读回的内容按普通结果处理，规范没有「只附一次」的约定。

**做法 3：控制每张图的清晰度**

```json
{ "type": "input_image", "file_id": "file-abc", "detail": "low" }
```

Gemini 是在单张图上设 `"resolution": "low"`（约 280 token）到 `"ultra_high"`（约 2240 token）。只决定看得多细、花多少 token，不决定看不看。

**我们对应的写法**

```json5
// 模型要比较亮度：先加载
vision.load({ numbers: [13, 14], detail: "low" })
// 历史里只留：已加载 #13、#14 供本次查看
// 下一次请求临时附上 #13、#14 的像素，每张标编号；再下一次就没有了
```

## 各家实际怎么做

### 1. 模型厂商：原图换成 file_id，多轮继续引用

OpenAI 的工具结果可以是字符串，也可以是图片或文件对象的数组。给模型的图片有三种写法：公网 URL、base64 data URL、Files API 上传后得到的 `file_id`（上传时 `purpose` 填 `vision`，文件存在 OpenAI 的文件存储里）。

多轮修图不靠模型记住像素，有两种接法：

- **`previous_response_id`**：接上一整次回复（`resp_…`）。服务端把那条链上的全部历史接回来，包括里面所有的图，不是只留一张；回复对象默认保存 30 天，链上历史仍按输入 token 计费。下一句「改得写实一点」改哪张，由模型看上下文自己判断。
- **`image_generation_call` 的 id**：只接某一次生图结果（`ig_…`），把它作为输入项放回请求，明确指定改这一张。

`resp_…`、`ig_…`、`file-…` 是三种不同对象的 id：一整次回复、回复里的一次生图、存储里的一个文件。它们由开发者的代码写进 API 请求结构，模型不读也不写；服务端把 `resp_…` 换成之前的历史，把 `file-…`、`ig_…` 换成图片，图片再被编码成视觉 token 交给模型。模型因此「看到」的是图本身，不是 id，也没有自带的编号。多张图时要么靠模型看图判断改哪张，要么由开发者传具体的 `ig_…`。

厂商自己也知道这个缺口。Anthropic 的视觉文档建议：一次给多张图时，在每张前面加一句文字标签（`Image 1:`、`Image 2:`），后续提问和后面的轮次就能按名字指代。这就是我们编号标签 `#n` 的最简形态；我们把它做成会话级、永不回收、可按批次引用。

Anthropic 的 Files API 是一个工作区级的文件存储：

| 能力 | 说明 |
|------|------|
| 上传一次、按 `file_id` 引用 | 用在 `image`（jpeg / png / gif / webp）、`document`（PDF、纯文本）、`container_upload`（交给代码执行工具的数据）三种内容块里，不用每轮重传 base64 |
| 下载 | 只能下载 skill 或代码执行工具生成的文件；自己上传的文件不能下载 |
| 管理 | 列表（分页，每页最多 1000 条）、查元数据、删除；上传后不能改、不能重命名 |
| 过期 | 上传时可设 `expires_in_seconds`，1 小时到 90 天；不设就一直保留到删除 |
| 容量 | 单文件 500 MB，每个组织共 1 TB |
| 隔离 | 按工作区，不按用户、会话；同一工作区的任何请求都能引用。官方要求不要接受终端用户传来的 `file_id`（否则一个用户能读到另一个用户上传的文件），用户与文件的对应关系由应用自己维护；多租户每个租户一个工作区。这是安全要求，和支不支持公网图无关 |
| 费用与限流 | 上传、下载、列表、删除都免费；文件内容进请求时按输入 token 计费。约 500 次 / 分钟 |
| 状态 | 已正式发布，不再需要 beta 请求头；不支持零数据保留 |

Files API 不是必经之路：Claude 的图片块本身支持三种来源，base64、公网 URL、`file_id`。公网图直接给 URL；本地图因为 API 在云端、读不到设备上的路径，要么转成 base64 随请求发，要么先上传拿 `file_id`。`file_id` 形如 `file_011CNha8iCJcU1wXNR6q4V8w`，由代码填写，模型不需要抄。

它解决的是「同一份字节不重复上传」，不管「这一会话里有哪些图、第几张是哪张」。用户、会话和文件之间的对应要应用自己记，这一层就是我们的视觉账本。

这对应我们的编号 `#n`：真正要传的是短号，不是整张图。差别是他们的短号由文件服务发，我们的由会话发，而且带来源、能按批次和序号取。他们没有「第 35 张」这种序号，因为默认需要看的那几张已经在对话里。

**看图的清晰度是可调的**，按单张图设置：

| 厂商 | 参数 | 档位 | 说明 |
|------|------|------|------|
| OpenAI | `detail` | `low` / `high` / `original` / `auto` | 各模型的尺寸规则不同；当前文档写明部分模型 `low` 不一定比 `high` 省 token |
| Gemini 3 / 4 | 单张图的 `resolution` | `low` ≈280、`medium` ≈560、`high` ≈1120、`ultra_high` ≈2240 token | 官方对一般识图推荐 `high`；同一请求里可以混用档位 |

来源：

- OpenAI Function calling：工具输出可以是字符串，或图片 / 文件对象数组。https://developers.openai.com/api/docs/guides/function-calling
- OpenAI Image generation：多轮用 `previous_response_id` 或 image call id。https://developers.openai.com/api/docs/guides/tools-image-generation
- OpenAI Conversation state：`previous_response_id` 串起整条历史，回复默认存 30 天，链上输入照常计费。https://developers.openai.com/api/docs/guides/conversation-state
- OpenAI Images and vision：URL / base64 / `file_id` 三种输入与 `detail` 档位。https://platform.openai.com/docs/guides/images-vision
- Gemini Media resolution：单张图档位与 token 数。https://ai.google.dev/gemini-api/docs/media-resolution
- Anthropic Vision：多轮用 `file_id`，避免每轮重传 base64。https://platform.claude.com/docs/en/build-with-claude/vision
- Anthropic Files API。https://platform.claude.com/docs/en/build-with-claude/files

### 2. Agent 框架：模型看摘要，程序留原件

**LangChain**：一次工具调用的结果是一条 `ToolMessage`，里面有两个字段：

- `content`：下一轮会发给模型的内容。可以是一段文字，也可以是文字块和图片块组成的列表；放了图片块，模型就会看到像素。
- `artifact`：一个字典，**不发给模型**，只给程序读，比如文档 id、页码、原始结果。

不是每张图都自带 `content`。一张图进不进模型，由写工具的人决定：把图片块放进 `content`，模型看图；只在 `content` 里写一句描述、把图的路径或 id 放进 `artifact`，模型只看到文字。`artifact` 是任意字典，框架不解释里面的值，本地路径、公网链接、云对象 id 都能放；怎么用由后续代码自己处理。

**Deep Agents**（LangChain 的 agent 框架）在多模态文档里直接给了建议：

- 工具产出大图时，存到文件系统或对象存储，返回一句简短描述加路径或 URL；
- 长对话里优先传引用，不传 base64 图片块；
- 看图多的活交给子 agent，主 agent 只拿回一段文字结果；
- 历史被压缩成摘要时，旧轮次里的图片块会丢掉，模型只能看到摘要里对图的文字描述。

**Google ADK 的 Artifact Service** 是一个存二进制文件的地方，和会话状态分开：会话状态只放小的键值，图片、PDF、音频这类大数据放 artifact。

- 每个 artifact 用文件名标识，默认属于当前会话；文件名加 `user:` 前缀则属于这个用户、跨会话可用；
- `save_artifact(文件名, 内容)`：把字节和类型存进去，返回版本号；同名再存会生成新版本，不覆盖；
- `load_artifact(文件名, 版本)`：把内容取回给**调用它的代码**，不填版本取最新；取不到返回空；
- 另有列出、删除、查版本。

`save` 和 `load` 都只是程序存取文件，本身不让模型看到任何东西。要让模型看，得用内置的 `LoadArtifactsTool`，它做两件事：

1. 把可用的 artifact 名单写进模型指令；
2. 模型调用 `load_artifacts` 后，把选中的内容**临时**附在这一次请求里，**不写回会话历史**；后面的轮次要再看，得再调一次。

这就是我们的 workmemory + 视觉账本 + 瘦视图 + `vision.load`：

- ADK 每轮列出的名单，对应我们每轮重算的瘦视图；
- `load_artifacts` 对应 `vision.load`，同样只附下一次请求、不进历史、占一轮；
- ADK 要工具自己调用 `save_artifact`。我们不改旧工具返回，所以用工具策略里的 `listPath` / `refPath` 由 Runtime 代为入账；新工具直接返回标准 `media[]` 字段。

来源：

- LangChain ToolMessage.artifact。https://docs.langchain.com/oss/python/langchain/messages
- Deep Agents 多模态：大图存后端，消息里传路径。https://docs.langchain.com/oss/python/deepagents/multimodal
- Google ADK Artifacts，含 LoadArtifactsTool。https://adk.dev/artifacts/

### 3. MCP：要看的图内联，不看的图给链接

MCP 工具结果里，图片有两种：

- `image`：base64 直接放进结果，给模型马上看。适合一张小图。
- `resource_link`：只给 URI、名字、说明。客户端或下一步真要用时再 `resources/read`。适合很多张、很大、或者只是给用户看。

一篇实践说明写得很直白：十二张缩略图应该回十二个链接，不要回十二段 base64。链接旁边要有一句文字，否则模型不知道这张图值不值得打开。

这对应我们「历史和瘦视图里只有编号与描述，像素按需加载」。MCP 没有统一的选图工具，打开哪张由客户端或模型再发一次读资源；而且仍是一张图一个链接，没有批次。

来源：

- MCP Tools：image 与 resource_link。https://modelcontextprotocol.io/specification/draft/server/tools
- 何时内联、何时给链接。https://mcporbit.com/blog/return-an-image-from-an-mcp-tool

### 4. 相册产品：先搜，用户点开，再修

Google Photos 的 Ask Photos 用自然语言搜库，复杂问题会在后台继续收窄结果。编辑是另一条路：先打开某一张，再在这张上说「去掉背景的车」。帮助文档写明，Ask Photos 只处理已经备份到云端的照片。端上没上传的图，云侧编辑用不了。

也就是说，消费级产品通常不让模型在 48 张里口头点「第 3 张」或「有太阳的那张」然后直接修。它们把选择交给用户点击，把「图必须在云上」交给备份。我们要的语音连续操作（不点开、直接说第几张、整批加进相册）比这条产品路径更进一步，所以才需要 `picked`、批次引用和调用前上传。

来源：

- Ask Photos 搜索与编辑。https://support.google.com/photos/answer/15318661
- 对话式编辑先落在当前打开的那张上。https://blog.google/products-and-platforms/products/photos/ai-photo-editing-google-photos/

## 多轮多图接续：做得好的靠什么

接得好的产品，靠的都不是模型自己记住哪张是哪张，而是下面三种办法之一：

| 办法 | 例子 | 接得好的地方 | 接不上的地方 |
|------|------|--------------|--------------|
| 界面上点选 | Midjourney 四宫格下的 U1～U4、V1～V4 按钮；ChatGPT 打开某张图后用 Comment / Select 圈出位置再描述 | 用户点了哪张就是哪张，没有歧义 | 依赖点击，语音场景用不上 |
| 服务端接上一条链 | Gemini 图像模型的 chat 会话，靠回传 thought signature 保持多轮修图一致；OpenAI `previous_response_id` | 「再写实一点」这类连续改最新一张很稳 | 只适合一条线往下改；「回到前天那张」「第二批第 3 张」仍要模型从历史里猜 |
| 提示词里给图贴名字 | Gemini 文档建议多参考图用「image 1 / image 2」、`displayName` 或图前插文字标签；Anthropic 的 `Image 1:` | 一次请求内多图分得清 | 名字只在本次请求有效，跨轮跨批不保证 |

公开评测也说明纯靠模型不够：MMID（KDD 2026）的「视觉指代召回」任务里，GPT-4o 在多图多轮对话中认对所指图片 85.5%，开源模型平均 28.8%；MMRC（ACL 2025）发现对话越长记忆越差、中段最差，加一个「记笔记」把关键信息记下来、每轮提醒模型，效果明显提升。

我们的编号账本和每轮瘦视图，相当于把「点选」换成语音能说的编号，把「记笔记」做成 runtime 维护的固定结构。

来源：

- Midjourney U / V 按钮。https://github.com/midjourney/docs/blob/main/data/faq.txt
- ChatGPT 图片编辑与图库。https://help.openai.com/en/articles/11084440-images-in-chatgpt
- Gemini 多轮修图与 thought signature。https://docs.cloud.google.com/gemini/platform/models/capabilities/thinking/thought-signatures
- Gemini 多参考图标注。https://docs.cloud.google.com/gemini/platform/models/capabilities/gemini-image-generation-best-practices
- MMID。https://dl.acm.org/doi/10.1145/3770855.3817554
- MMRC。https://aclanthology.org/2025.acl-long.1096/

## 和我们方案的对照

| 我们现在的做法 | 业界对应 | 差别 |
|----------------|----------|------|
| 账本不进模型，只给瘦视图：编号、来源、描述，搜索每批一个对象 | LangChain artifact、ADK artifact 名单、MCP resource_link | 思路一致。业界一张图一个名字或链接；我们把搜索结果压成批次对象 |
| 编号 `#n`，不让模型抄地址 | OpenAI / Anthropic `file_id` | 一致。他们的短号由文件服务发，我们的由会话发，而且永不回收 |
| 默认不附像素，`vision.load` 按需看、不写历史 | ADK `LoadArtifactsTool`；MCP 先给链接再读 | 一致，同样占一轮 |
| `vision.load` 的 `detail` | OpenAI `detail`、Gemini 单张 `resolution` | 透传给支持档位的模型；不能默认 `low` 一定更省 |
| 新工具返回标准 `media[]`；旧工具用 `listPath` / `refPath` 入账 | 新工具返回标准图片块，或自己调用 `save_artifact` | 配置抽取只为兼容改不动的旧工具 |
| `vision.select` 在一批或几批搜索结果里按内容挑 | 相册产品用用户点选；框架用「再加载这张」 | 语音场景补的。业界没有通用的选图工具 |
| `${vision.search[-2:]}` 整批、跨批引用 | 无 | 语音场景补的。业界都是逐个引用 |
| 云修图前上传图库图，端剪辑前下载公网图 | Google Photos 要求先备份；模型 API 只认 file_id / URL | 一致，而且都只搬即将使用的那几张，不搬整次搜索结果 |

## 业界没有直接对应、由我们自己定的

这几项找不到可以照抄的公开做法，依据见设计文档对应章节：

| 选择 | 原因 | 设计文档 |
|------|------|----------|
| 编号会话内永不回收 | 历史里的 `#52` 写下后不改，回收会让旧标签指到别的图 | §3.1、§9 |
| 瘦视图放在 developer 消息，位于历史之后、当前句之前 | 它是 Runtime 注入的状态，不是用户原话；位置固定，缓存稳定 | §4.1、§4.2 |
| 搜索结果按批给模型，保留最近几批 | 「第 x 张」「都要」都不需要逐张明细；逐张列行每轮约 1k token | §3.2 |
| 描述（caption）按需生成，不预先给每张上传图做 | 只靠编号、当前选中就能指代时不需要描述；要按内容认图时 `vision.load` 直接看图 | spec §13.4 |
| 端侧运行时自己维护账本 | 端上上传完成直接入账，每轮从账本裁瘦视图，不经过额外的轮级上下文中转 | spec §13.3 |

## 已采纳的借鉴

初稿列的两点都已进入方案：

1. 新工具直接返回标准图片引用：现方案的标准 `media[]` 字段，`listPath` 只留给旧工具。
2. 模型要看某一张时再加载，看完不写进历史：现方案的 `vision.load`，原来「前 30 张进多模态」随之下线。
