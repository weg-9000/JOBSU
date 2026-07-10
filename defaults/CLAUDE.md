# JOBSU 데이터 폴더 — 운영 규칙

이 폴더는 **JOBSU 플러그인**의 데이터 공간이다(엔진은 플러그인, 데이터는 여기). 모든 산출물 언어는 **한국어**.
스킬은 `/jobsu:exp-add` 처럼 네임스페이스로 실행한다. 스크립트는 플러그인 안에 있고 이 폴더의 데이터에 작용한다.

## 시스템 구조 (3단계)
```
[1단계] portfolio/    = 진실 공급원. 기업 무관, 계속 갱신. (car-/act-/prj-)
[2단계] companies/    = 기업별 JD·비전 분석 + 핏 매칭. 기업마다 폴더 1개.
[3단계] applications/ = 문항별 최적 답안. 1+2를 결합해 생성(누적 아카이브).
```
데이터 흐름: portfolio → companies → applications. **3단계는 경험을 지어내지 않는다** — 반드시 `portfolio/` 근거.

## 경험 구조
```
portfolio/career/      car-*   경력 (인턴·연구실·군)
portfolio/activities/  act-*   대외활동 (동아리·서포터즈·연수·연합)
portfolio/projects/    prj-*   프로젝트 (구체 산출물)
```
연결: 프로젝트 `activity:` ↔ 활동 `projects:[]`, 그 외 `related:[]`. 모든 파일 frontmatter에 `id`·`category`.

## 스크립트 (결정론 — 플러그인 제공)
경험을 추가/수정/삭제하면 INDEX를 손으로 고치지 말고 스크립트로 재생성·검증한다:
```
python "$CLAUDE_PLUGIN_ROOT/scripts/rebuild_index.py"   # frontmatter → INDEX.md 전량 재생성
python "$CLAUDE_PLUGIN_ROOT/scripts/validate.py"        # 태그·링크·참조·INDEX 정합성 검증
```
(`python`이 없고 `python3`만 있으면 그걸로. 스크립트는 현재 데이터 폴더를 `CLAUDE_PROJECT_DIR`/cwd로 자동 인식.)

## 저장 정책
- 원본은 로컬 마크다운. 경험 1건 = 파일 1개(원자 단위).
- INDEX·검증 결과는 frontmatter의 파생물. 스크립트로만 재생성.
- 승인된 답안은 `applications/{회사명}/answers.md`에 질문+답안+경험ID+작성일로 **누적**(덮어쓰기 X).
- 외부 소스(노션 등)를 쓰면 로컬 미러 대신 필요할 때 참고만. 검증된 사실·정량만 `portfolio/`로 반영.

## 핵심 원칙
1. **정량화 우선** — 결과(R)는 숫자·비율·규모로. 없으면 "정량 보강 필요".
2. **거짓 금지** — 없는 경험·과장 수치 금지. 빈 곳은 인터뷰로.
3. **태그가 매칭의 핵심** — `portfolio/TAGS.md` 표준 어휘에서만. 새 태그는 먼저 정의.
4. **근거 추적** — 답안에 쓴 경험(car-/act-/prj- ID)과 이유를 명시.
5. **연결 활용** — 활동↔프로젝트를 따라가 맥락+성과를 함께.
6. **선별 우선(3단계)** — 욱여넣지 말고 문항에 맞는 경험을 깊게. 기본 소수지만 상한 아님.
7. **재조립(3단계)** — 저장 STAR는 재료. 문항에 맞춰 강조점 재배치(사실 창작 아님).
8. **자체 평가·개선** — 산출물마다 원칙으로 자가 채점, 개선점은 `IMPROVEMENTS.md`에. 상세는 `/jobsu:retro`.
