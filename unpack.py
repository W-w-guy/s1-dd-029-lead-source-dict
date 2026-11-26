# -*- coding: utf-8 -*-
"""以正确的文件名解压本交付包（解决 Linux 上 unzip 中文乱码）。

背景（已实测复现）：Windows 打的 zip 里文件名是 UTF-8，但 Linux 上的
Info-ZIP `unzip` 6.00 会按 CP437 解码，中文变成
  3000_线索来源字典.md  ->  3000_ч║┐ч┤вцЭец║РхнЧхЕ╕.md
随后 verify_3000.py 直接 FileNotFoundError。
本脚本用 Python 的 zipfile，它读 UTF-8 标志位，解出来是对的。

用法（把本文件与 zip 放同一目录，或直接在本目录运行）：
    python3 unpack.py                # 解到 ./out
    python3 unpack.py 目标目录        # 解到指定目录
    python3 unpack.py 包.zip 目标目录  # 指定包与目标
"""
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))


def find_zip():
    """找要解压的包：**先本目录，本目录没有再找上一级**。

    ★ 2026-11-20 Ubuntu 实测踩到的坑：最初写成「两层目录里取体积最大的 zip」，
      如果上一级恰好放着别的包（比如一个 1.4MB 的源码包），就会被误取，
      于是解出一堆无关文件、out 里没有本单交付物。所以必须按目录优先级找，
      不能按体积找；同一目录内多个 zip 时才用体积取大。
    """
    for d in (HERE, os.path.dirname(HERE)):
        if not os.path.isdir(d):
            continue
        cands = [(os.path.getsize(os.path.join(d, f)), os.path.join(d, f))
                 for f in os.listdir(d) if f.lower().endswith(".zip")]
        cands = [c for c in cands if os.path.isfile(c[1])]
        if cands:
            return max(cands)[1]
    return None


def main() -> int:
    args = sys.argv[1:]
    pkg = next((a for a in args if a.lower().endswith(".zip")), None)
    dirs = [a for a in args if not a.lower().endswith(".zip")]
    dst = dirs[0] if dirs else os.path.join(HERE, "out")
    if pkg is None:
        pkg = find_zip()
    if not pkg or not os.path.exists(pkg):
        print("找不到 .zip。请把包与本文件放同一目录，或直接指定：python3 unpack.py 包.zip 目标目录")
        return 2
    os.makedirs(dst, exist_ok=True)
    with zipfile.ZipFile(pkg) as z:
        names = z.namelist()
        z.extractall(dst)
    print("解压 %s -> %s，共 %d 个文件" % (os.path.basename(pkg), dst, len(names)))
    bad = [n for n in names if "\ufffd" in n or any(c in n for c in ("├", "┬", "ч", "х"))]
    print("乱码文件名：%d 个" % len(bad))
    print("下一步：cd %s && python3 verify_3000.py" % os.path.basename(dst))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
