#!/usr/bin/env python3
"""Draw consistent vector PDF/SVG report figures from recorded result JSON.

Optional build dependency: requirements-report.txt. No inference is performed.
Coordinates use points, with an origin at the top left, in both output formats.
"""
from __future__ import annotations
import csv
import html
import json
import math
from pathlib import Path
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "paper/figures"
RESULTS = ROOT / "results/nuscenes_bev_pilot_full_mini"
INK, GRAY, BLUE, TEAL, AMBER = "#17324d", "#64748b", "#2563eb", "#0f766e", "#b45309"


class Figure:
    def __init__(self, name, width, height):
        self.w, self.h = width, height
        FIG.mkdir(exist_ok=True)
        self.path = FIG / name
        self.pdf = Canvas(str(self.path.with_suffix(".pdf")), pagesize=(width, height),
                          pageCompression=1, pdfVersion=(1, 5), invariant=1)
        self.pdf.setTitle("CrossViewGuard " + name)
        self.svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}pt" height="{height}pt" viewBox="0 0 {width} {height}">',
                    '<rect width="100%" height="100%" fill="white"/>']

    def text(self, x, y, value, size=9, color=INK, bold=False, anchor="start"):
        self.pdf.setFillColor(HexColor(color))
        self.pdf.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        method = {"start": self.pdf.drawString, "middle": self.pdf.drawCentredString,
                  "end": self.pdf.drawRightString}[anchor]
        method(x, self.h-y, value)
        self.svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-family="Helvetica,Arial,sans-serif" font-size="{size}" font-weight="{"bold" if bold else "normal"}" text-anchor="{anchor}">{html.escape(value)}</text>')

    def rect(self, x, y, w, h, fill="white", stroke=None):
        self.pdf.setFillColor(HexColor(fill))
        if stroke: self.pdf.setStrokeColor(HexColor(stroke))
        self.pdf.rect(x, self.h-y-h, w, h, fill=1, stroke=int(bool(stroke)))
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke or "none"}"/>')

    def line(self, x1, y1, x2, y2, color=GRAY, width=.8, dashed=False):
        self.pdf.setStrokeColor(HexColor(color)); self.pdf.setLineWidth(width)
        self.pdf.setDash([4,3] if dashed else [])
        self.pdf.line(x1,self.h-y1,x2,self.h-y2); self.pdf.setDash([])
        dash = ' stroke-dasharray="4 3"' if dashed else ''
        self.svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"{dash}/>')

    def arrow(self, x1, y1, x2, y2, color=GRAY):
        self.line(x1,y1,x2,y2,color,1)
        angle = math.atan2(y2-y1,x2-x1)
        for sign in (-1,1):
            self.line(x2,y2,x2-5*math.cos(angle+sign*.45),y2-5*math.sin(angle+sign*.45),color,1)

    def box(self,x,y,w,h,lines,fill="#eff6ff",size=10):
        self.rect(x,y,w,h,fill,INK)
        for i,line in enumerate(lines):
            self.text(x+w/2,y+h/2-(len(lines)-1)*6+i*12+3,line,size,anchor="middle")

    def save(self):
        self.pdf.showPage(); self.pdf.save()
        self.path.with_suffix(".svg").write_text("\n".join(self.svg+['</svg>'])+"\n",encoding="utf-8")


