# PDF资料提取

<cite>
**本文引用的文件**
- [extract_pdf.py](file://llm-wiki/scripts/extract_pdf.py)
- [SKILL.md](file://llm-wiki/SKILL.md)
- [spec.md](file://llm-wiki/references/spec.md)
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
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件面向“PDF资料提取”功能，围绕 extract_pdf.py 脚本展开，系统性说明其核心能力与工作流程，包括：
- PDF 文本提取与图片提取
- 基于 SHA256 的去重存储机制
- 从文件解析到结构化 Markdown 生成的完整流程
- 命令行参数、使用示例与故障排除
- 性能优化建议与批量处理最佳实践

该脚本是 LLM-Wiki 生态的一部分，遵循统一的三层架构与页面规范，确保提取产物可被后续摄取、查询与健康检查流程复用。

## 项目结构
与 PDF 提取相关的目录与文件如下：
- scripts/extract_pdf.py：PDF 资料提取主程序
- scripts/init_wiki.py：初始化 Wiki Vault，定义 raw/ 与 wiki/ 的目录结构
- scripts/check_links.py：断链检测与修复，保障提取产物的链接一致性
- references/spec.md：三层架构与页面规范
- references/workflows.md：摄取、查询、健康检查工作流
- SKILL.md：技能说明与使用指引

```mermaid
graph TB
subgraph "脚本层"
EP["extract_pdf.py"]
IW["init_wiki.py"]
CL["check_links.py"]
end
subgraph "参考规范"
SPEC["spec.md"]
WF["workflows.md"]
SK["SKILL.md"]
end
subgraph "目录结构"
RAW["raw/"]
ARTICLES["raw/articles/"]
ASSETS["raw/assets/"]
WIKI["wiki/"]
SOURCES["wiki/sources/"]
end
EP --> RAW
EP --> ASSETS
EP --> ARTICLES
IW --> RAW
IW --> WIKI
CL --> WIKI
SPEC --> WIKI
WF --> EP
WF --> CL
SK --> EP
```

图表来源
- [extract_pdf.py:157-242](file://llm-wiki/scripts/extract_pdf.py#L157-L242)
- [init_wiki.py:195-207](file://llm-wiki/scripts/init_wiki.py#L195-L207)
- [spec.md:10-24](file://llm-wiki/references/spec.md#L10-L24)
- [workflows.md:17-56](file://llm-wiki/references/workflows.md#L17-L56)

章节来源
- [extract_pdf.py:1-261](file://llm-wiki/scripts/extract_pdf.py#L1-L261)
- [init_wiki.py:1-280](file://llm-wiki/scripts/init_wiki.py#L1-L280)
- [spec.md:1-135](file://llm-wiki/references/spec.md#L1-L135)
- [workflows.md:1-94](file://llm-wiki/references/workflows.md#L1-L94)
- [SKILL.md:1-156](file://llm-wiki/SKILL.md#L1-L156)

## 核心组件
- 命令行参数解析与路径解析
  - 解析 pdf_file、--wiki-root、--output
  - 通过环境变量 LLM_WIKI_ROOT 或参数确定 Wiki 根路径
- PDF 文本提取
  - 使用 pdfplumber 打开 PDF 并逐页提取文本
- PDF 图片提取（可选）
  - 使用 PyMuPDF（fitz）提取图片，按页聚合
- 去重存储
  - 计算二进制数据 SHA256 前缀作为文件名，避免重复写入
- Markdown 生成与落盘
  - 生成带 Frontmatter 的 Markdown，按页插入文本与图片引用
- 去重统计与空间节省估算
  - 统计新增与重复资源数量，并估算节省空间

章节来源
- [extract_pdf.py:22-45](file://llm-wiki/scripts/extract_pdf.py#L22-L45)
- [extract_pdf.py:48-61](file://llm-wiki/scripts/extract_pdf.py#L48-L61)
- [extract_pdf.py:63-81](file://llm-wiki/scripts/extract_pdf.py#L63-L81)
- [extract_pdf.py:83-102](file://llm-wiki/scripts/extract_pdf.py#L83-L102)
- [extract_pdf.py:105-154](file://llm-wiki/scripts/extract_pdf.py#L105-L154)
- [extract_pdf.py:157-242](file://llm-wiki/scripts/extract_pdf.py#L157-L242)

## 架构概览
PDF 提取的整体流程如下：
- 输入：PDF 文件路径
- 处理：解析 PDF → 文本提取 → 图片提取（可选）→ 去重存储 → 生成 Markdown
- 输出：raw/articles/ 下的 Markdown 文件；raw/assets/ 下的去重资源文件

```mermaid
sequenceDiagram
participant CLI as "命令行"
participant EP as "extract_pdf.py"
participant FS as "文件系统"
participant PL as "pdfplumber"
participant PM as "PyMuPDF(fitz)"
CLI->>EP : 传入 pdf_file, --wiki-root, --output
EP->>EP : 解析参数与 wiki 根路径
EP->>FS : 创建 raw/assets 目录
EP->>PL : 打开 PDF 并遍历页面
PL-->>EP : 返回每页文本
EP->>PM : 可选：打开 PDF 并提取图片
PM-->>EP : 返回图片字节与扩展名
EP->>EP : 计算 SHA256 前缀并去重存储
EP->>FS : 写入 Markdown 到 raw/articles/
EP-->>CLI : 输出去重报告与保存路径
```

图表来源
- [extract_pdf.py:157-242](file://llm-wiki/scripts/extract_pdf.py#L157-L242)
- [extract_pdf.py:83-102](file://llm-wiki/scripts/extract_pdf.py#L83-L102)
- [extract_pdf.py:105-154](file://llm-wiki/scripts/extract_pdf.py#L105-L154)

## 详细组件分析

### 命令行参数与路径解析
- 参数
  - pdf_file：必填，PDF 文件路径
  - --wiki-root：可选，覆盖环境变量 LLM_WIKI_ROOT
  - --output：可选，输出 Markdown 路径，默认位于 raw/articles/
- 路径解析优先级
  - 环境变量 LLM_WIKI_ROOT > 参数 --wiki-root > 交互提示（脚本内未实现交互）

章节来源
- [extract_pdf.py:22-45](file://llm-wiki/scripts/extract_pdf.py#L22-L45)
- [extract_pdf.py:48-61](file://llm-wiki/scripts/extract_pdf.py#L48-L61)

### PDF 文本提取（pdfplumber）
- 依赖加载
  - 动态导入 pdfplumber，未安装时报错并提示安装
- 处理逻辑
  - 打开 PDF，遍历每一页，调用提取接口得到文本
  - 将每页文本存入列表，返回文本列表与页数

章节来源
- [extract_pdf.py:83-102](file://llm-wiki/scripts/extract_pdf.py#L83-L102)

### PDF 图片提取（PyMuPDF，可选）
- 依赖加载
  - 动态导入 fitz（PyMuPDF），未安装时打印警告并跳过图片提取
- 处理逻辑
  - 打开 PDF 文档，遍历每一页，获取页面图片列表
  - 对每个图片：提取图像字节与扩展名，计算 SHA256 前缀，去重存储
  - 记录每页对应的图片文件名，返回页码→图片名映射及新增/重复统计

章节来源
- [extract_pdf.py:105-154](file://llm-wiki/scripts/extract_pdf.py#L105-L154)

### 去重存储机制（SHA256 哈希）
- 哈希计算
  - 对图片二进制数据计算 SHA256，取前缀作为文件名前半段
- 命名规则
  - 文件名为 “sha256前缀.扩展名”
- 去重策略
  - 若目标文件已存在，则视为重复，不重复写入
  - 返回“是否新文件”的布尔值，便于统计新增与重复

```mermaid
flowchart TD
Start(["开始"]) --> Hash["计算二进制数据 SHA256 前缀"]
Hash --> BuildName["拼接文件名: sha256前缀 + '.' + 扩展名"]
BuildName --> Exists{"文件是否存在?"}
Exists --> |是| ReturnDup["返回 (文件名, False)"]
Exists --> |否| Write["写入文件字节"]
Write --> ReturnNew["返回 (文件名, True)"]
ReturnDup --> End(["结束"])
ReturnNew --> End
```

图表来源
- [extract_pdf.py:63-81](file://llm-wiki/scripts/extract_pdf.py#L63-L81)

章节来源
- [extract_pdf.py:63-81](file://llm-wiki/scripts/extract_pdf.py#L63-L81)

### Markdown 生成与落盘
- Frontmatter 字段
  - type: raw
  - source_file: 原始 PDF 文件名
  - extracted: 提取日期
  - pages: 页数
- 内容结构
  - 标题：PDF 基础名
  - 每页一个二级标题，先写入文本，再写入该页图片（若有）
  - 图片以相对路径 ../assets/{文件名} 引用
- 输出路径
  - 默认 raw/articles/{pdf文件名}.md，可通过 --output 覆盖

章节来源
- [extract_pdf.py:157-242](file://llm-wiki/scripts/extract_pdf.py#L157-L242)

### 依赖库作用与使用方法
- pdfplumber
  - 作用：从 PDF 中提取纯文本，按页返回
  - 使用：动态导入，打开 PDF 后遍历页面提取文本
- PyMuPDF（fitz）
  - 作用：提取 PDF 中的图片资源，返回字节与扩展名
  - 使用：打开 PDF 文档，遍历页面，获取图片列表，逐个提取并去重存储

章节来源
- [extract_pdf.py:83-102](file://llm-wiki/scripts/extract_pdf.py#L83-L102)
- [extract_pdf.py:105-154](file://llm-wiki/scripts/extract_pdf.py#L105-L154)

### 与 Wiki 架构与工作流的衔接
- 目录约定
  - raw/assets：存放去重后的图片等二进制资源
  - raw/articles：存放结构化的 Markdown
- 工作流衔接
  - 摄取阶段：先运行 extract_pdf.py，再进行资料摘要、实体/概念更新、交叉引用与导航更新
  - 健康检查：运行 check_links.py 确保链接有效

章节来源
- [spec.md:10-24](file://llm-wiki/references/spec.md#L10-L24)
- [workflows.md:17-56](file://llm-wiki/references/workflows.md#L17-L56)
- [SKILL.md:72-73](file://llm-wiki/SKILL.md#L72-L73)

## 依赖分析
- 内部依赖
  - extract_pdf.py 依赖 Python 标准库（os、sys、pathlib、argparse、hashlib、datetime）
  - 通过动态导入 pdfplumber 与 PyMuPDF，降低硬依赖风险
- 外部依赖
  - pdfplumber：用于文本提取
  - PyMuPDF：用于图片提取（可选）
- 目录与文件依赖
  - 读取 PDF 文件
  - 写入 raw/assets 与 raw/articles

```mermaid
graph LR
EP["extract_pdf.py"] --> OS["os/pathlib/sys"]
EP --> ARG["argparse/hashlib/datetime"]
EP --> PL["pdfplumber(动态)"]
EP --> PM["PyMuPDF(fitz, 动态)"]
EP --> FS["文件系统(raw/assets, raw/articles)"]
```

图表来源
- [extract_pdf.py:14-19](file://llm-wiki/scripts/extract_pdf.py#L14-L19)
- [extract_pdf.py:83-102](file://llm-wiki/scripts/extract_pdf.py#L83-L102)
- [extract_pdf.py:105-154](file://llm-wiki/scripts/extract_pdf.py#L105-L154)

章节来源
- [extract_pdf.py:14-19](file://llm-wiki/scripts/extract_pdf.py#L14-L19)

## 性能考量
- 图片提取的性能瓶颈
  - PyMuPDF 提取图片涉及 IO 与解码，建议：
    - 仅在需要图片时启用，避免不必要的 CPU/IO 开销
    - 对大文件可考虑分批处理或限制页数范围（在调用前预处理）
- 去重存储的性能
  - SHA256 计算与文件系统访问为 O(n) 级别，通常可忽略
  - 建议使用 SSD 以提升写入速度
- 文本提取的性能
  - pdfplumber 逐页提取文本，对超长 PDF 建议：
    - 分批处理（例如按章节或页区间）
    - 预估内存占用，避免一次性加载过多页
- 批量处理最佳实践
  - 批量脚本中串行或并行处理多个 PDF，注意：
    - 控制并发度，避免磁盘与 CPU 抖动
    - 统一输出到同一目录，便于后续健康检查
  - 建议在批量处理前：
    - 预先创建 raw/assets 与 raw/articles 目录
    - 清理历史日志，减少干扰

[本节为通用性能建议，不直接分析具体文件，故无章节来源]

## 故障排除指南
- 未安装 pdfplumber
  - 现象：运行时报错并提示安装
  - 处理：pip 安装 pdfplumber 后重试
- 未安装 PyMuPDF（图片提取）
  - 现象：打印警告并跳过图片提取
  - 处理：如需图片提取，pip 安装 PyMuPDF 后重试
- 未指定 Wiki 根路径
  - 现象：提示错误并退出
  - 处理：设置 LLM_WIKI_ROOT 环境变量或使用 --wiki-root 参数
- 文件不存在或扩展名非 .pdf
  - 现象：提示错误或警告并退出/继续
  - 处理：确认文件路径与扩展名
- 图片提取失败
  - 现象：打印失败信息并跳过该图片
  - 处理：检查 PDF 是否损坏或图片资源异常
- 健康检查发现问题
  - 现象：check_links.py 报告断链/索引不一致
  - 处理：按报告修复，必要时使用 --fix 自动修复索引条目

章节来源
- [extract_pdf.py:83-102](file://llm-wiki/scripts/extract_pdf.py#L83-L102)
- [extract_pdf.py:105-154](file://llm-wiki/scripts/extract_pdf.py#L105-L154)
- [extract_pdf.py:48-61](file://llm-wiki/scripts/extract_pdf.py#L48-L61)
- [extract_pdf.py:157-165](file://llm-wiki/scripts/extract_pdf.py#L157-L165)
- [check_links.py:137-346](file://llm-wiki/scripts/check_links.py#L137-L346)

## 结论
extract_pdf.py 提供了从 PDF 中提取文本与图片、基于 SHA256 去重存储、并生成结构化 Markdown 的完整能力。其设计遵循 LLM-Wiki 的三层架构与工作流，确保提取产物可被后续摄取与健康检查流程无缝衔接。通过合理使用命令行参数、按需启用图片提取、以及采用批量处理最佳实践，可在保证质量的同时提升整体效率。

[本节为总结性内容，不直接分析具体文件，故无章节来源]

## 附录

### 命令行参数说明
- 必选参数
  - pdf_file：PDF 文件路径
- 可选参数
  - --wiki-root：Wiki 根路径（优先级低于环境变量 LLM_WIKI_ROOT）
  - --output：输出 Markdown 文件路径（默认位于 raw/articles/）

章节来源
- [extract_pdf.py:22-45](file://llm-wiki/scripts/extract_pdf.py#L22-L45)

### 使用示例
- 基本用法
  - 在已初始化的 Wiki 根目录下运行，自动解析 LLM_WIKI_ROOT
- 指定 Wiki 根路径
  - 通过 --wiki-root 显式指定
- 指定输出路径
  - 通过 --output 指定 Markdown 输出路径

章节来源
- [extract_pdf.py:26-31](file://llm-wiki/scripts/extract_pdf.py#L26-L31)
- [SKILL.md:48-51](file://llm-wiki/SKILL.md#L48-L51)

### 与 Wiki 架构的关系
- raw/assets：存放去重后的图片等二进制资源
- raw/articles：存放结构化 Markdown
- wiki/：后续摄取与维护的目标目录

章节来源
- [spec.md:10-24](file://llm-wiki/references/spec.md#L10-L24)