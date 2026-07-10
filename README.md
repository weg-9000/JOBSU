# JOBSU — 지원서 에이전트 (Claude Code 플러그인)

이력서·자기소개서를 **근거 있게** 써주는 3단계 에이전트. 내 경험을 한 번 정리해두면, 기업마다 JD를 넣고 문항별 최적 답안을 뽑아냅니다. 모든 산출물은 한국어입니다.

**엔진(이 플러그인)과 데이터(개인 폴더)를 분리**합니다. 플러그인은 스킬·스크립트·에이전트만 담고, 경험·기업·답안 같은 개인 데이터는 사용자 폴더에 쌓입니다.

## 설치 & 시작

```bash
# 1a) GitHub 마켓플레이스에서 설치 (배포용)
/plugin marketplace add <owner>/<repo>       # 이 레포를 마켓플레이스로 추가
/plugin install jobsu@jobsu-plugins           # 플러그인 설치

# 1b) 또는 로컬 개발/사용 — 플러그인 폴더를 지정해 실행
claude --plugin-dir /path/to/jobsu

# 2) 데이터 폴더로 쓸 위치에서 Claude Code를 열고, 데이터 폴더를 스캐폴딩
/jobsu:init

# 3) 프로필 채우고 경험 추가 시작
#    - portfolio/profile.md 작성
#    - portfolio/TAGS.md 의 A(직무·도메인)를 본인 직군에 맞게 교체
/jobsu:exp-add
```

> **업데이트**: 시작 시 자동 감지(또는 `/plugin marketplace update jobsu-plugins`). 릴리스마다 `plugin.json`의 `version`을 올린다(안 올리면 사용자가 갱신을 못 받음).

> **요구사항**: Python 3.8+ (표준 라이브러리만, pip 설치 불필요). Windows/macOS/Linux 공통. `python` 또는 `python3` 중 있는 것을 사용.

## 3단계 흐름

```
[1단계] portfolio/     내 경험 원본(진실 공급원). 기업 무관, 재사용.
[2단계] companies/     기업별 JD·비전 분석 + 적합도 매칭. 기업마다 폴더 1개.
[3단계] applications/  문항별 최적 답안. 1+2를 결합해 생성(누적 아카이브).
```
핵심 규칙: **없는 경험은 지어내지 않는다.** 답안은 반드시 `portfolio/`의 경험에 근거.

## 스킬 (설치 후 `/jobsu:<이름>`)

| 스킬 | 언제 | 무엇 |
|---|---|---|
| `init` | 제일 먼저(폴더당 1회) | 데이터 폴더 스캐폴딩(portfolio/companies/applications + 기본 파일) |
| `exp-add` | 경험이 생기면 | 경험을 STAR + 역량 태그로 추가 (1단계) |
| `company-analyze` | 지원할 기업이 생기면 | JD·비전 분석 + 적합도 매칭. JD 여러 개면 적합도 비교 (2단계) |
| `answer` | 문항을 쓸 때 | 경험 매칭 → 방향 제안(확인) → 답안 초안 (3단계) |
| `retro` | 한 기업 끝낸 뒤 | 산출물·시스템 자체 평가 + 정리 |

## 아키텍처 (3계층)

- **스킬** (`skills/`) — 사람이 개입하는 판단(재조립·선별·톤·확인 게이트).
- **스크립트** (`scripts/`) — 결정론 작업(INDEX 재생성·정합성 검증·적합도 산식). LLM이 손으로 하던 걸 코드로 → 토큰↓·드리프트 0. 데이터 폴더는 `CLAUDE_PROJECT_DIR`/cwd로 자동 인식. 자세히는 [`scripts/README.md`](scripts/README.md).
- **에이전트** (`agents/`) — 읽기 무거운 탐색(로스터 스캔·JD 파싱)을 서브에이전트로 격리 → 메인 대화가 안 부풂.

## 훅 (선택)

[`hooks/hooks.json`](hooks/hooks.json)의 PostToolUse 훅이 `portfolio/**` 파일을 편집하면 **INDEX 재생성 + 정합성 검증을 자동 실행**합니다(스킬을 안 거친 수동 편집도 드리프트 0). `python3`/`python` 폴백 + `${CLAUDE_PLUGIN_ROOT}`로 크로스플랫폼. 도구를 절대 차단하지 않고 실패해도 graceful. bash가 필요하므로(순수 Windows PowerShell 예외) 훅은 선택 — 스킬이 이미 스크립트를 호출하므로 훅 없이도 정합성은 유지됩니다.

## 플러그인 폴더 구조

```
.claude-plugin/plugin.json   매니페스트
skills/    init · exp-add · company-analyze · answer · retro
agents/    experience-matcher · company-researcher
scripts/   lib · rebuild_index · validate · fit_score · init_data · on_portfolio_change
templates/ career · activity · project (경험 작성 템플릿)
defaults/  TAGS.md · profile.md · CLAUDE.md · IMPROVEMENTS.md (init이 데이터 폴더로 복사)
hooks/hooks.json
```

## 데이터 폴더 구조 (`/jobsu:init`이 생성)

```
CLAUDE.md                운영 규칙(항상 로드)
IMPROVEMENTS.md          시스템 개선 로그
portfolio/
  profile.md  TAGS.md  INDEX.md(자동 생성)
  career/ activities/ projects/   경험 파일
companies/               기업 분석
applications/            생성한 답안 아카이브
```
