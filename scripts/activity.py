"""Animated contribution calendar with original pixel sprites and timed spark bursts."""
from datetime import date

LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
DURATION = 18
STEP = 21


def position(x, y):
    return 59 + x * STEP, 98 + y * STEP


def sprite(robot, accent):
    outline = "#081636"
    hat = "#ff9fcf" if robot else "#fffbed"
    face = "#0d183b" if robot else "#fff4df"
    eyes = accent if robot else outline
    hair = ("M-10 -5V-10H-5V-12H5V-10H10V1H-10Z" if robot else
            "M-11 0V-7H-9V-10H-5V-12H1V-14H4V-12H8V-9H11V0H8V-4H5V-1H2V-4H-2V-2H-6V-4H-8V0Z")
    antenna = (f'<path stroke="{outline}" stroke-width="2" d="M0 -12V-16"/>'
               f'<rect x="-2.5" y="-18" width="5" height="5" fill="{accent}"/>') if robot else ""
    return f"""
    <ellipse cx="0" cy="11" rx="12" ry="3" opacity=".18" fill="#0b1b50"/>
    <g stroke="{outline}" stroke-width="2" stroke-linejoin="round">
      <path fill="{accent}" d="M-6 3H6V10H-6Z"/>
      <path fill="{outline}" d="M-6 10h4v3h-5z">
        <animateTransform attributeName="transform" type="translate" values="0 0;0 -3;0 0" dur=".4s" repeatCount="indefinite"/>
      </path>
      <path fill="{outline}" d="M2 10h4l1 3H2z">
        <animateTransform attributeName="transform" type="translate" values="0 -3;0 0;0 -3" dur=".4s" repeatCount="indefinite"/>
      </path>
      <rect x="-9" y="-7" width="18" height="13" fill="{face}" rx="4"/>
      <path d="{hair}" fill="{hat}"/>
    </g>
    {antenna}<path stroke="{eyes}" stroke-width="2.4" d="M-4 -1V3 M4 -1V3"/>
    <path stroke="{accent}" stroke-width="2" d="M-8 3h3 M5 3h3"/>"""


def animation(attr, frames):
    times = ";".join(f"{t / DURATION:.5f}" for t, _ in frames)
    values = ";".join(str(v) for _, v in frames)
    return (f'<animate attributeName="{attr}" dur="{DURATION}s" repeatCount="indefinite" '
            f'keyTimes="{times}" values="{values}"/>')


def burst(x, y, t, color, paper, cells):
    cx, cy = position(x, y)
    # A stepped halo, brief cross-shaped spark, then quiet tiles that fade back in.
    fuse = animation("opacity", [(0, 0), (t, 0), (t+.06, 1), (t+1.05, 1),
                                 (t+1.13, 0), (DURATION, 0)])
    spark = animation("opacity", [(0, 0), (t+1, 0), (t+1.15, 1),
                                  (t+1.34, .94), (t+1.68, 0), (DURATION, 0)])
    clear = animation("opacity", [(0, 0), (t+1.1, 0), (t+1.23, 1), (t+1.78, 1),
                                  (t+2.68, 0), (DURATION, 0)])
    mask = []
    for dx, dy in [(0, 0), (1, 0), (2, 0), (-1, 0), (-2, 0), (0, 1), (0, 2), (0, -1), (0, -2)]:
        if (x+dx, y+dy) in cells:
            mask.append(f'<rect x="{dx*STEP-9}" y="{dy*STEP-9}" width="18" height="18" rx="3"/>')
    return f"""
    <g transform="translate({cx} {cy})">
      <g opacity="0" fill="{paper}">{clear}{''.join(mask)}</g>
      <g opacity="0">{fuse}
        <circle r="9" fill="#071539" stroke="{color}" stroke-width="2.5"/>
        <path d="M-5 -1V-4H-2 M2 -9V-12H6" fill="none" stroke="#fff" stroke-width="2.5"/>
        <path d="M7 -18V-10 M3 -14H11" stroke="#ffb13d" stroke-width="3">
          <animate attributeName="opacity" values=".35;1;.35" dur=".42s" repeatCount="indefinite"/>
        </path>
      </g>
      <g opacity="0">{spark}
        <path d="M-44 0H44M0 -44V44" stroke="{color}" stroke-width="12"/>
        <path d="M-31 0H31M0 -31V31" stroke="#fff8ba" stroke-width="6"/>
        <path d="M-14 -14H14V14H-14Z" fill="{color}"/>
        <path d="M-8 -8H8V8H-8Z" fill="#fffadb"/>
        <path d="M-25 -22h6 M19 22h6 M-25 22h6 M19 -22h6" stroke="{color}" stroke-width="6"/>
      </g>
    </g>"""


