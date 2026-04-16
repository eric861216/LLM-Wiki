# SCHEMA.md 模板

以下是默认的 SCHEMA.md 模板，由 init_wiki.py 生成时自动填充变量。

```markdown
---
version: "1.0"
domain: "{DOMAIN}"
language: "{LANGUAGE}"
created: "{DATE}"
---

# Wiki Schema

## 域定义
{DOMAIN_DESCRIPTION}

## 命名约定
- 文件名: kebab-case (例: `deep-learning.md`)
- 目录: 预定义，不可新增

## Frontmatter 规范
所有 wiki 页面必须包含:
- type: source | entity | concept | comparison | synthesis | query
- created: YYYY-MM-DD
- updated: YYYY-MM-DD  
- tags: []
- sources: []

## 标签分类法
<!-- 根据领域自定义 -->

## 页面阈值
- 单页面建议上限: 500 行
- 超过阈值应拆分为子页面
```
