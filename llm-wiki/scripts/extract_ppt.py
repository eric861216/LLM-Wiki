#!/usr/bin/env python3
"""
extract_ppt.py - PPT/PPTX 资料提取

从 PPT/PPTX 提取文本、图片、视频，去重存储

依赖:
    pip install python-pptx
"""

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
        description="从 PPT/PPTX 提取文本、图片、视频",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s presentation.pptx
  %(prog)s slides.pptx --wiki-root ~/my-wiki
  %(prog)s deck.pptx --output ~/my-wiki/raw/articles/custom.md
        """
    )
    parser.add_argument(
        "ppt_file",
        help="PPT/PPTX 文件路径"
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


def _get_shape_position(shape):
    """获取 shape 的空间位置 (top, left)，单位 EMU。无位置信息返回 (0, 0)"""
    top = getattr(shape, "top", 0) or 0
    left = getattr(shape, "left", 0) or 0
    return (top, left)


def _group_shapes_by_spatial_proximity(shapes, row_threshold_emu=500000):
    """
    按空间位置对 shapes 分组。

    策略：
    1. 先按 top 坐标排序（从上到下）
    2. top 坐标差值在 row_threshold_emu (默认约 1.4cm) 内的视为同一"行"
    3. 同一行内按 left 坐标排序（从左到右）
    4. 相邻行之间 top 差距 > row_threshold_emu 时，插入分组边界

    返回: list[list[shape]]，每个子列表为一个空间分组
    """
    if not shapes:
        return []

    # 按 (top, left) 排序
    sorted_shapes = sorted(shapes, key=_get_shape_position)

    groups = []
    current_group = [sorted_shapes[0]]
    current_top = _get_shape_position(sorted_shapes[0])[0]

    for shape in sorted_shapes[1:]:
        shape_top = _get_shape_position(shape)[0]
        if abs(shape_top - current_top) <= row_threshold_emu:
            # 同一行，按 left 插入
            current_group.append(shape)
        else:
            # 新行：先将当前组内按 left 排序后保存
            current_group.sort(key=lambda s: _get_shape_position(s)[1])
            groups.append(current_group)
            current_group = [shape]
            current_top = shape_top

    # 最后一组
    current_group.sort(key=lambda s: _get_shape_position(s)[1])
    groups.append(current_group)

    return groups


def _merge_adjacent_text_groups(groups, gap_threshold_emu=1500000):
    """
    将空间上紧密相邻的纯文本行合并为"视觉块"。
    gap_threshold_emu: 两组之间 top 差距超过此值（约 4.2cm）则拆为不同块。

    返回: list[list[list[shape]]]
      外层 = 视觉块, 中层 = 行, 内层 = shape
    """
    if not groups:
        return []

    blocks = []
    current_block = [groups[0]]

    for prev_group, curr_group in zip(groups, groups[1:]):
        prev_bottom = max(
            (_get_shape_position(s)[0] + (getattr(s, "height", 0) or 0))
            for s in prev_group
        )
        curr_top = min(_get_shape_position(s)[0] for s in curr_group)
        if (curr_top - prev_bottom) > gap_threshold_emu:
            blocks.append(current_block)
            current_block = [curr_group]
        else:
            current_block.append(curr_group)

    blocks.append(current_block)
    return blocks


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


def extract_pptx(ppt_path: Path, wiki_root: Path, output_path: Path):
    """提取 PPTX 内容（按空间位置排序 + 分组）"""
    try:
        from pptx import Presentation
    except ImportError:
        print("❌ 错误: 未安装 python-pptx", file=sys.stderr)
        print("   请运行: pip install python-pptx", file=sys.stderr)
        sys.exit(1)
    
    if not ppt_path.exists():
        print(f"❌ 错误: 文件不存在: {ppt_path}", file=sys.stderr)
        sys.exit(1)
    
    if not ppt_path.suffix.lower() in (".ppt", ".pptx"):
        print(f"⚠️  警告: 文件扩展名不是 .ppt/.pptx: {ppt_path.suffix}", file=sys.stderr)
    
    print(f"📂 正在解析: {ppt_path}")
    
    try:
        prs = Presentation(ppt_path)
    except Exception as e:
        print(f"❌ 错误: 无法解析 PPT 文件: {e}", file=sys.stderr)
        sys.exit(1)
    
    assets_dir = wiki_root / "raw" / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    
    date = datetime.now().strftime("%Y-%m-%d")
    slide_count = len(prs.slides)
    
    # 收集提取结果
    slides_content = []
    new_assets = []
    dup_assets = []
    asset_manifest_entries = []   # 素材清单条目
    
    for slide_idx, slide in enumerate(prs.slides, 1):
        print(f"  📄 处理 Slide {slide_idx}/{slide_count}...", end="\r")
        
        slide_blocks = []   # list of {"texts": [...], "images": [...]}
        
        # 收集所有 shapes
        all_shapes = list(slide.shapes)
        
        # 按空间位置分组
        groups = _group_shapes_by_spatial_proximity(all_shapes)
        visual_blocks = _merge_adjacent_text_groups(groups)
        
        for block_idx_0, block in enumerate(visual_blocks):
            block_texts = []
            block_images = []
            for row in block:
                for shape in row:
                    # 提取文本
                    if hasattr(shape, "text") and shape.text.strip():
                        block_texts.append(shape.text.strip())
                    
                    # 提取图片
                    if shape.shape_type == 13:  # MSO_SHAPE_TYPE.PICTURE
                        try:
                            image = shape.image
                            image_data = image.blob
                            image_hash = compute_sha256(image_data)
                            ext = image.ext if image.ext else "png"
                            
                            filename, is_new = save_asset(image_data, ext, assets_dir, image_hash)
                            if is_new:
                                new_assets.append(filename)
                            else:
                                dup_assets.append(filename)
                            
                            block_images.append(filename)

                            # 收集素材元数据
                            context_snippet = " | ".join(block_texts[:3])[:200]
                            asset_manifest_entries.append({
                                "filename": filename,
                                "path": f"raw/assets/{filename}",
                                "source_file": ppt_path.name,
                                "source_type": "pptx",
                                "location": f"slide {slide_idx}, block {block_idx_0 + 1}",
                                "context_text": context_snippet,
                                "extracted_at": date,
                            })
                        except Exception as e:
                            print(f"\n   ⚠️  无法提取图片: {e}")
            
            if block_texts or block_images:
                slide_blocks.append({
                    "texts": block_texts,
                    "images": block_images
                })
        
        slides_content.append({
            "blocks": slide_blocks
        })
    
    print(f"  ✅ 处理完成 {slide_count} 张幻灯片")
    
    # 生成 Markdown
    base_name = ppt_path.stem
    md_content = f"""---
type: raw
source_file: {ppt_path.name}
extracted: {date}
slides: {slide_count}
---

# {base_name}

"""
    
    for idx, content in enumerate(slides_content, 1):
        md_content += f"## Slide {idx}\n\n"
        
        blocks = content["blocks"]
        if not blocks:
            md_content += "*(无内容)*\n\n"
            continue
        
        for block_idx, block in enumerate(blocks, 1):
            if len(blocks) > 1:
                md_content += f"### Block {block_idx}\n\n"
            
            if block["texts"]:
                md_content += "\n".join(block["texts"]) + "\n\n"
            
            for img in block["images"]:
                md_content += f"![slide{idx}-block{block_idx}-{img}](../assets/{img})\n\n"
    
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
    print(f"  新增文件: {len(new_assets)}")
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
    
    ppt_path = Path(args.ppt_file)
    wiki_root = get_wiki_root(args)
    
    # 确定输出路径
    if args.output:
        output_path = Path(args.output)
    else:
        output_path = wiki_root / "raw" / "articles" / f"{ppt_path.stem}.md"
    
    extract_pptx(ppt_path, wiki_root, output_path)


if __name__ == "__main__":
    main()
