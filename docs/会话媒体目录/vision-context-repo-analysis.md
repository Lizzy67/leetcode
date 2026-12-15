# 视觉上下文（VisionContext）改造对照分析

> 对照对象：三份方案文档（[定稿方案](./vision-context-design.md)、[讨论过程](./vision-context-search-edit-chain.md)、[业界对照](./vision-context-industry-practice.md)）
> 代码现状：dm = D:\codehub\dm\DialogManagerNewArch（Java，对话 Runtime/中控）、voiceApp = D:\codehub\voiceApp\HwHmosVAssistant（ArkTS，鸿蒙端 App）、search-vision = D:\codehub\search-vision\BD_SparkleSearch_..._vqa_sp91（Go/Java/Python，视觉搜索服务族）。
> 本文只做现状对照与改动量评估，不改方案结论；字段/引用语法仍以定稿方案为准。
> 分析方式：三仓并行代码摸底 + 关键类人工复核，证据均为「文件:行号」级。

---

## 0. 结论速览

1. **方案方向与现状演进是同向的**：三仓都已经各自长出了「图片上下文」机制的雏形——dm 仓 2026-07 新增了轮级 `VisionContext` 类（`DialogCore/context/VisionContext.java`，fileId/source/url/desc/obsBucketName 字段与方案 §3.1 高度重合）；图搜仓 vqa_vision 已在消费同名 `VisionContext`（修图 MCP 回写选图）；端侧有 clientVariable 传图片引用的先例。**方案的「图片账本」不是从零开始，而是把三份雏形收拢。**
2. **同事说的 imageContext 耦合属实，且比方案预想的面更大**：三个仓各有一个"imageContext"——dm 的 `SearchGateImageContext`（≥8 处分支构建，给大搜）、图搜仓 `dialogueHistory[].imageContext`（4 个 vqa 服务读 fileID）、端侧 `AppStorage['multiImage']`→`File/MultiFileInfo`（3 条上云通路 + 图片/文件共用 HeaderPayload 同名）。收编是改造量最大的部分，且跨三仓。
3. **改动量：中等偏大，P0 主链路约 1.5~2 人月（dm 为主），全量 P0+P1 约 2.5~3.5 人月、跨 dm/NLU/端/图搜 4 方**。比方案 §13 乐观面好（workmemory、resultId 引用、上传事件、端云路由都有现成地基），比方案 §13 悲观面也有新坑（"前 30 张进多模态"不存在、上下文最终拼装在 NLU 外部服务、resolver 不感知目标工具、类名冲突、本地下载能力缺失）。
4. **融合建议**：已有 imageContext 可以融合，路径是「dm 轮级 VisionContext 升级为账本条目 + 三仓入账写点收敛 + 图搜服务只读不动」。账本本体建议**不要**沿用 VisionContext 类名（已被轮级语义占用，27 处引用 + 图搜仓同名结构），命名 VisionLedger 之类，条目内嵌/复用现有 `VisionContext.FileInfo` 字段结构。

---

## 1. 三仓现状：图片链路全景

### 1.1 dm（Runtime / 云侧中控）

一次太初 Agent loop 的图片相关链路：

```text
上下文组装：NluAgentContextBuilder（图片轮 → SystemAgentTurn.promptContext / seeWorldImageUrls）
  → NLU PROMPT_BUILDER（外部服务）生成最终 messages ← 最终拼装不在 dm 手里
模型 tool_call → TaiChuToNluResponseAdapter 挂到 Action
工具执行：
  云 MCP 工具 → SkillToolExecutorExecMethod（processVisionContext 解析返回的 visionContext 键）
  端上工具   → DeviceToolExecutorExecMethod（WsSession ClientToolSessionBinder 下发端侧）
结果落地：
  ① SystemAgentContext.postProcessResultDataListWorkingMemory → WorkingMemory
     （resultDataList_{resultId} / dataForTool_{resultId} / responseText_{resultId}）
  ② AbstractContextManager.buildAndAddToolTurn → systemAgentContext.turns（T 轮）
  ③ CloudActionExecutorImpl.submitToolResult → TaiChuToolResult
     （文本 + convertToolResultToImageUrls 的 image_url content block 回太初 ← 多模态图片给模型在此处）
```

