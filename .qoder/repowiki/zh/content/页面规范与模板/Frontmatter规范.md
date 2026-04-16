# Frontmatter规范

<cite>
**本文引用的文件**
- [spec.md](file://llm-wiki/references/spec.md)
- [schema-template.md](file://llm-wiki/references/schema-template.md)
- [SKILL.md](file://llm-wiki/SKILL.md)
- [workflows.md](file://llm-wiki/references/workflows.md)
- [init_wiki.py](file://llm-wiki/scripts/init_wiki.py)
- [check_links.py](file://llm-wiki/scripts/check_links.py)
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
本文件面向 LLMtoWiki 的 Frontmatter 配置系统，系统性阐述 YAML 格式的 Frontmatter 结构、标准字段与页面类型专用字段的语义与用法，并给出最佳实践、常见错误与验证规则，帮助使用者在不同页面类型中正确填写与维护 Frontmatter，确保知识库的一致性与可检索性。

## 项目结构
- 规范与模板集中在 references 目录，包括核心规范、Schema 模板与工作流说明。
- 脚本层提供初始化、链接检查等工具，这些工具间接依赖并验证 Frontmatter 的存在与一致性。
- Wiki 层的页面遵循统一的 Frontmatter 约定，以便索引、导航与自动化检查。

```mermaid
graph TB
A["references/spec.md<br/>核心规范与Frontmatter结构"] --> B["wiki/*<br/>页面遵循Frontmatter约定"]
C["references/schema-template.md<br/>SCHEMA.md模板"] --> D["SCHEMA.md<br/>域定义与Frontmatter规范声明"]
E["scripts/init_wiki.py<br/>初始化与Frontmatter生成"] --> D
F["scripts/check_links.py<br/>索引一致性与Frontmatter完整性检查"] --> B
G["references/workflows.md<br/>工作流与Frontmatter使用场景"] --> B
```

图表来源
- [spec.md:1-135](file://llm-wiki/references/spec.md#L1-L135)
- [schema-template.md:1-37](file://llm-wiki/references/schema-template.md#L1-L37)
- [init_wiki.py:85-117](file://llm-wiki/scripts/init_wiki.py#L85-L117)
- [check_links.py:106-115](file://llm-wiki/scripts/check_links.py#L106-L115)
- [workflows.md:1-94](file://llm-wiki/references/workflows.md#L1-L94)

章节来源
- [spec.md:1-135](file://llm-wiki/references/spec.md#L1-L135)
- [schema-template.md:1-37](file://llm-wiki/references/schema-template.md#L1-L37)
- [init_wiki.py:85-117](file://llm-wiki/scripts/init_wiki.py#L85-L117)
- [check_links.py:106-115](file://llm-wiki/scripts/check_links.py#L106-L115)
- [workflows.md:1-94](file://llm-wiki/references/workflows.md#L1-L94)

## 核心组件
- 标准字段
  - type：页面类型，取值限定为 source | entity | concept | comparison | synthesis | query。
  - created：页面创建日期，YYYY-MM-DD。
  - updated：页面最后更新日期，YYYY-MM-DD。
  - tags：标签数组，用于分类与检索。
  - sources：来源页面数组，指向本页面引用的资料或相关页面。
- 页面类型专用字段
  - source_type：仅在 type: source 时使用，取值为 article | paper | book | transcript。
  - entity_type：仅在 type: entity 时使用，取值为 person | organization | product | place | event。
  - subjects：仅在 type: comparison 时使用，取值为至少两个被比较对象的标识符数组。
  - thesis：仅在 type: synthesis 时使用，表示跨资料综合的核心论题；另有 source_count 字段用于统计来源数量（在模板中出现）。
- 其他约定
  - 文件名采用 kebab-case，目录为预定义且不可新增。
  - 日期格式统一为 YYYY-MM-DD。
  - 页面大小建议不超过 500 行，超限应拆分。

章节来源
- [spec.md:36-48](file://llm-wiki/references/spec.md#L36-L48)
- [spec.md:52-127](file://llm-wiki/references/spec.md#L52-L127)
- [schema-template.md:22-28](file://llm-wiki/references/schema-template.md#L22-L28)
- [SKILL.md:129-151](file://llm-wiki/SKILL.md#L129-L151)
- [workflows.md:80-94](file://llm-wiki/references/workflows.md#L80-L94)

## 架构概览
Frontmatter 在知识库中的作用是“元数据即契约”：它统一约束页面类型、时间线、标签与来源，使索引、导航与自动化检查成为可能。初始化脚本负责生成基础约定，链接检查脚本负责验证索引与 Frontmatter 的一致性。

```mermaid
sequenceDiagram
participant Dev as "开发者"
participant Init as "init_wiki.py"
participant Spec as "references/spec.md"
participant Schema as "SCHEMA.md"
participant Wiki as "wiki/* 页面"
participant LinkChk as "check_links.py"
Dev->>Init : 运行初始化
Init->>Spec : 读取规范
Init->>Schema : 生成Frontmatter约定
Dev->>Wiki : 按模板创建页面并填写Frontmatter
Dev->>LinkChk : 运行链接检查
LinkChk->>Wiki : 读取Frontmatter并校验
LinkChk-->>Dev : 输出索引一致性与完整性报告
```

图表来源
- [init_wiki.py:85-117](file://llm-wiki/scripts/init_wiki.py#L85-L117)
- [spec.md:36-48](file://llm-wiki/references/spec.md#L36-L48)
- [check_links.py:106-115](file://llm-wiki/scripts/check_links.py#L106-L115)

## 详细组件分析

### 标准字段：type、created、updated、tags、sources
- type
  - 作用：标识页面类型，决定页面归属目录与模板行为。
  - 取值：source | entity | concept | comparison | synthesis | query。
  - 位置：Frontmatter 开头必需字段。
- created / updated
  - 作用：记录创建与更新时间，便于版本追踪与排序。
  - 格式：YYYY-MM-DD。
- tags
  - 作用：对页面进行分类标注，便于检索与聚合。
  - 类型：数组。
- sources
  - 作用：声明本页面引用的资料或相关页面，形成知识网络。
  - 类型：数组。

章节来源
- [spec.md:36-48](file://llm-wiki/references/spec.md#L36-L48)
- [schema-template.md:22-28](file://llm-wiki/references/schema-template.md#L22-L28)
- [SKILL.md:142-151](file://llm-wiki/SKILL.md#L142-L151)

### 页面类型专用字段
- source_type（type: source）
  - 作用：标注资料来源类型，便于分类与检索。
  - 取值：article | paper | book | transcript。
- entity_type（type: entity）
  - 作用：标注实体类别，便于实体图谱与关系分析。
  - 取值：person | organization | product | place | event。
- subjects（type: comparison）
  - 作用：列出被比较的对象集合。
  - 要求：至少包含两个元素。
- thesis（type: synthesis）
  - 作用：表达跨资料综合的核心论题。
  - 建议：与 source_count 配合使用，source_count 表示参与综合的资料数量。

章节来源
- [spec.md:52-127](file://llm-wiki/references/spec.md#L52-L127)

### Frontmatter 验证与索引一致性
- 索引一致性
  - check_links.py 会扫描 wiki/index.md，检查条目是否有效、是否存在悬空索引、以及页面是否被索引。
  - 该过程间接验证了页面的 Frontmatter 是否完整（type、sources 等），因为索引条目通常基于页面类型与文件名。
- Frontmatter 完整性
  - Lint 工作流明确将“Frontmatter 完整性”列为检查项，要求补全缺失字段。
- 初始化约定
  - init_wiki.py 生成的 SCHEMA.md 明确列出所有 wiki 页面必须包含的字段，作为统一契约。

```mermaid
flowchart TD
Start(["开始"]) --> ReadIndex["读取 index.md 并解析条目"]
ReadIndex --> ValidateType["按类型分组并校验文件存在性"]
ValidateType --> CheckSources["校验 sources 引用的有效性"]
CheckSources --> UpdateReport["汇总断链/悬空索引/缺失索引等"]
UpdateReport --> FixMode{"是否启用自动修复？"}
FixMode --> |是| AutoFix["自动修复：补充索引/标记悬空条目"]
FixMode --> |否| ReportOnly["仅输出报告"]
AutoFix --> End(["结束"])
ReportOnly --> End
```

图表来源
- [check_links.py:106-115](file://llm-wiki/scripts/check_links.py#L106-L115)
- [check_links.py:262-346](file://llm-wiki/scripts/check_links.py#L262-L346)

章节来源
- [check_links.py:106-115](file://llm-wiki/scripts/check_links.py#L106-L115)
- [check_links.py:262-346](file://llm-wiki/scripts/check_links.py#L262-L346)
- [workflows.md:80-94](file://llm-wiki/references/workflows.md#L80-L94)
- [init_wiki.py:85-117](file://llm-wiki/scripts/init_wiki.py#L85-L117)

### 页面模板与字段映射
- Source 模板
  - 必填：type: source；可选：source_type、ingested。
- Entity 模板
  - 必填：type: entity；可选：entity_type。
- Concept 模板
  - 必填：type: concept。
- Comparison 模板
  - 必填：type: comparison；必填：subjects。
- Synthesis 模板
  - 必填：type: synthesis；必填：thesis；可选：source_count。
- Query 模板
  - 必填：type: query。

章节来源
- [spec.md:52-127](file://llm-wiki/references/spec.md#L52-L127)

## 依赖分析
- 规范来源
  - references/spec.md 定义了标准字段与页面模板。
  - references/schema-template.md 与 init_wiki.py 生成的 SCHEMA.md 明确了必需字段。
- 工具依赖
  - check_links.py 依赖 wiki 目录结构与 index.md 的条目，间接依赖页面的 Frontmatter（type、sources 等）。
- 工作流依赖
  - Ingest/Query/Lint 工作流均要求页面具备完整的 Frontmatter，以保证索引与导航的正确性。

```mermaid
graph TB
Spec["references/spec.md"] --> SchemaGen["init_wiki.py 生成 SCHEMA.md"]
SchemaGen --> SchemaDoc["SCHEMA.md"]
SchemaDoc --> Pages["wiki/* 页面"]
Pages --> Index["wiki/index.md"]
Index --> LinkChk["check_links.py"]
Workflows["references/workflows.md"] --> Pages
```

图表来源
- [spec.md:36-48](file://llm-wiki/references/spec.md#L36-L48)
- [schema-template.md:22-28](file://llm-wiki/references/schema-template.md#L22-L28)
- [init_wiki.py:85-117](file://llm-wiki/scripts/init_wiki.py#L85-L117)
- [check_links.py:106-115](file://llm-wiki/scripts/check_links.py#L106-L115)
- [workflows.md:1-94](file://llm-wiki/references/workflows.md#L1-L94)

章节来源
- [spec.md:36-48](file://llm-wiki/references/spec.md#L36-L48)
- [schema-template.md:22-28](file://llm-wiki/references/schema-template.md#L22-L28)
- [init_wiki.py:85-117](file://llm-wiki/scripts/init_wiki.py#L85-L117)
- [check_links.py:106-115](file://llm-wiki/scripts/check_links.py#L106-L115)
- [workflows.md:1-94](file://llm-wiki/references/workflows.md#L1-L94)

## 性能考量
- 页面规模控制：建议单页面不超过 500 行，有助于提升渲染与检索性能。
- Frontmatter 简洁性：仅填写必要字段，避免冗余，减少解析与索引负担。
- 索引一致性：定期运行 check_links.py，保持 index.md 与实际页面一致，降低检索与导航成本。

章节来源
- [schema-template.md:33-35](file://llm-wiki/references/schema-template.md#L33-L35)
- [workflows.md:80-94](file://llm-wiki/references/workflows.md#L80-L94)

## 故障排查指南
- 断链与索引不一致
  - 现象：check_links.py 报告断链、悬空索引或缺失索引。
  - 处理：使用 --fix 自动修复，或手动更新 index.md。
- Frontmatter 缺失字段
  - 现象：Lint 工作流提示 Frontmatter 完整性不足。
  - 处理：补齐 type、created、updated、tags、sources 等字段。
- 类型不匹配
  - 现象：页面类型与目录不符，或模板字段缺失。
  - 处理：根据模板修正 type 与专用字段（如 source_type、entity_type、subjects、thesis）。
- 日期格式错误
  - 现象：created/updated 非 YYYY-MM-DD 格式。
  - 处理：统一为 YYYY-MM-DD。

章节来源
- [check_links.py:262-346](file://llm-wiki/scripts/check_links.py#L262-L346)
- [workflows.md:80-94](file://llm-wiki/references/workflows.md#L80-L94)
- [SKILL.md:117-127](file://llm-wiki/SKILL.md#L117-L127)

## 结论
Frontmatter 是 LLMtoWiki 的“元数据契约”，统一了页面类型、时间线、标签与来源，支撑索引、导航与自动化检查。遵循本文规范，结合模板与工具，可显著提升知识库的结构化程度与可维护性。

## 附录

### 完整 Frontmatter 示例（按页面类型）
- Source 页面
  - 必填：type: source；可选：source_type、ingested。
- Entity 页面
  - 必填：type: entity；可选：entity_type。
- Concept 页面
  - 必填：type: concept。
- Comparison 页面
  - 必填：type: comparison；必填：subjects。
- Synthesis 页面
  - 必填：type: synthesis；必填：thesis；可选：source_count。
- Query 页面
  - 必填：type: query。

章节来源
- [spec.md:52-127](file://llm-wiki/references/spec.md#L52-L127)

### 验证规则清单
- 必填字段
  - 所有页面：type、created、updated、tags、sources。
- 字段取值
  - type：限定集合。
  - source_type：限定集合。
  - entity_type：限定集合。
  - subjects：至少两项。
  - thesis：非空字符串。
- 格式与命名
  - 日期：YYYY-MM-DD。
  - 文件名：kebab-case。
  - 目录：预定义，不可新增。
- 工具辅助
  - 使用 check_links.py 检查索引一致性与断链。
  - 使用 Lint 工作流检查 Frontmatter 完整性。

章节来源
- [schema-template.md:22-28](file://llm-wiki/references/schema-template.md#L22-L28)
- [spec.md:36-48](file://llm-wiki/references/spec.md#L36-L48)
- [workflows.md:80-94](file://llm-wiki/references/workflows.md#L80-L94)
- [SKILL.md:129-151](file://llm-wiki/SKILL.md#L129-L151)