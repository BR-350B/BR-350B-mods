"""Calculate filename, byte size and SHA-256 for catalog.json.

Usage:
    python hash_file.py path/to/mod.scs path/to/mod_v1.0.zip
"""

import hashlib
import json
from pathlib import Path
import sys


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            sha.update(chunk)
    return sha.hexdigest()


def main():
    if len(sys.argv) < 2:
        print("用法: python hash_file.py 文件路径 [更多文件路径...]")
        print("示例: python hash_file.py D:/Downloads/my_mod_v1.0.scs")
        raise SystemExit(1)

    for arg in sys.argv[1:]:
        path = Path(arg)
        if not path.is_file():
            print(f"[跳过] 找不到文件：{path}")
            continue
        info = {
            "filename": path.name,
            "bytes": path.stat().st_size,
            "sha256": digest(path),
        }
        print(f"\n文件：{path.name}")
        print("把下面这段（含前后的逗号按位置加好）复制到 catalog.json 对应版本的 {} 里：")
        print('"archive": {')
        print(f'  "filename": {json.dumps(info["filename"], ensure_ascii=False)},')
        print(f'  "bytes": {info["bytes"]},')
        print(f'  "sha256": "{info["sha256"]}"')
        print('}')
        print("-" * 60)


if __name__ == "__main__":
    main()
