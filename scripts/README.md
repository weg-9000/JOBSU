# scripts/ — 결정론 유틸 (플러그인)

LLM이 손으로 하던 결정론적 작업을 코드로 옮긴 계층. **정합성 보장 + 토큰 절감**이 목적이다.
**Python 3.8+만 있으면 된다 (stdlib만 사용, pip 설치 불필요).** `python` 또는 `python3` 중 있는 것을 쓴다.

스크립트는 플러그인 안에 있고 **데이터 폴더에 작용**한다. 데이터 폴더 위치는 `find_data_root()`가 결정:
`CLAUDE_PROJECT_DIR`(Claude Code가 전 OS에 주입) → 없으면 cwd에서 위로 `portfolio/` 탐색. `os.path`만 써서 Windows/macOS/Linux 공통.

## 스크립트

| 스크립트 | 하는 일 | 호출처 |
|---|---|---|
| `init_data.py` | 데이터 폴더 스캐폴딩(폴더 + defaults 복사 + INDEX 생성). 멱등 | `/init` |
| `rebuild_index.py` | frontmatter → `INDEX.md` 전량 재생성(카테고리 표·연결 맵·태그 역색인·보강 TODO) | `/exp-add` |
| `validate.py` | 정합성 검증: 태그 어휘(TAGS.md)·링크 대칭(activity↔projects)·참조 무결·중복 ID·INDEX 최신. 문제 있으면 exit 1 | `/exp-add`, `/retro` |
| `fit_score.py` | JD 적합도 % 산식(필수 weight 2 / 우대 1). LLM은 분류만, 산수는 스크립트 | `/company-analyze` |
| `on_portfolio_change.py` | PostToolUse 훅 엔트리. portfolio 편집 시 rebuild+validate 자동 실행 | `hooks/hooks.json` |
| `lib.py` | 공용: frontmatter 파서·경험 로더·TAGS 어휘 추출·데이터 루트 탐색 (직접 실행 안 함) | — |

## 사용 (플러그인 루트 기준)

```bash
python "$CLAUDE_PLUGIN_ROOT/scripts/init_data.py"           # 데이터 폴더 스캐폴딩
python "$CLAUDE_PLUGIN_ROOT/scripts/rebuild_index.py"       # INDEX.md 갱신
python "$CLAUDE_PLUGIN_ROOT/scripts/rebuild_index.py" --check  # 최신 여부만 확인(다르면 exit 1)
python "$CLAUDE_PLUGIN_ROOT/scripts/validate.py"            # 전체 정합성 검증
python "$CLAUDE_PLUGIN_ROOT/scripts/fit_score.py" matches.json  # 적합도 % 계산
```

경험을 추가/수정/삭제한 뒤에는 **항상** `rebuild_index.py` → `validate.py` 순으로 돌린다.

### fit_score.py 입력 JSON
```json
{"jds": [
  {"name": "[1] 포지션명", "items": [
    {"label": "요구역량", "tier": "필수", "strength": 1.0, "uncertain": false, "evidence": "car-01"}
  ]}
]}
```
`strength`: 충족=1.0, 일부=0.5, 미충족=0.0 · `tier`: 필수|우대 · `uncertain:true`면 0.5 잠정 + `^` 표기.

## 설계 원칙
- **frontmatter가 SSOT.** INDEX·검증 결과는 전부 거기서 파생. 스크립트는 원본을 만들지 않고 파생·검증만.
- **stdlib만.** 이식성을 위해 PyYAML 등 외부 의존성을 쓰지 않는다(`lib.py`에 최소 frontmatter 파서 내장).
- Windows cp949 콘솔에서도 출력이 깨지지 않게 stdout을 UTF-8로 강제(`lib.force_utf8`).
