#!/usr/bin/env python3
"""Evaluate Audio Lab A1 against fixture ground truth. Writes results/*.json."""
from __future__ import annotations

import json
import math
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BIN = ROOT / "bin" / "audio_lab"
RESULTS = ROOT / "results"


def load_gt(path: Path) -> dict:
    return json.loads(path.read_text())


def run_analyze(wav: Path, mode: str, algo: str = "yin") -> dict:
    out = RESULTS / (wav.stem + f"_{algo}.json")
    cmd = [
        str(BIN),
        "analyze",
        str(wav),
        "--mode",
        mode,
        "--algo",
        algo,
        "--json",
        str(out),
    ]
    t0 = time.perf_counter()
    r = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    dt = (time.perf_counter() - t0) * 1000.0
    if r.returncode != 0:
        return {"error": r.stderr, "stdout": r.stdout, "ms": dt}
    data = json.loads(out.read_text())
    data["_wall_ms"] = dt
    return data


def match_notes(gt_notes, pred, onset_tol_frames: int, need_pitch: bool):
    used = set()
    tp = 0
    pitch_ok = 0
    onset_errs = []
    cent_errs = []
    for g in gt_notes:
        best = None
        best_d = None
        for i, p in enumerate(pred):
            if i in used:
                continue
            d = abs(int(p["onset_frame"]) - int(g["onset_frame"]))
            if best_d is None or d < best_d:
                best_d = d
                best = i
        if best is None or best_d is None or best_d > onset_tol_frames:
            continue
        used.add(best)
        tp += 1
        onset_errs.append(best_d)
        p = pred[best]
        if need_pitch and g.get("midi") is not None:
            if int(p["midi"]) == int(g["midi"]):
                pitch_ok += 1
                cent_errs.append(abs(float(p.get("cents", 0.0))))
            else:
                # octave?
                if abs(int(p["midi"]) - int(g["midi"])) % 12 == 0:
                    cent_errs.append(1200.0)
    fp = len(pred) - len(used)
    fn = len(gt_notes) - tp
    prec = tp / (tp + fp) if (tp + fp) else 1.0
    rec = tp / (tp + fn) if (tp + fn) else 1.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": prec,
        "recall": rec,
        "f1": f1,
        "pitch_correct": pitch_ok,
        "pitch_of_matched": tp,
        "onset_err_frames_mean": sum(onset_errs) / len(onset_errs) if onset_errs else None,
        "cent_abs_mean": sum(cent_errs) / len(cent_errs) if cent_errs else None,
    }


def eval_fixture(gt_path: Path, algo: str) -> dict:
    gt = load_gt(gt_path)
    wav = gt_path.with_suffix(".wav")
    mode = gt.get("mode", "melody")
    rate = int(gt["rate"])
    pred = run_analyze(wav, mode, algo)
    if "error" in pred and "notes" not in pred:
        return {"fixture": gt_path.name, "error": pred["error"], "category": gt.get("category")}

    onset_tol_ms = 20.0 if mode == "rhythm" else 50.0
    if gt.get("category") == "clean_tone":
        onset_tol_ms = 80.0  # sustained tones may lock after window fill
    onset_tol = int(rate * onset_tol_ms / 1000.0)
    need_pitch = mode == "melody"
    metrics = match_notes(gt.get("notes", []), pred.get("notes", []), onset_tol, need_pitch)

    # clean tone: also accept single predicted note with correct midi even if onset late
    if gt.get("category") == "clean_tone" and gt.get("notes"):
        gmidi = gt["notes"][0]["midi"]
        pred_midis = [int(n["midi"]) for n in pred.get("notes", [])]
        metrics["stable_pitch_hit"] = gmidi in pred_midis
        if pred_midis and not metrics["stable_pitch_hit"]:
            # octave error tracking
            metrics["octave_error"] = any(abs(m - gmidi) % 12 == 0 and m != gmidi for m in pred_midis)

    if gt.get("category") == "silence":
        metrics["silence_ok"] = len(pred.get("notes", [])) == 0

    if gt.get("max_false_notes") is not None:
        metrics["false_within_cap"] = len(pred.get("notes", [])) <= int(gt["max_false_notes"])

    return {
        "fixture": gt_path.stem,
        "set": gt.get("set"),
        "category": gt.get("category"),
        "mode": mode,
        "algo": algo,
        "soft": bool(gt.get("soft")),
        "polyphonic": bool(gt.get("polyphonic")),
        "processing_ms": pred.get("processing_ms"),
        "wall_ms": pred.get("_wall_ms"),
        "peak_scratch_bytes": pred.get("peak_scratch_bytes"),
        "pred_count": len(pred.get("notes", [])),
        "gt_count": len(gt.get("notes", [])),
        "metrics": metrics,
    }