def architecture():
    f=Figure("architecture",600,330)
    f.text(12,17,"A. Recorded inference: camera and BEV scored in separate passes",12,bold=True)
    for y,label,out in [(39,"Six-view camera mosaic","Camera scores"),(88,"Current actor-box BEV","BEV scores")]:
        f.box(12,y,145,32,[label]); f.box(193,y,132,32,["Frozen Qwen2.5-VL-3B"],size=9.5)
        f.box(358,y,104,32,[out],fill="#e6f5f1")
        f.arrow(157,y+16,193,y+16);f.arrow(325,y+16,358,y+16)
        f.arrow(462,y+16,503,75)
    f.box(503,56,85,38,["Recorded", "score archive"],fill="#f1f5f9")
    f.text(12,136,"Actor annotations are privileged inputs; the BEV has no map, route, velocity or history.",9,color=GRAY)
    f.line(12,146,588,146,color="#cbd5e1")
    f.text(12,166,"B. CPU policy replay: reuse recorded scores; no new model calls",12,bold=True)
    f.text(12,183,"Fit gate on calibration labels. Select risk threshold on validation scores. Evaluate fixed policy on test.",9,color=GRAY)
    f.box(12,202,180,42,["Camera scores + fitted risk gate"],size=10)
    f.box(249,202,144,35,["Accept camera"],fill="#e6f5f1")
    f.arrow(192,216,249,216);f.text(221,205,"low risk",8,anchor="middle")
    f.line(192,232,220,232);f.line(220,232,220,280);f.arrow(220,280,249,280)
    f.text(222,254,"high risk",8,anchor="start")
    f.box(12,270,180,32,["Stored actor-BEV action + score"],fill="#f1f5f9",size=9.5)
    f.arrow(192,289,249,289)
    f.box(249,265,144,42,["Actions agree AND", "BEV confidence >= 0.6?"],fill="#fff7ed",size=10)
    f.box(460,246,128,28,["Accept verified"],fill="#e6f5f1")
    f.box(460,285,128,28,["ABSTAIN"],fill="#fef2f2")
    f.arrow(393,275,460,260);f.text(424,261,"yes",8,anchor="middle")
    f.arrow(393,297,460,299);f.text(424,289,"no",8,anchor="middle")
    f.text(12,323,"The 0.6 BEV threshold is fixed; conditional latency is reconstructed from saved branch-forward times.",9,color=GRAY)
    f.save()
    (ROOT/"docs/assets/crossviewguard_architecture.svg").write_text(f.path.with_suffix('.svg').read_text(),encoding="utf-8")


def grid(f,x0,y0,w,h):
    for tick in (0,.2,.4,.6,.8,1):
        y=y0+h*(1-tick);f.line(x0,y,x0+w,y,color="#e2e8f0",width=.5)
        f.text(x0-6,y+3,f"{tick:.0%}",8,anchor="end")


def accuracy():
    data=json.loads((RESULTS/"pilot_results.json").read_text())
    f=Figure("accuracy",252,183);x0,y0,w,h=30,23,214,117
    grid(f,x0,y0,w,h)
    f.text(30,12,"73 test keyframes; two scenes",9,bold=True)
    baseline=data['test_majority_baseline'];yb=y0+h*(1-baseline)
    f.line(x0,yb,x0+w,yb,GRAY,1,True);f.text(242,yb-5,"majority 49.3%",8,anchor="end")
    names=[('clean',['Clean']),('gaussian_blur',['Blur']),('low_light',['Low','light']),('front_camera_loss',['Front','lost']),('bev_actor_boxes',['Actor','BEV'])]
    colors=[BLUE,'#d97706','#e11d48','#7c3aed',TEAL]
    for i,(key,label) in enumerate(names):
        row=data['test_accuracy'][key];x=x0+43*i+8;y=y0+h*(1-row['accuracy'])
        f.rect(x,y,25,y0+h-y,colors[i]);f.text(x+12.5,y-6,f"{row['accuracy']:.1%}",8,bold=True,anchor="middle")
        for j,line in enumerate(label):f.text(x+12.5,153+j*10,line,8,anchor="middle")
    f.text(30,178,"Accuracy against weak motion-proxy labels",8,color=GRAY);f.save()


def feature():
    data=json.loads((RESULTS/'ablation.json').read_text())['feature_ablation']
    f=Figure('feature_ablation',252,175);x0=102;w=118
    f.text(9,13,'Test failure-detection AUROC',9,bold=True)
    labels=['Confidence','Condition flags','Conf. + flags','Conf. + margin','Full pilot gate']
    for i,(r,label) in enumerate(zip(data,labels)):
        y=30+i*25;v=r['test_failure_auroc'];color=AMBER if i==4 else BLUE
        f.text(x0-7,y+9,label,8.5,anchor='end');f.rect(x0,y,w*v,14,color)
        f.text(x0+w*v+5,y+10,f'{v:.3f}',8.5,bold=True)
    f.line(x0+w*.5,24,x0+w*.5,151,GRAY,.7,True)
    for v in (0,.5,1):f.text(x0+w*v,164,f'{v:.1f}',8,anchor='middle')
    f.save()


