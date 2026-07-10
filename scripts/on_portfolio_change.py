#!/usr/bin/env python
"""
PostToolUse 훅 엔트리. portfolio/ 아래 파일이 편집되면 INDEX 재생성 + 정합성 검증을 자동 실행.

훅에서 호출된다. stdin으로 훅 페이로드(JSON: tool_input.file_path, cwd 등)를 받는다.
- 바뀐 파일이 portfolio/ 아래가 아니면 아무것도 안 하고 조용히 종료(exit 0).
- portfolio/ 변경이면 rebuild_index → validate 실행. 결과를 systemMessage로 알림.
- 절대 도구를 차단하지 않는다(항상 exit 0). Python/스크립트 문제도 graceful.

수동 실행도 가능: python scripts/on_portfolio_change.py < payload.json
"""
import os
import sys
import json
import subprocess

# 훅 stdout은 Claude Code가 UTF-8로 읽는다 → Windows cp949에서도 UTF-8 강제.
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8")
        except Exception:
            pass

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def emit(system_message=None):
    """훅 표준 출력(JSON). continue=true, 필요 시 systemMessage."""
    out = {"continue": True, "suppressOutput": True}
    if system_message:
        out["systemMessage"] = system_message
        out["suppressOutput"] = False
    sys.stdout.write(json.dumps(out, ensure_ascii=False))


def main():
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        emit()  # 페이로드 파싱 실패 → 조용히 통과
        return 0

    tool_input = payload.get("tool_input", {}) or {}
    fp = tool_input.get("file_path") or tool_input.get("path") or ""
    fp_norm = fp.replace("\\", "/")
    if "/portfolio/" not in fp_norm and not fp_norm.endswith("/portfolio"):
        emit()  # portfolio 변경 아님 → 무소음 통과
        return 0

    cwd = payload.get("cwd") or os.getcwd()
    env = dict(os.environ)
    env.setdefault("CLAUDE_PROJECT_DIR", cwd)

    def run(name):
        try:
            r = subprocess.run(
                [sys.executable, os.path.join(SCRIPT_DIR, name)],
                cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8",
            )
            return r.returncode, (r.stdout or "") + (r.stderr or "")
        except Exception as e:  # Python/스크립트 문제 — graceful
            return 0, f"(skip {name}: {e})"

    rc1, _ = run("rebuild_index.py")
    rc2, out2 = run("validate.py")

    if rc2 != 0:
        last = out2.strip().splitlines()[-1] if out2.strip() else "정합성 오류"
        emit(f"[JOBSU] portfolio 변경 감지 → INDEX 재생성 완료. 검증 실패: {last}")
    else:
        emit("[JOBSU] portfolio 변경 감지 → INDEX 재생성 + 정합성 검증 통과.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
