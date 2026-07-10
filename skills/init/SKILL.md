---
name: init
description: 지원서 에이전트 데이터 폴더를 현재 위치에 생성(스캐폴딩)한다. portfolio/companies/applications 폴더와 기본 TAGS·profile·CLAUDE·INDEX 파일을 만든다. 플러그인 설치 후 새 데이터 폴더를 시작할 때 가장 먼저 실행한다.
---

# /init — 데이터 폴더 스캐폴딩

플러그인(엔진)과 별개로, 사용자의 **데이터 폴더**를 현재 작업 폴더에 만든다.

## 절차
1. 현재 작업 폴더가 데이터 폴더로 적절한지 사용자에게 확인한다(여기에 `portfolio/`·`companies/`·`applications/`가 생성됨).
2. 스캐폴딩 스크립트를 실행한다:
   ```
   python "$CLAUDE_PLUGIN_ROOT/scripts/init_data.py"
   ```
   (`python`이 없으면 `python3`. 이미 있는 파일은 덮어쓰지 않는다 — 재실행해도 안전. 기본 파일까지 새로 덮으려면 `--force`.)
3. 스크립트가 만드는 것:
   - 폴더: `portfolio/{career,activities,projects}/`, `companies/`, `applications/`
   - 파일: `portfolio/TAGS.md`(표준 태그 용어집), `portfolio/profile.md`(기본정보 템플릿), `portfolio/INDEX.md`(빈 색인, 자동 생성), `CLAUDE.md`(데이터 폴더 운영 규칙), `IMPROVEMENTS.md`
4. 결과를 요약하고 다음 단계를 안내한다:
   - `portfolio/profile.md`를 본인 정보로 채운다.
   - `portfolio/TAGS.md`의 A(직무·도메인) 카테고리를 본인 지원 직군에 맞게 교체한다.
   - `/jobsu:exp-add`로 경험을 추가하기 시작한다.

## 출력
- 생성된 폴더·파일 목록 (이미 있어 건너뛴 것 포함)
- INDEX.md 생성 여부
- 다음 단계 안내(프로필 채우기 → 태그 커스터마이즈 → 경험 추가)