def sweep():
    rows=json.loads((RESULTS/'ablation.json').read_text())['trigger_sweep']
    f=Figure('trigger_sweep',252,184);x0,y0,w,h=30,25,210,112
    f.text(30,12,'Validation-selected routing sweep',9,bold=True);grid(f,x0,y0,w,h)
    for key,color in [('test_coverage',BLUE),('test_accepted_error',AMBER)]:
        points=[(x0+w*r['test_trigger_rate'],y0+h*(1-r[key])) for r in rows if r[key] is not None]
        for (a,b),(c,d) in zip(points,points[1:]):f.line(a,b,c,d,color,1.8)
    for v in (0,.25,.5,.75,1):f.text(x0+w*v,150,f'{v:.0%}',8,anchor='middle')
    f.text(135,164,'Observed test BEV trigger rate',8.5,anchor='middle')
    f.line(32,177,47,177,BLUE,2);f.text(51,180,'Coverage',8)
    f.line(125,177,140,177,AMBER,2);f.text(144,180,'Accepted error',8);f.save()


def failure_cases():
    cases=json.loads((RESULTS/'failure_cases.json').read_text())['cases']
    labels={
        'triggered_wrong_agreement':'Wrong camera--BEV agreement',
        'untriggered_wrong_camera':'Low-risk camera error',
        'triggered_correct_camera':'Correct camera action rejected',
    }
    f=Figure('failure_cases',252,213)
    f.text(8,12,'Deterministic held-out score records',9,bold=True)
    for i,row in enumerate(cases):
        y=23+i*60
        f.rect(7,y,238,52,'#f8fafc','#cbd5e1')
        f.text(13,y+12,labels[row['case']],8.5,bold=True)
        f.text(13,y+25,f"{row['corruption'].replace('_',' ')} | proxy: {row['label']}",7.7,color=GRAY)
        f.text(13,y+39,f"Camera: {row['camera_action']}  {row['camera_confidence']:.3f}",7.7)
        f.text(121,y+39,f"BEV: {row['bev_action']}  {row['bev_confidence']:.3f}",7.7)
        outcome=f"risk {row['fitted_risk']:.3f} | {'trigger' if row['trigger'] else 'no trigger'} | {row['b4_outcome']}"
        f.text(13,y+49,outcome,7.7,color=AMBER if row['b4_outcome']=='ABSTAIN' else TEAL,bold=True)
    f.text(8,208,'Confidence/risk values are replayed from frozen test scores.',7.5,color=GRAY)
    f.save()




EXTRAS = RESULTS / "report_extras"
ROSE, VIOLET, AMBER2 = "#e11d48", "#7c3aed", "#d97706"
ACTION_COLOR = {"STOP": "#e11d48", "SLOW_OR_YIELD": AMBER2, "MAINTAIN": BLUE,
                "ACCELERATE": TEAL, "LEFT": VIOLET, "RIGHT": "#94a3b8"}
SCENE_NAME = {"d25718445d89453381c659b9c8734939": "scene-1077",
              "e233467e827140efa4b42d2b4c435855": "scene-1100"}


def _rows(name):
    with (EXTRAS / name).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def per_scene():
    """Held-out accuracy split by test scene: the aggregate hides two regimes."""
    rows = _rows("per_scene_test_accuracy.csv")
    order = [("clean", ["Clean"]), ("gaussian_blur", ["Blur"]), ("low_light", ["Low", "light"]),
             ("front_camera_loss", ["Front", "lost"]), ("actor_box_bev", ["Actor", "BEV"])]
    scenes = ["d25718445d89453381c659b9c8734939", "e233467e827140efa4b42d2b4c435855"]
    lookup = {(r["scene_id"], r["condition"]): r for r in rows}
    f = Figure("per_scene_accuracy", 252, 196)
    x0, y0, w, h = 32, 26, 212, 112
    grid(f, x0, y0, w, h)
    f.text(32, 14, "Held-out accuracy by test scene", 9, bold=True)
    colors = [BLUE, ROSE]
    for i, (cond, label) in enumerate(order):
        gx = x0 + 6 + 42 * i
        for s, scene in enumerate(scenes):
            row = lookup[(scene, cond)]
            v = float(row["accuracy"])
            x = gx + s * 15
            y = y0 + h * (1 - v)
            f.rect(x, y, 13, y0 + h - y, colors[s])
            f.text(x + 6.5, y - 5, f"{100 * v:.0f}", 7, bold=True, anchor="middle")
        for j, line in enumerate(label):
            f.text(gx + 15, 151 + j * 9, line, 8, anchor="middle")
    f.rect(32, 171, 9, 7, BLUE)
    f.text(45, 178, "scene-1077 (37 frames, mixed labels)", 7.6)
    f.rect(32, 182, 9, 7, ROSE)
    f.text(45, 189, "scene-1100 (36 frames, all STOP proxy)", 7.6)
    f.save()


