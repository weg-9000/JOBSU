#!/usr/bin/env python
"""
포트폴리오 정합성 검증 (drift 탐지). 규칙 준수에 의존하던 self-check를 결정론으로 보장.

검사 항목:
  1. 태그 어휘   — 모든 tags 가 TAGS.md 표준 어휘에 있는가 / 폐기 태그를 쓰지 않는가
  2. 링크 대칭   — 프로젝트 activity ↔ 활동 projects[] 가 양쪽에 다 있는가
  3. ID 규칙     — id prefix 가 카테고리와 일치하는가 / 중복 ID 없는가
  4. 참조 무결   — activity/projects/related 가 실재하는 ID를 가리키는가
  5. INDEX 최신  — rebuild_index.py --check (INDEX 수==파일 수 포함)

사용:
    python scripts/validate.py            # 전체 검증, 문제 있으면 exit 1
"""
import sys
import os
import subprocess

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import (  # noqa: E402
    CATEGORIES, load_experiences, standard_tags, find_portfolio_dir, force_utf8,
)

force_utf8()


def main():
    portfolio = find_portfolio_dir()
    if not portfolio:
        print("ERROR: portfolio/ 디렉토리를 찾을 수 없습니다.", file=sys.stderr)
        return 2

    exps = load_experiences(portfolio)
    errors, warnings = [], []

    ids = {e["id"]: e for e in exps}

    # 0. 중복 ID
    seen = {}
    for e in exps:
        seen.setdefault(e["id"], []).append(e["_path"])
    for _id, paths in seen.items():
        if len(paths) > 1:
            errors.append(f"[중복 ID] {_id} 가 {len(paths)}개 파일에 있음: " + ", ".join(paths))

    # 1. ID prefix ↔ 카테고리
    for e in exps:
        prefix = CATEGORIES[e["_catkey"]]["prefix"]
        if not str(e["id"]).startswith(prefix):
            errors.append(f"[ID 규칙] {e['id']} 는 {e['_catkey']} 폴더인데 prefix '{prefix}' 아님: {e['_path']}")

    # 2. 태그 어휘
    std, deprecated = standard_tags(os.path.join(portfolio, "TAGS.md"))
    if not std:
        warnings.append("[태그] TAGS.md 에서 표준 어휘를 못 읽음 — 태그 검증 건너뜀")
    else:
        for e in exps:
            for t in e.get("tags", []):
                if t in deprecated:
                    errors.append(f"[태그 폐기] {e['id']} 가 폐기 태그 '{t}' 사용 (TAGS.md 대체어 참조)")
                elif t not in std:
                    errors.append(f"[태그 미정의] {e['id']} 의 '{t}' 는 TAGS.md 에 없음 (먼저 정의 필요)")

    # 3. 링크 대칭 + 참조 무결
    for e in exps:
        # 프로젝트 → 활동
        act = e.get("activity", "")
        if act:
            if act not in ids:
                errors.append(f"[참조 깨짐] {e['id']} 의 activity '{act}' 가 존재하지 않음")
            else:
                back = ids[act].get("projects", [])
                if e["id"] not in back:
                    errors.append(f"[링크 비대칭] {e['id']}.activity={act} 인데 {act}.projects 에 {e['id']} 없음")
        # 활동 → 프로젝트
        for pid in e.get("projects", []):
            if pid not in ids:
                errors.append(f"[참조 깨짐] {e['id']} 의 projects 항목 '{pid}' 가 존재하지 않음")
            else:
                if ids[pid].get("activity", "") != e["id"]:
                    errors.append(f"[링크 비대칭] {e['id']}.projects 에 {pid} 있는데 {pid}.activity != {e['id']}")
        # related 참조
        for rid in e.get("related", []):
            if rid not in ids:
                warnings.append(f"[참조 주의] {e['id']} 의 related '{rid}' 가 존재하지 않음")

    # 5. INDEX 최신 여부
    rebuild = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rebuild_index.py")
    r = subprocess.run([sys.executable, rebuild, "--check"],
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        errors.append("[INDEX drift] " + (r.stderr.strip() or "INDEX.md 가 최신이 아님"))

    # 리포트
    print(f"검증 대상: 경험 {len(exps)}건")
    for w in warnings:
        print("  [경고] " + w)
    for e in errors:
        print("  [오류] " + e)
    if not errors:
        print("PASS: 정합성 검증 통과" + (f" (경고 {len(warnings)}건)" if warnings else ""))
        return 0
    print(f"\nFAIL: 오류 {len(errors)}건. 위 항목을 고친 뒤 재검증하세요.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
