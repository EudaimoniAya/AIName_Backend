#!/usr/bin/env python3
"""
项目目录树生成器
用法: python scr_tree.py [目录路径] [--max-depth 深度] [--ignore 文件夹名]
"""

import os
import argparse
from pathlib import Path

def generate_tree(
    start_path: Path,
    prefix: str = "",
    max_depth: int = None,
    current_depth: int = 0,
    ignore_dirs: set = None
):
    """
    递归生成目录树的字符串表示
    """
    if ignore_dirs is None:
        ignore_dirs = {'.git', '__pycache__', '.idea', '.vscode', 'node_modules', 'venv', 'env', 'dist', 'build'}

    # 超出最大深度则停止
    if max_depth is not None and current_depth > max_depth:
        return ""

    # 获取所有条目并排序（文件夹在前，文件在后）
    try:
        entries = sorted(os.listdir(start_path), key=lambda x: (not os.path.isdir(os.path.join(start_path, x)), x.lower()))
    except PermissionError:
        return f"{prefix}└── [权限被拒绝]\n"

    tree_str = ""
    for index, entry in enumerate(entries):
        # 跳过忽略的目录
        if entry in ignore_dirs:
            continue

        path = start_path / entry
        is_last = (index == len(entries) - 1)

        # 当前层级的连接线
        connector = "└── " if is_last else "├── "
        tree_str += f"{prefix}{connector}{entry}\n"

        if path.is_dir():
            # 下一层级的前缀
            extension = "    " if is_last else "│   "
            tree_str += generate_tree(
                path,
                prefix=prefix + extension,
                max_depth=max_depth,
                current_depth=current_depth + 1,
                ignore_dirs=ignore_dirs
            )

    return tree_str


def main():
    parser = argparse.ArgumentParser(description="生成目录树")
    parser.add_argument("root_dir", nargs="?", default=".", help="根目录路径（默认为当前目录）")
    parser.add_argument("-d", "--max-depth", type=int, help="限制遍历的最大深度")
    parser.add_argument("-i", "--ignore", action="append", help="要忽略的目录名（可多次使用）")
    parser.add_argument("-o", "--output", help="将树状图保存到指定文件")

    args = parser.parse_args()

    root_path = Path(args.root_dir).resolve()
    if not root_path.exists():
        print(f"错误：目录 '{root_path}' 不存在")
        return

    ignore_set = {'.git', '__pycache__', '.idea', '.vscode', 'node_modules', 'venv', 'env', 'dist', 'build'}
    if args.ignore:
        ignore_set.update(args.ignore)

    print(f"正在生成目录树: {root_path}")
    if args.max_depth:
        print(f"最大深度: {args.max_depth}")

    tree = f"{root_path.name}/\n"
    tree += generate_tree(root_path, max_depth=args.max_depth, ignore_dirs=ignore_set)

    # 输出结果
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(tree)
        print(f"\n目录树已保存至: {args.output}")
    else:
        print("\n" + tree)


if __name__ == "__main__":
    main()