def confidence_distribution():
    """All recorded confidence mass sits far below the fixed 0.600 verifier gate."""
    rows = _rows("confidence_distribution.csv")
    cam = [float(r["confidence"]) for r in rows if r["branch"] == "camera"]
    bev = [float(r["confidence"]) for r in rows if r["branch"] == "bev"]
    lo, hi, nb = 0.15, 0.65, 25
    width = (hi - lo) / nb

    def hist(values):
        counts = [0] * nb
        for v in values:
            k = min(nb - 1, int((v - lo) / width))
            if k >= 0:
                counts[k] += 1
        return counts

    hc, hb = hist(cam), hist(bev)
    top = max(max(hc), max(hb))
    f = Figure("confidence_distribution", 252, 196)
    x0, y0, w, h = 30, 26, 212, 108
    f.text(30, 14, "Recorded confidence vs the fixed verifier gate", 9, bold=True)
    f.line(x0, y0 + h, x0 + w, y0 + h, "#cbd5e1", 0.8)
    for i in range(nb):
        bx = x0 + w * i / nb
        bw = w / nb - 1.2
        for counts, color in ((hc, BLUE), (hb, TEAL)):
            if counts[i]:
                bh = h * counts[i] / top
                f.rect(bx, y0 + h - bh, bw, bh, color)
    tx = x0 + w * (0.600 - lo) / (hi - lo)
    f.line(tx, y0 - 4, tx, y0 + h, ROSE, 1.1, True)
    f.text(tx - 3, y0 + 4, "B4 requires 0.600", 7.6, color=ROSE, anchor="end")
    mx = x0 + w * (0.485 - lo) / (hi - lo)
    f.line(mx, y0 + 30, mx, y0 + h, GRAY, 0.8, True)
    f.text(mx - 3, y0 + 38, "max observed 0.485", 7.2, color=GRAY, anchor="end")
    for v in (0.2, 0.3, 0.4, 0.5, 0.6):
        f.text(x0 + w * (v - lo) / (hi - lo), y0 + h + 11, f"{v:.1f}", 8, anchor="middle")
    f.text(x0 + w / 2, y0 + h + 24, "Restricted six-token softmax confidence", 8.5, anchor="middle")
    f.rect(30, 171, 9, 7, BLUE)
    f.text(43, 178, "Camera branch (all splits)", 7.6)
    f.rect(140, 171, 9, 7, TEAL)
    f.text(153, 178, "BEV branch", 7.6)
    f.text(30, 190, "Uniform over six actions is 0.167; no row reaches the threshold.", 7.4, color=GRAY)
    f.save()


def prediction_mix():
    """Blur and BEV collapse onto a single action, so agreement is uninformative."""
    rows = _rows("prediction_distribution_test.csv")
    mix = {}
    for r in rows:
        mix.setdefault((r["branch"], r["condition"]), {})[r["predicted_action"]] = int(r["count"])
    order = [("camera", "clean", "Clean"), ("camera", "gaussian_blur", "Blur"),
             ("camera", "low_light", "Low light"), ("camera", "front_camera_loss", "Front lost"),
             ("bev", "actor_box_bev", "Actor BEV")]
    f = Figure("prediction_mix", 252, 190)
    x0, w = 62, 168
    f.text(8, 14, "Predicted action mix on 73 test keyframes", 9, bold=True)
    for i, (branch, cond, label) in enumerate(order):
        y = 26 + i * 23
        counts = mix.get((branch, cond), {})
        total = sum(counts.values()) or 1
        f.text(x0 - 6, y + 11, label, 8.2, anchor="end")
        cx = x0
        for action in ("STOP", "SLOW_OR_YIELD", "MAINTAIN", "ACCELERATE", "LEFT", "RIGHT"):
            n = counts.get(action, 0)
            if not n:
                continue
            seg = w * n / total
            f.rect(cx, y, seg, 15, ACTION_COLOR[action])
            if seg > 16:
                f.text(cx + seg / 2, y + 11, str(n), 7.5, color="#ffffff", bold=True, anchor="middle")
            cx += seg
    ly = 150
    for j, action in enumerate(("STOP", "SLOW_OR_YIELD", "MAINTAIN", "ACCELERATE")):
        col = j % 2
        row = j // 2
        lx = 20 + col * 118
        f.rect(lx, ly + row * 12, 9, 7, ACTION_COLOR[action])
        f.text(lx + 13, ly + row * 12 + 7, action.replace("_OR_", " or "), 7.4)
    f.text(8, 186, "LEFT and RIGHT are never predicted on any test row.", 7.4, color=GRAY)
    f.save()


