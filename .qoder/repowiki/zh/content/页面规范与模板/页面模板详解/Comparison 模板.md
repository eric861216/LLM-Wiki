# Comparison 模板

<cite>
**本文引用的文件**
- [spec.md](file://llm-wiki/references/spec.md)
- [schema-template.md](file://llm-wiki/references/schema-template.md)
- [SKILL.md](file://llm-wiki/SKILL.md)
- [workflows.md](file://llm-wiki/references/workflows.md)
- [check_links.py](file://llm-wiki/scripts/check_links.py)
- [init_wiki.py](file://llm-wiki/scripts/init_wiki.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构概览](#架构概览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考量](#性能考量)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件面向 LLMtoWiki 的 Comparison 页面类型，系统化阐述 Comparison 模板的完整结构与使用规范，重点覆盖：
- Frontmatter 字段：type: comparison 与 subjects 数组
- 必要内容区块：对比维度表、详细分析、结论、交叉引用
- 多对象对比分析的模板使用指南与表格设计建议
- 如何有效组织对比信息并得出客观结论

该模板基于项目规范与脚本约定，确保 Comparison 页面在 Wiki 层的统一性、可检索性与可维护性。

## 项目结构
Comparison 模板位于 LLM-Wiki 的规范与脚本体系中，属于“页面类型”与“页面模板”的一部分，并与索引、链接检查、初始化等流程协同工作。

```mermaid
graph TB
A["规范与模板<br/>references/spec.md"] --> B["Comparison 模板片段"]
C["Schema 模板<br/>references/schema-template.md"] --> D["Frontmatter 规范与页面阈值"]
E["技能说明<br/>SKILL.md"] --> F["页面类型与约束"]
G["初始化脚本<br/>scripts/init_wiki.py"] --> H["index.md 模板含比较分析章节"]
I["链接检查脚本<br/>scripts/check_links.py"] --> J["索引一致性与自动修复含比较分析章节"]
```

图表来源
- [spec.md: 25-101:25-101](file://llm-wiki/references/spec.md#L25-L101)
- [schema-template.md: 22-36:22-36](file://llm-wiki/references/schema-template.md#L22-L36)
- [SKILL.md: 129-156:129-156](file://llm-wiki/SKILL.md#L129-L156)
- [init_wiki.py: 120-143:120-143](file://llm-wiki/scripts/init_wiki.py#L120-L143)
- [check_links.py: 282-293:282-293](file://llm-wiki/scripts/check_links.py#L282-L293)

章节来源
- [spec.md: 25-101:25-101](file://llm-wiki/references/spec.md#L25-L101)
- [schema-template.md: 22-36:22-36](file://llm-wiki/references/schema-template.md#L22-L36)
- [SKILL.md: 129-156:129-156](file://llm-wiki/SKILL.md#L129-L156)
- [init_wiki.py: 120-143:120-143](file://llm-wiki/scripts/init_wiki.py#L120-L143)
- [check_links.py: 282-293:282-293](file://llm-wiki/scripts/check_links.py#L282-L293)

## 核心组件
- 页面类型与目录归属
  - 类型：comparison
  - 目录：wiki/comparisons/
  - 定义：两个或多个对象的对比分析
  - 核心内容要素：对比维度表、详细分析、结论
- Frontmatter 规范
  - type: comparison
  - subjects: 对象数组（至少两个）
  - created/updated/tags/sources 等标准字段按规范补齐
- 内容区块
  - 对比维度表：列出用于比较的关键维度与评分/描述
  - 详细分析：逐维度展开，结合来源与证据
  - 结论：基于维度表与分析得出的综合判断
  - 交叉引用：在页面内与相关实体/概念/资料建立双向链接

章节来源
- [spec.md: 25-101:25-101](file://llm-wiki/references/spec.md#L25-L101)
- [schema-template.md: 22-29:22-29](file://llm-wiki/references/schema-template.md#L22-L29)
- [SKILL.md: 129-156:129-156](file://llm-wiki/SKILL.md#L129-L156)

## 架构概览
Comparison 模板在 Wiki 层的组织方式如下：
- 目录固定：仅允许在 wiki/comparisons/ 下创建页面
- 导航集成：index.md 中包含“比较分析”章节，新页面会在此处登记
- 索引修复：check_links.py 支持自动修复索引条目缺失（含比较分析章节）

```mermaid
graph TB
subgraph "Wiki 层"
W1["sources/"]
W2["entities/"]
W3["concepts/"]
W4["comparisons/"]
W5["queries/"]
W6["synthesis/"]
end
subgraph "Schema 层"
S1["SCHEMA.md域定义、命名约定、Frontmatter 规范、页面阈值"]
end
subgraph "Raw Sources 层"
R1["articles/"]
R2["papers/"]
R3["transcripts/"]
R4["assets/"]
end
S1 --> W1
S1 --> W2
S1 --> W3
S1 --> W4
S1 --> W5
S1 --> W6
R1 --> W1
R2 --> W1
R3 --> W1
R4 --> W1
```

图表来源
- [spec.md: 10-24:10-24](file://llm-wiki/references/spec.md#L10-L24)
- [init_wiki.py: 120-143:120-143](file://llm-wiki/scripts/init_wiki.py#L120-L143)
- [check_links.py: 282-293:282-293](file://llm-wiki/scripts/check_links.py#L282-L293)

## 详细组件分析

### Comparison 模板结构与字段
- Frontmatter
  - type: comparison
  - subjects: 字符串数组，至少包含两个对象标识
  - created/updated/tags/sources 等按规范补齐
- 标题
  - 使用“对象A vs 对象B”的标题形式，便于检索与理解
- 内容区块
  - 对比维度表：建议采用表格形式，列头包含各对象，行包含关键维度
  - 详细分析：针对每个维度给出依据、证据与权衡
  - 结论：总结优劣、适用场景、取舍建议
  - 交叉引用：在页面内使用 [[wikilink]] 指向相关实体/概念/资料

```mermaid
flowchart TD
Start(["创建 Comparison 页面"]) --> FM["填写 Frontmatter<br/>type: comparison<br/>subjects: [obj1, obj2, ...]"]
FM --> Title["设置标题<br/>A vs B 或多对象标题"]
Title --> Dim["构建对比维度表"]
Dim --> Analyze["逐维度详细分析"]
Analyze --> Conclude["得出结论"]
Conclude --> CrossRef["添加交叉引用"]
CrossRef --> End(["完成并更新 index.md"])
```

图表来源
- [spec.md: 90-101:90-101](file://llm-wiki/references/spec.md#L90-L101)
- [schema-template.md: 22-29:22-29](file://llm-wiki/references/schema-template.md#L22-L29)
- [workflows.md: 47-55:47-55](file://llm-wiki/references/workflows.md#L47-L55)

章节来源
- [spec.md: 90-101:90-101](file://llm-wiki/references/spec.md#L90-L101)
- [schema-template.md: 22-29:22-29](file://llm-wiki/references/schema-template.md#L22-L29)
- [workflows.md: 47-55:47-55](file://llm-wiki/references/workflows.md#L47-L55)

### 多对象对比分析模板使用指南
- 选择对象
  - 至少两个对象；建议来自同一类别（如产品、方法、模型、政策等）
  - subjects 数组按重要性或对比逻辑排序
- 设计维度
  - 维度应与目标决策相关（如性能、成本、易用性、生态等）
  - 维度数量建议控制在 5-8 个以内，避免信息过载
- 填写维度表
  - 表格列：对象标识（建议使用 [[wikilink]] 指向实体/概念页）
  - 表格行：维度名称与简要描述
  - 值：量化或定性评分、简短评述、差异标注
- 详细分析
  - 针对每个维度提供依据（引用来源页 [[source-name]]）
  - 指出优势、劣势、边界条件与假设
  - 说明权重与取舍逻辑
- 结论
  - 明确在不同场景下的推荐
  - 指出不确定性与后续关注点
- 交叉引用
  - 在页面内与相关实体/概念/资料建立双向链接
  - 在 index.md 中登记新页面条目

```mermaid
sequenceDiagram
participant U as "用户"
participant T as "Comparison 模板"
participant I as "index.md"
participant L as "check_links.py"
U->>T : "填写 Frontmatter 与内容区块"
T->>I : "更新索引条目比较分析章节"
T->>L : "运行链接检查"
L-->>T : "索引一致性与修复提示"
T-->>U : "完成页面并可检索"
```

图表来源
- [workflows.md: 47-55:47-55](file://llm-wiki/references/workflows.md#L47-L55)
- [check_links.py: 282-293:282-293](file://llm-wiki/scripts/check_links.py#L282-L293)
- [init_wiki.py: 120-143:120-143](file://llm-wiki/scripts/init_wiki.py#L120-L143)

章节来源
- [workflows.md: 47-55:47-55](file://llm-wiki/references/workflows.md#L47-L55)
- [check_links.py: 282-293:282-293](file://llm-wiki/scripts/check_links.py#L282-L293)
- [init_wiki.py: 120-143:120-143](file://llm-wiki/scripts/init_wiki.py#L120-L143)

### 表格设计建议
- 清晰性
  - 表头明确标注对象与维度
  - 使用简短、一致的表达方式
- 可比性
  - 维度口径统一；必要时注明单位或范围
  - 对于定性维度，提供评分尺度或等级说明
- 可追溯性
  - 在维度表旁或结论中标注来源页
  - 使用 [[wikilink]] 指向相关实体/概念/资料
- 可扩展性
  - 限制维度数量，避免信息过载
  - 为未来补充证据预留空间（如备注列）

章节来源
- [spec.md: 90-101:90-101](file://llm-wiki/references/spec.md#L90-L101)
- [schema-template.md: 22-29:22-29](file://llm-wiki/references/schema-template.md#L22-L29)

### 如何组织对比信息与得出客观结论
- 信息组织
  - 以“维度—证据—分析—结论”的结构展开
  - 对每个维度提供来源与证据，避免主观臆断
  - 标注不确定性与边界条件
- 客观性保障
  - 保持中立表述，避免倾向性措辞
  - 对相互矛盾的信息进行说明与权衡
- 结论表达
  - 明确推荐与不推荐场景
  - 提供取舍建议与后续关注点
  - 与来源页形成闭环引用

章节来源
- [spec.md: 90-101:90-101](file://llm-wiki/references/spec.md#L90-L101)
- [workflows.md: 69-78:69-78](file://llm-wiki/references/workflows.md#L69-L78)

## 依赖分析
Comparison 模板与以下组件存在直接依赖关系：
- 规范与模板：spec.md 定义页面类型、目录与模板
- Schema 规范：schema-template.md 定义 Frontmatter 与页面阈值
- 初始化与索引：init_wiki.py 生成 index.md，包含“比较分析”章节
- 链接检查：check_links.py 支持索引一致性检查与修复（含比较分析章节）
- 工作流：workflows.md 描述 Ingest/Query/Lint 流程，影响 Comparison 页面的创建与维护

```mermaid
graph LR
Spec["spec.md<br/>页面类型与模板"] --> Comp["Comparison 页面"]
Schema["schema-template.md<br/>Frontmatter 规范"] --> Comp
Init["init_wiki.py<br/>index.md 模板"] --> Comp
Links["check_links.py<br/>索引修复"] --> Comp
WF["workflows.md<br/>工作流"] --> Comp
```

图表来源
- [spec.md: 25-101:25-101](file://llm-wiki/references/spec.md#L25-L101)
- [schema-template.md: 22-36:22-36](file://llm-wiki/references/schema-template.md#L22-L36)
- [init_wiki.py: 120-143:120-143](file://llm-wiki/scripts/init_wiki.py#L120-L143)
- [check_links.py: 282-293:282-293](file://llm-wiki/scripts/check_links.py#L282-L293)
- [workflows.md: 17-79:17-79](file://llm-wiki/references/workflows.md#L17-L79)

章节来源
- [spec.md: 25-101:25-101](file://llm-wiki/references/spec.md#L25-L101)
- [schema-template.md: 22-36:22-36](file://llm-wiki/references/schema-template.md#L22-L36)
- [init_wiki.py: 120-143:120-143](file://llm-wiki/scripts/init_wiki.py#L120-L143)
- [check_links.py: 282-293:282-293](file://llm-wiki/scripts/check_links.py#L282-L293)
- [workflows.md: 17-79:17-79](file://llm-wiki/references/workflows.md#L17-L79)

## 性能考量
- 页面规模控制
  - 建议单页面不超过 500 行；超过阈值应拆分为子页面
- 维度数量与复杂度
  - 控制维度数量，避免过度复杂导致阅读与维护困难
- 索引与链接
  - 通过 check_links.py 保持索引一致性，减少无效扫描与查找成本

章节来源
- [schema-template.md: 33-36:33-36](file://llm-wiki/references/schema-template.md#L33-L36)
- [check_links.py: 249-313:249-313](file://llm-wiki/scripts/check_links.py#L249-L313)

## 故障排查指南
- 断链与索引不一致
  - 使用 check_links.py 进行断链检测与索引修复
  - 若比较分析章节缺少条目，脚本可自动修复（中文章节名映射）
- 目录与命名约束
  - 严格遵守“绝不新建目录”的约束，Comparison 页面仅限 wiki/comparisons/
  - 使用 kebab-case 命名，避免特殊字符与空格
- Frontmatter 完整性
  - 确保 type、subjects、created、updated、tags、sources 等字段齐全
- 页面大小与拆分
  - 超过阈值应拆分，避免影响检索与渲染性能

章节来源
- [check_links.py: 249-313:249-313](file://llm-wiki/scripts/check_links.py#L249-L313)
- [SKILL.md: 117-128:117-128](file://llm-wiki/SKILL.md#L117-L128)
- [schema-template.md: 22-36:22-36](file://llm-wiki/references/schema-template.md#L22-L36)

## 结论
Comparison 模板通过标准化的 Frontmatter 与内容区块，为多对象对比分析提供了清晰的结构与可执行的工作流。遵循规范与脚本约束，可以确保 Comparison 页面在 Wiki 层的一致性、可检索性与可维护性，同时为后续的查询与综合分析奠定基础。

## 附录
- 相关文件路径与用途
  - references/spec.md：页面类型、模板与命名约定
  - references/schema-template.md：Frontmatter 规范与页面阈值
  - SKILL.md：页面规范速查与关键约束
  - scripts/init_wiki.py：index.md 模板（含比较分析章节）
  - scripts/check_links.py：索引一致性检查与修复（含比较分析章节）
  - references/workflows.md：Ingest/Query/Lint 工作流

章节来源
- [spec.md: 25-101:25-101](file://llm-wiki/references/spec.md#L25-L101)
- [schema-template.md: 22-36:22-36](file://llm-wiki/references/schema-template.md#L22-L36)
- [SKILL.md: 129-156:129-156](file://llm-wiki/SKILL.md#L129-L156)
- [init_wiki.py: 120-143:120-143](file://llm-wiki/scripts/init_wiki.py#L120-L143)
- [check_links.py: 282-293:282-293](file://llm-wiki/scripts/check_links.py#L282-L293)
- [workflows.md: 17-79:17-79](file://llm-wiki/references/workflows.md#L17-L79)