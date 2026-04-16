# Entity 模板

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
本文件面向 LLMtoWiki 的“实体”页面类型，系统化阐述 Entity 模板的完整结构、字段规范、内容区块组织方式，并给出不同实体类型的实践示例与关系网络构建方法。目标是帮助使用者在遵循统一规范的前提下，高效产出高质量的实体页面，支撑知识库的可检索性与可扩展性。

## 项目结构
- 三层架构与页面类型分布
  - Raw Sources 层：存放不可变的原始资料（articles/papers/transcripts/assets）
  - Wiki 层：存放由 LLM 生成的结构化知识页面，其中 entities 目录专门承载实体页面
  - Schema 层：配置文件 SCHEMA.md，定义域、命名约定与页面阈值等

- 目录与职责边界
  - entities 目录由初始化脚本预定义，严禁新增目录
  - 所有页面均需遵循统一的 Frontmatter 字段与命名约定

```mermaid
graph TB
subgraph "Raw Sources 层"
RAW["raw/"]
RAW_ART["raw/articles/"]
RAW_PAPER["raw/papers/"]
RAW_TR["raw/transcripts/"]
RAW_ASSET["raw/assets/"]
end
subgraph "Wiki 层"
WIKI["wiki/"]
WIKI_SOURCES["wiki/sources/"]
WIKI_ENTITIES["wiki/entities/"]
WIKI_CONCEPTS["wiki/concepts/"]
WIKI_COMPARISONS["wiki/comparisons/"]
WIKI_QUERIES["wiki/queries/"]
WIKI_SYNTHESIS["wiki/synthesis/"]
end
subgraph "Schema 层"
SCHEMA["SCHEMA.md"]
end
RAW --> WIKI
WIKI --> SCHEMA
```

