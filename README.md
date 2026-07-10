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

## 요구사항

- **Claude Code** (플러그인·스킬·훅 지원 버전)
- **Python 3.8+** — 표준 라이브러리만 사용, `pip` 설치 불필요. `python` 또는 `python3` 중 있는 것을 사용.

## 라이선스

[MIT](LICENSE)
