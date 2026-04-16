# Source 模板

<cite>
**本文引用的文件**
- [spec.md](file://llm-wiki/references/spec.md)
- [schema-template.md](file://llm-wiki/references/schema-template.md)
- [SKILL.md](file://llm-wiki/SKILL.md)
- [workflows.md](file://llm-wiki/references/workflows.md)
- [init_wiki.py](file://llm-wiki/scripts/init_wiki.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考量](#性能考量)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件面向 LLMtoWiki 的“Source”页面类型，系统化阐述 Source 模板的完整结构、字段语义、内容区块要求与最佳实践，并给出不同资料类型的落地示例与创建流程。目标读者既包括知识库维护者，也包括希望快速上手的非技术用户。

## 项目结构
- 三层架构与目录边界清晰：Raw Sources 层（只读）、Wiki 层（LLM 主导）、Schema 层（约定与演进）。
- Source 页面位于 wiki/sources/，作为“原始资料的摘要与索引”，是知识库的入口与锚点。
- 与 Source 相关的关键文件与职责：
  - 规范与模板：references/spec.md
  - Schema 模板：references/schema-template.md
  - 技能与流程：SKILL.md、references/workflows.md
  - 初始化脚本：scripts/init_wiki.py（预定义目录与初始文件）

```mermaid
graph TB
subgraph "三层架构"
RAW["raw/只读<br/>articles/, papers/, transcripts/, assets/"]
WIKI["wiki/LLM 主导<br/>sources/, entities/, concepts/, comparisons/, queries/, synthesis/"]
SCHEMA["SCHEMA.md约定与演进"]
end
RAW --> |"摄取/提取"| WIKI
SCHEMA --> WIKI
WIKI --> |"交叉引用/导航更新"| SCHEMA
```

图表来源
- [spec.md:10-24](file://llm-wiki/references/spec.md#L10-L24)
- [init_wiki.py:196-207](file://llm-wiki/scripts/init_wiki.py#L196-L207)

章节来源
- [spec.md:10-24](file://llm-wiki/references/spec.md#L10-L24)
- [init_wiki.py:196-207](file://llm-wiki/scripts/init_wiki.py#L196-L207)

## 核心组件
- 页面类型：source
- 目录位置：wiki/sources/
- 定义：原始资料的摘要与索引
- 核心内容要素：核心观点、关键数据与引用、与已有知识的关系
- 前言区（Frontmatter）字段：
  - type: source
  - source_type: article | paper | book | transcript
  - ingested: YYYY-MM-DD
  - created: YYYY-MM-DD（标准规范）
  - updated: YYYY-MM-DD（标准规范）
  - tags: []（标准规范）
  - sources: []（标准规范）

章节来源
- [spec.md:25-63](file://llm-wiki/references/spec.md#L25-L63)
- [schema-template.md:22-29](file://llm-wiki/references/schema-template.md#L22-L29)

## 架构总览
Source 模板在三层架构中的角色与流程：
- 来源层（raw/）：存放不可变的原始资料（文章、论文、书籍、口述稿等），由提取脚本产出文本与资产。
- Wiki 层（wiki/sources/）：生成 Source 页面，作为资料的“摘要与索引”，并建立与实体、概念、比较、查询、综合分析的交叉引用。
- Schema 层（SCHEMA.md）：定义域、命名约定、Frontmatter 规范与页面阈值，确保知识库一致性。

```mermaid
sequenceDiagram
participant U as "用户"
participant RAW as "raw/"
participant EX as "提取脚本"
participant WIKI as "wiki/sources/"
participant ENT as "wiki/entities/"
participant CON as "wiki/concepts/"
participant IDX as "wiki/index.md"
participant LOG as "wiki/log.md"
U->>RAW : 放入资料文章/论文/书籍/口述稿
RAW->>EX : 运行提取脚本PDF/PPT
EX-->>WIKI : 产出文本与资产
U->>WIKI : 创建 Source 页面按模板
U->>ENT : 更新/创建实体页面
U->>CON : 更新/创建概念页面
U->>WIKI : 添加 [[wikilink]] 交叉引用
U->>IDX : 更新导航
U->>LOG : 追加日志
```

图表来源
- [workflows.md:17-56](file://llm-wiki/references/workflows.md#L17-L56)
- [spec.md:10-24](file://llm-wiki/references/spec.md#L10-L24)

## 详细组件分析

### Source 模板结构与字段详解
- 前言区（Frontmatter）
  - type: 固定为 source
  - source_type: 资料类型枚举（article | paper | book | transcript）
  - ingested: 摄取日期（YYYY-MM-DD）
  - created/updated/tags/sources: 标准规范字段，遵循统一格式
- 标题与内容区块
  - 标题：资料标题
  - 核心观点：提炼资料的主要主张或结论
  - 关键数据与引用：量化数据、统计信息、图表编号、参考文献条目
  - 与已有知识的关系：与实体、概念、比较、查询、综合分析页面的交叉引用与关联说明

章节来源
- [spec.md:50-63](file://llm-wiki/references/spec.md#L50-L63)
- [schema-template.md:22-29](file://llm-wiki/references/schema-template.md#L22-L29)

### 不同资料类型的模板应用示例
以下为四类资料在 Source 模板中的典型落地方案（仅说明结构与要点，不展示具体文本内容）：
- 文章（article）
  - 前言区：type=source, source_type=article, ingested=YYYY-MM-DD
  - 内容：核心观点聚焦文章主旨；关键数据与引用包含统计数据、图表编号与参考文献；与已有知识的关系标注相关实体/概念及交叉引用
- 论文（paper）
  - 前言区：type=source, source_type=paper, ingested=YYYY-MM-DD
  - 内容：核心观点突出研究假设、方法、结论；关键数据与引用列出实验数据、指标、图表与参考文献；与已有知识的关系说明与既有理论/模型的联系
- 书籍（book）
  - 前言区：type=source, source_type=book, ingested=YYYY-MM-DD
  - 内容：核心观点概括作者核心论点与章节要点；关键数据与引用标注章节、页码、图表；与已有知识的关系梳理书中的概念、人物与事件在知识库中的位置
- 口述稿（transcript）
  - 前言区：type=source, source_type=transcript, ingested=YYYY-MM-DD
  - 内容：核心观点提炼演讲/访谈的要点；关键数据与引用标注时间戳、段落编号、引用片段；与已有知识的关系标注提及的实体/概念与交叉引用

章节来源
- [spec.md:52-63](file://llm-wiki/references/spec.md#L52-L63)

### 模板创建流程与最佳实践
- 创建流程（基于工作流）
  1) 获取资料：将资料放入 raw/ 对应子目录（articles/papers/transcripts/assets）
  2) 讨论要点（可选）：与用户确认强调方向
  3) 创建资料摘要页：在 wiki/sources/ 按 Source 模板创建页面
  4) 更新实体/概念页：识别并更新实体、概念页面，标记矛盾与过时主张
  5) 维护交叉引用：在所有新建/更新页面添加 [[wikilink]]，确保双向链接
  6) 更新导航：更新 index.md 与 log.md
  7) 后续检查：运行链接检查脚本，必要时更新综合分析页面
- 最佳实践
  - 严格遵守目录边界：绝不新建目录，所有目录由初始化脚本预定义
  - 保持 Frontmatter 完整：type、created、updated、tags、sources 必填
  - 使用 kebab-case 命名：文件名与 wikilink 统一风格
  - 控制页面规模：单页面建议不超过 500 行，超限拆分子页面
  - 交叉引用闭环：新增/更新页面必须添加双向链接，避免孤立页面

章节来源
- [workflows.md:17-56](file://llm-wiki/references/workflows.md#L17-L56)
- [SKILL.md:117-128](file://llm-wiki/SKILL.md#L117-L128)
- [schema-template.md:33-36](file://llm-wiki/references/schema-template.md#L33-L36)

### 引用格式与交叉引用
- 引用来源：在“关键数据与引用”中明确标注参考文献条目与出处
- 交叉引用：在“与已有知识的关系”中使用 [[wikilink]] 指向实体、概念、比较、查询、综合分析等页面
- 导航更新：每次创建/更新页面后，务必更新 index.md 与 log.md，保证知识库导航一致

章节来源
- [workflows.md:42-55](file://llm-wiki/references/workflows.md#L42-L55)
- [SKILL.md:123-125](file://llm-wiki/SKILL.md#L123-L125)

## 依赖分析
- 目录依赖
  - wiki/sources/ 依赖 wiki/entities/ 与 wiki/concepts/ 中的实体/概念页面，以便进行交叉引用
  - wiki/sources/ 与 wiki/comparisons/、wiki/queries/、wiki/synthesis/ 之间形成双向引用网络
- 脚本依赖
  - init_wiki.py 预定义目录结构，确保 Source 模板的落地环境
  - 提取脚本（extract_pdf.py、extract_ppt.py）产出 raw/ 子目录下的文本与资产，为 Source 页面提供素材
- 约定依赖
  - SCHEMA.md 定义命名约定、Frontmatter 规范与页面阈值，保障 Source 模板的一致性与可维护性

```mermaid
graph LR
INIT["init_wiki.py<br/>预定义目录"] --> WIKI_SOURCES["wiki/sources/"]
RAW_ARTICLES["raw/articles/"] --> WIKI_SOURCES
RAW_PAPERS["raw/papers/"] --> WIKI_SOURCES
RAW_TRANSCRIPTS["raw/transcripts/"] --> WIKI_SOURCES
RAW_ASSETS["raw/assets/"] --> WIKI_SOURCES
WIKI_SOURCES --> WIKI_ENTITIES["wiki/entities/"]
WIKI_SOURCES --> WIKI_CONCEPTS["wiki/concepts/"]
WIKI_SOURCES --> WIKI_COMPARISONS["wiki/comparisons/"]
WIKI_SOURCES --> WIKI_QUERIES["wiki/queries/"]
WIKI_SOURCES --> WIKI_SYNTHESIS["wiki/synthesis/"]
```

图表来源
- [init_wiki.py:196-207](file://llm-wiki/scripts/init_wiki.py#L196-L207)
- [spec.md:12-23](file://llm-wiki/references/spec.md#L12-L23)

章节来源
- [init_wiki.py:196-207](file://llm-wiki/scripts/init_wiki.py#L196-L207)
- [spec.md:12-23](file://llm-wiki/references/spec.md#L12-L23)

## 性能考量
- 页面规模控制：单页面建议上限 500 行，超限应拆分为子页面，降低渲染与检索成本
- 目录边界与只读约束：raw/ 只读、wiki/ 由 LLM 主导，减少不必要的写入与冲突
- 交叉引用闭环：通过双向链接与链接检查脚本，避免断链导致的检索失败与性能退化

章节来源
- [schema-template.md:33-36](file://llm-wiki/references/schema-template.md#L33-L36)
- [SKILL.md:117-122](file://llm-wiki/SKILL.md#L117-L122)

## 故障排查指南
- 断链检测与修复：运行链接检查脚本，修复或标记断链
- 索引一致性：使用修复选项自动修复索引不一致问题
- 矛盾与过时主张：人工审查页面标记的矛盾，及时更新过时主张
- 孤立页面与缺失页面：为重要被引用但无页面的概念创建页面，添加入站链接
- Frontmatter 完整性：补全缺失字段，确保 type、created、updated、tags、sources 均存在
- 页面大小与日志轮转：超过阈值拆分页面；log.md 超过一定行数时考虑归档旧条目

章节来源
- [workflows.md:80-94](file://llm-wiki/references/workflows.md#L80-L94)
- [SKILL.md:89-106](file://llm-wiki/SKILL.md#L89-L106)

## 结论
Source 模板是 LLMtoWiki 的知识入口与锚点，通过标准化的 Frontmatter 字段与内容区块，结合严格的目录边界与交叉引用机制，能够高效地将各类资料转化为可检索、可扩展的知识资产。遵循本文提供的流程与最佳实践，可显著提升知识库的可维护性与可用性。

## 附录
- 相关文件与职责
  - 规范与模板：references/spec.md
  - Schema 模板：references/schema-template.md
  - 技能与流程：SKILL.md、references/workflows.md
  - 初始化脚本：scripts/init_wiki.py

章节来源
- [spec.md:1-135](file://llm-wiki/references/spec.md#L1-L135)
- [schema-template.md:1-37](file://llm-wiki/references/schema-template.md#L1-L37)
- [SKILL.md:1-156](file://llm-wiki/SKILL.md#L1-L156)
- [workflows.md:1-94](file://llm-wiki/references/workflows.md#L1-L94)
- [init_wiki.py:1-280](file://llm-wiki/scripts/init_wiki.py#L1-L280)