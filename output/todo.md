# 待办任务

## 进行中

## 待处理

### 📌 优化 index.md 加载策略（低优先级）

**背景**：index.md 过长会稀释模型对任务本身的注意力，即使上下文窗口足够也需控制。

**目标**：在 SKILL.md 和 workflows.md 中引入分层索引 + 按需加载策略，保持单次查询的上下文开销可控。

**方案**：
- [ ] 主 index.md 保持精简（50-100 行），仅列顶层分类和核心页面
- [ ] 子索引文件承载细节：`index-entities.md`、`index-concepts.md`、`index-sources.md` 等
- [ ] 条目按语义簇分组，而非穷举所有页面
- [ ] 查询流程更新：读 index.md → 判断域/簇 → 按需加载子索引 → 深入页面
- [ ] 考虑热点置顶 + 冷备归档机制（高频条目放主 index，低频归档到 `index-archive.md`）

**涉及文件**：
- `llm-wiki/SKILL.md` — Query 工作流步骤 1 更新
- `llm-wiki/references/workflows.md` — Query 工作流详细说明更新
- `llm-wiki/scripts/check_links.py` — 可能需要适配多索引文件检测

**备注**：不紧急，等 wiki 规模增长到痛点明显时再实施。
