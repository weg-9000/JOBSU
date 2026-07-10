"""
지원서 에이전트 공용 라이브러리.

경험 파일(frontmatter)을 SSOT로 삼아 INDEX 재생성·정합성 검증·적합도 산식이
공유하는 파싱/로딩 유틸. stdlib만 사용(PyYAML 등 pip 의존성 없음).

frontmatter 스키마는 플러그인의 templates/*.md 를 따른다.
"""
import os
import re
import sys
import glob


def force_utf8():
    """Windows cp949 콘솔에서도 한글·이모지 출력이 깨지지 않게 stdout/stderr를 UTF-8로."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except Exception:
                pass

# 카테고리 정의 (dir, ID prefix, 표시 라벨)
CATEGORIES = {
    "career":     {"dir": "career",     "prefix": "car-", "label": "경력"},
    "activities": {"dir": "activities", "prefix": "act-", "label": "대외활동"},
    "projects":   {"dir": "projects",   "prefix": "prj-", "label": "프로젝트"},
}

LIST_FIELDS = ("projects", "related", "tags", "tech")


def _strip_inline_comment(value):
    """따옴표로 시작하지 않는 스칼라/플로우에서 ' # 주석'을 제거."""
    v = value.strip()
    if v.startswith('"') or v.startswith("'"):
        return v
    return re.sub(r"\s+#.*$", "", v)


def _parse_scalar(v):
    v = v.strip()
    if v == "":
        return ""
    if (v[0] == '"' and v[-1] == '"') or (v[0] == "'" and v[-1] == "'"):
        return v[1:-1]
    low = v.lower()
    if low == "true":
        return True
    if low == "false":
        return False
    return v


def _parse_flow_list(v):
    """[a, b, c] 형태의 플로우 리스트 파싱."""
    inner = v.strip()[1:-1].strip()  # 대괄호 제거
    if not inner:
        return []
    out = []
    for part in inner.split(","):
        item = _parse_scalar(part)
        if item != "":
            out.append(item)
    return out


def parse_frontmatter(path):
    """마크다운 파일 최상단 --- ... --- 블록을 dict로 파싱.

    지원: 스칼라(문자열/불리언), 플로우 리스트([a, b]), 블록 리스트(- a).
    """
    with open(path, encoding="utf-8") as f:
        text = f.read()
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?", text, re.S)
    if not m:
        return {}
    lines = m.group(1).split("\n")
    data = {}
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        km = re.match(r"^([A-Za-z_][\w]*):\s*(.*)$", line)
        if not km:
            i += 1
            continue
        key, rest = km.group(1), km.group(2)
        rest_clean = _strip_inline_comment(rest).strip()
        if rest_clean.startswith("["):
            data[key] = _parse_flow_list(rest_clean)
        elif rest_clean == "":
            # 블록 리스트(- item) 후보
            block, j = [], i + 1
            while j < len(lines) and re.match(r"^\s*-\s+", lines[j]):
                item = re.sub(r"^\s*-\s+", "", lines[j])
                item = _strip_inline_comment(item)
                block.append(_parse_scalar(item))
                j += 1
            if block:
                data[key] = block
                i = j
                continue
            data[key] = ""
        else:
            data[key] = _parse_scalar(rest_clean)
        i += 1
    return data


def load_experiences(portfolio_dir):
    """career/activities/projects 의 경험 파일을 로드해 정규화된 dict 리스트로 반환.

    각 dict에 메타 필드 추가: _path(파일경로), _catkey(카테고리 키).
    리스트 필드(projects/related/tags/tech)는 항상 list로 정규화.
    id 없는 파일은 건너뛴다.
    """
    exps = []
    for catkey, meta in CATEGORIES.items():
        d = os.path.join(portfolio_dir, meta["dir"])
        if not os.path.isdir(d):
            continue
        for path in sorted(glob.glob(os.path.join(d, "*.md"))):
            fm = parse_frontmatter(path)
            if not fm.get("id"):
                continue
            fm["_path"] = path
            fm["_catkey"] = catkey
            for lf in LIST_FIELDS:
                val = fm.get(lf, [])
                if val == "" or val is None:
                    fm[lf] = []
                elif isinstance(val, str):
                    fm[lf] = [val]
                else:
                    fm[lf] = val
            exps.append(fm)
    return exps


def standard_tags(tags_md_path):
    """TAGS.md 에서 표준 태그 어휘와 폐기 태그를 추출.

    표준: 헤더 첫 칸이 '태그'인 표의 데이터 행 첫 칸.
    폐기: '~~태그~~' 취소선 표기.
    반환: (set(standard), set(deprecated))
    """
    standard, deprecated = set(), set()
    if not os.path.isfile(tags_md_path):
        return standard, deprecated
    with open(tags_md_path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    in_tag_table = False
    for line in lines:
        s = line.strip()
        for m in re.finditer(r"~~([^~]+)~~", s):
            deprecated.add(m.group(1).strip())
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            first = cells[0] if cells else ""
            if first == "태그":
                in_tag_table = True
                continue
            if re.match(r"^:?-{2,}:?$", first):  # 구분선
                continue
            if in_tag_table and first and first != "태그":
                standard.add(first)
        else:
            if s == "":
                in_tag_table = False
    return standard, deprecated


def find_data_root():
    """데이터 폴더(portfolio/·companies/·applications/의 부모)를 크로스플랫폼으로 찾는다.

    코드(플러그인)와 데이터(사용자 폴더)가 분리되므로, 스크립트 위치가 아니라
    실행 맥락에서 데이터 위치를 찾는다. os.path만 사용 → Windows/macOS/Linux 공통.
      1) Claude Code가 전 OS에 주입하는 CLAUDE_PROJECT_DIR (portfolio/ 있으면 채택)
      2) cwd에서 위로 올라가며 portfolio/ 탐색 (직접 CLI 실행 대비)
      3) 폴백: CLAUDE_PROJECT_DIR 또는 cwd (init 대상 등 아직 portfolio/ 없을 때)
    """
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    if env and os.path.isdir(os.path.join(env, "portfolio")):
        return env
    d = os.getcwd()
    while True:
        if os.path.isdir(os.path.join(d, "portfolio")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    return env or os.getcwd()


def find_portfolio_dir(start=None):
    """데이터 루트 아래 portfolio/ 경로를 반환(없으면 None)."""
    p = os.path.join(find_data_root(), "portfolio")
    return p if os.path.isdir(p) else None
