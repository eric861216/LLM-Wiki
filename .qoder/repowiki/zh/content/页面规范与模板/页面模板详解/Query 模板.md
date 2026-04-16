# Query 模板

<cite>
**本文档引用的文件**
- [schema-template.md](file://llm-wiki/references/schema-template.md)
- [spec.md](file://llm-wiki/references/spec.md)
- [SKILL.md](file://llm-wiki/SKILL.md)
- [workflows.md](file://llm-wiki/references/workflows.md)
- [init_wiki.py](file://llm-wiki/scripts/init_wiki.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构概览](#架构概览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)

## 简介

Query模板是LLMtoWiki知识管理系统中用于归档查询结果的核心页面类型。该模板遵循LLM-Wiki的统一架构设计，专门用于存储和展示通过知识查询获得的有价值信息。Query页面不仅记录问题本身，更重要的是提供经过深度分析和交叉验证的答案摘要，以及完整的引用来源和交叉引用链接。

在LLM-Wiki的三层架构中，Query页面位于Wiki层的queries目录下，作为知识库的重要组成部分，为用户提供快速检索和深度理解的双重价值。每个Query页面都必须遵循严格的Frontmatter规范和内容结构要求，确保知识的一致性和可追溯性。

## 项目结构

LLMtoWiki采用清晰的三层架构设计，每层都有明确的职责分工：

```mermaid
graph TB
subgraph "三层架构"
Raw["Raw Sources 层<br/>raw/"]
Wiki["Wiki 层<br/>wiki/"]
Schema["Schema 层<br/>SCHEMA.md"]
end
subgraph "Raw Sources 层"
Raw1["articles/"]
Raw2["papers/"]
Raw3["transcripts/"]
Raw4["assets/"]
end
subgraph "Wiki 层"
Wiki1["sources/"]
Wiki2["entities/"]
Wiki3["concepts/"]
Wiki4["comparisons/"]
Wiki5["queries/"]
Wiki6["synthesis/"]
end
subgraph "Schema 层"
Schema1["SCHEMA.md"]
end
Raw --> Raw1
Raw --> Raw2
Raw --> Raw3
Raw --> Raw4
Wiki --> Wiki1
Wiki --> Wiki2
Wiki --> Wiki3
Wiki --> Wiki4
Wiki --> Wiki5
Wiki --> Wiki6
Schema --> Schema1
```

**图表来源**
- [spec.md:10-24](file://llm-wiki/references/spec.md#L10-L24)

**章节来源**
- [spec.md:10-24](file://llm-wiki/references/spec.md#L10-L24)
- [init_wiki.py:195-207](file://llm-wiki/scripts/init_wiki.py#L195-L207)

## 核心组件

### Query页面类型定义

Query页面是LLM-Wiki六种页面类型之一，专门用于归档有价值的查询结果。根据核心规范，Query页面具有以下特征：

- **目录位置**: wiki/queries/
- **页面类型**: query
- **核心内容要素**: 问题、答案摘要、详细分析、引用来源
- **目标用户**: 需要快速获取特定问题答案的研究者和学习者

### Frontmatter规范

所有Wiki页面都必须包含标准化的Frontmatter元数据，Query页面也不例外：

```yaml
---
type: query
created: YYYY-MM-DD
updated: YYYY-MM-DD
tags: []
sources: []
---
```

**章节来源**
- [spec.md:36-48](file://llm-wiki/references/spec.md#L36-L48)
- [schema-template.md:22-28](file://llm-wiki/references/schema-template.md#L22-L28)

### 页面模板结构

Query页面采用简洁而功能完整的模板结构：

```markdown
---
type: query
---
# 问题
## 答案摘要
## 详细分析
## 引用来源
## 交叉引用
```

**章节来源**
- [spec.md:117-127](file://llm-wiki/references/spec.md#L117-L127)

## 架构概览

Query模板在整个LLM-Wiki系统中扮演着关键角色，它连接了知识摄取和知识应用两个重要环节：

```mermaid
flowchart TD
A["用户查询"] --> B["定位相关页面"]
B --> C["深入阅读"]
C --> D["综合生成答案"]
D --> E{"答案有价值?"}
E --> |是| F["归档到 wiki/queries/"]
E --> |否| G["直接返回答案"]
F --> H["更新导航文件"]
H --> I["完成查询"]
J["现有Query页面"] --> K["交叉验证"]
K --> L["引用来源"]
L --> M["完善答案"]
M --> N["更新页面"]
```

**图表来源**
- [workflows.md:59-79](file://llm-wiki/references/workflows.md#L59-L79)

**章节来源**
- [workflows.md:59-79](file://llm-wiki/references/workflows.md#L59-L79)
- [SKILL.md:77-87](file://llm-wiki/SKILL.md#L77-L87)

## 详细组件分析

### Query页面内容结构详解

#### 问题区域
问题区域应该清晰地表述查询的核心问题，确保读者能够快速理解查询的背景和目的。问题的表述应该：
- 具体明确，避免模糊不清
- 包含必要的上下文信息
- 便于后续检索和引用

#### 答案摘要区域
答案摘要提供查询结果的精炼概述，通常包含：
- 主要结论或答案要点
- 关键数据或事实
- 简洁明了的表述，便于快速理解

#### 详细分析区域
详细分析区域提供深入的论证和解释，包括：
- 分析过程和推理逻辑
- 支持证据和数据
- 不同观点的比较和权衡
- 结论的局限性和适用条件

#### 引用来源区域
引用来源区域列出所有支撑答案的参考资料，这是Query页面最重要的部分：
- 必须准确标注所有引用的来源页面
- 使用wikilink格式进行链接
- 确保引用的完整性和可追溯性
- 按照重要性或相关性排序

#### 交叉引用区域
交叉引用区域建立与其他相关页面的联系：
- 连接到相关的实体、概念页面
- 建立概念间的关联
- 提供进一步阅读的建议
- 维护知识网络的完整性

### Query页面模板类图

```mermaid
classDiagram
class QueryPage {
+string type
+string created
+string updated
+string[] tags
+string[] sources
+string question
+string summary
+string analysis
+Reference[] references
+string[] crossReferences
+validateStructure() bool
+addReference(source) void
+updateCrossReferences() void
+generateSummary() string
+performCrossValidation() bool
}
class Reference {
+string sourceName
+string pageLink
+string context
+Date timestamp
+validate() bool
+formatCitation() string
}
class CrossReference {
+string targetPage
+string displayName
+string reason
+createLink() string
+validateTarget() bool
}
QueryPage --> Reference : "引用"
QueryPage --> CrossReference : "交叉引用"
Reference --> CrossReference : "关联"
```

**图表来源**
- [spec.md:117-127](file://llm-wiki/references/spec.md#L117-L127)
- [schema-template.md:22-28](file://llm-wiki/references/schema-template.md#L22-L28)

### Query工作流程序列图

```mermaid
sequenceDiagram
participant User as "用户"
participant System as "LLM-Wiki系统"
participant Index as "index.md"
participant Pages as "知识页面"
participant QueryPage as "Query页面"
User->>System : 提交查询请求
System->>Index : 读取索引文件
Index-->>System : 返回页面列表
System->>Pages : 搜索相关页面
Pages-->>System : 返回匹配页面
System->>Pages : 深入阅读和交叉验证
Pages-->>System : 返回分析结果
System->>System : 综合生成答案
System->>System : 判断是否归档
alt 答案有价值
System->>QueryPage : 创建Query页面
QueryPage-->>System : 页面创建成功
System->>Index : 更新导航文件
Index-->>System : 导航更新完成
else 答案无需归档
System-->>User : 直接返回答案
end
System-->>User : 查询完成
```

**图表来源**
- [workflows.md:59-79](file://llm-wiki/references/workflows.md#L59-L79)
- [SKILL.md:77-87](file://llm-wiki/SKILL.md#L77-L87)

**章节来源**
- [workflows.md:59-79](file://llm-wiki/references/workflows.md#L59-L79)
- [SKILL.md:77-87](file://llm-wiki/SKILL.md#L77-L87)

### Query页面创建流程

```mermaid
flowchart TD
A["开始查询"] --> B["定位相关页面"]
B --> C["深入阅读和交叉验证"]
C --> D["综合生成答案"]
D --> E{"答案质量评估"}
E --> |低质量| F["直接返回答案"]
E --> |高质量| G["准备归档"]
G --> H["创建Query页面"]
H --> I["填写Frontmatter"]
I --> J["填充内容区域"]
J --> K["添加引用来源"]
K --> L["建立交叉引用"]
L --> M["更新导航文件"]
M --> N["完成归档"]
F --> O["结束查询"]
N --> O
```

**图表来源**
- [workflows.md:73-78](file://llm-wiki/references/workflows.md#L73-L78)

**章节来源**
- [workflows.md:73-78](file://llm-wiki/references/workflows.md#L73-L78)

## 依赖分析

### 目录结构依赖

Query模板的实现依赖于LLM-Wiki预定义的目录结构：

```mermaid
graph LR
A["init_wiki.py"] --> B["wiki/queries/"]
A --> C["wiki/index.md"]
A --> D["wiki/log.md"]
A --> E["SCHEMA.md"]
B --> F["Query页面模板"]
C --> G["导航管理"]
D --> H["操作日志"]
E --> I["规范约束"]
```

**图表来源**
- [init_wiki.py:195-207](file://llm-wiki/scripts/init_wiki.py#L195-L207)

### 模板依赖关系

Query模板与其他页面类型存在复杂的依赖关系：

```mermaid
graph TB
subgraph "Query模板依赖"
A["Query页面"]
B["Source页面"]
C["Entity页面"]
D["Concept页面"]
E["Comparison页面"]
F["Synthesis页面"]
end
A --> B
A --> C
A --> D
A --> E
A --> F
B --> C
B --> D
C --> D
E --> D
F --> A
F --> B
```

**图表来源**
- [spec.md:25-34](file://llm-wiki/references/spec.md#L25-L34)

**章节来源**
- [spec.md:25-34](file://llm-wiki/references/spec.md#L25-L34)
- [init_wiki.py:195-207](file://llm-wiki/scripts/init_wiki.py#L195-L207)

## 性能考虑

### 查询效率优化

为了提高Query页面的查询效率，建议考虑以下优化策略：

1. **内容结构优化**: 合理组织内容层次，使用清晰的标题层级
2. **引用管理**: 建立完善的引用体系，减少重复引用
3. **交叉引用**: 维护知识网络的连通性，提高相关性检索效果
4. **索引维护**: 定期更新index.md，保持导航信息的准确性

### 存储和访问性能

- **页面大小控制**: 遵循500行限制，避免单页面过大影响加载性能
- **资源管理**: 合理使用图片和其他媒体资源，避免不必要的存储开销
- **链接有效性**: 定期检查断链，维护知识库的完整性

## 故障排除指南

### 常见问题及解决方案

#### Query页面创建失败
**问题症状**: Query页面无法正常创建或保存
**可能原因**:
- 目录权限问题
- 文件名不符合kebab-case规范
- Frontmatter格式错误
- 缺少必要的引用来源

**解决步骤**:
1. 检查wiki/queries/目录的写入权限
2. 验证文件名是否符合kebab-case命名约定
3. 确认Frontmatter格式正确且字段完整
4. 确保至少有一个有效的引用来源

#### 引用来源无效
**问题症状**: 引用链接无法正常跳转或显示
**可能原因**:
- 引用的源页面不存在
- wikilink格式不正确
- 页面名称拼写错误
- 目录结构发生变化

**解决步骤**:
1. 检查引用的源页面是否存在于对应目录
2. 验证wikilink格式是否正确
3. 确认页面名称与实际文件名一致
4. 更新引用链接指向正确的页面

#### 交叉引用不完整
**问题症状**: 知识网络连接不完整，影响相关性检索
**可能原因**:
- 忽略了相关的实体或概念页面
- 未建立必要的概念关联
- 交叉引用建立不充分

**解决步骤**:
1. 回顾查询涉及的所有相关概念和实体
2. 检查这些页面是否存在并已正确维护
3. 建立必要的wikilink连接
4. 更新相关页面的交叉引用部分

**章节来源**
- [SKILL.md:117-128](file://llm-wiki/SKILL.md#L117-L128)
- [schema-template.md:22-28](file://llm-wiki/references/schema-template.md#L22-L28)

## 结论

Query模板作为LLMtoWiki知识管理系统的核心组件，为知识查询和结果归档提供了标准化的解决方案。通过严格遵循模板规范和工作流程，用户可以有效地组织查询过程，确保查询结果的质量和可追溯性。

Query模板的设计体现了LLM-Wiki系统的核心理念：持久积累vs每次重新发现。每个Query页面不仅是对特定问题的答案，更是知识网络中的一个重要节点，为后续的交叉引用和综合分析奠定基础。

在未来的发展中，Query模板将继续演进，以适应不断增长的知识需求和更复杂的应用场景。通过持续的优化和完善，Query模板将成为LLMtoWiki系统中最宝贵的资产之一。