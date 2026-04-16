# PPT提取脚本 (extract_ppt.py) 使用文档

<cite>
**本文档中引用的文件**
- [extract_ppt.py](file://llm-wiki/scripts/extract_ppt.py)
- [extract_pdf.py](file://llm-wiki/scripts/extract_pdf.py)
- [check_links.py](file://llm-wiki/scripts/check_links.py)
- [init_wiki.py](file://llm-wiki/scripts/init_wiki.py)
- [schema-template.md](file://llm-wiki/references/schema-template.md)
- [spec.md](file://llm-wiki/references/spec.md)
- [SKILL.md](file://llm-wiki/SKILL.md)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构概览](#架构概览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介

extract_ppt.py 是一个专门用于从 Microsoft PowerPoint 演示文稿（PPT 和 PPTX 格式）中提取内容的 Python 脚本。该脚本能够解析演示文稿的文本内容、图片和视频，并将其转换为结构化的 Markdown 格式，同时实现智能去重和资源管理。

该工具是 LLM-Wiki 系统的重要组成部分，遵循三层架构设计原则，确保原始资料的不可变性和知识库的长期可持续发展。

## 项目结构

LLM-Wiki 项目采用清晰的三层架构设计，extract_ppt.py 作为资料摄取层的核心组件：

```mermaid
graph TB
subgraph "LLM-Wiki 项目结构"
subgraph "llm-wiki/"
subgraph "scripts/"
EPPT[extract_ppt.py]
EPDF[extract_pdf.py]
CL[check_links.py]
INIT[init_wiki.py]
end
subgraph "references/"
ST[schema-template.md]
SPEC[spec.md]
end
subgraph "assets/"
SKILL[SKILL.md]
end
end
subgraph "output/"
TODO[skill-creation.todo.md]
end
end
```

**图表来源**
- [extract_ppt.py:1-219](file://llm-wiki/scripts/extract_ppt.py#L1-L219)
- [extract_pdf.py:1-261](file://llm-wiki/scripts/extract_pdf.py#L1-L261)
- [check_links.py:1-360](file://llm-wiki/scripts/check_links.py#L1-L360)
- [init_wiki.py:1-280](file://llm-wiki/scripts/init_wiki.py#L1-L280)

**章节来源**
- [extract_ppt.py:1-10](file://llm-wiki/scripts/extract_ppt.py#L1-L10)
- [SKILL.md:1-156](file://llm-wiki/SKILL.md#L1-L156)

## 核心组件

### 主要功能特性

extract_ppt.py 提供以下核心功能：

1. **多格式支持**：兼容 PPT 和 PPTX 两种 PowerPoint 格式
2. **内容提取**：自动提取幻灯片中的文本内容和图片
3. **智能去重**：基于 SHA256 哈希的资源去重机制
4. **Markdown 生成**：将提取内容转换为结构化的 Markdown 格式
5. **资源管理**：自动管理图片等二进制资源的存储和引用

### 命令行接口

脚本提供简洁而强大的命令行接口：

```mermaid
flowchart TD
Start([启动脚本]) --> ParseArgs[解析命令行参数]
ParseArgs --> ValidateFile[验证输入文件]
ValidateFile --> CheckDeps[检查依赖]
CheckDeps --> ExtractContent[提取内容]
ExtractContent --> ProcessText[处理文本内容]
ExtractContent --> ProcessImages[处理图片资源]
ProcessText --> GenerateMD[生成Markdown]
ProcessImages --> GenerateMD
GenerateMD --> SaveOutput[保存输出文件]
SaveOutput --> ShowReport[显示去重报告]
ShowReport --> End([完成])
```

**图表来源**
- [extract_ppt.py:19-42](file://llm-wiki/scripts/extract_ppt.py#L19-L42)
- [extract_ppt.py:80-200](file://llm-wiki/scripts/extract_ppt.py#L80-L200)

**章节来源**
- [extract_ppt.py:19-42](file://llm-wiki/scripts/extract_ppt.py#L19-L42)
- [extract_ppt.py:202-219](file://llm-wiki/scripts/extract_ppt.py#L202-L219)

## 架构概览

### 系统架构设计

```mermaid
graph TB
subgraph "用户界面层"
CLI[命令行界面]
end
subgraph "业务逻辑层"
Parser[参数解析器]
Extractor[内容提取器]
Generator[Markdown生成器]
Manager[资源管理器]
end
subgraph "数据访问层"
FS[文件系统]
Assets[资源存储]
Output[输出文件]
end
subgraph "外部依赖"
PPTX[python-pptx库]
Hash[SHA256哈希]
end
CLI --> Parser
Parser --> Extractor
Extractor --> Generator
Generator --> Manager
Manager --> FS
FS --> Assets
FS --> Output
Extractor --> PPTX
Manager --> Hash
```

**图表来源**
- [extract_ppt.py:80-200](file://llm-wiki/scripts/extract_ppt.py#L80-L200)
- [extract_ppt.py:65-78](file://llm-wiki/scripts/extract_ppt.py#L65-L78)

### 数据流架构

```mermaid
sequenceDiagram
participant U as 用户
participant S as 脚本
participant P as PPTX解析器
participant H as 哈希处理器
participant F as 文件系统
U->>S : 运行脚本
S->>S : 解析参数
S->>F : 检查输入文件
S->>P : 加载PPTX文件
P-->>S : 返回幻灯片集合
loop 遍历每张幻灯片
S->>P : 获取幻灯片内容
P-->>S : 返回形状和文本
S->>H : 计算图片哈希
H-->>S : 返回哈希值
S->>F : 保存图片资源
F-->>S : 确认保存
end
S->>S : 生成Markdown内容
S->>F : 保存输出文件
F-->>S : 确认保存
S-->>U : 显示处理报告
```

**图表来源**
- [extract_ppt.py:80-200](file://llm-wiki/scripts/extract_ppt.py#L80-L200)
- [extract_ppt.py:115-148](file://llm-wiki/scripts/extract_ppt.py#L115-L148)

## 详细组件分析

### 参数解析组件

参数解析器负责处理用户输入的各种参数，提供灵活的配置选项：

```mermaid
classDiagram
class ArgumentParser {
+parse_args() Arguments
+add_argument() void
+description : string
+epilog : string
}
class Arguments {
+ppt_file : string
+wiki_root : string
+output : string
}
class WikiRootResolver {
+get_wiki_root(args) Path
+resolve_env() Path
+resolve_arg() Path
}
ArgumentParser --> Arguments : creates
WikiRootResolver --> Path : returns
```

**图表来源**
- [extract_ppt.py:19-42](file://llm-wiki/scripts/extract_ppt.py#L19-L42)
- [extract_ppt.py:45-58](file://llm-wiki/scripts/extract_ppt.py#L45-L58)

#### 参数说明

| 参数 | 类型 | 必需 | 默认值 | 描述 |
|------|------|------|--------|------|
| `ppt_file` | 位置参数 | 是 | 无 | PPT/PPTX 文件路径 |
| `--wiki-root` | 可选参数 | 否 | 环境变量 `LLM_WIKI_ROOT` | Wiki 根路径 |
| `--output` | 可选参数 | 否 | `raw/articles/{filename}.md` | 输出 Markdown 文件路径 |

**章节来源**
- [extract_ppt.py:19-42](file://llm-wiki/scripts/extract_ppt.py#L19-L42)

### 内容提取组件

内容提取器是脚本的核心功能模块，负责解析 PPTX 文件并提取所需内容：

```mermaid
flowchart TD
LoadFile[加载PPTX文件] --> ParseSlides[解析幻灯片]
ParseSlides --> IterateShapes[遍历形状]
IterateShapes --> CheckText{检查文本}
CheckText --> |有文本| ExtractText[提取文本]
CheckText --> |无文本| CheckImage{检查图片}
ExtractText --> CheckImage
CheckImage --> |图片| ExtractImage[提取图片]
CheckImage --> |非图片| NextShape[下一个形状]
ExtractImage --> ComputeHash[计算哈希]
ComputeHash --> CheckDuplicate{检查重复}
CheckDuplicate --> |新文件| SaveNew[保存新文件]
CheckDuplicate --> |重复| SkipDuplicate[跳过重复]
SaveNew --> NextSlide[下一个幻灯片]
SkipDuplicate --> NextSlide
NextShape --> NextSlide
NextSlide --> Done[完成处理]
```

**图表来源**
- [extract_ppt.py:115-148](file://llm-wiki/scripts/extract_ppt.py#L115-L148)
- [extract_ppt.py:122-142](file://llm-wiki/scripts/extract_ppt.py#L122-L142)

#### 内容提取算法

脚本实现了以下内容提取策略：

1. **文本提取**：遍历所有形状，提取具有文本属性且非空的文本内容
2. **图片提取**：识别图片形状类型（MSO_SHAPE_TYPE.PICTURE），提取二进制数据
3. **资源管理**：使用 SHA256 哈希进行去重，避免重复存储相同资源

**章节来源**
- [extract_ppt.py:115-148](file://llm-wiki/scripts/extract_ppt.py#L115-L148)

### 资源管理组件

资源管理器负责处理图片等二进制资源的存储和去重：

```mermaid
classDiagram
class ResourceManager {
+compute_sha256(data) string
+save_asset(data, ext, assets_dir, hash_val) tuple
-generate_filename(hash_val, ext) string
-check_existing(filepath) boolean
}
class AssetStorage {
+assets_dir : Path
+mkdir(parents, exist_ok) void
+write_bytes(data) void
+stat() StatResult
}
class DuplicateTracker {
+new_assets : list
+dup_assets : list
+count_new() int
+count_dup() int
}
ResourceManager --> AssetStorage : manages
ResourceManager --> DuplicateTracker : tracks
```

**图表来源**
- [extract_ppt.py:60-78](file://llm-wiki/scripts/extract_ppt.py#L60-L78)
- [extract_ppt.py:65-78](file://llm-wiki/scripts/extract_ppt.py#L65-L78)

#### 去重机制

资源去重采用以下策略：

1. **哈希计算**：对每个图片资源计算 SHA256 哈希值
2. **文件命名**：使用哈希值的前12位作为文件名前缀
3. **重复检测**：检查目标文件是否存在，避免重复写入
4. **统计报告**：提供新增文件数量和重复跳过数量的统计

**章节来源**
- [extract_ppt.py:60-78](file://llm-wiki/scripts/extract_ppt.py#L60-L78)

### Markdown 生成组件

Markdown 生成器负责将提取的内容转换为结构化的 Markdown 格式：

```mermaid
sequenceDiagram
participant E as 提取器
participant G as 生成器
participant M as Markdown内容
participant O as 输出文件
E->>G : 提供幻灯片内容
G->>M : 生成Frontmatter
G->>M : 添加标题和元数据
loop 遍历每张幻灯片
G->>M : 添加Slide标题
G->>M : 添加文本内容
G->>M : 添加图片引用
end
G->>O : 保存Markdown文件
O-->>G : 确认保存
```

**图表来源**
- [extract_ppt.py:151-178](file://llm-wiki/scripts/extract_ppt.py#L151-L178)

#### Markdown 格式规范

生成的 Markdown 文件包含以下结构：

1. **Frontmatter**：包含类型、源文件、提取日期、幻灯片数量等元数据
2. **标题**：使用 PPTX 文件名作为主标题
3. **内容结构**：按幻灯片分段，每段包含文本内容和图片引用

**章节来源**
- [extract_ppt.py:151-178](file://llm-wiki/scripts/extract_ppt.py#L151-L178)

## 依赖关系分析

### 外部依赖

extract_ppt.py 依赖以下外部库：

```mermaid
graph LR
subgraph "Python标准库"
ARG[argparse]
HASH[hashlib]
OS[os]
SYS[sys]
DATETIME[datetime]
PATH[pathlib]
end
subgraph "第三方库"
PPTX[python-pptx]
end
subgraph "内部依赖"
UTILS[通用工具函数]
CONFIG[配置管理]
end
EXTRACT[extract_ppt.py] --> ARG
EXTRACT --> HASH
EXTRACT --> OS
EXTRACT --> SYS
EXTRACT --> DATETIME
EXTRACT --> PATH
EXTRACT --> PPTX
EXTRACT --> UTILS
EXTRACT --> CONFIG
```

**图表来源**
- [extract_ppt.py:11-16](file://llm-wiki/scripts/extract_ppt.py#L11-L16)
- [extract_ppt.py:82-87](file://llm-wiki/scripts/extract_ppt.py#L82-L87)

### 内部依赖关系

```mermaid
graph TB
subgraph "核心模块"
MAIN[main函数]
ARGS[参数解析]
ROOT[根路径解析]
EXTRACT[内容提取]
end
subgraph "辅助模块"
HASH[哈希计算]
SAVE[资源保存]
REPORT[报告生成]
end
subgraph "工具模块"
PATH[路径处理]
TIME[时间处理]
end
MAIN --> ARGS
MAIN --> ROOT
MAIN --> EXTRACT
EXTRACT --> HASH
EXTRACT --> SAVE
EXTRACT --> REPORT
ARGS --> PATH
ROOT --> PATH
ROOT --> TIME
```

**图表来源**
- [extract_ppt.py:202-219](file://llm-wiki/scripts/extract_ppt.py#L202-L219)
- [extract_ppt.py:45-58](file://llm-wiki/scripts/extract_ppt.py#L45-L58)

**章节来源**
- [extract_ppt.py:11-16](file://llm-wiki/scripts/extract_ppt.py#L11-L16)
- [extract_ppt.py:82-87](file://llm-wiki/scripts/extract_ppt.py#L82-L87)

## 性能考虑

### 处理大型演示文稿的策略

对于大型 PPTX 文件，建议采用以下优化策略：

1. **内存管理**：脚本采用逐张幻灯片处理的方式，避免一次性加载整个文件
2. **异步处理**：对于多个文件，可以考虑并行处理以提高效率
3. **资源限制**：合理设置系统内存限制，避免处理超大文件时的内存溢出

### 复杂动画的处理

脚本专注于内容提取而非动画渲染：

1. **动画忽略**：脚本不会提取或处理 PowerPoint 动画效果
2. **静态内容**：仅提取最终呈现的静态文本和图片内容
3. **格式保持**：通过 Markdown 格式保持内容的结构化表示

### 并发处理建议

```mermaid
flowchart TD
Start([开始批量处理]) --> CheckSize{检查文件大小}
CheckSize --> |小于10MB| SingleThread[单线程处理]
CheckSize --> |10-50MB| ModerateThread[适度并发]
CheckSize --> |大于50MB| ParallelProcess[并行处理]
SingleThread --> ProcessSingle[处理单个文件]
ModerateThread --> ProcessBatch[批处理]
ParallelProcess --> ProcessParallel[并行处理]
ProcessSingle --> MemoryCheck[内存使用检查]
ProcessBatch --> MemoryCheck
ProcessParallel --> MemoryCheck
MemoryCheck --> Optimize[优化内存使用]
Optimize --> End([完成])
```

## 故障排除指南

### 常见问题及解决方案

#### 依赖库缺失

**问题**：运行时提示缺少 python-pptx 库

**解决方案**：
```bash
pip install python-pptx
```

**章节来源**
- [extract_ppt.py:84-87](file://llm-wiki/scripts/extract_ppt.py#L84-L87)

#### 文件路径错误

**问题**：提示文件不存在或路径错误

**解决方案**：
1. 确认文件路径正确
2. 检查文件权限
3. 验证文件格式（.ppt 或 .pptx）

**章节来源**
- [extract_ppt.py:89-94](file://llm-wiki/scripts/extract_ppt.py#L89-L94)

#### Wiki 根路径未设置

**问题**：提示未指定 Wiki 根路径

**解决方案**：
```bash
export LLM_WIKI_ROOT=/path/to/your/wiki
```

**章节来源**
- [extract_ppt.py:55-57](file://llm-wiki/scripts/extract_ppt.py#L55-L57)

### 性能问题诊断

#### 处理速度慢

可能原因和解决方案：

1. **文件过大**：考虑分批处理或增加系统内存
2. **网络存储**：将文件复制到本地磁盘再处理
3. **资源过多**：检查幻灯片中的图片数量和大小

#### 内存不足

**解决方案**：
1. 分批处理大型文件
2. 清理临时文件
3. 增加系统虚拟内存

### 资源管理问题

#### 重复资源过多

**现象**：去重报告中重复跳过数量较多

**原因分析**：
1. 相同图片在不同幻灯片中重复出现
2. 图片经过不同的压缩或格式转换
3. 版权水印导致哈希值不同

**解决方案**：
1. 检查图片是否为同一内容的不同版本
2. 考虑使用更高级的图像相似度检测
3. 手动清理重复资源

## 结论

extract_ppt.py 脚本为 LLM-Wiki 系统提供了强大而可靠的 PPTX 文件处理能力。通过智能的内容提取、高效的资源去重和标准化的 Markdown 生成，该工具有效地支持了知识库的自动化构建和维护。

脚本的设计充分考虑了实用性、可维护性和扩展性，为后续的功能增强和性能优化奠定了良好的基础。配合 LLM-Wiki 生态系统的其他组件，extract_ppt.py 成为了个人知识管理和 AI 辅助学习的重要工具。

## 附录

### 使用示例

#### 基本使用

```bash
# 提取单个 PPTX 文件
python scripts/extract_ppt.py presentation.pptx

# 指定 Wiki 根路径
python scripts/extract_ppt.py slides.pptx --wiki-root ~/my-wiki

# 指定输出文件路径
python scripts/extract_ppt.py deck.pptx --output ~/my-wiki/raw/articles/custom.md
```

#### 批量处理

```bash
# 批量处理多个文件
for file in *.ppt*; do
    python scripts/extract_ppt.py "$file"
done
```

### 高级配置

#### 环境变量设置

```bash
# 设置 Wiki 根路径
export LLM_WIKI_ROOT=/path/to/your/wiki

# 验证设置
echo $LLM_WIKI_ROOT
```

#### 输出格式定制

脚本生成的 Markdown 文件遵循 LLM-Wiki 规范，包含标准的 Frontmatter 和内容结构，便于后续的 AI 处理和知识库集成。

**章节来源**
- [extract_ppt.py:23-28](file://llm-wiki/scripts/extract_ppt.py#L23-L28)
- [SKILL.md:72-73](file://llm-wiki/SKILL.md#L72-L73)