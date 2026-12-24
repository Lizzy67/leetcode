# 业界怎么做多轮多图的接续与选图

> 用来对照 [`vision-context-design.md`](./vision-context-design.md)（字段以它为准）。  
> 初稿 2026-11-17；2026-12-24 按「场景 → 方案大类 → 各家实现」重写，并核对了各家官方文档和 ADK、Codex、DeepSeek Harness 源码与说明。

## 结论

- 接得好的产品都不靠模型自己记住哪张是哪张，而是借外力：界面点选、服务端接上一条链、给图贴名字、名单加按需加载。
- 模型厂商只管「这张图有个 id，后面还能再用」，并建议多图时贴 `Image 1:` 这类标签；会话里有哪些图、第几张是哪张，要应用自己记。
- Agent 框架里最接近我们的是 Google ADK：文件存在会话旁边，每轮现加一份名单，模型要看时再加载、只附一次。它没有编号、来源、描述和批次，也不负责把指代换成工具要的地址。编程类 agent（Cursor、DeepSeek Harness 等）走的是另一条路：默认把图全给模型，路径当名字，超预算才降级成占位。
- 没找到哪家做了会话级、永不回收、可按批次引用的编号，这一层是语音场景要我们自己补的。

## 一、场景入口

| 场景 | 例子 | 难在哪 |
|------|------|--------|
| 连续改最新一张 | 文生图后「再写实一点」 | 只要接上上一张 |
| 回到之前某张 | 「把两轮前修的那张再改一下」 | 中间插了别的图，模型容易拿错（我们的错误用例：文生图续写拿到了两轮前的修图结果） |
| 在一批里按序号挑 | 「第 3 张」 | 序号要跨轮稳定，下一次搜索不能又从 1 开始 |
| 按内容挑 | 「有太阳的那张」 | 要看像素或描述 |
| 整批、跨批 | 「猫和狗都加进萌宠相册」 | 要能指代一整批，甚至几批 |
| 跨来源组合 | 「把我上传的那张和刚生成的拼一起」 | 上传、图库、生成的地址格式不同，工具要的格式也不同 |

公开评测说明纯靠模型不够：

- **MMID（KDD 2026）视觉指代召回**：韩语服装导购对话，平均每段约 10 张图；用户说「刚才选的那件」，从 4 张候选图里选对（另两个干扰项是对话里出现过的别的图、属性略改的相似图）。GPT-4o 85.5%，开源模型平均 28.8%，接近 4 选 1 的瞎猜水平。即使只有 4 个候选，GPT-4o 也约 1/7 选错；把图换成属性文字后 GPT-4o 降到 64.5%。
- **MMRC（ACL 2025）**：354 个真实用户的多图开放对话，4～22 轮。对话越长记忆越差、中段最差。它的「记笔记」是另起一个模型，每轮用户发言后把关键偏好和事实更新进一份 JSON 笔记，答题时把笔记附进提示。对文字事实的回忆、更新提升明显，弱模型 0～5 分制能涨 1.5～2 分，GPT-4o 涨 0.2～0.4 分；但对「记住哪张图是哪张、属于谁」的图片管理能力几乎没用（+0.02～0.20）。

两者合起来看：文字笔记管得住事实，管不住图的身份；要稳定指代，得给每张图一个明确的标识。

## 二、可选的几大类方案

| 方案 | 怎么指代 | 代表 | 适合的场景 | 接不上的地方 |
|------|----------|------|------------|--------------|
| A. 界面点选 | 用户点哪张就是哪张 | Midjourney 四宫格的 U1～U4 / V1～V4；ChatGPT 打开图后用 Comment / Select 圈位置；Google Photos 先打开一张再说怎么改 | 全部，且没有歧义 | 依赖点击，语音用不上 |
| B. 服务端接上一条链 | 模型从接回来的历史里自己判断 | OpenAI `previous_response_id`；Gemini chat 会话回传 thought signature；Grok `previous_response_id` | 连续改最新一张 | 回到之前某张、按序号、整批，仍靠模型猜 |
| C. 给图贴名字 | 文字标签 `Image 1:` / `image 1` | Anthropic、Gemini 的官方建议；Codex 把附件标成 `[Image #N]`；DeepSeek Harness 每张图前写哈希 id 和路径 | 一次请求内多图分得清 | 名字由开发者或产品自己发，框架不保证跨轮跨批稳定 |
| D. 名单 + 按需加载 | 文件名或路径 | ADK `LoadArtifactsTool`；Cursor、Claude Code、Codex、DeepSeek Harness 按路径读图；MCP `resource_link` | 图多、大部分轮次不用看像素 | 名单只有名字；看图多一轮 |
| E. 图片块一直留在历史 | 模型直接看历史里的图 | LangChain `content` 放图片块；OpenAI Agents SDK `ToolOutputImage`；Vercel AI SDK `toModelOutput`；MCP `image` | 图少、轮次短 | 每轮都占 token，历史一压缩旧图就丢 |