关键现状组件（与方案对照）：

| 组件 | 位置 | 与方案的关系 |
|------|------|--------------|
| WorkingMemory | `ExecuteEngine/.../WorkingMemory.java`，挂 `SystemAgentContext` | 方案 §10 的 workmemory，**有**；resultId=UUID 前 8 位（`LlmUnifiedUtils.generateUnifyResultId`） |
| `${resultId.jsonpath}` 解析 | `CloudActionVarsSynchronizer.resolveReference`（两段式，优先 dataForTool 后 resultDataList）+ `ExecuteEngine/ActionExecutor`（老链路） | 方案 §6 引用机制的地基，**有** |
| 三段式域占位符 SPI | `CloudActionVarsSynchronizer.domainResolvers`（`VarsPlaceholderResolver`：getDomain/isEnabled/buildValueMap）+ `VarsPlaceholderConfig.domainFieldWhitelist`（etcd 白名单），现成参考实现 `AppBundleNameResolver` | `${vision.…}` 的天然接入点，**有但要扩展**（见 §5 M7） |
| 轮级 VisionContext | `DialogCore/context/VisionContext.java`：`imageInfo[]{fileId,imageId,source,url,expireTime,desc,obsBucketName}` + `useVision` + `imageUrls[]{image_url}` | MCP 工具返回 `structuredContent.visionContext` → `SkillToolExecutorExecMethod.processVisionContext` 写入 → `FusionToolInfo.buildVisionContext` → ①image_url block 给模型 ②useVision 触发切多模模型。**方案 imageInfo 的字段几乎已就位** |
| SearchGateImageContext | `CloudDM/external/searchgate/`，`SimpleTurn.imageContext` / `SearchGateReqContext.shortcutImageContext` | 同事说的耦合主体（§2） |
| 上传事件 | `File/FileInfo`、`File/MultiFileInfo`、`PreFileUploaded/FileInfo` → `AgentFileInfoEventExecMethod` → CGS 签名 url → DCS `agentFileInfo` | 方案 M3 的地基，**有**（含 DCS 上限淘汰先例 `agentFileInfoMaxContextTurns`） |
| 端云路由 | Skill router `executeServer = osFunction(端)/atomicService`；端工具名映射 `hivoice.tool.name.mapping.config` | 方案 `runsOn` 的现成等价物，**有** |
| 工具策略配置 | 全部 etcd（`EtcdCenterConfig` @ConfigName），如 `vision.tool.config`→`VisionToolConfig{toolNames:Set}` | 方案假设的 mask/beforeHook JSON 策略文件**不存在**，实际是 etcd+代码白名单模式 |
| obs 上传/签名 | `ObsUploadService`+`ReportAddressService`+`AuthorizationGenerator`（**休眠，无调用方**）；CGS/NSP 签名 url **在用** | M9 一半地基在、一半要激活 |
| 本地下载到沙箱 | **无**（只有 url/base64 透传） | M9 缺口，需新建 |
| "前 30 张进多模态" | **全仓不存在**（截断按轮数：100 turns/12 user turns；无按图数截断） | 方案 §4 假设的机制需新建 |
| 会话生命周期 | `ConversationContext`（挂 `systemAgentContext`），`IContextManager.saveContext` 持久化 IDS/DCS | M1 挂点：ConversationContext 兄弟字段或照 `agentFileInfo` DCS 独立 key |

### 1.2 voiceApp（鸿蒙端）

```text
上传：PhotoViewPicker/拖拽/截图/HiVision → 压缩 → NSP 申请（getUploadUrl/getUploadInfoHmos/
  getUploadUrlByCGS 三种分支）→ request.uploadFile PUT OBS → key=云 fileId 回填 + 本地映射
  （FileManager uuidMap / ImageAttachmentDb）
上云：AppStorage['multiImage']（ImageSendBean[] JSON，读后即删）→ File/MultiFileInfo HeaderPayload
  → DialogRequestParams.contexts → WSS /hivoice/v6/voice/ws（多模态请求只带 fileId+元数据，不带字节）
展示：上传卡（本地 targetPath）/ markdown image + multiImagesBanner（云 URL）/ MultiSearchCard（图搜 SDK 卡）
工具：dm 下行 directives（语音通路内嵌 或 toolExecution 独立 WSS）→ EcaActionGroup 端侧执行
图搜：SearchPhotoVideo→FusionSearch、LocalImageSearch→PAB 本地搜索、结果 compressString(base64) 上云、
  HTTP visualsearch 族——共 5 条平行通路
```

