"""Generate vector recording cards from the recorded pilot's diagnostic JSON."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
diagnostics = json.loads((ROOT / "results/nuscenes_bev_pilot_full_mini/ablation.json").read_text())["verifier_diagnostics"]
head = '<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080"><rect width="1920" height="1080" fill="#10283f"/><style>text{font-family:Arial,Helvetica,sans-serif;fill:#f8fafc}.muted{fill:#bfd1e0}.accent{fill:#5eead4}</style>'
footer = '<text x="110" y="960" font-size="32" class="muted">Aryan Dandwekar + Harshit Jangam</text><text x="110" y="1015" font-size="28" class="muted">github.com/Aryannn97/CrossViewGuard</text></svg>'
cards = {
    "title.svg": '<text x="110" y="125" font-size="42" class="accent">CrossViewGuard</text><text x="110" y="300" font-size="112" font-weight="700">Can agreement</text><text x="110" y="430" font-size="112" font-weight="700">be wrong?</text><text x="110" y="650" font-size="150" class="accent" font-weight="700">41 / 45</text><text x="110" y="750" font-size="49">triggered camera-BEV agreements were wrong.</text><text x="110" y="825" font-size="31" class="muted">Recorded nuScenes-mini pilot; weak motion-proxy labels.</text>',
    "negative_result.svg": f'<text x="110" y="125" font-size="42" class="accent">The central negative result</text><text x="110" y="340" font-size="150" font-weight="700">{diagnostics["approved_triggered_rows"]} / {diagnostics["triggered_test_rows"]}</text><text x="110" y="425" font-size="50">triggered test cases approved by BEV</text><text x="110" y="620" font-size="130" class="accent" font-weight="700">{diagnostics["wrong_agreements_on_triggered_rows"]} / {diagnostics["camera_bev_agreements_on_triggered_rows"]}</text><text x="110" y="700" font-size="50">triggered agreements were wrong</text><text x="110" y="815" font-size="33" class="muted">B4 acts as gate-based abstention on this recorded export.</text>',
    "end.svg": '<text x="110" y="125" font-size="42" class="accent">CrossViewGuard: what we learned</text><text x="110" y="300" font-size="90" font-weight="700">A second view has</text><text x="110" y="415" font-size="90" font-weight="700">to earn trust.</text><text x="110" y="590" font-size="46" class="accent">73 test keyframes. Two scenes. Weak proxy labels.</text><text x="110" y="685" font-size="42">Actor boxes only; no map, route or history.</text><text x="110" y="800" font-size="35" class="muted">A reproducible negative result, not a safety claim.</text>',
}
for name, body in cards.items():
    (HERE / name).write_text(head + body + footer + "\n", encoding="utf-8")
print("Generated three vector recording cards from recorded diagnostics.")
