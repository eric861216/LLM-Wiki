#!/usr/bin/env python3
"""
check_links.py - 断链检测与修复

扫描 wiki/ 目录，检测断链、孤立页、索引不一致
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path


def parse_args():
    parser = argparse.ArgumentParser(
        description="检测 Wiki 中的断链、孤立页、索引不一致",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s
  %(prog)s --wiki-root ~/my-wiki
  %(prog)s --fix  # 自动修复模式
        """
    )
    parser.add_argument(
        "--wiki-root",
        help="Wiki 根路径（默认读取 LLM_WIKI_ROOT 环境变量）"
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="自动修复模式（修复索引，不修复断链）"
    )
    return parser.parse_args()


def get_wiki_root(args) -> Path:
    """确定 wiki 根路径"""
    # 优先级: 环境变量 > 参数
    env_root = os.environ.get("LLM_WIKI_ROOT")
    if env_root:
        return Path(env_root)
    
    if getattr(args, "wiki_root", None):
        return Path(args.wiki_root)
    
    print("❌ 错误: 未指定 Wiki 根路径", file=sys.stderr)
    print("   请设置 LLM_WIKI_ROOT 环境变量或 --wiki-root 参数", file=sys.stderr)
    sys.exit(1)


def to_kebab_case(name: str) -> str:
    """转换为 kebab-case"""
    # 替换空格、下划线为连字符
    name = re.sub(r'[\s_]+', '-', name)
    # 移除多余连字符
    name = re.sub(r'-+', '-', name)
    # 转小写
    return name.lower().strip('-')


def extract_wikilinks(content: str) -> list[tuple[str, str]]:
    """
    提取 wikilink
    支持 [[name]] 和 [[name|alias]] 格式
    返回 [(目标, 别名), ...]
    """
    pattern = r'\[\[([^\]|]+)(?:\|([^\]]*))?\]\]'
    matches = re.findall(pattern, content)
    return [(m[0].strip(), m[1].strip() if m[1] else m[0].strip()) for m in matches]


def find_wiki_files(wiki_dir: Path) -> list[Path]:
    """收集 wiki/ 下所有 .md 文件"""
    if not wiki_dir.exists():
        return []
    return list(wiki_dir.rglob("*.md"))


def resolve_link(target: str, wiki_files: list[Path], wiki_dir: Path) -> Path | None:
    """
    解析 wikilink 目标到实际文件
    搜索策略:
    1. 精确匹配 target.md
    2. kebab-case 匹配
    3. 包含 target 的文件名
    """
    target_kebab = to_kebab_case(target)
    
    # 策略 1: 精确匹配
    for f in wiki_files:
        if f.stem == target or f.stem == target_kebab:
            return f
    
    # 策略 2: 包含匹配
    for f in wiki_files:
        if target_kebab in to_kebab_case(f.stem):
            return f
    
    return None


def get_file_type(file_path: Path, wiki_dir: Path) -> str:
    """根据文件所在子目录判断类型"""
    try:
        rel_path = file_path.relative_to(wiki_dir)
        parts = rel_path.parts
        if len(parts) > 1:
            return parts[0]
    except:
        pass
    return "other"


def parse_index_entries(index_content: str) -> list[tuple[str, str]]:
    """解析 index.md 中的条目，返回 [(类型, 条目名), ...]"""
    entries = []
    current_section = ""
    
    for line in index_content.split('\n'):
        # 检测章节
        if line.startswith('## '):
            current_section = line[3:].strip()
            continue
        
        # 检测 wikilink 条目
        links = extract_wikilinks(line)
        for target, alias in links:
            entries.append((current_section, target))
    
    return entries