关键点：端侧发给模型的图片由服务侧组装（端只给 fileId+concatInfo.box 拼图坐标）；「上传完成」已有 3 条并行上云通路（`startFileRecognize` / `updateVoiceContext` / `updateEvent`）；用户点选（修图页 currentDisplayMediaIndex）纯本地状态、无 picked 上报；**图片与文件共用 `File/MultiFileInfo` 同名 HeaderPayload** 且 `MultimodalContext.addOrMergeContexts` 按 namespace 合并会互相覆盖；手机/PC 两套 imageEdit 代码高度复制（改动要 ×1.5 系数）。

### 1.3 search-vision（图搜服务族）

```text
DM → vqa_modality / vqa_vision_fast（SSE，选图：chooseFileId 九级优先级）
   → vision_aggregator_server（distribute_rules 按 intent 派发）
   → general-search（以图搜图）/ product-search / lemondb / mms 垂域 ranking
DM → vqa_generation（多轮 vqa，历史截断依赖 imageContext.FileId）
DM → thinking/tools（深思工具）→ RAG
MCP 工具族：vqa_image_skill（返回 visionContext 回写修图结果）、vqa_image_download、vqa_vision_search
```

关键点：`dialogueHistory[].imageContext`（`{fileID,source,readingOrder,exif,fileList}`）在 vqa_vision / vqa_agent / vqa_query_classification（Go）与 vqa-multimodal-classification（Python）**只读不写**，写入方是 DM 构造 dialogueContext 时；**fileID 本质是 Redis(DCS) 图片缓存 key（base64 图，TTL+PExpire 续期）**；聚合器另用 img_id/ori_img_id 两套 id；vqa_vision 已有 `DialogueHistoryItem.VisionContext` 字段（与 dm 新类同构同向）。resultDataList/dataForTool/galleryId **不在本仓**（在 dm）。

### 1.4 术语对齐：方案 vs 三仓的「imageContext」

| 名字 | 所在仓 | 实际语义 | 方案里的对应 |
|------|--------|----------|--------------|
| `SearchGateImageContext`（SimpleTurn.imageContext） | dm | 当前轮/历史轮附带的那张图（fileID+ocr+selectArea），给大搜 | 方案说的「现有 imageContext」主体，收编目标 `source=upload` 等 |
| `dialogueHistory[].imageContext` | search-vision | 同一结构在 vqa 服务侧的读点，fileID=Redis DCS key | 收编后由 DM 从账本取 fileId 构造 |
| `AppStorage['multiImage']` → File/MultiFileInfo | voiceApp | 端侧待上传图的临时交接 + 上云报文 | M3 上传入账的事件源 |
| `VisionContext`（轮级） | dm / search-vision 两处同名 | 工具返回的结构化图片信息（fileId/source/url/desc/obsBucketName） | 方案 imageInfo 条目的直接前体 |
| `ImageEditImageContextList` 等 UI 组件 | voiceApp | 纯 UI（横滑切图条），与数据无关 | 无关，但贡献了「到处都是 imageContext」的观感 |

---

## 2. 同事说的耦合：imageContext 与多接口耦合的实证

**dm 仓 `SearchGateImageContext` 的构建分支（≥8 处）**：`SearchGateReqBody.buildByImageInfo`（vqa 上传多图/后发图/截图 shortcut）、`buildByOnAppImageInfo`、`buildByReadScreenImageInfo`（读屏）、`buildByCarImageInfo`（车机 DVR）、`buildShortcutImageContext`/`buildCompanionImageContext`（截图/伴生模式，还被 `PredictNewBuilder`、`PrefillBuilder`、`AbstractProModeImageBuilder`、`ProactiveCompanionBuilder` 各自调用）、`SeeWorldOrchestrations`（看世界）、`SearchGateRagExecMethod.setImageContextForQa`（AI 眼镜 PQA）；多图另有 `buildImageContextMultiImageScene`（ProMode ReferenceContext）。每条分支独立决定「图从哪来、要不要带 ocr/exif/selectArea」——这正是方案 §1 说的「来源不同、地址形态不同、各自为政」在代码上的样子。

