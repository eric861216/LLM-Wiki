# 初始化脚本 (init_wiki.py)

<cite>
**本文引用的文件**
- [init_wiki.py](file://llm-wiki/scripts/init_wiki.py)
- [schema-template.md](file://llm-wiki/references/schema-template.md)
- [spec.md](file://llm-wiki/references/spec.md)
- [SKILL.md](file://llm-wiki/SKILL.md)
- [check_links.py](file://llm-wiki/scripts/check_links.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件是针对 llm-wiki 仓库中 init_wiki.py 脚本的完整使用与实现说明。该脚本用于一键初始化一个“三层目录结构”的 Wiki Vault，并生成必要的初始文件（如 SCHEMA.md、index.md、log.md），同时可选择生成 Obsidian 配置文件，帮助用户快速搭建基于 LLM 的个人知识管理系统。本文将从命令行参数、路径解析优先级、生成的文件结构、Obsidian 集成、使用示例、常见问题与最佳实践等方面进行系统化说明。

## 项目结构
- 脚本位于 llm-wiki/scripts/init_wiki.py
- 参考规范与模板位于 llm-wiki/references/spec.md、llm-wiki/references/schema-template.md
- 使用说明与技能定义位于 llm-wiki/SKILL.md
- 链接检查工具位于 llm-wiki/scripts/check_links.py（用于后续健康检查）

```mermaid
graph TB
A["llm-wiki/scripts/init_wiki.py"] --> B["llm-wiki/references/spec.md"]
A --> C["llm-wiki/references/schema-template.md"]
A --> D["llm-wiki/SKILL.md"]
A --> E["llm-wiki/scripts/check_links.py"]
```

图表来源
- [init_wiki.py:1-280](file://llm-wiki/scripts/init_wiki.py#L1-L280)
- [spec.md:1-135](file://llm-wiki/references/spec.md#L1-L135)
- [schema-template.md:1-37](file://llm-wiki/references/schema-template.md#L1-L37)
- [SKILL.md:1-156](file://llm-wiki/SKILL.md#L1-L156)
- [check_links.py:1-360](file://llm-wiki/scripts/check_links.py#L1-L360)

章节来源
- [init_wiki.py:1-280](file://llm-wiki/scripts/init_wiki.py#L1-L280)
- [SKILL.md:1-156](file://llm-wiki/SKILL.md#L1-L156)

## 核心组件
- 命令行参数解析：负责接收并校验用户输入的参数。
- 路径解析器：按优先级决定 Wiki 根路径。
- 目录与文件创建器：幂等地创建目录与文件。
- 模板生成器：生成 SCHEMA.md、index.md、log.md 的初始内容。
- Obsidian 配置生成器：在需要时生成 .obsidian 目录及配置文件。
- 主流程：组合上述组件，输出创建报告并提示设置环境变量。

章节来源
- [init_wiki.py:15-50](file://llm-wiki/scripts/init_wiki.py#L15-L50)
- [init_wiki.py:53-66](file://llm-wiki/scripts/init_wiki.py#L53-L66)
- [init_wiki.py:68-83](file://llm-wiki/scripts/init_wiki.py#L68-L83)
- [init_wiki.py:85-118](file://llm-wiki/scripts/init_wiki.py#L85-L118)
- [init_wiki.py:120-155](file://llm-wiki/scripts/init_wiki.py#L120-L155)
- [init_wiki.py:157-183](file://llm-wiki/scripts/init_wiki.py#L157-L183)
- [init_wiki.py:185-276](file://llm-wiki/scripts/init_wiki.py#L185-L276)

## 架构总览
下图展示了 init_wiki.py 的调用序列：从命令行参数解析到路径解析、目录与文件创建、以及可选的 Obsidian 配置生成。

```mermaid
sequenceDiagram
participant U as "用户"
participant CLI as "命令行参数解析"
participant Root as "路径解析器"
participant FS as "文件系统"
participant Gen as "模板生成器"
participant Obs as "Obsidian配置生成器"
U->>CLI : 传入 --name/--domain/--language/--path/--no-obsidian
CLI-->>U : 返回参数对象
U->>Root : 请求计算 Wiki 根路径
Root-->>U : 返回最终根路径优先级：环境变量 > 参数 > 默认
U->>FS : 创建目录结构raw/ 与 wiki/ 子目录
U->>Gen : 生成 SCHEMA.md / index.md / log.md
Gen-->>FS : 写入初始文件
alt 未启用 --no-obsidian
U->>Obs : 生成 .obsidian 配置
Obs-->>FS : 写入 app.json/appearance.json/core-plugins.json
end
U->>U : 输出创建报告并提示设置 LLM_WIKI_ROOT
```

图表来源
- [init_wiki.py:15-50](file://llm-wiki/scripts/init_wiki.py#L15-L50)
- [init_wiki.py:53-66](file://llm-wiki/scripts/init_wiki.py#L53-L66)
- [init_wiki.py:185-276](file://llm-wiki/scripts/init_wiki.py#L185-L276)
- [init_wiki.py:157-183](file://llm-wiki/scripts/init_wiki.py#L157-L183)

## 详细组件分析

### 命令行参数
- --name（必需）：Wiki 名称，作为目录名使用。
- --domain（可选）：领域描述，用于 SCHEMA.md 的域定义。
- --language（可选，默认 zh）：主要语言标识，用于 SCHEMA.md 的语言字段。
- --path（可选）：显式指定 Wiki 根路径；若未设置，则回退到当前工作目录下的同名目录。
- --no-obsidian（可选）：跳过生成 .obsidian 配置文件。

章节来源
- [init_wiki.py:15-50](file://llm-wiki/scripts/init_wiki.py#L15-L50)

### 路径解析优先级与机制
- 优先级 1：环境变量 LLM_WIKI_ROOT（若存在则直接使用）
- 优先级 2：命令行参数 --path（若提供则使用）
- 优先级 3：默认行为（当前工作目录下的 --name 目录）

该机制确保用户可以在不同环境中灵活指定根路径，且脚本不会覆盖已存在的目录或文件。

章节来源
- [init_wiki.py:53-66](file://llm-wiki/scripts/init_wiki.py#L53-L66)
- [SKILL.md:20-29](file://llm-wiki/SKILL.md#L20-L29)

### 目录结构（三层架构）
脚本会创建以下预定义的目录（均不可新增）：
- raw/articles、raw/papers、raw/transcripts、raw/assets
- wiki/sources、wiki/entities、wiki/concepts、wiki/comparisons、wiki/queries、wiki/synthesis

此外，当未启用 --no-obsidian 时，还会创建 .obsidian 目录及其配置文件。

章节来源
- [init_wiki.py:195-211](file://llm-wiki/scripts/init_wiki.py#L195-L211)
- [spec.md:10-24](file://llm-wiki/references/spec.md#L10-L24)

### 初始文件生成
- SCHEMA.md：定义版本、域、语言、创建日期等元信息，以及命名约定、Frontmatter 规范、标签分类法、页面阈值等。
- wiki/index.md：索引导航，包含各类型页面的摘要与统计。
- wiki/log.md：操作日志，记录初始化等关键动作。

章节来源
- [init_wiki.py:85-118](file://llm-wiki/scripts/init_wiki.py#L85-L118)
- [init_wiki.py:120-144](file://llm-wiki/scripts/init_wiki.py#L120-L144)
- [init_wiki.py:146-155](file://llm-wiki/scripts/init_wiki.py#L146-L155)
- [schema-template.md:1-37](file://llm-wiki/references/schema-template.md#L1-L37)
- [spec.md:36-48](file://llm-wiki/references/spec.md#L36-L48)

### Obsidian 集成配置
- 当未启用 --no-obsidian 时，脚本会生成 .obsidian 目录及以下配置文件：
  - app.json：启用链接自动更新、新文件位置与附件目录等
  - appearance.json：主题与基础字体大小
  - core-plugins.json：启用常用插件集合
- 生成的配置遵循 LLM-Wiki 的三层架构与命名约定，便于在 Obsidian 中高效浏览与编辑。

章节来源
- [init_wiki.py:157-183](file://llm-wiki/scripts/init_wiki.py#L157-L183)
- [init_wiki.py:229-236](file://llm-wiki/scripts/init_wiki.py#L229-L236)

### 主流程与创建报告
- 主流程会：
  - 解析参数与路径
  - 创建目录结构
  - 生成初始文件
  - 可选生成 .obsidian 配置
  - 输出创建报告（区分新建与已存在）
  - 提示设置 LLM_WIKI_ROOT 环境变量以便后续脚本使用

章节来源
- [init_wiki.py:185-276](file://llm-wiki/scripts/init_wiki.py#L185-L276)

## 依赖分析
- init_wiki.py 与规范文件之间的耦合体现在：
  - SCHEMA.md 的生成依赖于 --domain 与 --language
  - 目录结构严格遵循 spec.md 的三层架构
  - index.md 与 log.md 的生成遵循 SKILL.md 中的约定
- 与 check_links.py 的间接依赖体现在：
  - 初始化完成后，后续可使用 check_links.py 进行断链检测与索引修复

```mermaid
graph LR
Init["init_wiki.py"] --> Spec["spec.md<br/>三层架构与页面类型"]
Init --> SchemaT["schema-template.md<br/>SCHEMA.md 模板"]
Init --> Skill["SKILL.md<br/>使用说明与路径解析"]
Init --> CL["check_links.py<br/>后续健康检查"]
```

图表来源
- [init_wiki.py:1-280](file://llm-wiki/scripts/init_wiki.py#L1-L280)
- [spec.md:1-135](file://llm-wiki/references/spec.md#L1-L135)
- [schema-template.md:1-37](file://llm-wiki/references/schema-template.md#L1-L37)
- [SKILL.md:1-156](file://llm-wiki/SKILL.md#L1-L156)
- [check_links.py:1-360](file://llm-wiki/scripts/check_links.py#L1-L360)

章节来源
- [init_wiki.py:1-280](file://llm-wiki/scripts/init_wiki.py#L1-L280)
- [spec.md:1-135](file://llm-wiki/references/spec.md#L1-L135)
- [schema-template.md:1-37](file://llm-wiki/references/schema-template.md#L1-L37)
- [SKILL.md:1-156](file://llm-wiki/SKILL.md#L1-L156)
- [check_links.py:1-360](file://llm-wiki/scripts/check_links.py#L1-L360)

## 性能考虑
- 目录与文件创建采用幂等逻辑，避免重复写入，提升可重入性。
- 路径解析仅进行一次环境变量读取与字符串拼接，开销极低。
- 生成文件内容为静态模板拼接，复杂度与参数数量线性相关，适合一次性初始化场景。

## 故障排查指南
- 未设置 LLM_WIKI_ROOT 且未提供 --path
  - 现象：路径解析回退到当前工作目录下的 --name 目录
  - 建议：明确设置 --path 或导出 LLM_WIKI_ROOT 环境变量
- 目录或文件已存在
  - 现象：脚本会跳过已存在项并在报告中标注
  - 建议：如需重建，请先清理目标目录或使用不同的 --name
- 未生成 .obsidian 配置
  - 现象：启用 --no-obsidian 后不会生成 .obsidian
  - 建议：移除 --no-obsidian 或手动创建配置
- 后续脚本无法定位 Wiki 根路径
  - 现象：check_links.py 等脚本需要 LLM_WIKI_ROOT
  - 建议：按照脚本输出提示设置 LLM_WIKI_ROOT 并在当前会话生效

章节来源
- [init_wiki.py:53-66](file://llm-wiki/scripts/init_wiki.py#L53-L66)
- [init_wiki.py:209-211](file://llm-wiki/scripts/init_wiki.py#L209-L211)
- [init_wiki.py:273-275](file://llm-wiki/scripts/init_wiki.py#L273-L275)
- [check_links.py:40-53](file://llm-wiki/scripts/check_links.py#L40-L53)

## 结论
init_wiki.py 提供了标准化、可复用的 Wiki Vault 初始化能力，通过严格的三层目录结构与初始文件模板，为后续的知识摄取、查询与健康检查奠定了坚实基础。其灵活的路径解析与可选的 Obsidian 集成，使得该脚本既适配命令行工作流，也便于在 Obsidian 中进行日常编辑与浏览。

## 附录

### 使用示例
- 基本初始化
  - 示例命令：scripts/init_wiki.py --name my-wiki --domain "机器学习"
  - 说明：在当前工作目录下创建 my-wiki 目录，生成三层结构与初始文件
- 自定义路径
  - 示例命令：scripts/init_wiki.py --name research --domain "AI研究" --language en --path ~/wikis
  - 说明：将 Wiki 根路径指向 ~/wikis/research，并设置语言为 en
- 跳过 Obsidian 配置
  - 示例命令：scripts/init_wiki.py --name test --no-obsidian
  - 说明：不生成 .obsidian 目录与配置文件
- 设置环境变量
  - 示例命令：export LLM_WIKI_ROOT=/path/to/my-wiki
  - 说明：后续脚本（如 check_links.py）将优先读取该环境变量

章节来源
- [init_wiki.py:19-25](file://llm-wiki/scripts/init_wiki.py#L19-L25)
- [init_wiki.py:273-275](file://llm-wiki/scripts/init_wiki.py#L273-L275)
- [SKILL.md:41-51](file://llm-wiki/SKILL.md#L41-L51)

### 生成的文件结构与作用
- SCHEMA.md：定义 Wiki 的域、语言、命名约定、Frontmatter 规范、标签分类法与页面阈值
- wiki/index.md：索引导航，汇总各类型页面
- wiki/log.md：操作日志，记录初始化等关键动作
- .obsidian（可选）：Obsidian 配置目录，包含 app.json、appearance.json、core-plugins.json

章节来源
- [init_wiki.py:222-226](file://llm-wiki/scripts/init_wiki.py#L222-L226)
- [init_wiki.py:229-236](file://llm-wiki/scripts/init_wiki.py#L229-L236)
- [schema-template.md:1-37](file://llm-wiki/references/schema-template.md#L1-L37)
- [spec.md:36-48](file://llm-wiki/references/spec.md#L36-L48)

### 与规范的一致性
- 目录结构与页面类型严格遵循 references/spec.md 的三层架构与六种页面类型
- 命名约定与 Frontmatter 规范在 SCHEMA.md 与 spec.md 中统一定义
- index.md 与 log.md 的生成遵循 SKILL.md 的使用流程

章节来源
- [spec.md:10-50](file://llm-wiki/references/spec.md#L10-L50)
- [SKILL.md:31-39](file://llm-wiki/SKILL.md#L31-L39)