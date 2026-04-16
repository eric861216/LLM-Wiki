# 操作工作流

## 目录
- 会话恢复
- Ingest 工作流
- Query 工作流
- Lint 工作流

## 会话恢复 (每次新会话必做)

1. 读取环境变量 `LLM_WIKI_ROOT` 确定 wiki 路径
2. 读取 SCHEMA.md 了解域定义和约定
3. 读取 wiki/index.md 了解当前内容全貌
4. 读取 wiki/log.md 尾部 20-30 行了解最近操作
5. 准备就绪，等待用户指令

## Ingest 工作流 (7 步)

**Step 1: 获取资料**
- 用户提供 URL、文件路径或直接粘贴内容
- 如果是 PPT: 运行 `scripts/extract_ppt.py` 提取
- 如果是 PDF: 运行 `scripts/extract_pdf.py` 提取
- 如果是网页: 阅读网页内容，识别关键视觉素材（架构图、数据图表、产品截图等），按下方「网页视觉素材处理」流程存档
- 提取脚本会自动更新 `raw/assets-manifest.json` 素材清单
- ⚠️ 影响文件: raw/{type}/{filename}, raw/assets-manifest.json

**网页视觉素材处理**:
1. 浏览网页，识别关键视觉素材（架构图、数据图表、产品截图、核心流程图）
2. 忽略装饰性图片（logo、广告、头像、装饰图标、背景图）
3. 对每个关键素材：下载图片数据 → SHA256 哈希去重 → 存入 `raw/assets/`
4. 更新 `raw/assets-manifest.json`，记录：`filename`、`path`、`source_file`（网页 URL 或标题）、`source_type: web`、`location`（网页中的位置描述）、`context_text`（图片附近文本前 200 字）
5. 在 Source 页面的「关键视觉素材」章节引用这些图片

**Step 2: 讨论要点 (可选)**
- 与用户确认需要强调的方向
- 可跳过，直接进入 Step 3

**Step 3: 创建资料摘要页**
- 在 wiki/sources/ 创建摘要页面
- 遵循 Source 页面模板
- 阅读 `raw/assets-manifest.json`，从中挑选与本资料相关的关键视觉素材（架构图、数据图表等），在页面底部添加「关键视觉素材」章节，附上图片引用和简短描述
- ⚠️ 影响文件: wiki/sources/{source-name}.md

**Step 4: 更新实体和概念页面**
- 识别资料中提及的实体和概念
- 新实体/概念: 创建新页面
- 已有实体/概念: 更新页面，添加新信息
- 标记新数据与旧主张的矛盾
- ⚠️ 影响文件: wiki/entities/*.md, wiki/concepts/*.md

**Step 5: 维护交叉引用**
- 在所有新建/更新的页面添加 [[wikilink]]
- 确保双向链接
- ⚠️ 影响文件: 所有被触及的页面

**Step 6: 更新导航文件**
- 更新 index.md: 添加新页面条目
- 更新 log.md: 追加本次 ingest 记录
- ⚠️ 影响文件: wiki/index.md, wiki/log.md

**Step 7: 后续检查**
- 运行 `scripts/check_links.py` 检查链接完整性
- 如有需要，更新综合分析页面
- ⚠️ 影响文件: wiki/synthesis/*.md (如需更新)

> 注意: 单次 Ingest 可能触及 10-15 个 wiki 页面。

## Query 工作流 (5 步)

**Step 1: 定位相关页面**
- 读取 index.md 定位
- 根据关键词搜索 wiki/ 下文件

**Step 2: 深入阅读**
- 读取相关页面
- 交叉验证多个来源

**Step 3: 综合生成答案**
- 可以是 Markdown 文本、对比表格、列表等
- 引用来源页面 [[source-name]]

**Step 4: 判断是否归档**
- 如果答案有普遍价值 → 归档
- 归档到 wiki/queries/ 或 wiki/synthesis/

**Step 5: 更新导航**
- 如归档了新页面，更新 index.md 和 log.md

## Lint 工作流 (10 项检查)

| # | 检查项 | 严重性 | 操作 |
|---|--------|--------|------|
| 1 | 断链检测 | ERROR | 运行 check_links.py，修复或标记 |
| 2 | 索引一致性 | ERROR | check_links.py --fix 自动修复 |
| 3 | 矛盾检测 | HIGH | 人工审查，在页面标记 ⚠️ 矛盾 |
| 4 | 过时主张 | HIGH | 标记或更新被新资料取代的内容 |
| 5 | 孤立页面 | WARN | 添加入站链接或合并到相关页面 |
| 6 | 缺失页面 | WARN | 为重要被引用但无页面的概念创建页面 |
| 7 | Frontmatter 完整性 | WARN | 补全缺失字段 |
| 8 | 标签审计 | INFO | 统一标签命名，清理无用标签 |
| 9 | 页面大小 | INFO | 超过 500 行的页面建议拆分 |
| 10 | Log 轮转 | INFO | log.md 超过 500 行时考虑归档旧条目 |