def summarize(rows: list[dict]) -> dict:
    by_cat: dict[str, list] = {}
    for r in rows:
        if r.get("error"):
            continue
        by_cat.setdefault(r["category"], []).append(r)

    out = {}
    for cat, rs in by_cat.items():
        hard = [r for r in rs if not r.get("soft")]
        use = hard or rs
        f1s = [r["metrics"]["f1"] for r in use]
        out[cat] = {
            "n": len(use),
            "mean_f1": sum(f1s) / len(f1s) if f1s else None,
            "pitch_hits": sum(
                1
                for r in use
                if r["metrics"].get("stable_pitch_hit")
                or (
                    r["metrics"].get("pitch_of_matched", 0) > 0
                    and r["metrics"].get("pitch_correct", 0) == r["metrics"].get("pitch_of_matched")
                )
            ),
        }
    return out


def acceptance(rows: list[dict]) -> dict:
    """Provisional targets from A1 brief — report honestly."""
    clean = [
        r
        for r in rows
        if r.get("category") == "clean_tone" and r.get("set") == "dev" and not r.get("error")
    ]
    melody = [
        r for r in rows if r.get("category") == "melody" and r.get("set") == "dev" and not r.get("error")
    ]
    rhythm = [
        r for r in rows if r.get("category") == "rhythm" and r.get("set") == "dev" and not r.get("error")
    ]
    silence = [
        r
        for r in rows
        if r.get("category") == "silence" and r.get("set") == "dev" and not r.get("error")
    ]

    clean_hits = sum(1 for r in clean if r["metrics"].get("stable_pitch_hit"))
    clean_rate = clean_hits / len(clean) if clean else 0.0
    mel_f1 = sum(r["metrics"]["f1"] for r in melody) / len(melody) if melody else 0.0
    rh_f1 = sum(r["metrics"]["f1"] for r in rhythm) / len(rhythm) if rhythm else 0.0
    sil_ok = all(r["metrics"].get("silence_ok") for r in silence) if silence else False

    checks = {
        "clean_tone_pitch_ge_98": {
            "target": 0.98,
            "actual": clean_rate,
            "pass": clean_rate >= 0.98,
            "n": len(clean),
        },
        "melody_f1_ge_90": {
            "target": 0.90,
            "actual": mel_f1,
            "pass": mel_f1 >= 0.90,
            "n": len(melody),
        },
        "rhythm_f1_ge_95": {
            "target": 0.95,
            "actual": rh_f1,
            "pass": rh_f1 >= 0.95,
            "n": len(rhythm),
        },
        "silence_no_notes": {"target": True, "actual": sil_ok, "pass": sil_ok, "n": len(silence)},
    }
    checks["all_hard_targets"] = all(
        checks[k]["pass"]
        for k in ("clean_tone_pitch_ge_98", "melody_f1_ge_90", "rhythm_f1_ge_95", "silence_no_notes")
    )
    return checks


def main() -> int:
    if not BIN.exists():
        print("missing bin/audio_lab — run make", file=sys.stderr)
        return 2
    RESULTS.mkdir(parents=True, exist_ok=True)

    rows = []
    for folder in (ROOT / "fixtures" / "dev", ROOT / "fixtures" / "holdout"):
        for gt in sorted(folder.glob("*.json")):
            # primary algo yin
            rows.append(eval_fixture(gt, "yin"))

    # pitch comparison on clean tones only
    cmp_rows = []
    for gt in sorted((ROOT / "fixtures" / "dev").glob("sine_*.json")):
        for algo in ("yin", "nacf"):
            cmp_rows.append(eval_fixture(gt, algo))

    # mapping smoke via convert
    wav = ROOT / "fixtures" / "dev" / "melody_asc.wav"
    for steps in (16, 32, 64):
        mid = RESULTS / f"melody_asc_{steps}.mid"
        js = RESULTS / f"melody_asc_map_{steps}.json"
        subprocess.run(
            [
                str(BIN),
                "convert",
                str(wav),
                "--mode",
                "melody",
                "--bpm",
                "120",
                "--steps",
                str(steps),
                "--fit",
                "--mid",
                str(mid),
                "--json",
                str(js),
            ],
            cwd=str(ROOT),
            check=False,
        )

    report = {
        "summary_by_category": summarize(rows),
        "acceptance": acceptance(rows),
        "fixtures": rows,
        "pitch_algo_comparison": cmp_rows,
        "notes": [
            "Host desktop metrics only — not Play+ runtime proof.",
            "Holdout fixtures were not used for algorithm tuning in this phase.",
        ],
    }
    (RESULTS / "eval_report.json").write_text(json.dumps(report, indent=2) + "\n")

    acc = report["acceptance"]
    print("Acceptance:")
    for k, v in acc.items():
        if k == "all_hard_targets":
            print(f"  {k}: {v}")
        else:
            print(f"  {k}: pass={v['pass']} actual={v['actual']} target={v['target']} n={v['n']}")
    print(f"wrote {RESULTS / 'eval_report.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