**图搜仓读点（4 个服务强依赖 imageContext.fileID）**：vqa_vision `chooseFileId` 九级优先级（无图直接失败返回）、`setHistory` 按 FileId 截断历史；vqa_agent `vqa_generation` 按 ImageContext.FileId 截断；vqa_query_classification 同构两处；vqa-multimodal-classification（Python）用 `imageContext.fileID` 判定首轮/打断。另有 `runtime_info.vqa`、`webExtraInfo.vqa[].fileId`、MCP `image_id`、聚合器 `img_id/ori_img_id` 四套旁路 id。**改 imageContext 结构=动 4 个服务的 Go/Python 结构体+JSON 键（fileID/file_id/image_id/img_id 大小写混用）**。

**端侧**：`File/MultiFileInfo` 与文件报文共名（合并覆盖风险）、上传完成 3 条平行通路、图搜 5 条分支通路、`uri: item.key || imageFileInfo.fileId` 的 fileId 二义（本地 UUID vs 云 key）。

> 结论：这不是「一个 imageContext 类被多处引用」的普通耦合，而是**同一语义（当前会话里有哪些图）在三仓用三种结构、十几个入口各自实现**。方案的账本正是收敛手段；收编顺序建议见 §8。

---

## 3. 已有 imageContext / VisionContext 能否融合

**能，且应该融合，分四层：**

1. **dm 轮级 `VisionContext` → 账本条目**（融合度最高）。`imageInfo[]{fileId,imageId,source,url,expireTime,desc,obsBucketName}` 与方案 §3.1 逐字段对得上；缺的只是 `number/resultId/batchIndex/turn` 四个账本字段和 `lastSearch/picked/nextNumber` 三个指针（外挂在账本层，不动条目结构）。现有消费方（`FusionToolInfo.buildVisionContext` → image_url blocks / useVision 切模）完全不受影响。**做法：账本类持有 `List<VisionContext.FileInfo>` 级别的条目 + 指针，`processVisionContext` 从「写 TaskResponse」扩为「写 TaskResponse 的同时入账」。**
2. **`SearchGateImageContext` → 收编为账本的读方**。它不是账本（只有一张当前图+元数据），构建处全部从 `HiVisionResult`/`ReferenceContext` 取数。收编后 `buildImageContext*` 改为「从账本取该轮/该 source 的行 → 拼成 SearchGateImageContext」，fileID 继续用 DCS key（图搜侧零改动）。**风险最低的收编路径是保留 SearchGateImageContext 作为「给大搜的投影」，只换数据源。**
3. **图搜仓 `VisionContext`（vqa_vision 已消费）→ 编号体系的落点**。vqa_vision 的 chooseFileId 第 8 优先级已认 `DialogueHistoryItem.VisionContext`——账本下发 dialogueContext 时带上 visionContext（含编号），图搜侧无需新结构即可参与选图；vqa_agent/vqa_query_classification/vqa-multimodal-classification 三个服务**补字段是可选项不是前置**（初期靠 imageContext.fileID 继续工作）。
4. **端侧 `File/MultiFileInfo` / clientVariable → 入账事件源 + picked 上报通道**。上传完成已有 3 条通路，收敛为 1 条账本回执（建议复用 `updateVoiceContext` 语义）；picked 点选扩展 clientVariable（已有持久化键 STORAGE_KEY_AGENT_PERSISTENT_CLIENT_VARIABLES）。

**不融合/需重命名的**：账本本体不要叫 VisionContext——dm 仓已有 27 处 `VisionContext` 引用（轮级语义）+ 图搜仓同名结构，评审与文档会混淆。建议 `VisionLedger`（或 VisionBook），条目复用 `VisionContext.FileInfo`。

---

## 4. 方案 §13.2 检查点逐项结论