我们的方案 = C 做成会话级（编号由 Runtime 统一发、永不回收、可按批次）+ D（瘦视图当名单，`vision.load` 按需看）+ 补一个按内容挑的 `vision.select`。语音场景没有 A，所以要用编号顶替点选。

## 三、模型厂商（简写）

**图片怎么传**：OpenAI、Anthropic、Gemini、Grok 都支持公网 URL 和 base64；OpenAI、Anthropic 另有 Files API 上传后用 `file_id`。这些 id 写在请求结构里，由代码填，服务端换成图片再给模型，模型不读也不写。

**多轮接续**：

- OpenAI：`previous_response_id` 接回整条历史（含其中所有图，默认存 30 天，照常按输入 token 计费）；或把某次生图结果的 `ig_…` 放回请求，指定改这一张。
- Gemini：图像模型走 chat 会话，每轮回传 thought signature 以保持人物和构图一致；Nano Banana 3 缺签名直接报 400。
- Grok：服务端 `image_generation` 工具，生成项 id 前缀 `ig_`、编辑项 `ie_`；文档写明模型可以编辑「对话里已有的任何图」，改哪张由模型判断；`action: "edit"` 可限定只改不生成。

**编号建议**：

- Anthropic：多图时每张前加 `Image 1:`、`Image 2:`，后续提问和后面的轮次就能按名字指代。
- Gemini：多参考图用「image 1 / image 2」、`displayName`，或在每张图前插文字标签。

两家都只是建议，因为 API 无状态，消息由调用方拼，编号只能交给开发者。

**Files API 能力**：

| 能力 | OpenAI | Anthropic |
|------|--------|-----------|
| 上传后引用 | `purpose: "vision"`，在图片输入里用 `file_id` | 用在 `image`、`document`、`container_upload`（交给代码执行沙箱）三种块里 |
| 下载 | — | 只能下载 skill / 代码执行生成的文件，自己上传的不能下载 |
| 管理 | 列表、查询、删除 | 列表（每页最多 1000）、查元数据、删除；不能改名 |
| 过期 | — | 可设 1 小时到 90 天，不设就一直保留 |
| 容量 | — | 单文件 500 MB，每组织 1 TB |
| 隔离 | — | 按工作区，不按用户、会话；官方要求不要接受终端用户传来的 `file_id`，用户和文件的对应由应用自己维护 |

两家的 Files API 解决的都是「同一份字节不重复上传」，不管「这个会话里有哪些图、第几张是哪张」。

**清晰度**：OpenAI 单张图设 `detail`；Gemini 单张图设 `resolution`（`low` 约 280 token 到 `ultra_high` 约 2240 token）。只决定看多细，不决定看不看。

## 四、Agent 框架怎么做

### 4.1 Google ADK（最接近我们）

ADK 是 Google 的开源 agent 开发框架，和 LangChain 同类，主要配 Gemini。图片相关的是两样东西。

**`ArtifactService`：存在会话旁边的文件库**

- 会话状态只放小的键值，图片、PDF、音频放 artifact。
- 用文件名标识，默认属于当前会话；文件名加 `user:` 前缀则属于这个用户、跨会话可用。
- `save_artifact(文件名, 内容)` 存字节和类型，返回版本号，同名再存生成新版本；`load_artifact(文件名, 版本)` 把内容取回给调用它的代码。
- 这两个都只是程序存取，本身不让模型看到任何东西。

**`LoadArtifactsTool`：让模型知道有哪些、要看时再看**

每次请求，它往指令里追加一段名单（源码原文）：

```text
You have a list of artifacts:
  ["sunset.png", "beach.png", "user:selfie.png"]

  When the user asks questions about any of the artifacts, you should call the
  `load_artifacts` function to load the artifact. Always call load_artifacts
  before answering questions related to the artifacts, regardless of whether the
  artifacts have been loaded before. Do not depend on prior answers about the
  artifacts.
```

模型要看图时的流程：

