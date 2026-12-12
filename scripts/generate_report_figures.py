#!/usr/bin/env python3
"""Draw consistent vector PDF/SVG report figures from recorded result JSON.

Optional build dependency: requirements-report.txt. No inference is performed.
Coordinates use points, with an origin at the top left, in both output formats.
"""
from __future__ import annotations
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


if __name__=='__main__':
    architecture();accuracy();feature();sweep();failure_cases()
    print('Regenerated five vector PDF/SVG figures from recorded evidence.')
