---
name: llm-wiki
description: >
  基于 Karpathy LLM-Wiki 理念的个人知识管理系统。通过 LLM 增量构建和维护持久的
  Markdown 知识库，支持资料摄取(Ingest)、知识查询(Query)、一致性检查(Lint)三大操作。
  适用于：(1) 初始化新的知识库 wiki vault，(2) 摄取文章/论文/PPT/PDF等资料并生成
  结构化知识页面，(3) 查询已有知识并归档有价值的答案，(4) 检查知识库健康状态并修复
  断链/矛盾/孤立页面，(5) 任何涉及个人知识积累和管理的学习场景。
  当用户提到「学习」「知识库」「wiki」「摄取资料」「ingest」「知识管理」时触发。
---

# LLM-Wiki Skill

## 核心理念

- Obsidian = IDE, LLM = 程序员, Wiki = 代码库
- 与 RAG 的关键区别：持久积累 vs 每次重新发现
- 人做策划和指导，LLM 做总结和维护

## 环境与路径

**环境变量**: `LLM_WIKI_ROOT` 指向 wiki 根目录

**路径解析优先级**:
1. 环境变量 `LLM_WIKI_ROOT`
2. 脚本参数 `--wiki-root` 或 `--path`
3. 交互询问用户

**关键约束**: 所有目录由 `init_wiki.py` 预定义，**绝不新建目录**

## 会话恢复（每次新会话必做）

```
1. 读取 $LLM_WIKI_ROOT 确定路径
2. 读取 SCHEMA.md 了解域定义和约定
3. 读取 wiki/index.md 了解当前内容
4. 读取 wiki/log.md 尾部 20-30 行了解最近操作
5. 就绪
```

## 快速开始

**初始化新 wiki**:
```bash
scripts/init_wiki.py --name my-wiki --domain "AI技术研究"
```

**设置环境变量**:
```bash
export LLM_WIKI_ROOT=/path/to/my-wiki
```

**第一次 ingest 流程**:
1. 将资料放入 raw/ 目录
2. 执行 Ingest 工作流（见下文）
3. 运行 `check_links.py` 验证

## 三大操作

### Ingest（摄取资料）

7 步流程：

1. **获取资料** — 接收 URL、文件或文本，PPT/PDF 先运行提取脚本，网页按 LLM 筛选保存关键素材
2. **讨论要点** — 与用户确认强调方向（可选）
3. **创建资料摘要页** — 在 wiki/sources/ 创建 Source 页面
4. **更新实体/概念页** — 识别新实体/概念，创建或更新页面
5. **维护交叉引用** — 添加 [[wikilink]] 确保双向链接
6. **更新导航** — 更新 index.md 和 log.md
7. **后续检查** — 运行 check_links.py 检查链接

**PPT 资料**: 先运行 `scripts/extract_ppt.py <file.pptx>` 提取文本和图片
**PDF 资料**: 先运行 `scripts/extract_pdf.py <file.pdf>` 提取文本和图片
**网页资料**: 由 LLM 筛选关键视觉素材（架构图、图表、截图等），下载去重后存入 `raw/assets/`

> 提取脚本会自动生成/更新 `raw/assets-manifest.json` 素材清单，记录每个素材的来源文件、
> 位置（slide/page）和上下文文本，便于后续快速检索素材。

详细流程见 [references/workflows.md](references/workflows.md)

### Query（查询知识）

5 步流程：

1. **定位相关页面** — 读取 index.md，搜索 wiki/ 目录
2. **深入阅读** — 读取相关页面，交叉验证
3. **综合生成答案** — Markdown 文本、表格、列表，引用 [[source]]
4. **判断是否归档** — 有价值则归档到 wiki/queries/ 或 wiki/synthesis/
5. **更新导航** — 如归档新页面，更新 index.md 和 log.md

详细流程见 [references/workflows.md](references/workflows.md)

### Lint（健康检查）

10 项检查清单：

| # | 检查项 | 严重性 | 操作 |
|---|--------|--------|------|
| 1 | 断链检测 | ERROR | 运行 check_links.py |
| 2 | 索引一致性 | ERROR | check_links.py --fix |
| 3 | 矛盾检测 | HIGH | 人工审查，标记 ⚠️ |
| 4 | 过时主张 | HIGH | 标记或更新 |
| 5 | 孤立页面 | WARN | 添加入站链接 |
| 6 | 缺失页面 | WARN | 创建被引用页面 |
| 7 | Frontmatter 完整性 | WARN | 补全缺失字段 |
| 8 | 标签审计 | INFO | 统一标签命名 |
| 9 | 页面大小 | INFO | 超过 500 行拆分 |
| 10 | Log 轮转 | INFO | 超过 500 行归档 |

详细流程见 [references/workflows.md](references/workflows.md)

## 脚本参考

| 脚本 | 用途 | 核心参数 |
|------|------|----------|
| `scripts/init_wiki.py` | 初始化 wiki vault | `--name`, `--domain`, `--path`, `--no-obsidian` |
| `scripts/extract_ppt.py` | PPT 提取（文本+图片去重） | `<ppt_file>`, `--wiki-root`, `--output` |
| `scripts/extract_pdf.py` | PDF 提取（文本+图片去重） | `<pdf_file>`, `--wiki-root`, `--output` |
| `scripts/check_links.py` | 断链检测与修复 | `--wiki-root`, `--fix` |

> 提取脚本运行后会在 `raw/assets-manifest.json` 中记录每个素材的元数据（来源文件、位置、上下文文本），
> 可通过读取此文件按关键词检索素材。网页素材由 LLM 在 Ingest Step 1 中筛选存档，元数据格式与脚本输出一致。

## 关键约束

⚠️ **绝不新建目录** — 所有目录由 init_wiki.py 预定义

⚠️ **绝不修改 raw/** — 原始资料不可变，LLM 只读

⚠️ **每次 Ingest 必须更新 index.md 和 log.md**

⚠️ **新建/更新页面必须添加 [[wikilink]] 交叉引用**

⚠️ **使用 kebab-case 文件命名**（例: deep-learning.md）

## 页面规范速查

**6 种页面类型**：

| 类型 | 目录 | 定义 |
|------|------|------|
| source | wiki/sources/ | 资料摘要和索引 |
| entity | wiki/entities/ | 具名实体（人物、组织、产品等） |
| concept | wiki/concepts/ | 抽象概念（理论、方法、术语） |
| comparison | wiki/comparisons/ | 对比分析 |
| query | wiki/queries/ | 归档的查询结果 |
| synthesis | wiki/synthesis/ | 跨多资料的综合分析 |

**Frontmatter 必需字段**:
```yaml
---
type: source | entity | concept | comparison | synthesis | query
created: YYYY-MM-DD
updated: YYYY-MM-DD
tags: []
sources: []
---
```

详细规范见 [references/spec.md](references/spec.md)

Schema 模板见 [references/schema-template.md](references/schema-template.md)
