# -*- coding: utf-8 -*-
"""
将明文暗号转换成《寄往 2027》使用的 SHA-256 哈希。

只使用 Python 标准库。推荐直接双击项目根目录的
「生成暗号哈希.bat」，不用自己敲命令。
"""

from __future__ import annotations

import argparse
import hashlib
import re
import unicodedata
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / "assets" / "js" / "config.js"
HASH_PATTERN = re.compile(r"(passcodeSha256\s*:\s*')([^']*)(')")


def normalize_secret(value: str) -> str:
    """与网页端保持一致：NFKC 规范化后去掉首尾空白。"""
    return unicodedata.normalize("NFKC", value).strip()


def sha256_hex(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def read_secret(from_argument: str | None) -> str | None:
    if from_argument is not None:
        normalized = normalize_secret(from_argument)
        if not normalized:
            print("\n暗号不能为空。")
            return None
        return normalized

    print("请输入新的暗号，输完按回车。下面会显示出来方便你核对：")
    first = input("暗号：")
    normalized = normalize_secret(first)

    if not normalized:
        print("\n暗号不能为空。")
        return None

    second = input("再输入一次确认：")
    if normalize_secret(second) != normalized:
        print("\n两次输入不一致，没有修改任何文件。")
        return None

    return normalized


def ask_yes_no(prompt: str) -> bool:
    try:
        answer = input(prompt).strip().lower()
    except (EOFError, KeyboardInterrupt):
        return False
    return answer in {"y", "yes", "是"}


def update_config(hash_value: str) -> bool:
    if not CONFIG_PATH.exists():
        print(f"\n找不到配置文件：{CONFIG_PATH}")
        return False

    source = CONFIG_PATH.read_text(encoding="utf-8")
    if HASH_PATTERN.search(source) is None:
        print("\nconfig.js 里找不到 passcodeSha256 字段，请检查文件是否完整。")
        return False

    updated, count = HASH_PATTERN.subn(
        lambda match: f"{match.group(1)}{hash_value}{match.group(3)}",
        source,
        count=1,
    )

    if count != 1:
        print("\n写入失败：没有找到唯一的 passcodeSha256 字段。")
        return False

    # newline="" avoids silently converting the whole file to CRLF on Windows.
    with CONFIG_PATH.open("w", encoding="utf-8", newline="") as handle:
        handle.write(updated)

    line_number = next(
        (
            index
            for index, line in enumerate(updated.splitlines(), start=1)
            if HASH_PATTERN.search(line)
        ),
        None,
    )

    print(f"\n已写入：{CONFIG_PATH}")
    if line_number:
        print(f"对应行号：第 {line_number} 行")
    print("\n如果网页已经打开过，请把这个站点的标签页全部关掉，再重新打开。")
    print("（已解锁状态存在 sessionStorage 里，不关标签页可能仍会跳过门禁。）")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(
        description="把明文暗号转换成 config.js 需要的 SHA-256 哈希。"
    )
    parser.add_argument(
        "--text",
        "-t",
        help="直接从命令行传入暗号。仅建议测试时使用，正常使用请直接双击 bat。",
    )
    output_group = parser.add_mutually_exclusive_group()
    output_group.add_argument(
        "--write",
        action="store_true",
        help="生成后自动写入 config.js，不再询问。",
    )
    output_group.add_argument(
        "--no-write",
        action="store_true",
        help="只显示哈希，不修改 config.js。",
    )
    args = parser.parse_args()

    print("=" * 58)
    print("《寄往 2027》暗号哈希工具")
    print("SHA-256 · 与网页端使用完全相同的规范化方式")
    print("=" * 58)

    secret = read_secret(args.text)
    if secret is None:
        return 1

    digest = sha256_hex(secret)

    print("\n" + "-" * 58)
    print("你的 SHA-256 哈希值（64 位）：\n")
    print(digest)
    print("\n" + "-" * 58)
    print("这串就是要填进 config.js 的 passcodeSha256。")
    print("注意：哈希不可逆，明文暗号自己另外记好。")

    if args.no_write:
        print(f"\n没有修改配置文件。文件位置：\n{CONFIG_PATH}")
        return 0

    should_write = args.write
    if not args.write:
        should_write = ask_yes_no(
            "\n要自动写入 config.js 吗？输入 y 回车写入；直接回车只看哈希："
        )

    if not should_write:
        print(f"\n未写入。你可以手动修改：\n{CONFIG_PATH}")
        return 0

    return 0 if update_config(digest) else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\n已取消，没有修改文件。")
        raise SystemExit(130)
