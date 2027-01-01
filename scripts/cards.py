"""Draw the two public statistics panels in the profile palette."""
from html import escape


def panels(data, dark, mobile):
    paper, ink, muted, blue, pink = (
        ("#112957", "#f1f8ff", "#b9d7fc", "#56f4ef", "#ff91cb") if dark else
        ("#e6f2ff", "#122957", "#405c88", "#06689e", "#b01c70")
    )
    colors = (["#53eee4", "#ff90c4", "#6ab7ff", "#ffdc77", "#c1a7ff", "#b2c6dd"]
              if dark else ["#009eac", "#e45097", "#287fda", "#e9a52b", "#8864ce", "#8da5c6"])
    w, h = (584, 646) if mobile else (1200, 312)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
           f'<title>{data["prs"]} public pull requests, {data["merged"]} merged. Languages by bytes.</title>',
           '<style>text{font-family:"Segoe UI",Arial,sans-serif}.num{font-family:Consolas,monospace}</style>']

    def text(x, y, content, size=22, fill=ink, weight=600, anchor="start", style=""):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                   f'font-weight="{weight}" fill="{fill}" class="{style}">{escape(str(content))}</text>')

    def panel(title):
        svg.append(f'<rect width="584" height="312" rx="21" fill="{paper}"/>')
        text(28, 52, title, 29, blue, 750)
        for x, y, scale, color in [(530, 40, 1.2, blue), (550, 53, .7, pink)]:
            svg.append(f'<path transform="translate({x} {y}) scale({scale})" fill="{color}" '
                       'd="M0 -13Q1 -1 11 0Q1 1 0 13Q-1 1 -11 0Q-1 -1 0 -13"/>')

    panel("GitHub activity")
    rows = [
        ("Public pull requests", "prs", "M5 6V21M14 5H18Q22 5 22 10V22M17 1L13 5L17 9"),
        ("External repos", "external", "M6 4V22M6 14H13Q20 14 20 8V4"),
        ("Stars earned", "stars", "M13 1L16.5 9L25 10L19 16L21 25L13 21L5 25L7 16L1 10L10 9Z"),
        ("Original repos", "repos", "M5 22V5Q5 2 9 2H23V19H8Q2 20 6 24H11M16 24H23V19M10 7H17"),
    ]
    for idx, (key, field, outline) in enumerate(rows):
        y = 108 + idx * 43
        text(67, y, key)
        text(345, y, data[field], 25, ink, 700, "end", "num")
        color = blue if idx % 2 == 0 else pink
        svg.append(f'<g transform="translate(27 {y-21}) scale(.88)" stroke="{color}" '
                   f'stroke-width="2.3" fill="{paper}" stroke-linecap="round" stroke-linejoin="round">'
                   f'<path d="{outline}" fill="none"/>')
        if idx < 2:
            for x, cy in ([(5, 5), (5, 22), (22, 22)] if not idx else [(6, 4), (6, 22), (20, 4)]):
                svg.append(f'<circle cx="{x}" cy="{cy}" r="3"/>')
        svg.append("</g>")
    for color, pct in [(blue, 100), (pink, 100 * data["merged"] / data["prs"])]:
        svg.append(f'<circle cx="462" cy="162" r="68" pathLength="100" stroke="{color}" '
                   f'stroke-width="9" fill="none" stroke-dasharray="{pct:.3f} 100" '
                   'transform="rotate(-90 462 162)"/>')
    text(462, 171, data["merged"], 49 if data["merged"] < 1000 else 36, ink, 800, "middle")
    text(462, 198, "MERGED", 17, blue, 700, "middle", "num")
    text(28, 282, "PUBLIC REPOS  /  ALL TIME", 16, muted, 600, style="num")
    svg.append('<g transform="translate(0 334)">' if mobile else '<g transform="translate(616 0)">')
    panel("Most used languages")
    items = sorted(data["languages"].items(), key=lambda a: (-a[1], a[0]))
    total = sum(n for _, n in items)
    if len(items) > 6:
        items = items[:5] + [("Other", sum(n for _, n in items[5:]))]
    svg.append('<clipPath id="bar"><rect x="28" y="83" width="528" height="17" rx="8"/></clipPath>')
    left = 28.0
    for idx, (language, n) in enumerate(items):
        segment = 528 * n / total
        color = colors[idx]
        svg.append(f'<rect x="{left:.2f}" y="83" width="{segment+.2:.2f}" height="17" '
                   f'fill="{color}" clip-path="url(#bar)"/>')
        left += segment
        x, y = 28 + (idx % 2) * 275, 147 + (idx // 2) * 44
        svg.append(f'<circle cx="{x+8}" cy="{y-7}" r="7" fill="{color}"/>')
        text(x+26, y, language if len(language) < 15 else language[:12] + "…", 21 if len(language) <= 11 else 17)
        text(x+249, y, f"{100*n/total:.1f}%", 22, ink, 700, "end", "num")
    text(28, 282, "BYTES  /  PUBLIC NON-FORK REPOS", 16, muted, 600, style="num")
    return "\n".join(svg + ["</g></svg>\n"])
