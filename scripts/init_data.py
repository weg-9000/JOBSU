#!/usr/bin/env python
"""
데이터 폴더 스캐폴딩. 플러그인의 defaults/·templates/를 사용자 데이터 폴더로 복사한다.

대상 폴더 = CLAUDE_PROJECT_DIR(있으면) 또는 현재 작업 폴더(cwd).
플러그인 루트 = CLAUDE_PLUGIN_ROOT(있으면) 또는 이 스크립트의 조부모 폴더.
이미 있는 파일은 덮어쓰지 않는다(멱등). 크로스플랫폼(os.path/shutil).

사용:
    python scripts/init_data.py            # cwd(또는 CLAUDE_PROJECT_DIR)에 데이터 폴더 생성
    python scripts/init_data.py --force     # 기존 기본 파일도 덮어씀
"""
import os
import sys
import shutil
import subprocess

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8")
        except Exception:
            pass

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PLUGIN_ROOT = os.environ.get("CLAUDE_PLUGIN_ROOT") or os.path.dirname(SCRIPT_DIR)
TARGET = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()

DIRS = [
    "portfolio", "portfolio/career", "portfolio/activities", "portfolio/projects",
    "companies", "applications",
]
# (플러그인 defaults 경로, 데이터 폴더 대상 경로)
COPY = [
    ("defaults/TAGS.md",         "portfolio/TAGS.md"),
    ("defaults/profile.md",      "portfolio/profile.md"),
    ("defaults/CLAUDE.md",       "CLAUDE.md"),
    ("defaults/IMPROVEMENTS.md", "IMPROVEMENTS.md"),
]


def main():
    force = "--force" in sys.argv[1:]
    print(f"플러그인: {PLUGIN_ROOT}")
    print(f"데이터 폴더: {TARGET}")

    created, skipped = [], []
    for d in DIRS:
        path = os.path.join(TARGET, d)
        if not os.path.isdir(path):
            os.makedirs(path, exist_ok=True)
            created.append(d + "/")

    # .gitkeep (빈 폴더 유지용)
    for d in ("portfolio/career", "portfolio/activities", "portfolio/projects",
              "companies", "applications"):
        keep = os.path.join(TARGET, d, ".gitkeep")
        if not os.path.exists(keep):
            open(keep, "w").close()

    for src_rel, dst_rel in COPY:
        src = os.path.join(PLUGIN_ROOT, src_rel)
        dst = os.path.join(TARGET, dst_rel)
        if not os.path.isfile(src):
            print(f"  경고: 기본 파일 없음 {src}")
            continue
        if os.path.exists(dst) and not force:
            skipped.append(dst_rel)
            continue
        shutil.copyfile(src, dst)
        created.append(dst_rel)

    # INDEX.md 생성 (rebuild_index 가 TARGET 을 데이터 루트로 인식하도록 cwd=TARGET)
    rebuild = os.path.join(SCRIPT_DIR, "rebuild_index.py")
    env = dict(os.environ, CLAUDE_PROJECT_DIR=TARGET)
    r = subprocess.run([sys.executable, rebuild], cwd=TARGET, env=env,
                       capture_output=True, text=True, encoding="utf-8")
    index_ok = r.returncode == 0

    print("\n생성:")
    for c in created:
        print("  + " + c)
    if skipped:
        print("건너뜀(이미 있음, --force로 덮어쓰기):")
        for s in skipped:
            print("  = " + s)
    print(f"\nINDEX.md: {'생성됨' if index_ok else '실패 — ' + r.stderr.strip()}")
    print("\n완료. 다음: portfolio/profile.md 를 채우고 /jobsu:exp-add 로 경험을 추가하세요.")
    return 0 if index_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
