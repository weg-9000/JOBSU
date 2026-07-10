<div align="center">

# JOBSU

**근거 기반 지원서(이력서·자기소개서) 3단계 에이전트 — Claude Code 플러그인**

내 경험을 한 번 STAR 구조로 정리해두면, 기업마다 JD를 넣어 문항별 최적 답안을 뽑아냅니다.
없는 경험은 지어내지 않고, 모든 산출물은 한국어입니다.

![Claude Code Plugin](https://img.shields.io/badge/Claude_Code-Plugin-5A3FD6)
![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB)
![Platform](https://img.shields.io/badge/Platform-Windows_%7C_macOS_%7C_Linux-444)
![License](https://img.shields.io/badge/License-MIT-green)

</div>

---

## 무엇인가

이력서·자소서를 **근거 있게** 써주는 에이전트입니다. 핵심은 **엔진(플러그인)과 데이터(개인 폴더)의 분리**입니다.

- **엔진** = 이 플러그인. 스킬·스크립트·에이전트만 담고, 설치·업데이트·재사용됩니다.
- **데이터** = 사용자 폴더(`portfolio/`·`companies/`·`applications/`). 경험·기업분석·답안이 여기 쌓입니다.

한 번 정리한 경험은 기업이 몇 곳이든 재사용되고, 답안은 반드시 저장된 경험에 근거합니다.

## 목차

- [설치 및 시작](#설치-및-시작)
- [3단계 흐름](#3단계-흐름)
- [스킬](#스킬)
- [아키텍처](#아키텍처-3계층)
- [훅 (선택)](#훅-선택)
- [버전 관리 (자동)](#버전-관리-자동)
- [폴더 구조](#폴더-구조)
- [요구사항](#요구사항)

## 설치 및 시작

```bash
# 1) GitHub 마켓플레이스에서 설치 (배포용)
/plugin marketplace add weg-9000/JOBSU
/plugin install jobsu@jobsu-plugins

#    또는 로컬 개발/사용
claude --plugin-dir /path/to/jobsu

# 2) 데이터 폴더로 쓸 위치에서 Claude Code 를 열고 스캐폴딩
/jobsu:init

# 3) 프로필 작성 후 경험 추가 시작
#    - portfolio/profile.md 채우기
#    - portfolio/TAGS.md 의 A(직무·도메인) 카테고리를 본인 직군에 맞게 교체
/jobsu:exp-add
```

## 3단계 흐름

```
[1단계] portfolio/     내 경험 원본(진실 공급원). 기업 무관, 재사용.
[2단계] companies/     기업별 JD·비전 분석 + 적합도 매칭. 기업마다 폴더 1개.
[3단계] applications/  문항별 최적 답안. 1+2 를 결합해 생성(누적 아카이브).
```

핵심 규칙: **없는 경험은 지어내지 않는다.** 답안은 반드시 `portfolio/` 의 경험에 근거합니다.

## 스킬

설치 후 `/jobsu:<이름>` 으로 실행합니다.

| 스킬 | 언제 | 무엇 |
|---|---|---|
| `init` | 제일 먼저 (폴더당 1회) | 데이터 폴더 스캐폴딩(portfolio/companies/applications + 기본 파일) |
| `exp-add` | 경험이 생기면 | 경험을 STAR + 역량 태그 구조로 추가 (1단계) |
| `company-analyze` | 지원할 기업이 생기면 | JD·비전 분석 + 적합도 매칭. JD 여러 개면 적합도 비교 (2단계) |
| `answer` | 문항을 쓸 때 | 경험 매칭 → 방향 제안(확인) → 답안 초안 (3단계) |
| `retro` | 한 기업을 끝낸 뒤 | 산출물·시스템 자체 평가 및 정리 |

## 아키텍처 (3계층)

역할을 나눠 **토큰 절감과 정합성**을 동시에 확보합니다.

| 계층 | 위치 | 역할 |
|---|---|---|
| 스킬 | `skills/` | 사람이 개입하는 판단(재조립·선별·톤·확인 게이트) |
| 스크립트 | `scripts/` | 결정론 작업(INDEX 재생성·정합성 검증·적합도 산식). LLM 대신 코드로 → 토큰 절감·드리프트 0 |
| 에이전트 | `agents/` | 읽기 무거운 탐색(로스터 스캔·JD 파싱)을 서브에이전트로 격리 → 메인 대화 오염 방지 |

데이터 폴더 위치는 스크립트가 `CLAUDE_PROJECT_DIR`(Claude Code 주입) 또는 cwd 상향탐색으로 자동 인식합니다.
`os.path` 만 써서 Windows/macOS/Linux 공통. 자세히는 [`scripts/README.md`](scripts/README.md).

## 훅 (선택)

[`hooks/hooks.json`](hooks/hooks.json) 의 PostToolUse 훅이 `portfolio/**` 파일 편집 시 **INDEX 재생성 + 정합성 검증을 자동 실행**합니다. 스킬을 거치지 않은 수동 편집에서도 드리프트를 막습니다. `python3`/`python` 폴백과 `${CLAUDE_PLUGIN_ROOT}` 로 크로스플랫폼이며, 도구를 절대 차단하지 않고 실패해도 무해하게 넘어갑니다. bash 가 필요하므로(순수 Windows PowerShell 예외) 훅은 선택입니다 — 스킬이 이미 스크립트를 호출하므로 훅 없이도 정합성은 유지됩니다.

## 버전 관리 (자동)

`main` 에 기능 변경이 push 되면 GitHub Action([`.github/workflows/version-bump.yml`](.github/workflows/version-bump.yml))이 patch 버전을 자동으로 올립니다.

- **누가 push해도** 버전이 오릅니다 — 특정 관리자가 수동으로 버전을 올릴 필요가 없습니다.
- 사용자는 Claude Code 시작 시 자동으로, 또는 `/plugin marketplace update jobsu-plugins` 로 최신을 받습니다.
- `GITHUB_TOKEN` 으로 push 하므로 워크플로가 재트리거되지 않아 무한 루프가 없습니다.
- 수동으로 올릴 때: `python scripts/bump_version.py` (또는 `--set X.Y.Z`).

## 폴더 구조

플러그인(엔진):

```
.claude-plugin/  plugin.json · marketplace.json (self-host 마켓플레이스)
skills/          init · exp-add · company-analyze · answer · retro
agents/          experience-matcher · company-researcher
scripts/         lib · rebuild_index · validate · fit_score · init_data · on_portfolio_change · bump_version
templates/       career · activity · project (경험 작성 템플릿)
defaults/        TAGS.md · profile.md · CLAUDE.md · IMPROVEMENTS.md (init 이 데이터 폴더로 복사)
hooks/           hooks.json
.github/         workflows/version-bump.yml
```

데이터 폴더(`/jobsu:init` 이 생성):

```
CLAUDE.md                운영 규칙(항상 로드)
IMPROVEMENTS.md          시스템 개선 로그
portfolio/
  profile.md  TAGS.md  INDEX.md(자동 생성)
  career/ activities/ projects/   경험 파일
companies/               기업 분석
applications/            생성한 답안 아카이브
```

## 요구사항

- **Claude Code** (플러그인·스킬·훅 지원 버전)
- **Python 3.8+** — 표준 라이브러리만 사용, `pip` 설치 불필요. `python` 또는 `python3` 중 있는 것을 사용.

## 라이선스

[MIT](LICENSE)