| # | 检查点 | 结论 | 证据要点 |
|---|--------|------|----------|
| 1 | workmemory 缓存 resultDataList/dataForTool + resultId | **有** | `SystemAgentContext.postProcessResultDataListWorkingMemory`（三键写）、`CloudActionVarsSynchronizer.resolveReference`（两段式读） |
| 2 | 统一工具调用前拦截（解析 `${…}`） | **部分有** | 三段式 domainResolvers SPI + etcd 白名单可挂 `${vision.…}`；但 MCP/端工具的 `afterParamsProcess` 不走它，resolver 签名不含 toolName/executeServer → M7 是中等偏大，不是「新建拦截点」的 worst case |
| 3 | 工具策略按工具可配 | **有（形态不同）** | 全 etcd（`vision.tool.config.toolNames`、`device.tool.timeout.whitelist`、Skill router executeServer）；方案设想的 JSON mask/beforeHook 文件不存在，M5 照 VisionToolConfig 模式写 |
| 4 | 上下文拼装可插入固定位置 | **部分有** | DM 侧 `NluAgentContextBuilder` 图片轮组装；**最终 messages 在 NLU PROMPT_BUILDER（外部服务）**，瘦视图需走 promptContext/promptBuilder 通道，跨团队 |
| 5 | imageContext 存哪、谁读 | **已列全** | §2 三仓清单；M12 是最大收编面 |
| 6 | 上传完成服务端事件 | **有** | `File/FileInfo`、`File/MultiFileInfo`、`PreFileUploaded/FileInfo` → `AgentFileInfoEventExecMethod`（含 CGS 签名+DCS 落账先例） |
| 7 | 文生图同步/异步、图在 Markdown? | **走 MCP** | PhotoStudio 等 MCP upstream，返回 `structuredContent.visionContext` 已有直通链（M4 改造量小） |
| 8 | 上传 obs/下载沙箱/签名能力 | **部分有** | 签名 url（CGS/NSP）在用；obs 上传组件休眠需激活；**本地下载缺失需新建** |
| 9 | 前 30 张截断在哪层 | **不存在** | 无按图数截断的实现（只有按轮数）；需新建，落点 NluAgentContextBuilder / promptBuilder 约定 |

---

## 5. 模块级改动量（M1–M14 映射现状）

| 模块 | 现状地基 | 需新做 | 量级 | 备注 |
|------|----------|--------|------|------|
| M1 账本存储 | ConversationContext/DCS 挂载先例（agentFileInfo） | 新类（建议 VisionLedger）+ 指针 | **小**（2~3 人日） | 注意类名冲突；TTL 对齐 expireTime |
| M2 入账：工具返回 | `processVisionContext` 已解析 visionContext 键 | 扩为「写 TaskResponse 同时入账」+ `media` 配置（listPath/refPath 抽取，方案 §5.1） | **中**（5~8 人日） | 图库搜索是端侧工具，结果走 `GallerySearchServiceUpload` 事件回传（compressString），入账要单独接这个事件 |
| M3 入账：上传 | AgentFileInfoEventExecMethod + MultiFileInfo 事件 | 收敛端侧 3 条通路→1 条账本回执 | **小~中**（3~5 人日，含端侧） | fileId 二义（key vs 本地 UUID）要清洗 |
| M4 入账：文生图 | MCP 返回直通 | 确认 Markdown 吐图前已入账 | **小**（1~2 人日） | |
| M5 工具策略 | etcd toolNames 模式成熟 | `media`/`runsOn`（复用 executeServer）/`accepts` 字段 | **小**（1~2 人日） | runsOn 建议直接映射现有 executeServer，不再造一套 |
| M6 瘦视图 | NluAgentContextBuilder 图片轮先例 | 每次请求拼瘦视图进 promptContext + **30 张截断新建** + 缩略图标 number | **中~大**（5~10 人日，含 NLU 侧配合） | 最终 messages 在 NLU，需跨团队；挂载策略见 §7（固定挂载，不走场景路由） |
| M7 引用解析 | domainResolvers SPI + 白名单 | VisionResolver（三段式 `${vision.N.url}`）+ vision 首段短路（防误查 resultDataList_vision）+ **resolver 感知 toolName/executeServer（签名扩展）** + Skill/DeviceToolExecutor 两条路径接入 | **中~大**（8~12 人日） | 方案预估「最大」，实际 SPI 已有略降；但 per-tool 语义是方案没预见的扩展 |
| M8 vision.select | 无 | 内置工具：tag 过滤+视觉模型 | **中**（5~8 人日） | 可后置 P1；vqa_vision chooseFileId 有参考实现 |
| M9 端云搬运 | executeServer 判定在；obs 上传组件休眠 | 激活 ObsUploadService 调用链 + **新建本地下载** + 搬运编排 + 写回行 | **大**（10~15 人日） | 端侧工具收 fileId 后可经 FileManager uuidMap 反查本地路径（端已有能力） |
| M10 老化 | agentFileInfo maxTurns 淘汰先例 | 轮次筛选 | **小**（1~2 人日） | |
| M11 系统提示 | promptBuilder 通道在 | §11 约定进 promptBuilder（NLU 侧）+ Skill 改引用 | **中**（2~3 人日+协同） | 系统提示约定一次性写入，与瘦视图的固定挂载（§7）互不干扰 |
| M12 imageContext 收编 | SearchGateImageContext 8 构建点、图搜 4 读点、端侧 AppStorage | 数据源换成账本，投影结构保留 | **大**（5~8 人日 dm + 端侧配合） | 分三步走（§3），图搜侧初期零改动 |
| M13 工具接入配置 | — | 图库搜索/文生图/网搜/修图/剪辑逐个补 | **中**（3~5 人日） | 图库搜索结果在端侧回传事件，是 M2 的坑 |
| M14 观测 | tracing 体系在（dm-trace） | 入账数/引用失败/搬运耗时 | **小**（2 人日） | |