1. 第 N 次请求带着名单。用户问「哪张最亮」。
2. 模型调用 `load_artifacts({"artifact_names": ["sunset.png", "beach.png"]})`。
3. 写进历史的工具结果只有一句：`artifact contents temporarily inserted and removed. to access these artifacts, call load_artifacts tool again.`
4. 第 N+1 次请求：ADK 只在这一次请求里临时追加「`Artifact sunset.png is:` + 图片」，模型看着图回答。
5. 第 N+2 次请求：图不在了，要看得再调一次。

两个可定制的回调：`process_artifact_names` 可以把某些文件从名单里藏起来（只给程序用）；`process_artifact` 可以在附给模型前改写或过滤内容。

**和我们的对应**

| ADK | 我们 | 差别 |
|-----|------|------|
| artifact 文件库 | 视觉账本 | 账本一行还记来源、地址类型、描述、批次 |
| 每次请求现加名单，不进历史 | 每轮瘦视图，不进历史 | 名单只有文件名；瘦视图有编号、来源、描述，搜索结果每批一个对象 |
| 名字由 `save_artifact` 的调用方起，可能重名、按版本覆盖 | 编号由 Runtime 统一发，永不回收 | 我们的编号短、不重复，历史里写下的 `#n` 一直有效 |
| 模型填文件名 | 模型填编号或 `${vision...}` 引用 | 我们支持 `search[-2:]`、`image[13:24]` 整批和范围 |
| `load_artifacts` 只附下一次请求 | `vision.load` 只附下一次请求 | 一致，同样多一轮 |
| 工具自己调 `save_artifact` | 新工具返回标准 `media[]`；旧工具用 `listPath` / `refPath` 由 Runtime 代为入账 | 我们不要求改旧工具 |
| 不管地址转换 | 调用前按工具要的格式上传、下载或签名 | 我们补的 |
| 默认指令「问到就先加载」，假定要看图 | 默认不看像素，按编号能定的直接调业务工具 | 端侧主模型可以是纯文本 |

### 4.2 LangChain / Deep Agents

一次工具调用的结果是一条 `ToolMessage`：

```python
ToolMessage(
    tool_call_id="call_1",
    content="找到 3 张：1. 海边日落  2. 沙滩阴天  3. 戴墨镜自拍",
    artifact={"photos": [{"path": "file://media/Photo/10082"}, ...]},
)
```

- `content` 发给模型，可以是文字，也可以放图片块（放了模型就看到像素）。
- `artifact` 是任意字典，不发给模型，本地路径、公网链接、云对象 id 都能放。
- 「1、2、3」是工具这一次自己写的序号，下一次搜索又从 1 开始。
- 让下一个工具拿到「第 2 张」：工具签名加 `runtime: ToolRuntime` 能读 `runtime.state["messages"]`（含之前的 `artifact`），返回 `Command(update=...)` 能写自定义 state。怎么把「第 2 张」对到路径，要开发者自己写；不写的话常见做法是把路径放进 `content` 让模型抄。

Deep Agents（LangChain 的 agent 框架）的多模态建议：大图存文件系统或对象存储，返回一句描述加路径；长对话传引用不传 base64；看图多的活交给子 agent，主 agent 只拿回文字；历史压缩成摘要时旧图会丢，只剩摘要里的文字。

### 4.3 编程类 agent：Cursor、Claude Code、Codex、DeepSeek Harness

这一类都是「用户贴的图直接进消息，工作区里的图按路径读」，路径就是图的名字。

- **Cursor**：用户粘贴、拖入的截图作为附件随消息发给模型；工作区里的图片用读文件工具按路径读（png / jpg / gif / webp / svg，需模型支持看图）；`@Browser` 和浏览器工具能截图。看图多的活可以交给子 agent：主 agent 把文件路径传给它，子 agent 看完只回文字。长对话会被压缩成文字摘要。
- **Claude Code**：`Read` 工具传绝对路径即可读图，按模型限制缩放后给模型看。MCP 工具返回的图（如浏览器截图）内联显示的同时存到会话的 `tool-results` 目录，后面可以按路径再裁剪、复用。
- **Codex**：内置 `view_image(path, detail?)` 按本地路径加载图片；用户附上的图标成 `[Image #N]`。
- **DeepSeek Harness（dsh）**：DeepSeek 开源的 agent 框架，自带编程 CLI。这一类里图片处理做得最细（以下按源码）：
  - 图片是会话里的持久附件，id 是内容哈希 `sha256:<64 位>`；历史里存附件引用，不存字节。`read_image(file_path)` 读进来的图也成为附件。
  - **默认每次请求都带上全部保留的图**（走 Files API 的 `file_id`，省带宽不省视觉 token），每张图前插一句：

    ```text
    Image "screenshot.png" (sha256:9f2c1a7b…); request preview 1302x1302px. Normalized copy (read-only; …): "/…/attachments/9f2c….png" … Copy to a writable path ending in .png before editing.
    ```

  - 纯文本模型：每张图换成 `[image omitted because this model accepts text only; attachment sha256:9f2c1a7b]`，历史里的引用不变。
  - 超过每次请求 600 张或 128 MiB：从最老的按台阶成批去掉（20 张 / 64 MiB 一批，保住提示缓存），换成 `[image omitted to fit request image limits; "名字" (sha256:…). Normalized copy …: "路径" …]`，并记成事件，换模型、恢复会话后仍保持。要再看就用 `read_image` 按路径读回。