def confusion():
    """Clean-camera test confusion: ACCELERATE and STOP are essentially never recovered."""
    rows = _rows("confusion_clean_camera_test.csv")
    actions = ["STOP", "SLOW_OR_YIELD", "MAINTAIN", "ACCELERATE", "LEFT", "RIGHT"]
    short = ["STOP", "SLOW", "MAIN", "ACCL", "LEFT", "RGHT"]
    table = {r["true_label"]: r for r in rows}
    f = Figure("confusion", 252, 212)
    x0, y0, cell = 58, 38, 27
    f.text(8, 14, "Clean-camera test confusion matrix", 9, bold=True)
    f.text(8, 26, "Rows: weak proxy label. Columns: predicted action.", 7.6, color=GRAY)
    for j, name in enumerate(short):
        f.text(x0 + cell * j + cell / 2, y0 - 5, name, 7.4, anchor="middle")
    for i, true in enumerate(actions):
        y = y0 + cell * i
        f.text(x0 - 5, y + cell / 2 + 3, short[i], 7.4, anchor="end")
        for j, pred in enumerate(actions):
            n = int(table[true][pred]) if true in table else 0
            x = x0 + cell * j
            shade = "#ffffff" if n == 0 else ("#dbeafe" if n < 10 else "#93c5fd")
            if i == j and n:
                shade = "#a7f3d0"
            f.rect(x, y, cell - 1.5, cell - 1.5, shade, "#e2e8f0")
            if n:
                f.text(x + (cell - 1.5) / 2, y + cell / 2 + 3, str(n), 8, bold=(i == j), anchor="middle")
    f.text(8, 208, "Diagonal shaded green. 28 of 73 clean predictions are correct.", 7.4, color=GRAY)
    f.save()


def reliability():
    """The fitted gate systematically under-states risk in its most populated bins."""
    rows = [r for r in _rows("reliability_bins.csv") if r["count"] and int(r["count"]) > 0]
    f = Figure("reliability", 252, 200)
    x0, y0, w, h = 34, 24, 200, 124
    f.rect(x0, y0, w, h, "#ffffff", "#e2e8f0")
    for tick in (0, 0.25, 0.5, 0.75, 1.0):
        gx = x0 + w * tick
        gy = y0 + h * (1 - tick)
        f.line(x0, gy, x0 + w, gy, "#f1f5f9", 0.5)
        f.text(x0 - 5, gy + 3, f"{tick:.2f}", 7.4, anchor="end")
        f.text(gx, y0 + h + 11, f"{tick:.2f}", 7.4, anchor="middle")
    f.line(x0, y0 + h, x0 + w, y0, GRAY, 0.9, True)
    f.text(x0 + w - 6, y0 + h - 8, "perfect calibration", 7.2, color=GRAY, anchor="end")
    pts = []
    for r in rows:
        px = x0 + w * float(r["mean_predicted_risk"])
        py = y0 + h * (1 - float(r["observed_error_rate"]))
        pts.append((px, py, int(r["count"])))
    for (ax, ay, _), (bx, by, _) in zip(pts, pts[1:]):
        f.line(ax, ay, bx, by, AMBER, 1.4)
    for px, py, n in pts:
        rad = 2.2 + min(6.0, n / 18.0)
        f.rect(px - rad, py - rad, rad * 2, rad * 2, AMBER)
        f.text(px, py - rad - 3, str(n), 6.6, color=GRAY, anchor="middle")
    f.text(x0 + w / 2, y0 + h + 24, "Mean predicted camera-error risk", 8.5, anchor="middle")
    f.text(8, 14, "Risk-gate reliability on held-out rows", 9, bold=True)
    f.text(8, 186, "Vertical axis: observed error rate. Marker area scales with bin count.", 7.2, color=GRAY)
    f.text(8, 195, "Points above the diagonal mean the gate under-states the real error rate.", 7.2, color=GRAY)
    f.save()



if __name__=='__main__':
    architecture();accuracy();feature();sweep();failure_cases()
    per_scene();confidence_distribution();prediction_mix();confusion();reliability()
    print('Regenerated ten vector PDF/SVG figures from recorded evidence.')
