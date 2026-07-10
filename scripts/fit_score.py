#!/usr/bin/env python
"""
JD 적합도 % 산식 (결정론). LLM은 '분류'만, 산수는 스크립트가.

LLM이 각 요구역량을 (필수/우대 · 매칭강도 충족/일부/미충족)로 분류해 JSON으로 넘기면,
이 스크립트가 가중 산식으로 적합도 %를 계산·순위화한다.
→ 82% 같은 숫자가 근거 없이 나오지 않게(거짓 정밀도 차단), 산식이 항상 동일.

산식:
  strength: 충족=1.0, 일부=0.5, 미충족=0.0  (uncertain=true 면 미확인 → 0.5 잠정 + ^ 표기)
  weight:   필수=2, 우대=1
  적합도% = Σ(strength·weight) / Σ(1.0·weight) × 100, 반올림

입력 JSON (파일 경로 인자 또는 stdin):
  {"jds": [
     {"name": "포지션명",
      "items": [
        {"label": "요구역량", "tier": "필수|우대", "strength": 1.0|0.5|0.0,
         "uncertain": false, "evidence": "매칭 경험 ID/메모(선택)"}
      ]}
  ]}

사용:
    python scripts/fit_score.py matches.json
    cat matches.json | python scripts/fit_score.py
"""
import sys
import json

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8")
        except Exception:
            pass

WEIGHT = {"필수": 2, "우대": 1}


def score_jd(jd):
    num = den = 0.0
    caret = False
    met_required, gap_required = [], []
    for it in jd.get("items", []):
        tier = it.get("tier", "우대")
        w = WEIGHT.get(tier, 1)
        s = float(it.get("strength", 0.0))
        if it.get("uncertain"):
            caret = True
        num += s * w
        den += 1.0 * w
        if tier == "필수":
            if s >= 1.0:
                met_required.append(it.get("label", "?"))
            elif s <= 0.0:
                gap_required.append(it.get("label", "?"))
    pct = round(num / den * 100) if den else 0
    return {
        "name": jd.get("name", "?"),
        "pct": pct,
        "caret": caret,
        "met_required": met_required,
        "gap_required": gap_required,
    }


def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8"))

    results = [score_jd(jd) for jd in data.get("jds", [])]
    results.sort(key=lambda r: r["pct"], reverse=True)

    print("| JD/포지션 | 적합도 % | 핵심 근거(충족한 필수) | 결정적 공백(빈 필수) |")
    print("|----|:----:|----|----|")
    for r in results:
        pct = f"{r['pct']}%" + ("^" if r["caret"] else "")
        met = ", ".join(r["met_required"]) or "—"
        gap = ", ".join(r["gap_required"]) or "—"
        print(f"| {r['name']} | {pct} | {met} | {gap} |")

    if any(r["caret"] for r in results):
        print("\n^ = 확인필요 항목이 0.5로 잠정 반영됨 — 확인 후 재계산 시 순위가 바뀔 수 있음.")

    if len(results) >= 2 and abs(results[0]["pct"] - results[1]["pct"]) <= 10:
        print(f"\n참고: 1·2위 차이 {abs(results[0]['pct']-results[1]['pct'])}%p (±10 이내) "
              "— 우열보다 '결이 다름'으로 해석 권장.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
