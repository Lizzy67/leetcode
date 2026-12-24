# 业界怎么处理「先搜图，再选一张去修」

> 调研结论，用来对照 [`vision-context-design.md`](./vision-context-design.md)（字段以它为准）和讨论过程 [`vision-context-search-edit-chain.md`](./vision-context-search-edit-chain.md)。  
> 初稿 2026-11-17；2026-12-24 按现方案更新，并重新核对了 ADK、MCP、OpenAI、Gemini、Anthropic Files API 的官方文档。

## 结论

业界把这件事拆成两层，和我们的分法一致：

- **给模型看的**：一段说明，外加按需加载的少量图片。图片用 `file_id`、URL 或资源链接，不把原图字节反复塞进每一轮。
- **给程序留的**：原图放在会话旁边的文件库里。后面的工具拿短号去取，不从对话原文里抠 URL。

没有一家把「图库 id、沙箱路径、公网 URL、云对象」合成一本会话图片账本，再支持「第 3 张」「有太阳的那张」「猫和狗都要」。这一层是产品自己做的。模型厂商只保证「这张图有一个稳定 id，后面还能再交给模型或工具」。

## 各家实际怎么做

### 1. 模型厂商：原图换成 file_id，多轮继续引用

OpenAI 的工具结果可以是字符串，也可以是图片或文件对象的数组。给模型的图片有三种写法：公网 URL、base64 data URL、Files API 上传后得到的 `file_id`（上传时 `purpose` 填 `vision`，文件存在 OpenAI 的文件存储里）。

多轮修图不靠模型记住像素，有两种接法：

- **`previous_response_id`**：接上一整次回复（`resp_…`）。服务端把那条链上的全部历史接回来，包括里面所有的图，不是只留一张；回复对象默认保存 30 天，链上历史仍按输入 token 计费。下一句「改得写实一点」改哪张，由模型看上下文自己判断。
- **`image_generation_call` 的 id**：只接某一次生图结果（`ig_…`），把它作为输入项放回请求，明确指定改这一张。

`resp_…`、`ig_…`、`file-…` 是三种不同对象的 id：一整次回复、回复里的一次生图、存储里的一个文件。它们都写在 API 请求结构里，由服务端换成历史或像素，模型看到的是图和文字，不是这些 id。所以多张图时「改哪张」仍要么靠模型看图判断，要么由开发者传具体的 `ig_…`。OpenAI 没有给图编号，这正是我们要补的。

Anthropic 的 Files API 是一个工作区级的文件存储：

| 能力 | 说明 |
|------|------|
| 上传一次、按 `file_id` 引用 | 用在 `image`（jpeg / png / gif / webp）、`document`（PDF、纯文本）、`container_upload`（交给代码执行工具的数据）三种内容块里，不用每轮重传 base64 |
| 下载 | 只能下载 skill 或代码执行工具生成的文件；自己上传的文件不能下载 |
| 管理 | 列表（分页，每页最多 1000 条）、查元数据、删除；上传后不能改、不能重命名 |
| 过期 | 上传时可设 `expires_in_seconds`，1 小时到 90 天；不设就一直保留到删除 |
| 容量 | 单文件 500 MB，每个组织共 1 TB |
| 隔离 | 按工作区，不按用户、会话；同一工作区的任何请求都能引用。官方要求不要接受用户传来的 `file_id`，用户与文件的对应关系由应用自己维护；多租户每个租户一个工作区 |
| 费用与限流 | 上传、下载、列表、删除都免费；文件内容进请求时按输入 token 计费。约 500 次 / 分钟 |
| 状态 | 已正式发布，不再需要 beta 请求头；不支持零数据保留 |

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

LangChain 的工具可以返回两份：`content` 进模型，`artifact` 不进模型。文档写明 artifact 是给程序用的，例如大图的 base64、文档 id。Deep Agents 更直接：大图存到文件系统或对象存储，消息里只留路径或 URL。

Google ADK 有独立的 Artifact Service，和会话状态分开。工具里 `save_artifact("chart.png", 图片)`，另一个工具 `load_artifact("chart.png")`。内置的 `LoadArtifactsTool` 做两件事：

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
