"""Generate the repository's exact CrossViewGuard architecture figure."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "assets" / "crossviewguard_architecture.png"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    candidates = [
        Path("/usr/share/fonts/truetype/dejavu") / name,
        Path("/usr/local/share/fonts") / name,
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default()


def multiline_center(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int, int, int],
    text: str,
    text_font: ImageFont.ImageFont,
    fill: str,
    spacing: int = 8,
) -> None:
    left, top, right, bottom = xy
    box = draw.multiline_textbbox((0, 0), text, font=text_font, spacing=spacing, align="center")
    width = box[2] - box[0]
    height = box[3] - box[1]
    draw.multiline_text(
        ((left + right - width) / 2, (top + bottom - height) / 2),
        text,
        font=text_font,
        fill=fill,
        spacing=spacing,
        align="center",
    )


def rounded_box(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int, int, int],
    text: str,
    fill: str,
    outline: str,
    text_fill: str = "#102A43",
    radius: int = 22,
    line_width: int = 4,
    text_size: int = 32,
    bold: bool = True,
) -> None:
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=line_width)
    multiline_center(draw, xy, text, font(text_size, bold=bold), text_fill)


def arrow(
    draw: ImageDraw.ImageDraw,
    start: tuple[int, int],
    end: tuple[int, int],
    color: str = "#486581",
    width: int = 6,
    dashed: bool = False,
) -> None:
    x1, y1 = start
    x2, y2 = end
    if dashed:
        segments = 12
        for i in range(segments):
            if i % 2 == 0:
                t1 = i / segments
                t2 = (i + 1) / segments
                draw.line(
                    (x1 + (x2 - x1) * t1, y1 + (y2 - y1) * t1,
                     x1 + (x2 - x1) * t2, y1 + (y2 - y1) * t2),
                    fill=color,
                    width=width,
                )
    else:
        draw.line((x1, y1, x2, y2), fill=color, width=width)

    import math

    angle = math.atan2(y2 - y1, x2 - x1)
    length = 20
    spread = 0.6
    points = [
        (x2, y2),
        (x2 - length * math.cos(angle - spread), y2 - length * math.sin(angle - spread)),
        (x2 - length * math.cos(angle + spread), y2 - length * math.sin(angle + spread)),
    ]
    draw.polygon(points, fill=color)


def label(draw: ImageDraw.ImageDraw, point: tuple[int, int], text: str, color: str) -> None:
    box = draw.textbbox((0, 0), text, font=font(24, bold=True))
    width = box[2] - box[0]
    height = box[3] - box[1]
    x, y = point
    draw.rounded_rectangle((x - 12, y - 7, x + width + 12, y + height + 7), 10, fill="#FFFFFF")
    draw.text((x, y), text, font=font(24, bold=True), fill=color)


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", (1800, 1250), "#F7FAFC")
    draw = ImageDraw.Draw(image)

    draw.text((90, 50), "CrossViewGuard", font=font(54, bold=True), fill="#0B2545")
    draw.text(
        (90, 118),
        "Conditional BEV verification before accepting an uncertain driving action",
        font=font(28),
        fill="#486581",
    )

    input_box = (560, 205, 1240, 330)
    camera_box = (560, 390, 1240, 525)
    gate_box = (560, 590, 1240, 730)
    camera_accept = (90, 820, 610, 960)
    bev_box = (1120, 810, 1710, 965)
    agreement_box = (700, 1010, 1260, 1140)
    verified_box = (70, 1170, 600, 1235)
    abstain_box = (1320, 1170, 1730, 1235)

    rounded_box(draw, input_box, "Six camera views + driving prompt", "#E6F0FF", "#2E74B5")
    rounded_box(draw, camera_box, "Frozen Qwen2.5-VL-3B\nCamera action scores", "#D9EAF7", "#2E74B5")
    rounded_box(draw, gate_box, "Calibrated reliability gate\nConfidence + image-quality signals", "#FFF3CD", "#B7791F")
    rounded_box(draw, camera_accept, "ACCEPT CAMERA ACTION\nNo verifier cost", "#E3F7EC", "#2F855A", text_size=29)
    rounded_box(draw, bev_box, "Semantic BEV verifier\nIndependent action scores", "#E6FFFA", "#2C7A7B", text_size=30)
    rounded_box(draw, agreement_box, "Camera-BEV agreement +\nverifier-confidence check", "#EDF2F7", "#486581", text_size=30)
    rounded_box(draw, verified_box, "ACCEPT VERIFIED ACTION", "#E3F7EC", "#2F855A", text_size=25)
    rounded_box(draw, abstain_box, "ABSTAIN + FALLBACK", "#FDE8E8", "#C53030", text_size=25)

    arrow(draw, (900, 330), (900, 390))
    arrow(draw, (900, 525), (900, 590))
    arrow(draw, (560, 660), (350, 820))
    label(draw, (385, 695), "Low risk", "#2F855A")
    arrow(draw, (1240, 660), (1415, 810))
    label(draw, (1240, 695), "High risk", "#B7791F")
    arrow(draw, (1415, 965), (1160, 1010))
    arrow(draw, (1240, 455), (1285, 1040), color="#7B8794", width=4, dashed=True)
    label(draw, (1280, 530), "Retain camera action", "#486581")
    arrow(draw, (820, 1140), (470, 1170))
    label(draw, (575, 1140), "Agree + confident", "#2F855A")
    arrow(draw, (1140, 1140), (1480, 1170))
    label(draw, (1195, 1140), "Disagree / uncertain", "#C53030")

    image.save(OUTPUT, quality=95)
    print(OUTPUT)


if __name__ == "__main__":
    main()
