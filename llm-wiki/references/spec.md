# LLM-Wiki 核心规范

## 目录
- 三层架构
- 页面类型
- Frontmatter 规范
- 页面模板
- 命名约定

## 三层架构

### Raw Sources 层 (raw/)
- 不可变，LLM 只读不改
- 子目录: articles/, papers/, transcripts/, assets/
- assets/ 存放提取的图片、视频等二进制资源

### Wiki 层 (wiki/)
- LLM 完全拥有，用户只读浏览
- 子目录: sources/, entities/, concepts/, comparisons/, queries/, synthesis/

### Schema 层
- SCHEMA.md: 配置文件，定义 wiki 的结构约定
- 用户与 LLM 共同演进

## 页面类型

| 类型 | 目录 | 定义 | 核心内容要素 |
|------|------|------|-------------|
| source | wiki/sources/ | 原始资料的摘要和索引 | 核心观点、关键数据、与已有知识的关系 |
| entity | wiki/entities/ | 具名实体 - 人物、组织、产品、地点、事件 | 基本信息、关键关系、提及记录 |
| concept | wiki/concepts/ | 抽象概念 - 理论、模式、方法、术语 | 定义、核心要素、应用场景 |
| comparison | wiki/comparisons/ | 两个或多个对象的对比分析 | 对比维度表、详细分析、结论 |
| query | wiki/queries/ | 归档的查询结果 | 问题、答案摘要、详细分析、引用来源 |
| synthesis | wiki/synthesis/ | 跨多资料的深度综合分析 | 核心论题、论据与证据、矛盾与争议 |

## Frontmatter 规范

标准 YAML frontmatter 格式:

```yaml
---
type: source | entity | concept | comparison | synthesis | query
created: YYYY-MM-DD
updated: YYYY-MM-DD
tags: [tag1, tag2]
sources: [source1, source2]
---
```

## 页面模板

### Source 模板
```markdown
---
type: source
source_type: article | paper | book | transcript
ingested: YYYY-MM-DD
---
# 资料标题
## 核心观点
## 关键数据与引用
## 与已有知识的关系
## 关键视觉素材
<!-- 从 raw/assets-manifest.json 中挑选本资料的关键图表/架构图，网页素材同理 -->
- ![描述](../../raw/assets/{hash}.ext) - 简要说明该素材内容
```

### Entity 模板
```markdown
---
type: entity
entity_type: person | organization | product | place | event
---
# 实体名称
## 基本信息
## 关键关系
## 在资料中的提及
## 交叉引用
```

### Concept 模板
```markdown
---
type: concept
---
# 概念名称
## 定义
## 核心要素
## 应用场景
## 交叉引用
```

### Comparison 模板
```markdown
---
type: comparison
subjects: [subject1, subject2]
---
# A vs B
## 对比维度表
## 详细分析
## 结论
## 交叉引用
```

### Synthesis 模板
```markdown
---
type: synthesis
thesis: 核心论题
source_count: n
---
# 综合主题
## 核心论题
## 论据与证据
## 矛盾与争议
## 交叉引用
```

### Query 模板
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

## 命名约定

- **文件名**: kebab-case (例: deep-learning.md, andrej-karpathy.md)
- **目录**: 预定义，绝不新建
- **Wikilink**: `[[kebab-case-name]]` 或 `[[kebab-case-name|显示名称]]`
- **日期格式**: YYYY-MM-DD