这一类本质是「全给 + 路径当名字」：Cursor、Claude Code、Codex 靠模型从对话里抄路径；DeepSeek Harness 在此基础上给每张图贴哈希 id 和路径，并在超预算或换纯文本模型时降级成占位。和我们相同的只有两点：历史存引用、纯文本模型看占位。不同的是它默认给全部像素（我们默认不给），标识是长哈希加路径（我们是短编号），没有批次、序号引用，也不负责把指代换成工具要的地址。可借鉴的是按台阶成批降级以保住缓存，以及在占位里写明怎么把图再拿回来。

### 4.4 图片块直接进历史的框架

- **OpenAI Agents SDK**：工具可以返回 `ToolOutputImage(image_url=… | file_id=…, detail=…)`，SDK 转成 `input_image` 放进工具结果。
- **Vercel AI SDK**：工具的 `toModelOutput` 把结果转成图片内容块；多模态工具结果仍标为实验性。
- **AutoGen**：消息可以是 `MultiModalMessage`（文字和图片混排），但 `AssistantAgent` 的工具结果会被拍平成字符串，原生不能让工具返回图片给模型。

这一类都是方案 E：图进历史后每轮重发，没有编号和批次，选哪张靠模型看。

### 4.5 MCP

工具结果里的图有两种：

- `image`：base64 直接放进结果，给模型马上看。
- `resource_link`：只给 `uri`、`name`、`description`，要用时再 `resources/read`。

```json
{ "type": "resource_link", "uri": "file:///media/Photo/10082", "name": "海边日落", "description": "有太阳", "mimeType": "image/jpeg" }
```

`uri` 符合 RFC 3986 即可：规范列了 `https://`（仅当客户端能自己下载时用）、`file://`、`git://`，也允许自定义，如 `photo://album/10082`。规范没规定客户端怎么把链接交给模型，常见做法是原样给，下一步多半由模型抄 `uri`，URI 越长越容易抄错。读回的内容按普通结果处理，没有「只附一次」的约定。

和我们现状像：各工具按统一格式返回带地址的结果。这次改造要去掉的正是「模型抄地址」这一步。

## 五、和我们方案的对照

没有哪个产品整体上和我们的思路一样。按模块拆，各有最接近的：

| 我们方案里的一块 | 最接近的 | 像在哪 | 差在哪 |
|------------------|----------|--------|--------|
| 账本不进模型，每轮给清单，要看再加载、只附一次 | Google ADK `LoadArtifactsTool` | 结构几乎一样：文件放在会话旁边，每次请求现加名单，加载的图只附这一次 | 名单只有文件名，没有编号、来源、描述、批次 |
| 一批结果里按序号挑 | Midjourney U1～U4 / V1～V4 | 每次出图一批 4 张，按序号选，相当于 `lastSearch[3]` | 序号只在这一批有效，靠点按钮，不能跨批 |
| 给图贴短编号 | Codex `[Image #N]` | 用户附件标短编号，双方都能按编号指代 | 只管用户附件，工具产出的图不编号，没有批次 |
| 历史只存引用，纯文本模型看占位 | DeepSeek Harness | 历史存附件引用，纯文本模型看到固定占位 | 默认给全部像素，标识是长哈希加路径 |
| 主模型不看图，看图交给专门模型 | Deep Agents 子 agent 建议、Cursor 子 agent | 主 agent 把图交出去，只拿回文字 | 通用委派，不是选图工具，不回编号 |
| 调用前把编号换成工具要的地址 | 无通用做法 | OpenAI 由开发者手工把 `ig_…` 放回请求 | 没人在 runtime 里做成通用转换 |

架构上以 ADK 为基线，我们在它之上加了编号、来源和描述、批次引用和调用前地址转换；体验上最接近 Midjourney 的「一批、按序号挑」，我们把点按钮换成了说出来，且跨批、跨轮有效。