**图表来源**
- [spec.md:10-24](file://llm-wiki/references/spec.md#L10-L24)
- [init_wiki.py:196-207](file://llm-wiki/scripts/init_wiki.py#L196-L207)

**章节来源**
- [spec.md:10-24](file://llm-wiki/references/spec.md#L10-L24)
- [init_wiki.py:196-207](file://llm-wiki/scripts/init_wiki.py#L196-L207)

## 核心组件
- 页面类型与目录
  - 实体页面属于 wiki/entities/，用于记录具名实体（人物、组织、产品、地点、事件）
  - 页面类型定义与目录映射见页面类型表

- Frontmatter 规范
  - 必填字段：type、created、updated、tags、sources
  - 实体页面特有字段：entity_type（枚举值：person、organization、product、place、event）

- 页面模板结构
  - 标题：实体名称
  - 内容区块：基本信息、关键关系、在资料中的提及、交叉引用

- 命名约定与链接
  - 文件名采用 kebab-case
  - Wikilink 格式：[[kebab-case-name]] 或 [[kebab-case-name|显示名称]]
  - 日期格式：YYYY-MM-DD

**章节来源**
- [spec.md:25-48](file://llm-wiki/references/spec.md#L25-L48)
- [spec.md:65-76](file://llm-wiki/references/spec.md#L65-L76)
- [schema-template.md:22-28](file://llm-wiki/references/schema-template.md#L22-L28)
- [SKILL.md:129-156](file://llm-wiki/SKILL.md#L129-L156)

## 架构总览
- 实体页面在摄取流程中的位置
  - Step 3：创建资料摘要页（Source）
  - Step 4：识别并更新实体/概念页面（Entity/Concept）
  - Step 5：维护交叉引用（wikilink）
  - Step 6：更新导航（index.md/log.md）

- 关系网络构建
  - 通过 wikilink 建立双向链接，形成实体间的关系图谱
  - 在“在资料中的提及”区块标注来源，便于溯源与交叉验证

```mermaid
sequenceDiagram
participant U as "用户"
participant RAW as "Raw Sources 层"
participant WIKI as "Wiki 层"
participant ENT as "entities/*"
participant IDX as "index.md/log.md"
U->>RAW : 提供资料
RAW-->>WIKI : 原始资料入库
WIKI->>WIKI : Step 3 创建 Source 摘要页
WIKI->>ENT : Step 4 识别并更新实体页面
WIKI->>ENT : Step 5 维护交叉引用wikilink
WIKI->>IDX : Step 6 更新导航
WIKI-->>U : 完成摄取与索引
```

**图表来源**
- [workflows.md:17-56](file://llm-wiki/references/workflows.md#L17-L56)

**章节来源**
- [workflows.md:17-56](file://llm-wiki/references/workflows.md#L17-L56)

## 详细组件分析

### Entity 模板结构与字段
- Frontmatter 字段
  - type: 固定为 entity
  - entity_type: 枚举值（person、organization、product、place、event）
  - created/updated：页面创建与更新日期
  - tags：标签数组
  - sources：引用来源数组

- 内容区块
  - 基本信息：实体的核心属性与事实
  - 关键关系：与其它实体/概念的关联
  - 在资料中的提及：列出该实体出现在哪些资料中及上下文摘要
  - 交叉引用：使用 wikilink 链接到相关页面

- 示例模板（路径）
  - [Entity 模板片段:65-76](file://llm-wiki/references/spec.md#L65-L76)

**章节来源**
- [spec.md:65-76](file://llm-wiki/references/spec.md#L65-L76)
- [schema-template.md:22-28](file://llm-wiki/references/schema-template.md#L22-L28)
- [SKILL.md:142-151](file://llm-wiki/SKILL.md#L142-L151)

### 不同实体类型的实践示例
以下示例仅给出页面命名与内容区块的组织思路，具体细节请在实际页面中按模板填充。

- 人物（person）
  - 页面命名：kebab-case 的人物姓名（如：zhang-san.md）
  - 内容组织：
    - 基本信息：出生地、职业、教育背景、代表作品
    - 关键关系：导师、学生、同事、所属组织
    - 在资料中的提及：列出该人物出现在哪些资料中及关键语句
    - 交叉引用：链接到其所属组织、合作过的学者、相关事件

- 组织（organization）
  - 页面命名：kebab-case 的组织名称（如：acme-inc.md）
  - 内容组织：
    - 基本信息：成立时间、总部、创始人、业务范围
    - 关键关系：投资方、合作伙伴、竞争者、子公司
    - 在资料中的提及：列出该组织出现在哪些资料中及关键语句
    - 交叉引用：链接到相关人物、地点、事件、产品

- 产品（product）
  - 页面命名：kebab-case 的产品名称（如：super-widget.md）
  - 内容组织：
    - 基本信息：发布年份、版本、功能特性、技术栈
    - 关键关系：开发者、竞品、使用案例、相关技术
    - 在资料中的提及：列出该产品出现在哪些资料中及关键语句
    - 交叉引用：链接到开发者组织、使用场景、技术概念

- 地点（place）
  - 页面命名：kebab-case 的地点名称（如：beijing.md）
  - 内容组织：
    - 基本信息：行政区划、人口、地理特征、历史背景
    - 关键关系：相关人物、事件、组织、周边地点
    - 在资料中的提及：列出该地点出现在哪些资料中及关键语句
    - 交叉引用：链接到相关人物、事件、组织

- 事件（event）
  - 页面命名：kebab-case 的事件名称（如：ai-conference-2024.md）
  - 内容组织：
    - 基本信息：时间、地点、参与方、结果与影响
    - 关键关系：相关人物、组织、产品、地点
    - 在资料中的提及：列出该事件出现在哪些资料中及关键语句
    - 交叉引用：链接到参与者、地点、相关产品、技术概念

**章节来源**
- [spec.md:65-76](file://llm-wiki/references/spec.md#L65-L76)

### 关系网络构建方法
- 建立双向链接
  - 在实体页面的“交叉引用”区块添加 wikilink
  - 在被引用页面的“在资料中的提及”或“关键关系”中补充反向链接

- 统一命名与链接
  - 使用 kebab-case 文件名，确保 wikilink 一致
  - 保持链接显示名称的一致性，便于阅读与检索

- 摄取流程中的维护
  - Step 4：识别实体并创建/更新页面
  - Step 5：为新建/更新页面添加 wikilink
  - Step 6：更新 index.md 与 log.md

```mermaid
flowchart TD
START(["开始摄取"]) --> IDENTIFY["识别资料中的实体"]
IDENTIFY --> NEW_OR_EXIST{"实体已存在？"}
NEW_OR_EXIST --> |否| CREATE["创建实体页面<br/>填写基本信息与区块"]
NEW_OR_EXIST --> |是| UPDATE["更新实体页面<br/>补充新信息"]
CREATE --> LINK["维护交叉引用<br/>添加 wikilink"]
UPDATE --> LINK
LINK --> NAV["更新导航<br/>index.md/log.md"]
NAV --> END(["完成"])
```

**图表来源**
- [workflows.md:35-56](file://llm-wiki/references/workflows.md#L35-L56)

**章节来源**
- [workflows.md:35-56](file://llm-wiki/references/workflows.md#L35-L56)
- [SKILL.md:125](file://llm-wiki/SKILL.md#L125)

## 依赖分析
- 目录与脚本依赖
  - entities 目录由初始化脚本预定义，不得自行创建
  - 所有页面需遵循统一的命名约定与 Frontmatter 规范

- 页面类型与模板依赖
  - 实体页面模板与规范由 spec.md 定义
  - SCHEMA.md 提供命名约定与页面阈值等基础约束

```mermaid
graph LR
INIT["init_wiki.py"] --> DIRS["预定义目录结构<br/>entities/ 等"]
SPEC["spec.md"] --> ENTITY_TPL["Entity 模板与字段规范"]
SCHEMA["SCHEMA.md"] --> NAMING["命名约定与阈值"]
ENTITY_TPL --> ENTITY_PAGES["entities/*.md"]
NAMING --> ENTITY_PAGES
DIRS --> ENTITY_PAGES
```

**图表来源**
- [init_wiki.py:196-207](file://llm-wiki/scripts/init_wiki.py#L196-L207)
- [spec.md:25-48](file://llm-wiki/references/spec.md#L25-L48)
- [schema-template.md:18-36](file://llm-wiki/references/schema-template.md#L18-L36)

**章节来源**
- [init_wiki.py:196-207](file://llm-wiki/scripts/init_wiki.py#L196-L207)
- [spec.md:25-48](file://llm-wiki/references/spec.md#L25-L48)
- [schema-template.md:18-36](file://llm-wiki/references/schema-template.md#L18-L36)

## 性能考量
- 页面规模控制
  - 建议单页面不超过 500 行；超过阈值应拆分为子页面，保持信息密度与可读性

- 摄取效率
  - 一次摄取可能影响 10-15 个 wiki 页面，建议批量维护交叉引用与导航更新

- 链接完整性
  - 使用 check_links.py 进行断链检测与修复，避免孤立页面与死链

**章节来源**
- [schema-template.md:33-36](file://llm-wiki/references/schema-template.md#L33-L36)
- [workflows.md:57](file://llm-wiki/references/workflows.md#L57)
- [SKILL.md:89-106](file://llm-wiki/SKILL.md#L89-L106)

## 故障排查指南
- 断链与索引不一致
  - 使用 check_links.py 检测断链；必要时执行修复或标记

- 矛盾与过时主张
  - 人工审查页面，标记矛盾与过时内容，及时更新

- 孤立页面与缺失页面
  - 为重要被引用但无页面的概念创建页面，或添加入站链接

- Frontmatter 完整性
  - 补全缺失字段（type、created、updated、tags、sources）

- 页面大小与日志轮转
  - 超过 500 行的页面建议拆分；log.md 超过阈值进行归档

**章节来源**
- [SKILL.md:89-106](file://llm-wiki/SKILL.md#L89-L106)

## 结论
Entity 模板为 LLMtoWiki 的知识组织提供了标准化入口。通过严格的 Frontmatter 字段、统一的内容区块与命名约定，以及在摄取流程中维护的交叉引用，实体页面能够有效融入知识库的关系网络。建议在创建与更新实体页面时，严格遵循模板与规范，持续完善关系图谱，提升知识库的整体质量与可用性。

## 附录
- 快速参考
  - 页面类型：entity
  - 必填字段：type、entity_type、created、updated、tags、sources
  - 内容区块：基本信息、关键关系、在资料中的提及、交叉引用
  - 命名约定：kebab-case；wikilink 格式：[[name]] 或 [[name|显示名称]]

**章节来源**
- [spec.md:65-76](file://llm-wiki/references/spec.md#L65-L76)
- [schema-template.md:22-28](file://llm-wiki/references/schema-template.md#L22-L28)
- [SKILL.md:129-156](file://llm-wiki/SKILL.md#L129-L156)