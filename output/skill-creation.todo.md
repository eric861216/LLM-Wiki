# Skill Creation TODO (Plan-With-Files)

> Copy this file to `./output/skill-creation.todo.md` before implementation.
> This file is the single source of truth for progress.

## 0. Context

- Request source: 用户对话
- Task history scope: 基于 Karpathy LLM-Wiki 理念构建知识管理 skill
- Enabled skills observed:
- Final status of source task(s): 已完成研究和计划

## 1. Understanding Record (internal, must be confirmed before implementation)

> Note: This section is for internal tracking.
> When talking to the user, use natural paragraph-style Chinese and do not mirror these fields as a rigid template.

- User goal: 构建可复用的 LLM-Wiki 知识管理 skill
- Context and audience: Qoder Agent / 钉钉悟空 Agent
- Reusable successful methods from history: 三层架构(raw/wiki/schema) + 三大操作(Ingest/Query/Lint)
- User preferences and hard constraints: 环境变量管理路径、PPT/PDF 去重提取、断链检测修复
- Recommended skill granularity: 完整知识管理能力
- Proposed skill id (kebab-case): llm-wiki
- Proposed display name: LLM Wiki
- User confirmation status: `[x] confirmed`

## 2. Task Checklist

Legend:

- `[ ]` not started
- `[-]` in progress
- `[x]` completed
- `[!]` blocked

### T0 - Extract and summarize intent from task history

- Status: `[x]`
- Files:
  - `./output/skill-creation.todo.md`
- Commands/evidence:
  - 从任务历史提取和总结意图
- Completion criteria:
  - Understanding record is filled with concrete evidence
  - A user-facing recap can be stated in natural conversational Chinese

### T1 - Get user confirmation on understanding recap

- Status: `[x]`
- Files:
  - `./output/skill-creation.todo.md`
- Commands/evidence:
  - 用户已确认需求
- Completion criteria:
  - `User confirmation status` is `[x] confirmed`

### T2 - Initialize skill skeleton

- Status: `[x]`
- Files:
  - `<skill-root>/SKILL.md`
  - `<skill-root>/scripts/`
  - `<skill-root>/references/`
  - `<skill-root>/assets/`
- Commands/evidence:
  - 手动创建骨架目录结构
- Completion criteria:
  - New skill folder exists with required structure

### T3a - Implement scripts

- Status: `[x]`
- Files:
  - `llm-wiki/scripts/init_wiki.py`
  - `llm-wiki/scripts/extract_ppt.py`
  - `llm-wiki/scripts/extract_pdf.py`
  - `llm-wiki/scripts/check_links.py`
- Commands/evidence:
- Completion criteria:
  - 所有脚本实现完成

### T3b - Write reference documents

- Status: `[x]`
- Files:
  - `llm-wiki/references/spec.md`
  - `llm-wiki/references/workflows.md`
  - `llm-wiki/references/schema-template.md`
- Commands/evidence:
- Completion criteria:
  - 参考文档编写完成

### T3c - Write SKILL.md

- Status: `[x]`
- Files:
  - `llm-wiki/SKILL.md`
- Commands/evidence:
- Completion criteria:
  - SKILL.md 编写完成

### T4 - Validate skill

- Status: `[x]`
- Files:
  - `llm-wiki/scripts/init_wiki.py`
  - `llm-wiki/scripts/check_links.py`
  - `llm-wiki/scripts/extract_ppt.py`
  - `llm-wiki/scripts/extract_pdf.py`
- Commands/evidence:
  - init_wiki.py: 基本初始化 ✅ | 幂等性 ✅ | 环境变量优先 ✅ | --help ✅
  - check_links.py: 断链检测 ✅ | 缺失索引检测 ✅ | --fix 自动修复 ✅
  - extract_ppt.py: --help ✅ | 无效文件错误处理 ✅ | 完整 PPT 提取 ✅
  - extract_pdf.py: --help ✅ | 无效文件错误处理 ✅ | 完整 PDF 提取 ✅
  - Bug 修复: extract_pdf.py extract_pdf_images 返回类型不一致 → 已修复
- Completion criteria:
  - 所有 4 个脚本核心功能测试通过

### T5 - Package zip artifact

- Status: `[x]`
- Files:
  - `./output/<skill-id>.zip`
- Commands/evidence:
  - `scripts/package_skill.py <skill-root> ./output --todo ./output/skill-creation.todo.md`
- Completion criteria:
  - Zip file exists with `.zip` suffix and valid structure

### T6 - Verify delivery path and artifact info

- Status: `[x]`
- Files:
  - `./output/<skill-id>.zip`
- Commands/evidence:
  - `ls -la ./output`
  - `unzip -l ./output/<skill-id>.zip`
- Completion criteria:
  - Artifact path and filename are shared clearly with user

## 3. Progress Log

- 2026-04-13 : 创建 TODO 跟踪文件，初始化 llm-wiki Skill 骨架
- 2026-04-13 : T4 完成 — 4 个核心脚本全部测试通过，修复 extract_pdf.py 返回类型 bug
- 2026-04-13 : T5/T6 完成 — llm-wiki.zip 打包成功 (19KB, 11 files)
