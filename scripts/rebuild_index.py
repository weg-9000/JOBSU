#!/usr/bin/env python
"""
portfolio/INDEX.md 를 경험 파일 frontmatter로부터 결정론적으로 재생성한다.

INDEX 는 원본이 아니라 frontmatter의 파생 뷰(derived view). 이 스크립트가
SSOT(경험 파일)를 스캔해 4개 섹션(카테고리 표 / 연결 맵 / 태그별 인덱스 /
보강 TODO)을 전부 다시 산출한다. 손으로 한 줄 끼워넣기 금지 → drift 구조적 차단.

사용:
    python scripts/rebuild_index.py            # INDEX.md 갱신
    python scripts/rebuild_index.py --check     # 갱신 없이, 재생성 결과와 현재 파일이 같은지만 확인(다르면 exit 1)
"""
import sys
import os
import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import CATEGORIES, load_experiences, find_portfolio_dir, force_utf8  # noqa: E402

force_utf8()


def _quant_mark(exp):
    return "O" if exp.get("quant") is True else "△"


def _star_mark(exp):
    return "O" if exp.get("star_ready") is True else "X"


def _tags_summary(exp):
    tags = exp.get("tags", [])
    return ", ".join(tags) if tags else "—"


def _empty_row(cols):
    cells = ["_(비어 있음 — `/exp-add`로 추가)_"] + [""] * (cols - 1)
    return "| " + " | ".join(cells) + " |"


def build_index(exps):
    by_cat = {k: [] for k in CATEGORIES}
    for e in exps:
        by_cat[e["_catkey"]].append(e)
    for k in by_cat:
        by_cat[k].sort(key=lambda e: e.get("id", ""))

    out = []
    w = out.append

    w("# 경험 인덱스")
    w("")
    w("> 모든 경험을 검색·매칭하기 위한 색인. 3단계 `/answer`가 여기서 후보를 찾는다.")
    w("> 경험은 3개 카테고리로 분리되며, 활동↔프로젝트는 양방향으로 연결된다.")
    w("> 태그 어휘는 `portfolio/TAGS.md`(표준 용어집)를 따른다. INDEX는 경험 frontmatter의 파생물 — 손으로 고치지 말고 `python scripts/rebuild_index.py`로 재생성.")
    today = datetime.date.today().isoformat()
    w(f"> 최종 갱신: {today} — scripts/rebuild_index.py 자동 생성 (경험 {len(exps)}건)")
    w("")
    w("## 카테고리 구조")
    w("```")
    w("career/      car-*   경력 (인턴·연구실·군)")
    w("activities/  act-*   대외활동 (동아리·서포터즈·연수·연합)")
    w("projects/    prj-*   프로젝트 (구체 산출물)")
    w("연결: 프로젝트 frontmatter `activity:` ↔ 활동 frontmatter `projects:[]`, 그 외 `related:[]`")
    w("```")
    w("")

    # 경력
    w("## 경력 (career)")
    w("| ID | 제목 | 기간 | 역량 태그 | 정량 | STAR |")
    w("|----|------|------|-----------|:----:|:----:|")
    if by_cat["career"]:
        for e in by_cat["career"]:
            w(f"| {e.get('id','')} | {e.get('title','')} | {e.get('period','')} "
              f"| {_tags_summary(e)} | {_quant_mark(e)} | {_star_mark(e)} |")
    else:
        w(_empty_row(6))
    w("")

    # 대외활동
    w("## 대외활동 (activities)")
    w("| ID | 제목 | 기간 | 하위 프로젝트 | 역량 태그 | 정량 | STAR |")
    w("|----|------|------|---------------|-----------|:----:|:----:|")
    if by_cat["activities"]:
        for e in by_cat["activities"]:
            subs = ", ".join(e.get("projects", [])) or "—"
            w(f"| {e.get('id','')} | {e.get('title','')} | {e.get('period','')} "
              f"| {subs} | {_tags_summary(e)} | {_quant_mark(e)} | {_star_mark(e)} |")
    else:
        w(_empty_row(7))
    w("")

    # 프로젝트
    w("## 프로젝트 (projects)")
    w("| ID | 제목 | 기간 | 소속 활동 | 역량 태그 | 정량 | STAR |")
    w("|----|------|------|-----------|-----------|:----:|:----:|")
    if by_cat["projects"]:
        for e in by_cat["projects"]:
            act = e.get("activity", "") or "—"
            w(f"| {e.get('id','')} | {e.get('title','')} | {e.get('period','')} "
              f"| {act} | {_tags_summary(e)} | {_quant_mark(e)} | {_star_mark(e)} |")
    else:
        w(_empty_row(7))
    w("")
    w("범례: O 충족 · △ 일부(보강 권장) · X 미작성 · ? 확인 필요")
    w("")

    # 연결 맵 (활동 → 프로젝트)
    w("## 연결 맵 (활동 → 프로젝트)")
    links = []
    for e in by_cat["activities"]:
        subs = e.get("projects", [])
        if subs:
            links.append(f"- **{e.get('id','')}** {e.get('title','')} → " + ", ".join(subs))
    if links:
        out.extend(links)
    else:
        w("- _(활동↔프로젝트 연결 없음)_")
    w("")

    # 태그별 인덱스 (역색인)
    w("## 태그별 인덱스 (질문 매칭용)")
    tag_index = {}
    for e in exps:
        for t in e.get("tags", []):
            tag_index.setdefault(t, []).append(e.get("id", ""))
    if tag_index:
        for t in sorted(tag_index):
            ids = ", ".join(sorted(tag_index[t]))
            w(f"- **{t}** → {ids}")
    else:
        w("- _(경험을 추가하면 태그 역색인이 여기 생성됨)_")
    w("")

    # 보강 필요 (TODO)
    w("## 보강 필요 (TODO)")
    todos = []
    for e in exps:
        flags = []
        if e.get("quant") is not True:
            flags.append("정량 보강")
        if e.get("star_ready") is not True:
            flags.append("STAR 미완성")
        if flags:
            todos.append(f"- {e.get('id','')} {e.get('title','')} — " + " · ".join(flags))
    if todos:
        out.extend(todos)
    else:
        w("- _(정량 누락·STAR 미완성 항목 없음)_")
    w("")

    return "\n".join(out) + "\n"


def main():
    check_only = "--check" in sys.argv[1:]
    portfolio = find_portfolio_dir()
    if not portfolio:
        print("ERROR: portfolio/ 디렉토리를 찾을 수 없습니다.", file=sys.stderr)
        return 2
    exps = load_experiences(portfolio)
    new_content = build_index(exps)
    index_path = os.path.join(portfolio, "INDEX.md")

    if check_only:
        current = ""
        if os.path.isfile(index_path):
            with open(index_path, encoding="utf-8") as f:
                current = f.read()
        if current.strip() == new_content.strip():
            print(f"OK: INDEX.md 는 최신입니다 (경험 {len(exps)}건).")
            return 0
        print("DRIFT: INDEX.md 가 frontmatter와 다릅니다. "
              "`python scripts/rebuild_index.py` 로 재생성하세요.", file=sys.stderr)
        return 1

    with open(index_path, "w", encoding="utf-8") as f:
        f.write(new_content)
    n_tags = len({t for e in exps for t in e.get("tags", [])})
    print(f"INDEX.md 재생성 완료: 경험 {len(exps)}건, 태그 {n_tags}종.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
