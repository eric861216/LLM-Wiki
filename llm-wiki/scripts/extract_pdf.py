#!/usr/bin/env python3
"""
extract_pdf.py - PDF 资料提取

从 PDF 提取文本和图片，去重存储

依赖:
    pip install pdfplumber
    pip install PyMuPDF  # 可选，用于图片提取
"""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import sys
from datetime import datetime
from pathlib import Path


def parse_args():
    parser = argparse.ArgumentParser(
        description="从 PDF 提取文本和图片",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s document.pdf
  %(prog)s paper.pdf --wiki-root ~/my-wiki
  %(prog)s book.pdf --output ~/my-wiki/raw/articles/custom.md
        """
    )
    parser.add_argument(
        "pdf_file",
        help="PDF 文件路径"
    )
    parser.add_argument(
        "--wiki-root",
        help="Wiki 根路径（默认读取 LLM_WIKI_ROOT 环境变量）"
    )
    parser.add_argument(
        "--output",
        help="输出 Markdown 文件路径（默认: raw/articles/{filename}.md）"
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


def compute_sha256(data: bytes) -> str:
    """计算数据的 SHA256 哈希"""
    return hashlib.sha256(data).hexdigest()


def save_asset(data: bytes, ext: str, assets_dir: Path, hash_val: str) -> tuple[str, bool]:
    """
    保存资源文件，返回 (文件名, 是否为新文件)
    使用哈希去重
    """
    filename = f"{hash_val[:12]}.{ext}"
    filepath = assets_dir / filename
    
    if filepath.exists():
        return filename, False
    
    filepath.write_bytes(data)
    return filename, True


def extract_pdf_text(pdf_path: Path) -> tuple[list[str], int]:
    """使用 pdfplumber 提取文本，返回 (每页文本列表, 页数)"""
    try:
        import pdfplumber
    except ImportError:
        print("❌ 错误: 未安装 pdfplumber", file=sys.stderr)
        print("   请运行: pip install pdfplumber", file=sys.stderr)
        sys.exit(1)
    
    pages_text = []
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                pages_text.append(text.strip() if text else "")
    except Exception as e:
        print(f"❌ 错误: 无法提取 PDF 文本: {e}", file=sys.stderr)
        sys.exit(1)
    
    return pages_text, len(pages_text)


def extract_pdf_images(pdf_path: Path, assets_dir: Path) -> tuple[dict[int, list[str]], list[str], list[str]] | None:
    """
    使用 PyMuPDF (fitz) 提取图片
    返回: (页码→图片文件名字典, 新增资源列表, 重复资源列表)
    如果 PyMuPDF 不可用或提取失败，返回 None
    """
    try:
        import fitz  # PyMuPDF
    except ImportError:
        print("⚠️  未安装 PyMuPDF，跳过图片提取")
        print("   如需图片提取，请运行: pip install PyMuPDF")
        return None
    
    page_images = {}
    new_assets = []
    dup_assets = []
    
    try:
        doc = fitz.open(pdf_path)
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            images = page.get_images()
            page_images[page_num] = []
            
            for img_index, img in enumerate(images):
                xref = img[0]
                try:
                    base_image = doc.extract_image(xref)
                    image_data = base_image["image"]
                    ext = base_image["ext"]
                    
                    image_hash = compute_sha256(image_data)
                    filename, is_new = save_asset(image_data, ext, assets_dir, image_hash)
                    
                    if is_new:
                        new_assets.append(filename)
                    else:
                        dup_assets.append(filename)
                    
                    page_images[page_num].append(filename)
                except Exception as e:
                    print(f"   ⚠️  无法提取图片 (xref={xref}): {e}")
        
        doc.close()
    except Exception as e:
        print(f"⚠️  图片提取失败: {e}")
        return None
    
    return page_images, new_assets, dup_assets


def update_assets_manifest(manifest_path: Path, new_entries: list[dict]):
    """
    更新素材清单文件 (assets-manifest.json)。
    如果文件已存在，加载现有条目并合并（按 filename 去重）；否则新建。
    使用文件锁保护并发写入。
    """
    existing = []
    if manifest_path.exists():
        try:
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
            if isinstance(data, list):
                existing = data
            # 如果 JSON 不是 list 类型，视为无效，从空开始
        except (json.JSONDecodeError, OSError):
            existing = []

    # 按 filename 去重：已有条目优先保留，新条目仅追加
    known = {e["filename"] for e in existing}
    for entry in new_entries:
        if entry["filename"] not in known:
            existing.append(entry)
            known.add(entry["filename"])

    # 使用文件锁保护写入，避免并发冲突
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with open(manifest_path, "w", encoding="utf-8") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            json.dump(existing, f, ensure_ascii=False, indent=2)
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)

    return len(new_entries), len(existing)


def extract_pdf(pdf_path: Path, wiki_root: Path, output_path: Path):
    """提取 PDF 内容"""
    if not pdf_path.exists():
        print(f"❌ 错误: 文件不存在: {pdf_path}", file=sys.stderr)
        sys.exit(1)
    
    if not pdf_path.suffix.lower() == ".pdf":
        print(f"⚠️  警告: 文件扩展名不是 .pdf: {pdf_path.suffix}", file=sys.stderr)
    
    print(f"📂 正在解析: {pdf_path}")
    
    assets_dir = wiki_root / "raw" / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    
    date = datetime.now().strftime("%Y-%m-%d")
    
    # 提取文本
    print("  📝 提取文本...")
    pages_text, page_count = extract_pdf_text(pdf_path)
    print(f"  ✅ 提取了 {page_count} 页文本")
    
    # 提取图片
    print("  🖼️  提取图片...")
    result = extract_pdf_images(pdf_path, assets_dir)
    if result:
        page_images, new_assets, dup_assets = result
        print(f"  ✅ 图片提取完成")
    else:
        page_images = {}
        new_assets = []
        dup_assets = []
    
    # 生成 Markdown
    base_name = pdf_path.stem
    asset_manifest_entries = []   # 素材清单条目
    md_content = f"""---
type: raw
source_file: {pdf_path.name}
extracted: {date}
pages: {page_count}
---

# {base_name}

"""
    
    for page_idx in range(page_count):
        page_num = page_idx + 1
        md_content += f"## Page {page_num}\n\n"
        
        # 添加文本
        text = pages_text[page_idx] if page_idx < len(pages_text) else ""
        if text:
            md_content += text + "\n\n"
        else:
            md_content += "*(无文本内容)*\n\n"
        
        # 添加图片
        if page_idx in page_images:
            for img in page_images[page_idx]:
                md_content += f"![page{page_num}-{img}](../assets/{img})\n\n"
                # 收集素材元数据
                context_snippet = text[:200] if text else ""
                asset_manifest_entries.append({
                    "filename": img,
                    "path": f"raw/assets/{img}",
                    "source_file": pdf_path.name,
                    "source_type": "pdf",
                    "location": f"page {page_num}",
                    "context_text": context_snippet,
                    "extracted_at": date,
                })
    
    # 保存 Markdown
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(md_content, encoding="utf-8")
    
    print(f"\n✅ Markdown 已保存: {output_path}")
    
    # 更新素材清单
    if asset_manifest_entries:
        manifest_path = wiki_root / "raw" / "assets-manifest.json"
        added, total = update_assets_manifest(manifest_path, asset_manifest_entries)
        print(f"\n📋 素材清单已更新: {manifest_path}")
        print(f"   本次新增 {added} 条，清单共 {total} 条")
    
    # 输出去重报告
    print("\n" + "=" * 50)
    print("📊 去重报告")
    print("=" * 50)
    print(f"  新增图片: {len(new_assets)}")
    print(f"  重复跳过: {len(dup_assets)}")
    
    # 计算节省空间（估算）
    saved_mb = 0
    for dup in dup_assets:
        try:
            filepath = assets_dir / dup
            saved_mb += filepath.stat().st_size / (1024 * 1024)
        except:
            pass
    
    print(f"  节省空间: {saved_mb:.2f} MB")
    print("=" * 50)


def main():
    args = parse_args()
    
    pdf_path = Path(args.pdf_file)
    wiki_root = get_wiki_root(args)
    
    # 确定输出路径
    if args.output:
        output_path = Path(args.output)
    else:
        output_path = wiki_root / "raw" / "articles" / f"{pdf_path.stem}.md"
    
    extract_pdf(pdf_path, wiki_root, output_path)


if __name__ == "__main__":
    main()