def runner(cells, robot, color, paper, width):
    # Stagger the actors. Each walks one half of the calendar in both directions.
    left, right = (width//2 + 1, width-1) if robot else (0, width//2-1)
    start = right-2 if robot else left+1
    current = (start, 4 if robot else 2)
    frames = [(0, current)]
    effects = []
    for idx in range(3):
        i = 2-idx if robot else idx
        lo = left + (right-left+1)*i//3
        hi = left + (right-left+1)*(i+1)//3
        options = [p for p in cells if lo <= p[0] < hi]
        x, y = max(options, key=lambda p: (cells[p], -abs(2*p[0]-lo-hi), -abs(p[1]-3)))
        t = 1.65 + idx*5 + (1.2 if robot else 0)
        safe = x+3 if x+3 <= right else x-3
        frames.extend([(t-0.75, (x, current[1])), (t, (x, y)),
                       (t+.78, (safe, y)), (t+1.9, (safe, y))])
        current = (safe, y)
        effects.append(burst(x, y, t, color, paper, cells))
    frames.extend([(16.8, (start, current[1])), (DURATION, frames[0][1])])
    coords = ";".join("%d %d" % position(*pt) for _, pt in frames)
    times = ";".join(f"{time/DURATION:.5f}" for time, _ in frames)
    return "".join(effects) + f"""
    <g>
      <animateTransform attributeName="transform" type="translate" dur="{DURATION}s"
        keyTimes="{times}" values="{coords}" repeatCount="indefinite"/>
      <g>{sprite(robot, color)}
        <animateTransform attributeName="transform" type="translate" values="0 0;0 -2;0 0"
          dur=".4s" repeatCount="indefinite"/>
      </g>
    </g>"""


def calendar_svg(calendar, dark):
    colors = (["#1d3b69", "#1477bc", "#129fd8", "#37e6dc", "#ff8acb"] if dark else
              ["#d4e6fa", "#73d9e2", "#2798de", "#2259bd", "#ce3187"])
    paper, ink = ("#10254e", "#d9f2ff") if dark else ("#f0f7ff", "#153766")
    weeks = calendar["weeks"]
    cells, tiles, months = {}, [], []
    total = calendar["totalContributions"]
    last_month = -4
    first_slot = None
    for x, week in enumerate(weeks):
        for day in week["contributionDays"]:
            y = day["weekday"]
            cx, cy = position(x, y)
            stamp = date.fromisoformat(day["date"])
            # A missing week with no contributions leaves the total unchanged.
            # Match each displayed grid slot to its actual calendar date.
            slot = x * 7 + y
            if first_slot is None:
                first_slot = slot
                first_date = stamp
            if (not 0 <= y <= 6 or stamp.isoweekday() % 7 != y
                    or slot - first_slot != len(cells)
                    or (stamp - first_date).days != len(cells)):
                raise ValueError("Non-contiguous contribution calendar")
            if stamp.day == 1 and x-last_month >= 3 and x < len(weeks):
                months.append(f'<text x="{cx-8}" y="72">{MONTHS[stamp.month-1]}</text>')
                last_month = x
            cells[x, y] = day["contributionCount"]
            fill = colors[LEVELS.index(day["contributionLevel"])]
            tiles.append(f'<rect x="{cx-8.5}" y="{cy-8.5}" width="17" height="17" rx="3" fill="{fill}"/>')
    if not (52 <= len(weeks) <= 54 and len(cells) >= 360 and sum(cells.values()) == total):
        raise ValueError("Incomplete contribution calendar")
    legend = "".join(f'<rect x="{980+i*24}" y="21" width="18" height="18" rx="3" fill="{v}"/>'
                     for i, v in enumerate(colors))
    sprites = runner(cells, False, "#1de7db", paper, len(weeks))
    sprites += runner(cells, True, "#ff79be", paper, len(weeks))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="260" viewBox="0 0 1200 260">
    <title>{total} contributions in the last year</title>
    <style>text{{font:600 16px "Segoe UI",Arial,sans-serif;fill:{ink}}}
      @media (prefers-reduced-motion: reduce){{.motion{{display:none}}}}</style>
    <rect width="1200" height="260" rx="22" fill="{paper}"/>
    <text x="49" y="38" style="font-size:23px">{total} contributions in the last year</text>
    <text x="932" y="36">Less</text>{legend}<text x="1106" y="36">More</text>
    {''.join(months)}
    <text x="7" y="124">Mon</text><text x="7" y="166">Wed</text><text x="7" y="208">Fri</text>
    {''.join(tiles)}
    <clipPath id="play"><rect x="41" y="77" width="1150" height="175" rx="5"/></clipPath>
    <g class="motion" clip-path="url(#play)">{sprites}</g></svg>
    """
