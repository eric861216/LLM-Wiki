#!/usr/bin/env python3
"""
init_wiki.py - 初始化 Wiki Vault

创建完整的 LLM-Wiki 三层目录结构 + 初始文件
"""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path


def parse_args():
    parser = argparse.ArgumentParser(
        description="初始化 LLM-Wiki Vault 目录结构",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s --name my-wiki --domain "机器学习"
  %(prog)s --name research --domain "AI研究" --language en --path ~/wikis
  %(prog)s --name test --no-obsidian
        """
    )
    parser.add_argument(
        "--name",
        required=True,
        help="Wiki 名称（用于目录名）"
    )
    parser.add_argument(
        "--domain",
        default="",
        help="领域描述（用于 SCHEMA.md）"
    )
    parser.add_argument(
        "--language",
        default="zh",
        help="主要语言 (默认: zh)"
    )
    parser.add_argument(
        "--path",
        help="Wiki 根路径（优先级低于 LLM_WIKI_ROOT 环境变量）"
    )
    parser.add_argument(
        "--no-obsidian",
        action="store_true",
        help="跳过 .obsidian 配置生成"
    )
    return parser.parse_args()


def get_wiki_root(args) -> Path:
    """根据优先级确定 wiki 根路径"""
    # 优先级 1: 环境变量
    env_root = os.environ.get("LLM_WIKI_ROOT")
    if env_root:
        return Path(env_root)
    
    # 优先级 2: --path 参数
    if args.path:
        return Path(args.path)
    
    # 优先级 3: 默认当前目录下以 --name 命名
    return Path.cwd() / args.name


def create_directory(path: Path) -> bool:
    """创建目录，返回是否为新创建"""
    if path.exists():
        return False
    path.mkdir(parents=True, exist_ok=True)
    return True


def create_file(path: Path, content: str) -> bool:
    """创建文件，返回是否为新创建（幂等）"""
    if path.exists():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return True


def generate_schema_md(name: str, domain: str, language: str, date: str) -> str:
    domain_display = domain if domain else "通用知识库"
    return f"""---
version: "1.0"
domain: "{domain_display}"
language: "{language}"
created: "{date}"
---

# Wiki Schema

## 域定义
{domain_display}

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
"""


def generate_index_md(date: str) -> str:
    return f"""# Wiki Index

> 最后更新: {date}
> 总页数: 0 | 资料数: 0

## 资料摘要
<!-- 暂无 -->

## 实体
<!-- 暂无 -->

## 概念
<!-- 暂无 -->

## 比较分析
<!-- 暂无 -->

## 综合分析
<!-- 暂无 -->

## 查询
<!-- 暂无 -->
"""


def generate_log_md(name: str, domain: str, language: str, date: str) -> str:
    domain_display = domain if domain else "未指定"
    return f"""# Wiki Log

## [{date}] init | {name}
- 初始化 Wiki Vault
- 域: {domain_display}
- 语言: {language}
"""


def generate_obsidian_config() -> dict:
    """生成 Obsidian 配置文件内容"""
    return {
        "app.json": {
            "alwaysUpdateLinks": True,
            "newFileLocation": "folder",
            "newFileFolderPath": "wiki",
            "attachmentFolderPath": "raw/assets"
        },
        "appearance.json": {
            "theme": "obsidian",
            "baseFontSize": 16
        },
        "core-plugins.json": [
            "backlink",
            "graph",
            "outgoing-link",
            "page-preview",
            "templates",
            "note-composer",
            "command-palette",
            "editor-status",
            "starred",
            "outline"
        ]
    }


def main():
    args = parse_args()
    
    wiki_root = get_wiki_root(args)
    date = datetime.now().strftime("%Y-%m-%d")
    
    print(f"🚀 初始化 Wiki: {args.name}")
    print(f"📁 目标路径: {wiki_root}")
    print()
    
    # 定义目录结构
    directories = [
        wiki_root / "raw" / "articles",
        wiki_root / "raw" / "papers",
        wiki_root / "raw" / "transcripts",
        wiki_root / "raw" / "assets",
        wiki_root / "wiki" / "sources",
        wiki_root / "wiki" / "entities",
        wiki_root / "wiki" / "concepts",
        wiki_root / "wiki" / "comparisons",
        wiki_root / "wiki" / "queries",
        wiki_root / "wiki" / "synthesis",
    ]
    
    if not args.no_obsidian:
        directories.append(wiki_root / ".obsidian")
    
    # 创建目录
    created_dirs = []
    existing_dirs = []
    for dir_path in directories:
        if create_directory(dir_path):
            created_dirs.append(dir_path.relative_to(wiki_root))
        else:
            existing_dirs.append(dir_path.relative_to(wiki_root))
    
    # 创建文件
    files_to_create = [
        (wiki_root / "SCHEMA.md", generate_schema_md(args.name, args.domain, args.language, date)),
        (wiki_root / "wiki" / "index.md", generate_index_md(date)),
        (wiki_root / "wiki" / "log.md", generate_log_md(args.name, args.domain, args.language, date)),
    ]
    
    # Obsidian 配置文件
    if not args.no_obsidian:
        obsidian_configs = generate_obsidian_config()
        for filename, content in obsidian_configs.items():
            import json
            files_to_create.append(
                (wiki_root / ".obsidian" / filename, json.dumps(content, indent=2))
            )
    
    created_files = []
    existing_files = []
    for file_path, content in files_to_create:
        if create_file(file_path, content):
            created_files.append(file_path.relative_to(wiki_root))
        else:
            existing_files.append(file_path.relative_to(wiki_root))
    
    # 输出报告
    print("=" * 50)
    print("📊 创建报告")
    print("=" * 50)
    
    if created_dirs:
        print(f"\n✅ 新建目录 ({len(created_dirs)}):")
        for d in created_dirs:
            print(f"   + {d}")
    
    if existing_dirs:
        print(f"\n⏭️  已存在目录 ({len(existing_dirs)}):")
        for d in existing_dirs:
            print(f"   - {d}")
    
    if created_files:
        print(f"\n✅ 新建文件 ({len(created_files)}):")
        for f in created_files:
            print(f"   + {f}")
    
    if existing_files:
        print(f"\n⏭️  已存在文件 ({len(existing_files)}):")
        for f in existing_files:
            print(f"   - {f}")
    
    print("\n" + "=" * 50)
    print("🎉 Wiki Vault 初始化完成！")
    print("=" * 50)
    print(f"\n💡 设置环境变量以使用其他脚本:")
    print(f"   export LLM_WIKI_ROOT={wiki_root}")
    print()


if __name__ == "__main__":
    main()
