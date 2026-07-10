#!/usr/bin/env python
"""plugin.json 의 version(patch)을 +1 하고 marketplace.json 도 같은 값으로 동기화한다.

CI(.github/workflows/version-bump.yml)가 main push 마다 자동 실행한다
→ 특정 사람이 아니라 **누가 push해도** 버전이 오르고 사용자에게 업데이트가 나간다.
stdlib만 사용. 로컬 수동 실행도 가능: python scripts/bump_version.py [--set X.Y.Z]

출력: 새 버전 문자열(stdout). version 필드를 못 찾으면 exit 1.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(ROOT, ".claude-plugin", "plugin.json")
MARKET = os.path.join(ROOT, ".claude-plugin", "marketplace.json")
VER_RE = re.compile(r'("version"\s*:\s*")(\d+)\.(\d+)\.(\d+)(")')


def _set_all(text, new):
    return VER_RE.sub(lambda m: f"{m.group(1)}{new}{m.group(5)}", text)


def main():
    forced = None
    if "--set" in sys.argv:
        forced = sys.argv[sys.argv.index("--set") + 1]

    with open(PLUGIN, encoding="utf-8") as f:
        ptext = f.read()
    m = VER_RE.search(ptext)
    if not m:
        print("plugin.json 에서 version 을 찾지 못했습니다.", file=sys.stderr)
        return 1

    if forced:
        new = forced
    else:
        major, minor, patch = int(m.group(2)), int(m.group(3)), int(m.group(4))
        new = f"{major}.{minor}.{patch + 1}"

    with open(PLUGIN, "w", encoding="utf-8") as f:
        f.write(_set_all(ptext, new))

    if os.path.isfile(MARKET):
        with open(MARKET, encoding="utf-8") as f:
            mtext = f.read()
        with open(MARKET, "w", encoding="utf-8") as f:
            f.write(_set_all(mtext, new))

    print(new)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
