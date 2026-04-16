# 链接检查脚本 (check_links.py)

<cite>
**本文引用的文件**
- [check_links.py](file://llm-wiki/scripts/check_links.py)
- [spec.md](file://llm-wiki/references/spec.md)
- [schema-template.md](file://llm-wiki/references/schema-template.md)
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
10. [附录](#附录)

## 简介
本文件是针对 LLM-Wiki 项目中链接检查脚本 check_links.py 的完整使用文档。该脚本用于扫描 wiki/ 目录，检测断链、孤立页面以及索引不一致问题，并在启用自动修复模式时对索引进行修复。脚本支持多种链接解析策略，包括精确匹配、kebab-case 转换和包含匹配，能够帮助维护知识库的链接健康度和一致性。

## 项目结构
LLM-Wiki 采用三层架构，其中 wiki/ 目录存放由 LLM 生成的维基页面，index.md 作为全局索引文件，按页面类型组织条目。check_links.py 位于 scripts/ 目录中，负责扫描和验证这些页面之间的链接关系。

```mermaid
graph TB
subgraph "LLM-Wiki 项目"
RAW["raw/ (原始资料层)"]
WIKI["wiki/ (维基页面层)"]
SCHEMA["SCHEMA.md (配置层)"]
SCRIPTS["scripts/ (工具脚本)"]
subgraph "wiki/ 子目录"
SOURCES["sources/"]
ENTITIES["entities/"]
CONCEPTS["concepts/"]
COMPARISONS["comparisons/"]
QUERIES["queries/"]
SYNTHESIS["synthesis/"]
INDEX["index.md (索引)"]
LOG["log.md (日志)"]
end
SCRIPTS --> CHECK["check_links.py"]
CHECK --> WIKI
WIKI --> INDEX
end
```

图表来源
- [spec.md:10-35](file://llm-wiki/references/spec.md#L10-L35)
- [check_links.py:137-144](file://llm-wiki/scripts/check_links.py#L137-L144)

章节来源
- [spec.md:10-35](file://llm-wiki/references/spec.md#L10-L35)
- [check_links.py:137-144](file://llm-wiki/scripts/check_links.py#L137-L144)

## 核心组件
- 命令行参数解析：支持 --wiki-root 指定根路径，--fix 启用自动修复模式。
- wiki 根路径确定：优先使用环境变量 LLM_WIKI_ROOT，其次使用 --wiki-root 参数。
- Wikilink 提取：支持 [[name]] 和 [[name|alias]] 两种格式。
- 链接解析策略：精确匹配、kebab-case 转换、包含匹配。
- 索引解析：解析 index.md 中各章节下的条目。
- 报告输出：统计断链、孤立页面、缺失索引条目、悬空索引条目。
- 自动修复：在启用 --fix 时，自动补充缺失索引条目并标记悬空索引条目。

章节来源
- [check_links.py:17-37](file://llm-wiki/scripts/check_links.py#L17-L37)
- [check_links.py:40-52](file://llm-wiki/scripts/check_links.py#L40-L52)
- [check_links.py:65-74](file://llm-wiki/scripts/check_links.py#L65-L74)
- [check_links.py:83-103](file://llm-wiki/scripts/check_links.py#L83-L103)
- [check_links.py:118-134](file://llm-wiki/scripts/check_links.py#L118-L134)
- [check_links.py:137-346](file://llm-wiki/scripts/check_links.py#L137-L346)

## 架构概览
check_links.py 的工作流程如下：
1. 解析命令行参数并确定 wiki 根路径。
2. 扫描 wiki/ 目录下的所有 .md 文件。
3. 提取每行中的 Wikilink 并构建出站/入站链接图。
4. 使用三种解析策略尝试解析目标链接。
5. 检测孤立页面（除 index.md 和 log.md 外）。
6. 解析 index.md 并检查条目有效性。
7. 统计各类问题并输出报告。
8. 在启用 --fix 时，自动修复缺失索引条目和悬空索引条目。

```mermaid
sequenceDiagram
participant CLI as "命令行"
participant Args as "参数解析"
participant Root as "根路径确定"
participant Scan as "文件扫描"
participant Parse as "Wikilink解析"
participant Resolve as "链接解析策略"
participant Report as "报告输出"
participant Fix as "自动修复"
CLI->>Args : 解析 --wiki-root/--fix
Args->>Root : 确定 LLM_WIKI_ROOT 或参数
Root->>Scan : 扫描 wiki/ 目录
Scan->>Parse : 提取 [[name]]/[[name|alias]]
Parse->>Resolve : 精确匹配/kebab-case/包含匹配
Resolve->>Report : 统计断链/孤立页面/索引问题
Report->>Fix : 若启用 --fix，则修复索引
Fix-->>CLI : 输出修复结果
```

图表来源
- [check_links.py:17-37](file://llm-wiki/scripts/check_links.py#L17-L37)
- [check_links.py:40-52](file://llm-wiki/scripts/check_links.py#L40-L52)
- [check_links.py:76-80](file://llm-wiki/scripts/check_links.py#L76-L80)
- [check_links.py:65-74](file://llm-wiki/scripts/check_links.py#L65-L74)
- [check_links.py:83-103](file://llm-wiki/scripts/check_links.py#L83-L103)
- [check_links.py:137-346](file://llm-wiki/scripts/check_links.py#L137-L346)

## 详细组件分析

### 命令行参数与入口点
- --wiki-root：指定 wiki 根路径，若未提供则从环境变量 LLM_WIKI_ROOT 获取。
- --fix：启用自动修复模式，仅修复索引不一致问题，不修复断链。
- 退出码：当存在错误（断链或悬空索引）时返回 1，否则返回 0。

章节来源
- [check_links.py:17-37](file://llm-wiki/scripts/check_links.py#L17-L37)
- [check_links.py:349-354](file://llm-wiki/scripts/check_links.py#L349-L354)

### wiki 根路径确定
- 优先级：LLM_WIKI_ROOT 环境变量 > --wiki-root 参数 > 当前目录。
- 若未找到根路径，脚本会打印错误并退出。

章节来源
- [check_links.py:40-52](file://llm-wiki/scripts/check_links.py#L40-L52)

### Wikilink 提取
- 支持格式：[[name]] 和 [[name|alias]]。
- 返回值：(目标, 别名) 的元组列表。

章节来源
- [check_links.py:65-74](file://llm-wiki/scripts/check_links.py#L65-L74)

### 链接解析策略
- 精确匹配：直接匹配文件名 stem 或 kebab-case 版本。
- kebab-case 转换：将目标转换为 kebab-case 后再匹配。
- 包含匹配：在文件名 stem 中查找包含目标 kebab-case 的项。
- 优先级：精确匹配 > kebab-case 匹配 > 包含匹配。

```mermaid
flowchart TD
Start(["开始解析"]) --> Kebab["转换目标为 kebab-case"]
Kebab --> Exact["精确匹配 (文件名或 kebab-case)"]
Exact --> Found{"找到匹配?"}
Found --> |是| ReturnExact["返回匹配文件"]
Found --> |否| Contains["包含匹配 (文件名包含 kebab-case)"]
Contains --> Found2{"找到匹配?"}
Found2 --> |是| ReturnContains["返回匹配文件"]
Found2 --> |否| ReturnNone["返回 None"]
```

图表来源
- [check_links.py:83-103](file://llm-wiki/scripts/check_links.py#L83-L103)

章节来源
- [check_links.py:83-103](file://llm-wiki/scripts/check_links.py#L83-L103)

### 索引解析
- 解析 index.md 中的章节（## 开头）。
- 提取章节下的 Wikilink 条目，记录 (章节, 目标)。
- 通过链接解析策略验证条目有效性。

章节来源
- [check_links.py:118-134](file://llm-wiki/scripts/check_links.py#L118-L134)

### 报告输出与问题类型
- 断链：源文件行号处的链接无法解析。
- 孤立页面：除 index.md 和 log.md 外没有入站链接的页面。
- 缺失索引条目：页面存在于 wiki/ 中但未在 index.md 中列出。
- 悬空索引条目：index.md 中存在但 wiki/ 中不存在的条目。

章节来源
- [check_links.py:157-160](file://llm-wiki/scripts/check_links.py#L157-L160)
- [check_links.py:226-255](file://llm-wiki/scripts/check_links.py#L226-L255)

### 自动修复机制
- 修复缺失索引条目：按页面类型分组，查找对应章节，插入新的条目。
- 修复悬空索引条目：标记为“已删除”以便后续清理。
- 修复范围：仅针对 index.md 进行修改，不处理断链。

```mermaid
flowchart TD
AutoFix["启用 --fix"] --> Missing["处理缺失索引条目"]
Missing --> GroupByType["按类型分组页面"]
GroupByType --> FindSection["查找对应章节"]
FindSection --> InsertEntries["插入新条目"]
AutoFix --> Dangling["处理悬空索引条目"]
Dangling --> MarkDeleted["标记为已删除"]
InsertEntries --> SaveIndex["保存 index.md"]
MarkDeleted --> SaveIndex
```

图表来源
- [check_links.py:262-343](file://llm-wiki/scripts/check_links.py#L262-L343)

章节来源
- [check_links.py:262-343](file://llm-wiki/scripts/check_links.py#L262-L343)

## 依赖分析
- 内部依赖：脚本内部函数相互协作，形成完整的链接检查与修复流程。
- 外部依赖：依赖于 wiki/ 目录结构、index.md 索引文件以及页面命名约定（kebab-case）。
- 环境变量：LLM_WIKI_ROOT 用于确定 wiki 根路径。

```mermaid
graph TB
CHECK["check_links.py"] --> SPEC["spec.md<br/>页面类型与命名约定"]
CHECK --> SCHEMA["schema-template.md<br/>命名约定模板"]
CHECK --> INIT["init_wiki.py<br/>初始化脚本"]
SPEC --> CHECK
SCHEMA --> CHECK
INIT --> CHECK
```

图表来源
- [check_links.py:137-144](file://llm-wiki/scripts/check_links.py#L137-L144)
- [spec.md:129-134](file://llm-wiki/references/spec.md#L129-L134)
- [schema-template.md:18-20](file://llm-wiki/references/schema-template.md#L18-L20)
- [init_wiki.py:185-272](file://llm-wiki/scripts/init_wiki.py#L185-L272)

章节来源
- [check_links.py:137-144](file://llm-wiki/scripts/check_links.py#L137-L144)
- [spec.md:129-134](file://llm-wiki/references/spec.md#L129-L134)
- [schema-template.md:18-20](file://llm-wiki/references/schema-template.md#L18-L20)
- [init_wiki.py:185-272](file://llm-wiki/scripts/init_wiki.py#L185-L272)

## 性能考虑
- 文件扫描：使用递归遍历 wiki/ 目录，时间复杂度近似 O(N)，N 为 .md 文件数量。
- Wikilink 提取：每行使用正则表达式提取，整体复杂度 O(M)，M 为总字符数。
- 链接解析：对每个目标进行三次匹配操作，最坏情况下复杂度 O(N×K)，K 为平均文件名长度。
- 建议：
  - 在大型知识库中，优先使用精确匹配策略，减少包含匹配的开销。
  - 确保 wiki/ 目录结构清晰，避免过多层级嵌套。
  - 定期运行检查脚本，及时发现并修复索引问题，降低修复成本。

[本节为一般性指导，无需特定文件来源]

## 故障排除指南
- 未指定 wiki 根路径
  - 症状：脚本报错并退出。
  - 解决：设置 LLM_WIKI_ROOT 环境变量或使用 --wiki-root 指定路径。
- wiki 目录不存在
  - 症状：提示 wiki 目录不存在并退出。
  - 解决：确认 LLM_WIKI_ROOT 或 --wiki-root 指向正确的根目录。
- 断链问题
  - 症状：报告中出现断链条目。
  - 解决：检查目标页面是否存在，确保文件名符合 kebab-case 命名约定。
- 孤立页面
  - 症状：报告中出现孤立页面。
  - 解决：为页面添加入站链接或将页面移动到合适的目录。
- 缺失索引条目
  - 症状：报告中出现缺失索引条目。
  - 解决：运行 --fix 模式自动修复，或手动添加到 index.md 对应章节。
- 悬空索引条目
  - 症状：报告中出现悬空索引条目。
  - 解决：运行 --fix 模式自动标记为已删除，或手动移除条目。
- 自动修复无效
  - 症状：--fix 模式未产生预期效果。
  - 解决：确认 index.md 存在且章节标题正确；检查页面类型与章节映射关系。

章节来源
- [check_links.py:40-52](file://llm-wiki/scripts/check_links.py#L40-L52)
- [check_links.py:142-144](file://llm-wiki/scripts/check_links.py#L142-L144)
- [check_links.py:262-343](file://llm-wiki/scripts/check_links.py#L262-L343)

## 结论
check_links.py 提供了全面的链接健康检查与自动修复能力，通过多种解析策略确保链接解析的准确性，并通过自动修复功能维护索引的一致性。结合 LLM-Wiki 的三层架构和命名约定，该脚本能够有效提升知识库的质量和可维护性。

[本节为总结性内容，无需特定文件来源]

## 附录

### 命令行参数详解
- --wiki-root：指定 wiki 根路径，优先级低于 LLM_WIKI_ROOT 环境变量。
- --fix：启用自动修复模式，仅修复索引不一致问题。

章节来源
- [check_links.py:17-37](file://llm-wiki/scripts/check_links.py#L17-L37)

### 使用示例
- 基本检查：直接运行脚本，扫描当前 LLM_WIKI_ROOT 指向的 wiki/ 目录。
- 指定路径：使用 --wiki-root 指定不同的 wiki 根路径。
- 自动修复：添加 --fix 参数，自动修复缺失索引条目和悬空索引条目。

章节来源
- [check_links.py:17-37](file://llm-wiki/scripts/check_links.py#L17-L37)

### 输出格式与状态报告
- 报告头部：显示“Link Health Report”标题。
- 问题分类：
  - [ERROR] Broken Links：断链数量及详情。
  - [WARN] Orphan Pages：孤立页面数量及详情。
  - [WARN] Missing Index Entries：缺失索引条目数量及详情。
  - [ERROR] Dangling Index Entries：悬空索引条目数量及详情。
- 汇总：显示错误总数和警告总数。
- 退出码：存在错误时返回 1，否则返回 0。

章节来源
- [check_links.py:218-260](file://llm-wiki/scripts/check_links.py#L218-L260)

### 链接修复最佳实践
- 同义词与别名：使用 [[name|显示名称]] 格式，确保链接可读性。
- 跨域链接：遵循 kebab-case 命名约定，避免大小写和特殊字符差异。
- 索引维护：定期运行检查脚本，保持 index.md 与实际页面一致。
- 页面类型：确保页面放置在正确的子目录中，便于自动修复按类型分组。

章节来源
- [spec.md:25-35](file://llm-wiki/references/spec.md#L25-L35)
- [spec.md:129-134](file://llm-wiki/references/spec.md#L129-L134)

### 性能优化建议
- 大规模知识库处理策略：
  - 分批运行检查脚本，避免一次性处理过多文件。
  - 优化 wiki/ 目录结构，减少层级嵌套。
  - 使用精确匹配策略优先，减少包含匹配的计算开销。
- 命名约定一致性：严格遵守 kebab-case 命名约定，提高解析效率。

章节来源
- [check_links.py:83-103](file://llm-wiki/scripts/check_links.py#L83-L103)