---

## 6. 改动量总结（分仓分阶段）

**dm 仓（主战场）**
- P0 主链路（M1+M2+M5+M7+M6+M11 + 图库/修图两工具配置）：约 **25~40 人日**，涉及 DialogCore（账本类/resolver）、CloudDM（NluAgentContextBuilder/CloudActionVarsSynchronizer/searchgate 投影）、CloudTaskModels（processVisionContext 入账钩子）。
- P0 端云（M9）：约 **10~15 人日**（激活休眠上传 + 新建下载）。
- P1（M3+M4+M12 收编 + M8）：约 **15~25 人日**。
- dm 仓合计约 **50~80 人日**。

**端 App**
- P0 基本不动（上传 fileId 已上云，账本在云侧即可闭环）。
- P1：上传回执收敛（3→1）、picked 点选上报（clientVariable 扩展）、图搜卡选中→number。约 **10~15 人日**，手机/PC 双份代码 ×1.5 系数。

**图搜仓**
- 初期零改动（fileID=DCS key 语义不变，dialogueHistory 由 DM 构造）。
- P1/P2 可选：vqa_agent / vqa_query_classification / vqa-multimodal-classification 补 `visionContext` 字段消费编号（2~4 人日）；Redis TTL 续期与账本对齐确认（1 人日）。

**跨团队协同成本（不含在上数）**：NLU promptBuilder（瘦视图插位+30 张截断+系统提示约定）是唯一硬依赖；图搜侧只需评审不用改码。

**一句话回答「改动量大吗」**：主链路不是重写级，是「挂账本+换数据源」级——dm 仓约一个人 2~3 个月；但收编 imageContext（M12）和端云搬运（M9）两个模块占了大头，且 NLU 侧协同是排期关键路径。

---

## 7. 瘦视图挂载策略：固定挂载，不走场景化 prompt 路由

> 回答一个方案 §4 落地时的关键问题：visionContext 瘦视图是否要按场景引入，还是固定挂在每轮对话上下文的某个位置。

**结论：账本（全量）与场景无关；瘦视图「固定挂载」（账本非空就挂、位置固定），不做按场景路由。像素级内容由裁剪规则决定挂不挂，那是内容判断，不是场景开关。**

### 7.1 现状：图片上下文目前就是「按场景/按轮」挂的