逐项对照：

| 我们的做法 | 业界对应 | 差别 |
|------------|----------|------|
| 账本不进模型，每轮给瘦视图 | ADK 名单、LangChain `artifact`、MCP `resource_link` | 思路一致；我们带来源和描述，搜索结果按批折叠 |
| 编号 `#n`，模型不抄地址 | Anthropic / Gemini 的 `Image 1:` 建议；Codex `[Image #N]`；DeepSeek Harness 附件 id；Files API `file_id` | 我们的编号会话级、永不回收、可按批次 |
| `vision.load` 按需看、不写历史 | ADK `load_artifacts`；Cursor / Claude Code 读文件；Codex `view_image`；DeepSeek Harness `read_image` | 一致 |
| `vision.select` 按内容挑，只回编号 | 产品用用户点选 | 语音场景补的，业界没有通用选图工具 |
| `${vision.search[-2:]}` 整批、跨批 | 无 | 语音场景补的 |
| 调用前按工具要求上传、下载、签名 | Google Photos 要求先备份到云；模型 API 只认 `file_id` / URL | 都只搬即将使用的那几张 |

由我们自己定、业界找不到可照抄做法的几项：

| 选择 | 原因 | 设计文档 |
|------|------|----------|
| 编号会话内永不回收 | 历史里写下的 `#52` 不改，回收会让旧标签指到别的图 | §3.1、§9 |
| 瘦视图放在 developer 消息，位于历史之后、当前句之前 | 它是 Runtime 注入的状态，位置固定，缓存稳定 | §4.1、§4.2 |
| 搜索结果每批一个对象，保留最近几批 | 「第 x 张」「都要」不需要逐张明细；逐张列每轮约 1k token | §3.2 |
| 描述按需生成 | 编号、当前选中能指代时不需要描述 | spec §13.4 |

## 来源

- MMID：https://dl.acm.org/doi/10.1145/3770855.3817554 ；MMRC：https://aclanthology.org/2025.acl-long.1096/
- Midjourney U / V 按钮：https://github.com/midjourney/docs/blob/main/data/faq.txt
- ChatGPT 图片编辑：https://help.openai.com/en/articles/11084440-images-in-chatgpt
- Google Photos 对话式编辑：https://support.google.com/photos/answer/15318661
- OpenAI 图片输入、`detail`：https://platform.openai.com/docs/guides/images-vision ；多轮生图：https://developers.openai.com/api/docs/guides/tools-image-generation ；会话状态：https://developers.openai.com/api/docs/guides/conversation-state
- Gemini thought signature：https://docs.cloud.google.com/gemini/platform/models/capabilities/thinking/thought-signatures ；多参考图标注：https://docs.cloud.google.com/gemini/platform/models/capabilities/gemini-image-generation-best-practices ；清晰度：https://ai.google.dev/gemini-api/docs/media-resolution
- Grok 生图工具：https://docs.grok.com/developers/tools/image-generation
- Anthropic 视觉：https://platform.claude.com/docs/en/build-with-claude/vision ；Files API：https://platform.claude.com/docs/en/build-with-claude/files
- ADK Artifacts：https://adk.dev/artifacts/ ；`LoadArtifactsTool` 源码：https://github.com/google/adk-python/blob/main/src/google/adk/tools/load_artifacts_tool.py
- LangChain 工具与 `ToolRuntime`：https://docs.langchain.com/oss/python/langchain/tools ；Deep Agents 多模态：https://docs.langchain.com/oss/python/deepagents/multimodal
- Claude Code `Read`：https://code.claude.com/docs/en/tools-reference ；Codex `view_image`：https://github.com/openai/codex/blob/main/codex-rs/tools/src/view_image.rs
- Cursor 图片输入与读图：https://cursor.com/changelog/1-7
- DeepSeek Harness 图片附件：https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/llm/llm-deepseek/README.md ；超预算换占位：https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/compaction/compaction-image-offload/README.md ；`read_image`：https://deepseek-harness.github.io/deepseek-harness/en/reference/tool-catalog
- OpenAI Agents SDK 工具：https://openai.github.io/openai-agents-python/tools/ ；Vercel AI SDK：https://ai-sdk.dev/docs/ai-sdk-core/tools-and-tool-calling ；AutoGen 工具结果只支持字符串：https://github.com/microsoft/autogen/discussions/6381
- MCP 工具结果：https://modelcontextprotocol.io/specification/draft/server/tools ；资源 URI：https://modelcontextprotocol.io/specification/2025-06-18/server/resources