def check_links(wiki_root: Path, auto_fix: bool):
    """执行链接检测"""
    wiki_dir = wiki_root / "wiki"
    index_file = wiki_dir / "index.md"
    
    if not wiki_dir.exists():
        print(f"❌ 错误: wiki 目录不存在: {wiki_dir}", file=sys.stderr)
        sys.exit(1)
    
    print(f"🔍 扫描目录: {wiki_dir}")
    
    # 收集所有 wiki 文件
    wiki_files = find_wiki_files(wiki_dir)
    print(f"   发现 {len(wiki_files)} 个页面")
    
    if not wiki_files:
        print("⚠️  没有可检查的页面")
        return
    
    # 初始化问题列表
    broken_links = []  # (源文件, 行号, 目标, 原因)
    orphan_pages = []  # (文件路径,)
    missing_index = []  # (文件路径, 类型)
    dangling_index = []  # (条目名, 章节)
    
    # 构建链接图
    outgoing_links = {}  # 文件 -> [目标]
    incoming_links = {}  # 文件 -> [源文件]
    
    for f in wiki_files:
        outgoing_links[f] = []
        incoming_links[f] = []
    
    # 解析每个文件
    for file_path in wiki_files:
        content = file_path.read_text(encoding="utf-8")
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            links = extract_wikilinks(line)
            for target, alias in links:
                outgoing_links[file_path].append((target, line_num))
                
                resolved = resolve_link(target, wiki_files, wiki_dir)
                if resolved:
                    incoming_links[resolved].append((file_path, line_num))
                else:
                    # 断链
                    broken_links.append((file_path, line_num, target, "not found"))
    
    # 检测孤立页面（index.md 和 log.md 除外）
    excluded = {wiki_dir / "index.md", wiki_dir / "log.md"}
    for f in wiki_files:
        if f in excluded:
            continue
        if not incoming_links.get(f):
            orphan_pages.append(f)
    
    # 解析 index.md
    index_entries = []
    indexed_files = set()
    if index_file.exists():
        index_content = index_file.read_text(encoding="utf-8")
        index_entries = parse_index_entries(index_content)
        
        # 检查索引条目是否有效
        for section, target in index_entries:
            resolved = resolve_link(target, wiki_files, wiki_dir)
            if resolved:
                indexed_files.add(resolved)
            else:
                dangling_index.append((target, section))
    
    # 检测缺失索引条目
    for f in wiki_files:
        if f == index_file or f.name == "log.md":
            continue
        if f not in indexed_files:
            file_type = get_file_type(f, wiki_dir)
            missing_index.append((f, file_type))
    
    # 输出报告
    print("\n" + "=" * 60)
    print("📋 Link Health Report")
    print("=" * 60)
    
    error_count = 0
    warning_count = 0
    
    # 断链
    if broken_links:
        error_count += len(broken_links)
        print(f"\n[ERROR] Broken Links ({len(broken_links)}):")
        for file_path, line_num, target, reason in broken_links:
            rel_path = file_path.relative_to(wiki_root)
            print(f"   - {rel_path}:{line_num} → [[{target}]] ({reason})")
    
    # 孤立页面
    if orphan_pages:
        warning_count += len(orphan_pages)
        print(f"\n[WARN] Orphan Pages ({len(orphan_pages)}):")
        for f in orphan_pages:
            rel_path = f.relative_to(wiki_root)
            print(f"   - {rel_path}")
    
    # 缺失索引
    if missing_index:
        warning_count += len(missing_index)
        print(f"\n[WARN] Missing Index Entries ({len(missing_index)}):")
        for f, file_type in missing_index:
            rel_path = f.relative_to(wiki_root)
            print(f"   - {rel_path} (类型: {file_type})")
    
    # 悬空索引
    if dangling_index:
        error_count += len(dangling_index)
        print(f"\n[ERROR] Dangling Index Entries ({len(dangling_index)}):")
        for target, section in dangling_index:
            print(f"   - [[{target}]] in index.md (章节: {section})")
    
    # 汇总
    print("\n" + "-" * 60)
    print(f"Summary: {error_count} errors, {warning_count} warnings")
    print("=" * 60)
    
    # 自动修复
    if auto_fix:
        print("\n🔧 自动修复模式")
        print("-" * 60)
        
        fixes = []
        
        # 修复缺失索引条目
        if missing_index and index_file.exists():
            index_content = index_file.read_text(encoding="utf-8")
            
            # 按类型分组
            by_type = {}
            for f, file_type in missing_index:
                if file_type not in by_type:
                    by_type[file_type] = []
                by_type[file_type].append(f)
            
            for file_type, files in by_type.items():
                # 查找对应章节
                section_header = f"## {file_type.capitalize()}"
                if section_header not in index_content:
                    # 尝试中文映射
                    type_map = {
                        "entities": "实体",
                        "concepts": "概念",
                        "comparisons": "比较分析",
                        "synthesis": "综合分析",
                        "sources": "资料摘要",
                        "queries": "查询"
                    }
                    section_header = f"## {type_map.get(file_type, file_type.capitalize())}"
                
                if section_header in index_content:
                    # 在章节后添加条目
                    new_entries = []
                    for f in files:
                        link_name = f.stem
                        new_entries.append(f"- [[{link_name}]]")
                    
                    # 找到章节位置并插入
                    section_idx = index_content.find(section_header)
                    if section_idx != -1:
                        # 找到章节结束位置（下一个 ## 或文件末尾）
                        next_section = index_content.find("\n## ", section_idx + len(section_header))
                        if next_section == -1:
                            insert_pos = len(index_content)
                        else:
                            insert_pos = next_section
                        
                        # 在章节内容后插入新条目
                        new_content = "\n".join(new_entries)
                        if index_content[insert_pos-1:insert_pos] != "\n":
                            new_content = "\n" + new_content
                        
                        index_content = index_content[:insert_pos] + new_content + "\n" + index_content[insert_pos:]
                        fixes.append(f"添加 {len(files)} 个条目到 {section_header}")
            
            # 移除悬空条目
            if dangling_index:
                for target, section in dangling_index:
                    # 移除 [[target]] 或 [[target|alias]]
                    patterns = [
                        rf'\[\[{re.escape(target)}\|[^\]]*\]\]',
                        rf'\[\[{re.escape(target)}\]\]'
                    ]
                    for pattern in patterns:
                        index_content = re.sub(pattern, f"*(已删除: {target})*", index_content)
                    fixes.append(f"标记悬空条目 [[{target}]] 为已删除")
            
            # 保存修改
            index_file.write_text(index_content, encoding="utf-8")
            print(f"✅ 已更新 index.md")
        
        if fixes:
            print(f"\n修复内容:")
            for fix in fixes:
                print(f"   + {fix}")
        else:
            print("无需修复")
        
        print("-" * 60)
    
    # 返回退出码
    return 1 if error_count > 0 else 0


def main():
    args = parse_args()
    
    wiki_root = get_wiki_root(args)
    exit_code = check_links(wiki_root, args.fix)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()

