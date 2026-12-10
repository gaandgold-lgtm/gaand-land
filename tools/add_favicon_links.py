#!/usr/bin/env python3
"""루트의 모든 .html (google*/naver* 소유확인 파일 제외) <head>에 파비콘 링크 4줄 삽입."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BLOCK = (
    '<link rel="icon" href="/favicon.ico" sizes="any">\n'
    '<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">\n'
    '<link rel="icon" type="image/png" sizes="192x192" href="/favicon-192x192.png">\n'
    '<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">\n'
)


def skip(name):
    low = name.lower()
    return low.startswith("google") or low.startswith("naver")


def main(apply=False):
    files = sorted(f for f in os.listdir(ROOT)
                   if f.lower().endswith((".html", ".htm")) and not skip(f))
    changed, already, failed = [], [], []
    for f in files:
        p = os.path.join(ROOT, f)
        src = open(p, encoding="utf-8").read()
        if 'href="/favicon.ico"' in src:
            already.append(f)
            continue
        if "</head>" not in src:
            failed.append(f)
            continue
        m = re.search(r'[ \t]*<link rel="stylesheet"', src)
        if m:
            # 스타일시트 줄의 들여쓰기에 맞춰 그 앞에 넣는다
            indent = m.group(0)[:len(m.group(0)) - len(m.group(0).lstrip())]
            ins = "".join(indent + line + "\n" for line in BLOCK.strip().split("\n"))
            out = src[:m.start()] + ins + src[m.start():]
        else:
            idx = src.index("</head>")
            ins = BLOCK
            if src[:idx].endswith("\n"):
                out = src[:idx] + ins + src[idx:]
            else:
                out = src[:idx] + "\n" + ins + src[idx:]
        if apply:
            open(p, "w", encoding="utf-8").write(out)
        changed.append(f)
    print(f"대상 {len(files)}개 / {'삽입' if apply else '삽입예정'} {len(changed)}개 / "
          f"이미있음 {len(already)}개 / head없음 {len(failed)}개")
    if failed:
        print("head 없음:", failed)
    return changed, failed


if __name__ == "__main__":
    main(apply="--apply" in sys.argv)
