# PPT资料提取

<cite>
**本文引用的文件**
- [extract_ppt.py](file://llm-wiki/scripts/extract_ppt.py)
- [extract_pdf.py](file://llm-wiki/scripts/extract_pdf.py)
- [SKILL.md](file://llm-wiki/SKILL.md)
- [spec.md](file://llm-wiki/references/spec.md)
- [schema-template.md](file://llm-wiki/references/schema-template.md)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考量](#性能考量)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件面向“PPT资料提取”功能，系统性说明 extract_ppt.py 的设计与实现，涵盖以下方面：
- PPT/PPTX 内容提取机制：从幻灯片解析到文本与图片提取，再到资源去重与 Markdown 输出的完整流程
- python-pptx 库的使用方式与 PPT 内容结构解析过程
- 与 PDF 提取脚本的技术差异与各自优势
- 命令行参数、使用示例与常见问题解决
- PPT 格式兼容性说明与性能优化建议

## 项目结构
该功能位于 llm-wiki/scripts 目录中，与 PDF 提取脚本并列，遵循统一的“先提取、后摄取”的工作流。结合知识库规范，提取产物以 Markdown + 去重资源的形式落盘至 wiki 根目录下的 raw/articles 与 raw/assets。

```mermaid
graph TB
subgraph "脚本层"
EPP["extract_ppt.py"]
EPF["extract_pdf.py"]
end
subgraph "知识库规范"
SPEC["spec.md<br/>三层架构/页面类型/Frontmatter"]
SKILL["SKILL.md<br/>环境与路径/三大操作"]
SCHEMA["schema-template.md<br/>SCHEMA.md 模板"]
end
EPP --> SPEC
EPP --> SKILL
EPF --> SPEC
EPF --> SKILL
SKILL --> SCHEMA
```

图表来源
- [extract_ppt.py:1-219](file://llm-wiki/scripts/extract_ppt.py#L1-L219)
- [extract_pdf.py:1-261](file://llm-wiki/scripts/extract_pdf.py#L1-L261)
- [spec.md:1-135](file://llm-wiki/references/spec.md#L1-L135)
- [SKILL.md:1-156](file://llm-wiki/SKILL.md#L1-L156)
- [schema-template.md:1-37](file://llm-wiki/references/schema-template.md#L1-L37)

章节来源
- [extract_ppt.py:1-219](file://llm-wiki/scripts/extract_ppt.py#L1-L219)
- [SKILL.md:20-30](file://llm-wiki/SKILL.md#L20-L30)
- [spec.md:10-24](file://llm-wiki/references/spec.md#L10-L24)

## 核心组件
- 命令行参数解析：支持输入 PPT/PPTX 文件、指定 wiki 根路径与输出 Markdown 路径
- 路径解析与校验：优先使用环境变量 LLM_WIKI_ROOT，其次使用 --wiki-root；若均未提供则报错退出
- PPTX 解析与内容提取：使用 python-pptx 加载演示文稿，遍历幻灯片 shapes，提取文本与图片
- 资源去重与存储：基于 SHA256 哈希对图片进行去重，写入 raw/assets，并在 Markdown 中引用
- Markdown 生成：按幻灯片组织内容，输出 Frontmatter + 标题 + 文本 + 图片引用
- 去重统计与空间节省估算：输出新增/重复数量及估算节省空间

章节来源
- [extract_ppt.py:19-42](file://llm-wiki/scripts/extract_ppt.py#L19-L42)
- [extract_ppt.py:45-58](file://llm-wiki/scripts/extract_ppt.py#L45-L58)
- [extract_ppt.py:60-78](file://llm-wiki/scripts/extract_ppt.py#L60-L78)
- [extract_ppt.py:80-200](file://llm-wiki/scripts/extract_ppt.py#L80-L200)
- [extract_ppt.py:202-219](file://llm-wiki/scripts/extract_ppt.py#L202-L219)

## 架构总览
下图展示 PPT 提取的端到端流程：从命令行入口到资源落盘与 Markdown 输出。

```mermaid
sequenceDiagram
participant CLI as "命令行"
participant Args as "参数解析"
participant Root as "路径解析"
participant PPTX as "PPTX解析"
participant Extract as "内容提取"
participant Assets as "资源去重/存储"
participant MD as "Markdown生成"
participant FS as "文件系统"
CLI->>Args : 传入 PPT 文件与可选参数
Args-->>Root : 返回 wiki 根路径
Root->>PPTX : 打开 PPTX 文件
PPTX->>Extract : 遍历幻灯片与形状
Extract->>Assets : 提取图片并去重存储
Extract->>MD : 汇总文本与图片引用
MD->>FS : 写入 Markdown 到 raw/articles
Assets->>FS : 写入图片到 raw/assets
FS-->>CLI : 输出去重报告与完成提示
```

图表来源
- [extract_ppt.py:19-42](file://llm-wiki/scripts/extract_ppt.py#L19-L42)
- [extract_ppt.py:45-58](file://llm-wiki/scripts/extract_ppt.py#L45-L58)
- [extract_ppt.py:80-200](file://llm-wiki/scripts/extract_ppt.py#L80-L200)

## 详细组件分析

### 命令行参数与使用
- 必选参数：PPT/PPTX 文件路径
- 可选参数：
  - --wiki-root：覆盖环境变量 LLM_WIKI_ROOT
  - --output：指定输出 Markdown 文件路径，默认写入 raw/articles/{filename}.md
- 示例用法参见脚本帮助信息与 SKILL.md 中的“PPT 资料”说明

章节来源
- [extract_ppt.py:19-42](file://llm-wiki/scripts/extract_ppt.py#L19-L42)
- [SKILL.md:72-73](file://llm-wiki/SKILL.md#L72-L73)

### 路径解析与校验
- 优先级：LLM_WIKI_ROOT 环境变量 > --wiki-root > 交互询问（脚本内未实现交互，未满足条件时直接退出）
- 若未提供 wiki 根路径，打印错误并退出
- 校验输入文件存在性与扩展名（接受 .ppt/.pptx）

章节来源
- [extract_ppt.py:45-58](file://llm-wiki/scripts/extract_ppt.py#L45-L58)
- [extract_ppt.py:89-95](file://llm-wiki/scripts/extract_ppt.py#L89-L95)

### PPTX 解析与内容提取
- 使用 python-pptx 加载演示文稿，异常时提示安装依赖并退出
- 遍历每张幻灯片的 shapes：
  - 文本提取：过滤空字符串，收集非空文本
  - 图片提取：识别图片形状类型，读取 image.blob，计算 SHA256，去重存储，记录文件名
- 统计处理进度并在完成后输出完成提示

章节来源
- [extract_ppt.py:82-103](file://llm-wiki/scripts/extract_ppt.py#L82-L103)
- [extract_ppt.py:115-148](file://llm-wiki/scripts/extract_ppt.py#L115-L148)

### 资源去重与存储
- 去重策略：对图片二进制数据计算 SHA256，取前缀作为文件名，避免重复写入
- 存储位置：raw/assets，确保目录存在
- 返回值：(文件名, 是否为新文件)，用于统计新增与重复

章节来源
- [extract_ppt.py:60-78](file://llm-wiki/scripts/extract_ppt.py#L60-L78)
- [extract_ppt.py:104-105](file://llm-wiki/scripts/extract_ppt.py#L104-L105)

### Markdown 生成与输出
- Frontmatter 字段：type、source_file、extracted、slides
- 标题：使用 PPT 文件名
- 内容组织：逐张幻灯片输出“Slide N”，先文本后图片，无内容时输出占位提示
- 图片引用：相对路径 ../assets/{filename}

章节来源
- [extract_ppt.py:152-178](file://llm-wiki/scripts/extract_ppt.py#L152-L178)
- [extract_ppt.py:170-171](file://llm-wiki/scripts/extract_ppt.py#L170-L171)

### 去重报告与空间估算
- 统计新增资源数与重复跳过数
- 估算节省空间：遍历重复资源，累加其文件大小（MB）

章节来源
- [extract_ppt.py:182-199](file://llm-wiki/scripts/extract_ppt.py#L182-L199)

### 与 PDF 提取的差异与优势
- 技术实现差异
  - PPT：使用 python-pptx，按幻灯片 shapes 提取文本与图片，无需额外图片提取库
  - PDF：使用 pdfplumber 提取文本，PyMuPDF 提取图片，可选依赖更丰富
- 功能覆盖
  - PPT：聚焦演示文稿的文本与图片提取，适合会议纪要、讲稿、课件等
  - PDF：同时支持文本与图片提取，适合论文、报告、手册等
- 优势
  - PPT 提取逻辑更简单，依赖少，执行速度快
  - PDF 提取能力更强，但需要更多依赖与更复杂的图片提取流程

章节来源
- [extract_ppt.py:83-87](file://llm-wiki/scripts/extract_ppt.py#L83-L87)
- [extract_pdf.py:85-90](file://llm-wiki/scripts/extract_pdf.py#L85-L90)
- [extract_pdf.py:111-116](file://llm-wiki/scripts/extract_pdf.py#L111-L116)

## 依赖关系分析
- 外部库
  - python-pptx：用于 PPT/PPTX 解析与内容提取
  - hashlib：用于 SHA256 哈希计算
  - pathlib/os/sys/datetime：用于路径、环境变量、系统交互与时间格式化
- 内部规范
  - 知识库规范要求：raw/ 不可变、assets/ 存放二进制资源、articles/ 存放提取后的 Markdown
  - 页面类型与 Frontmatter 规范用于统一输出格式

```mermaid
graph LR
EX["extract_ppt.py"] --> PP["python-pptx"]
EX --> HL["hashlib"]
EX --> PB["pathlib/os/sys/datetime"]
EX --> SPEC["spec.md<br/>三层架构/资源落盘规范"]
EX --> SK["SKILL.md<br/>环境变量/路径解析优先级"]
```

图表来源
- [extract_ppt.py:11-16](file://llm-wiki/scripts/extract_ppt.py#L11-L16)
- [extract_ppt.py:83](file://llm-wiki/scripts/extract_ppt.py#L83)
- [spec.md:10-16](file://llm-wiki/references/spec.md#L10-L16)
- [SKILL.md:20-27](file://llm-wiki/SKILL.md#L20-L27)

章节来源
- [extract_ppt.py:11-16](file://llm-wiki/scripts/extract_ppt.py#L11-L16)
- [spec.md:10-16](file://llm-wiki/references/spec.md#L10-L16)
- [SKILL.md:20-27](file://llm-wiki/SKILL.md#L20-L27)

## 性能考量
- 并发与批量：当前实现逐张幻灯片顺序处理，未启用并发。对于大型 PPT，可考虑按幻灯片分块并行处理（需注意线程安全与资源竞争）
- I/O 优化：图片写入采用去重策略，减少重复 I/O；建议在高并发场景下引入轻量缓存或批量写入
- 内存占用：大图片加载到内存可能造成峰值内存上升，建议在提取图片时增加分块读取或流式处理
- 依赖安装：确保仅安装必要依赖（python-pptx），避免不必要的第三方包影响启动速度
- 日志与进度：已内置进度提示，建议在大规模任务中加入更细粒度的日志与断点续传能力

[本节为通用性能建议，不直接分析具体文件，故无章节来源]

## 故障排查指南
- 未安装依赖
  - 症状：提示未安装 python-pptx
  - 处理：安装依赖后重试
- 未设置 wiki 根路径
  - 症状：提示未指定 Wiki 根路径
  - 处理：设置 LLM_WIKI_ROOT 环境变量或使用 --wiki-root 指定
- 输入文件不存在或扩展名不符
  - 症状：提示文件不存在或扩展名警告
  - 处理：确认文件路径与扩展名为 .ppt/.pptx
- PPT 文件解析失败
  - 症状：提示无法解析 PPT 文件
  - 处理：检查文件完整性与版本兼容性；尝试用官方 PowerPoint 或在线工具转换后再试
- 图片提取异常
  - 症状：提示无法提取图片
  - 处理：检查图片形状类型与图像数据有效性；确认 assets 目录可写
- 输出路径权限问题
  - 症状：无法写入 Markdown 或图片
  - 处理：确认目标目录存在且具备写权限

章节来源
- [extract_ppt.py:84-87](file://llm-wiki/scripts/extract_ppt.py#L84-L87)
- [extract_ppt.py:55-57](file://llm-wiki/scripts/extract_ppt.py#L55-L57)
- [extract_ppt.py:89-95](file://llm-wiki/scripts/extract_ppt.py#L89-L95)
- [extract_ppt.py:100-102](file://llm-wiki/scripts/extract_ppt.py#L100-L102)
- [extract_ppt.py:141-142](file://llm-wiki/scripts/extract_ppt.py#L141-L142)

## 结论
extract_ppt.py 提供了简洁高效的 PPT/PPTX 内容提取能力，围绕“先提取、后摄取”的知识库工作流，实现了文本与图片的统一提取、去重存储与 Markdown 输出。相较 PDF 提取，其依赖更少、流程更直接，适合快速处理演示文稿类资料。结合知识库规范与 SKILL.md 的路径约定，可无缝融入 LLM-Wiki 的整体流程。

[本节为总结性内容，不直接分析具体文件，故无章节来源]

## 附录

### 命令行参数说明
- 必选参数
  - ppt_file：PPT/PPTX 文件路径
- 可选参数
  - --wiki-root：Wiki 根路径（优先级低于环境变量）
  - --output：输出 Markdown 文件路径（默认写入 raw/articles/{filename}.md）

章节来源
- [extract_ppt.py:19-42](file://llm-wiki/scripts/extract_ppt.py#L19-L42)

### 使用示例
- 基本用法：对单个 PPTX 文件进行提取
- 指定 wiki 根路径：通过 --wiki-root 或 LLM_WIKI_ROOT 环境变量
- 指定输出路径：通过 --output 指定 Markdown 输出文件

章节来源
- [extract_ppt.py:23-28](file://llm-wiki/scripts/extract_ppt.py#L23-L28)
- [SKILL.md:72-73](file://llm-wiki/SKILL.md#L72-L73)

### PPT 格式兼容性说明
- 支持 .ppt 与 .pptx
- 依赖 python-pptx，解析能力取决于库版本与文件结构
- 建议优先使用 .pptx，兼容性与稳定性更佳

章节来源
- [extract_ppt.py:93-94](file://llm-wiki/scripts/extract_ppt.py#L93-L94)
- [extract_ppt.py:83](file://llm-wiki/scripts/extract_ppt.py#L83)

### 与 PDF 提取的对比流程
```mermaid
flowchart TD
A["开始"] --> B["解析参数与路径"]
B --> C{"文件类型"}
C --> |PPT/PPTX| D["使用 python-pptx 解析"]
C --> |PDF| E["使用 pdfplumber 提取文本<br/>可选 PyMuPDF 提取图片"]
D --> F["遍历幻灯片 shapes 提取文本/图片"]
E --> G["逐页提取文本/图片"]
F --> H["去重存储到 raw/assets"]
G --> H
H --> I["生成 Markdown 写入 raw/articles"]
I --> J["输出去重报告"]
J --> K["结束"]
```

图表来源
- [extract_ppt.py:82-200](file://llm-wiki/scripts/extract_ppt.py#L82-L200)
- [extract_pdf.py:83-242](file://llm-wiki/scripts/extract_pdf.py#L83-L242)