- **prompt 上下文体系按 promptId 场景分发**：`LlmContextBuilderFactory.getBuilderByPromptId`（CloudDM/llm/bean/contextbuilder/LlmContextBuilderFactory.java:106-160）按 promptId 返回十几种 builder（`ImageQaPromptContextBuilder`、`MultiModalCoordinatePromptContextBuilder`、`AigcMultiModePromptContextBuilder`、`RecognizeImagePromptContextBuilder` 等），每个场景 builder 各自决定上下文带什么。
- **图片「有图轮才挂」，且后续轮主动清理**：`NluAgentContextBuilder.processOneImageScene/processMultiModelScene` 只在图片轮把 `imageInfo/imageUrl` 写进 `SystemAgentTurn.promptContext`（JsonObject）；`NluAgentContextBuilder.java:1121-1123` 会在后续轮 `remove("imageInfo")/remove("imageUrl")`。现有图片上下文通道 = turn 级、按轮、按场景。
- **旁证（大搜链路反而是固定形态）**：`dialogueContext.dialogueHistory` 每次请求全量带，history item 的 `imageContext` 无图为 null；图搜仓 4 个服务读的就是它。

### 7.2 为什么瘦视图要固定挂载

1. **场景路由必然漏**：用户会在「纯聊天」轮说「刚才那张再淡一点」——若 visionContext 只在修图/图搜等已知场景挂载，跨场景回指就瞎了。「哪些场景需要图」是无法闭合的枚举。
2. **瘦身职责已由内容裁剪承担**：老化（N 轮不列）、`lastSearch` 只列前 30 行、`picked` 必列——体积控制在块内部，无需「挂不挂」再做一层场景开关。
3. **位置稳定对缓存友好**：方案 §4 把瘦视图从系统提示拿出来就是为了不破坏系统提示缓存；同理，每次请求拼在同一位置（历史之后、当前用户句之前）、覆盖重写，promptBuilder/前缀缓存行为可预期。按场景忽挂忽不挂，缓存模式会碎。
4. **唯一的「条件」是账本非空**：会话没图时整块不挂——这是「条件存在」，不是「场景路由」。

### 7.3 落地通道：复用通用键 + NLU 统一渲染

关键现实：**最终 messages 在 NLU PROMPT_BUILDER（外部服务）拼，dm 只负责把材料放进 agentContext/promptContext 传过去**（见 §5 M6 与 §8 坑 3）。因此：

- 走 `SystemAgentTurn.promptContext` 的**专用键**（如 `visionContext`）或 agentContext 固定槽——与现有 `imageInfo/imageUrl` 键同一通道，但行为从「图片轮才挂」改为「账本非空就挂」。
- NLU 侧把 visionContext 渲染成**统一附加块**（类似系统级附件），**不要**让十几个场景 PromptContextBuilder 各自决定带不带——漏一个场景，该场景下模型就看不见账本，这是最现实的翻车方式。
- 与 `NluAgentContextBuilder:1121-1123` 的老图片轮清理逻辑解耦：对老键（imageInfo/imageUrl）的 remove 不能误删新 vision 键。

### 7.4 三层拆分：只有后两层有「条件」语义

| 层 | 挂载策略 | 现状机制 |
|----|----------|----------|
| 文本瘦视图（number/source/desc + lastSearch/picked） | **固定挂载**（账本非空才挂，位置固定，每次覆盖重写） | 新建（M6），走 promptContext 通用键 + NLU 统一渲染 |
| 缩略图像素块（图像内容） | 内容裁剪：只挂 `picked` + `lastSearch` 前 30 张 | 方案 §4 已定；对应现有 `convertToolResultToImageUrls` 的 image_url blocks |
| 多模态模型切换 | 按需：工具返回带图后切（useVision） | 现有 `VisionContext.useVision` 机制，保持不动 |

即：**场景化只存在于像素层的裁剪判断里，不存在于「挂不挂账本视图」这一层。** 大搜 dialogueHistory 的 imageContext 维持现状固定形态（每次全量随历史带，无图为 null），收编后照旧，图搜侧零改动。

---

## 8. 方案未预判到的坑（新增风险清单）

