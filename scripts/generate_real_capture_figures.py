#!/usr/bin/env python3
"""Full-width figures built only from genuine nuScenes captures and recorded scores.

Inputs are the clean camera mosaics and actor-box BEVs that
export_nuscenes_evidence.py reconstructed from the official v1.0-mini archive.
The blur, low-light and front-camera-loss inputs are regenerated with the pilot's
own corrupt_camera(); the script first checks that this reproduces the exported
blur image pixel for pixel and stops otherwise. Decisions come from the frozen
score CSV and the committed risk gate. No model is run and nothing is drawn by hand
except the vector annotation.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
from run_nuscenes_bev_pilot import corrupt_camera  # noqa: E402
from evaluate_scores import load_rows, predict_risk  # noqa: E402

EVIDENCE = ROOT / "docs/assets/evidence"
RESULTS = ROOT / "results/nuscenes_bev_pilot_full_mini"
FIG = ROOT / "paper/figures"
INK, GRAY, LINE = "#17324d", "#64748b", "#cbd5e1"
GOOD, BAD, HOLD = "#0f766e", "#e11d48", "#b45309"
CONDITIONS = [("clean", "Clean"), ("gaussian_blur", "Gaussian blur"),
              ("low_light", "Low light"), ("front_camera_loss", "Front camera lost")]
SCENES = {
    "ed2e7d24f2ad41abb3d37cd9a0ca8e89": ("scene-1077", "real_scene_1077"),
    "050b2d9c4bb647b7ab4ee94bdb538e1d": ("scene-1100", "real_scene_1100"),
}
BEV_THRESHOLD = 0.6


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_corruption_reproduction() -> None:
    token = "050b2d9c4bb647b7ab4ee94bdb538e1d"
    clean = Image.open(EVIDENCE / f"{token}_clean_camera.png").convert("RGB")
    ref = Image.open(EVIDENCE / f"{token}_gaussian_blur_camera.png").convert("RGB")
    out = corrupt_camera(clean, "gaussian_blur").convert("RGB")
    if ImageChops.difference(out, ref).getbbox() is not None:
        raise SystemExit("corrupt_camera() does not reproduce the exported blur input; refusing to draw.")


def decisions() -> tuple[float, dict]:
    ev = json.loads((RESULTS / "evaluation.json").read_text())
    thr = ev["validation_camera_risk_threshold"]
    out = {}
    for r in load_rows(RESULTS / "nuscenes_bev_pilot_scores.csv"):
        token, cond = r["sample_id"].split(":", 1)
        if token not in SCENES:
            continue
        risk = predict_risk(r, ev["risk_gate"])
        trig = risk >= thr
        approved = r["camera_action"] == r["bev_action"] and float(r["bev_confidence"]) >= BEV_THRESHOLD
        out[(token, cond)] = dict(label=r["label"], cam=r["camera_action"], conf=float(r["camera_confidence"]),
                                  bev=r["bev_action"], bconf=float(r["bev_confidence"]), risk=risk,
                                  trigger=trig, outcome="ABSTAIN" if trig and not approved else "ACCEPT")
    return thr, out


class Page:
    def __init__(self, path: Path, w: float, h: float):
        self.w, self.h = w, h
        self.c = Canvas(str(path), pagesize=(w, h), pageCompression=1, invariant=1)

    def text(self, x, y, s, size=8, color=INK, bold=False, anchor="start"):
        self.c.setFillColor(HexColor(color))
        self.c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        {"start": self.c.drawString, "middle": self.c.drawCentredString, "end": self.c.drawRightString}[anchor](x, self.h - y, s)

    def width(self, s, size, bold=False):
        return self.c.stringWidth(s, "Helvetica-Bold" if bold else "Helvetica", size)

    def rect(self, x, y, w, h, fill=None, stroke=None, radius=0, lw=0.6):
        if fill: self.c.setFillColor(HexColor(fill))
        if stroke: self.c.setStrokeColor(HexColor(stroke)); self.c.setLineWidth(lw)
        args = (x, self.h - y - h, w, h)
        if radius: self.c.roundRect(*args, radius, fill=int(bool(fill)), stroke=int(bool(stroke)))
        else: self.c.rect(*args, fill=int(bool(fill)), stroke=int(bool(stroke)))

    def image(self, img: Image.Image, x, y, w, h):
        self.c.drawImage(ImageReader(img), x, self.h - y - h, w, h)
        self.rect(x, y, w, h, stroke=LINE, lw=0.5)

    def tag(self, x, y, s, color):
        tw = self.width(s, 6.6, True) + 8
        self.rect(x - tw, y - 8, tw, 10.5, fill=color, radius=2)
        self.text(x - tw / 2, y, s, 6.6, color="#ffffff", bold=True, anchor="middle")

    def save(self):
        self.c.showPage(); self.c.save()


def panel(token: str, thr: float, rows: dict) -> dict:
    scene, stem = SCENES[token]
    clean = Image.open(EVIDENCE / f"{token}_clean_camera.png").convert("RGB")
    bev = Image.open(EVIDENCE / f"{token}_actor_bev.png").convert("RGB")
    label = rows[(token, "clean")]["label"]
    W, H = 516, 262
    p = Page(FIG / f"{stem}.pdf", W, H)
    p.text(8, 13, f"Held-out keyframe from {scene}", 10, bold=True)
    p.text(8 + p.width(f"Held-out keyframe from {scene}", 10, True) + 8, 13,
           f"weak proxy label {label.replace('_', ' ')}", 8.5, color=GRAY)
    p.text(W - 8, 13, f"gate threshold {thr:.3f}  |  BEV approval needs >= {BEV_THRESHOLD:.3f}", 7.2, color=GRAY, anchor="end")
    iw, ih, gap, x0, y0 = 182, 182 * clean.height / clean.width, 8, 8, 24
    for k, (cond, name) in enumerate(CONDITIONS):
        cx = x0 + (k % 2) * (iw + gap)
        cy = y0 + (k // 2) * (ih + 31 + 6)
        p.image(corrupt_camera(clean, cond).convert("RGB"), cx, cy, iw, ih)
        r = rows[(token, cond)]
        correct = r["cam"] == r["label"]
        by = cy + ih + 11
        p.text(cx, by, name.upper(), 7.2, bold=True)
        if r["outcome"] == "ABSTAIN":
            p.tag(cx + iw, by, "ABSTAINED", HOLD)
        else:
            p.tag(cx + iw, by, "ACCEPTED, CORRECT" if correct else "ACCEPTED, WRONG", GOOD if correct else BAD)
        p.text(cx, by + 11, "Camera:", 7, color=GRAY)
        p.text(cx + 28, by + 11, f"{r['cam'].replace('_', ' ')} ({r['conf']:.3f})", 7, color=GOOD if correct else BAD, bold=True)
        rel = ">=" if r["trigger"] else "<"
        p.text(cx + iw, by + 11, f"risk {r['risk']:.3f} {rel} {thr:.3f}", 7, color=HOLD if r["trigger"] else GRAY, anchor="end")
    bx, bw = x0 + 2 * iw + gap + 10, W - (x0 + 2 * iw + gap + 10) - 8
    p.image(bev, bx, y0, bw, bw)
    rb = rows[(token, "clean")]
    bcorrect = rb["bev"] == rb["label"]
    p.text(bx, y0 + bw + 11, "ACTOR-BOX BEV", 7.2, bold=True)
    p.text(bx, y0 + bw + 22, "BEV:", 7, color=GRAY)
    p.text(bx + 18, y0 + bw + 22, f"{rb['bev'].replace('_', ' ')} ({rb['bconf']:.3f})", 7, color=GOOD if bcorrect else BAD, bold=True)
    notes = ["One BEV per keyframe, shared", "by all four camera conditions.",
             f"Confidence {rb['bconf']:.3f} is below the", f"{BEV_THRESHOLD:.3f} approval requirement, so", "no triggered row is verified."]
    for i, line in enumerate(notes):
        p.text(bx, y0 + bw + 36 + i * 9, line, 6.8, color=GRAY)
    p.text(8, H - 5, "Official nuScenes v1.0-mini inputs. Corruptions regenerated with the pilot's corrupt_camera(); "
           "predictions are frozen recorded Qwen2.5-VL-3B scores, not a rerun.", 6.6, color=GRAY)
    p.save()
    return {"scene": scene, "figure": f"paper/figures/{stem}.pdf",
            "inputs": {f.name: sha256(f) for f in (EVIDENCE / f"{token}_clean_camera.png", EVIDENCE / f"{token}_actor_bev.png")},
            "rows": {c: {k: (round(v, 6) if isinstance(v, float) else v) for k, v in rows[(token, c)].items()} for c, _ in CONDITIONS}}


def main() -> None:
    verify_corruption_reproduction()
    thr, rows = decisions()
    record = {"evidence_type": "genuine official nuScenes inputs joined to frozen recorded scores; no inference",
              "corruption_check": "corrupt_camera(clean, 'gaussian_blur') equals exported blur input pixel for pixel",
              "score_csv_sha256": sha256(RESULTS / "nuscenes_bev_pilot_scores.csv"),
              "risk_threshold": thr, "panels": [panel(t, thr, rows) for t in SCENES]}
    (EVIDENCE / "real_capture_figures_provenance.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print("Wrote", ", ".join(p["figure"] for p in record["panels"]))


if __name__ == "__main__":
    main()