1. **类名冲突**：`VisionContext` 已是轮级语义（27 处引用+图搜同名）。账本必须换名。
2. **「前 30 张进多模态」不存在**：方案当它是既有上限，实际按图数截断全仓无实现，需在 NluAgentContextBuilder/promptBuilder 新建（NLU 侧协同）。
3. **最终 messages 不在 dm**：PROMPT_BUILDER 是外部 NLU 服务，瘦视图「放当前用户句之前」的插位要经 promptContext 通道约定，不是 dm 单方面能落。
4. **resolver 不感知目标工具**：现有 `VarsPlaceholderResolver.buildValueMap(observation)` 无 toolName/executeServer，「按端/云换地址」需扩签名或在 Skill/DeviceToolExecutor 的 `afterParamsProcess` 各挂 per-tool 改写（后者更贴现状）。
5. **两段式误伤**：`${vision.xxx}` 会被 `resolveReference` 当 `resultId="vision"` 空查 WorkingMemory（无害但不生效）→ 引用语法按三段式设计+首段短路。
6. **图库搜索结果在端侧**：图搜是端指令工具（SearchPhotoVideo/LocalImageSearch），结果经 `GallerySearchServiceUpload` 事件以 compressString(base64) 回云——「搜索结果第 3 张」入账需要 DM 解析这个事件，是 M2/M13 的隐藏工作量（方案假想的 `gallery.search` MCP 工具形态与现实不符）。
7. **上传完成 3 条并行通路**（端侧）：不收敛会出第 4 条；fileId 有「云 key vs 本地 UUID」二义。
8. **Redis TTL**：图搜侧 fileID 的 DCS 图片有 TTL+续期机制（HistoryReserveTimeout/PExpire），账本引用过期图会取到空——编号永不回收 ≠ 字节永在。
9. **上下文体积**：账本若全量塞 ConversationContext 序列化会膨胀；照 `agentFileInfo` DCS 独立 key 模式更稳。
10. **obs 上传组件休眠**：M9 依赖的 ObsUploadService 无调用方，激活要补调用链+验证。
11. **端侧图片/文件共用 HeaderPayload 同名**：新视觉 namespace（或专用事件）更安全，防 addOrMergeContexts 覆盖。
12. **dm 仓工程约束**：新功能必须开关+IAC 模板+本地配置双写（AGENTS.md 约定）；太初源码不可改、协议转换只在 DM 入口做。

---

## 9. 建议落地顺序修订（对照方案 §13.3）

1. **P0-a（dm 内闭环，不依赖 NLU/端改动）**：M1（VisionLedger）+ M2（processVisionContext 入账钩子 + GallerySearchServiceUpload 事件解析）+ M5（etcd media/runsOn≈executeServer）+ M7（VisionResolver 三段式 + 短路 + Skill/DeviceTool 两路径）。跑通：图搜/上传入账 → `${vision.N}` 解析。
2. **P0-b（NLU 协同）**：M6 瘦视图（按 §7 固定挂载，非空才挂）+ 30 张截断新建 + M11 系统提示约定。跑通方案验收用例 1/2/3/4。
3. **P0-c（端云搬运）**：M9（激活 obs 上传+新建下载+搬运编排+写回）。跑通用例 7/8/9。
4. **P1**：M3/M4 收敛 + M12 三步收编（先 SearchGateImageContext 换数据源→端侧 AppStorage 换账本回执→图搜侧补 visionContext 字段可选）+ M8 vision.select + 网搜/文生图 M13。
5. **P2**：M10 全量上限 + M14。

方案 §14 验收用例基本可保留，修订两点：用例 1（搜 48 张入账）依赖端侧图搜事件解析（坑 6）；用例 5（vision.select）为 P1；用例 10（越界报错）依赖 M7 短路规则先落地。

---

## 10. 与业界对照的印证（补充）

业界对照文档的两点「可借鉴」在三仓现状中都有对应落点：①「新工具直接带标准图片引用」= MCP 工具的 `structuredContent.visionContext` 键（已运行，vqa_image_skill 在用）；②「要看时再加载，不写永久历史」= dm 的 image_url content block 只挂当轮工具结果 + 图搜 chooseFileId 的历史轮选图——编号账本把这两种临时引用升级为可长期指代的会话短号，与 OpenAI file_id/Anthropic Files API 同构（业界对照文档结论一致）。
