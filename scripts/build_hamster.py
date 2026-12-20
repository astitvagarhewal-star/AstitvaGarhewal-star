import datetime
import json
import os
import sys
import urllib.request

USERNAME = os.environ.get("USERNAME", "AstitvaGarhewal-star")
OUT_PATH = os.environ.get("OUT_PATH", "assets/hamster.svg")

# Card & stage geometry (exact 4px integer pixel grid: 96x64)
W, H = 840, 324
SX, SY, SW, SH, PX = 24, 38, 384, 256, 4
GW, GH = SW // PX, SH // PX  # 96 x 64

PALETTE = {
    "K": "#111622",  # outline
    "W": "#f8fafd",  # white fur
    "S": "#cdd9ec",  # cool shadow
    "D": "#9fb2d4",  # deeper shadow
    "P": "#f2a885",  # peach inner ear / blush / pad
    "R": "#e86a5e",  # pink nose
}

# Left half (18 cols), mirrored automatically -> 36 x 46 fluffy white hamster
BIG_LEFT = [
    "........KKKK......",
    ".......KPPPPK.....",
    "......KPWPPWPK....",
    "......KWWWWWWKKKKK",
    "......KWWWWWWWWWWW",
    ".....KSSWWWWWWWWWW",
    "....KSSWWWWWWWWWWW",
    "....KSWWWWWWWWWWWW",
    "...KSSWWWWWWWWWWWW",
    "...KSWWWWWWWWWWWWW",
    "...KSWWWWWWWWWWWWW",
    "..KSSWWWWWWWWWWWWW",
    "..KSWWWWWWWWWWWWWW",
    "..KSWWWWWWWWWWWWWW",
    "..KSWWWWWWWWWWWWWW",
    "..KSWWWWWWWWWWWWWW",
    "..KSSWWWWWWWWWWWWW",
    "..KSWWWWPPWWWWWWWW",
    "..KSWWWWPPPWWWWWWW",
    "..KSSSWWWWWWWWWWWW",
    "...KSSWWWWWWWWWWWW",
    "...KDSSWWWWWWWWWWW",
    "..KKDDSSSWWWWWWWWW",
    ".KWWKDDSSWWWWWWWWW",
    "KWWWWKSSSWWWWWWWWW",
    "KWWWWPKWWWWWWWWWWW",
    "KWWWWWKSSWWWWWWWWW",
    ".KWWWWKSSWWWWWWWWW",
    "..KKKKSSSWWWWWWWWW",
    "..KSSSWWWWWWWWWWWW",
    "..KSSWWWWWWWWWWWWW",
    "..KSWWWWWWWWWWWWWW",
    "..KSWWWWWWWWWWWWWW",
    ".KSSWWWWWWWWWWWWWW",
    ".KSWWWWWWWWWWWWWWW",
    ".KSWWWWWWWWWWWWWWW",
    ".KSWWWWWWWWWWWWWWW",
    "KSSWWWWWWWWWWWWWWW",
    "KSSWWWWWWWWWWWWWWW",
    "KSWWWWWWWWWWWWWWWW",
    "KSWWWWWWWWWWWWWWWW",
    "KSWWWWWWWWWWWWWWWW",
    "KSWWWWWWWWWWWWWWWW",
    "KSWWWWWWWWWWWWWWWW",
    "KSWWWWWWWWWWWWWWWW",
    "KSWWWWWWWWWWWWWWWW",
]
BIG_ROWS = [r + r[::-1] for r in BIG_LEFT]

SMALL_SLEEP = [
    "..KK......KK..",
    ".KPPK....KPPK.",
    ".KPWKKKKKKWPK.",
    ".KWWWWWWWWWWK.",
    "KWWWWWWWWWWWWK",
    "KWWKKWWWWKKWWK",
    "KWPWWWPPWWWPWK",
    "KSWWWWWWWWWWSK",
    ".KSWWWWWWWWSK.",
    "..KKPPWWPPKK..",
    "....KKKKKK....",
]
SMALL_AWAKE = [
    "..KK......KK..",
    ".KPPK....KPPK.",
    ".KPWKKKKKKWPK.",
    ".KWWWWWWWWWWK.",
    "KWWWKWWWWKWWWK",
    "KWWWKWWWWKWWWK",
    "KWPWWWPPWWWPWK",
    "KSWWWKWWKWWWSK",
    ".KSWWWWWWWWSK.",
    "..KKPPWWPPKK..",
    "....KKKKKK....",
]


def rect(gx, gy, gw, gh, color, ox=SX, oy=SY):
    return (
        f'<rect x="{ox + gx * PX}" y="{oy + gy * PX}" '
        f'width="{gw * PX}" height="{gh * PX}" fill="{color}"/>'
    )


def rle_rects(rows, ox, oy):
    out = []
    for y, row in enumerate(rows):
        x = 0
        n = len(row)
        while x < n:
            ch = row[x]
            color = PALETTE.get(ch)
            if not color:
                x += 1
                continue
            end = x + 1
            while end < n and row[end] == ch:
                end += 1
            out.append(rect(x, y, end - x, 1, color, ox, oy))
            x = end
    return "".join(out)


def build_sky_and_floor():
    bands = [
        (0, 14, "#1b2f78", None),
        (14, 16, "#1b2f78", "#244099"),
        (16, 28, "#244099", None),
        (28, 30, "#244099", "#2f52ba"),
        (30, 41, "#2f52ba", None),
        (41, 43, "#2f52ba", "#3e67d6"),
        (43, 51, "#3e67d6", None),
        (51, 53, "#3e67d6", "#4e7be8"),
        (53, 56, "#4e7be8", None),
    ]
    parts = []
    for y0, y1, c1, c2 in bands:
        if c2 is None:
            parts.append(rect(0, y0, GW, y1 - y0, c1))
        else:
            parts.append(rect(0, y0, GW, y1 - y0, c1))
            for y in range(y0, y1):
                offset = y % 2
                for x in range(offset, GW, 2):
                    parts.append(rect(x, y, 1, 1, c2))

    # Crisp pixel floor ledge (rows 56..63)
    parts.append(rect(0, 56, GW, 1, "#5e7ec7"))
    parts.append(rect(0, 57, GW, 1, "#385294"))
    parts.append(rect(0, 58, GW, 6, "#1f2e5e"))
    for sx, sy, c in [
        (7, 60, "#2f4582"), (22, 62, "#172247"), (36, 59, "#2f4582"),
        (52, 61, "#172247"), (67, 60, "#2f4582"), (83, 62, "#172247"),
        (14, 61, "#172247"), (76, 59, "#2f4582"),
    ]:
        parts.append(rect(sx, sy, 2, 1, c))

    # Pixel stars
    stars_a = [(8, 6), (25, 11), (42, 5), (61, 9), (79, 7), (89, 17), (16, 22), (71, 24)]
    stars_b = [(12, 15), (33, 18), (52, 13), (68, 16), (85, 11), (20, 31), (49, 29)]
    tw_a = "".join(rect(x, y, 1, 1, "#dbe7ff") for x, y in stars_a)
    tw_b = "".join(rect(x, y, 1, 1, "#a7c2ff") for x, y in stars_b)
    parts.append(f'<g class="tw1">{tw_a}</g><g class="tw2">{tw_b}</g>')
    return "".join(parts)


def build_pellets():
    # Little floating orange food crumbs during the sleepy/wake-up intro
    items = [
        (46, 24, 2, "#f08c28", "#ffc266"),
        (21, 35, 3, "#f08c28", "#ffc266"),
        (59, 49, 2, "#e87f24", "#ffc266"),
    ]
    out = []
    for x, y, s, body, hi in items:
        out.append(rect(x, y, s, s, body))
        out.append(rect(x, y, 1, 1, hi))
    return "".join(out)


def build_big_hamster_parts():
    ox, oy = SX + 6 * PX, SY + 18 * PX
    body = rle_rects(BIG_ROWS, ox, oy)

    # Nose (always shown)
    nose = rect(17, 17, 2, 2, "#e86a5e", ox, oy) + rect(17, 17, 1, 1, "#ffb8b0", ox, oy)

    # Open eyes + happy squint blink
    eyes_open = (
        rect(10, 12, 3, 4, "#111622", ox, oy)
        + rect(10, 12, 1, 1, "#ffffff", ox, oy)
        + rect(23, 12, 3, 4, "#111622", ox, oy)
        + rect(23, 12, 1, 1, "#ffffff", ox, oy)
    )
    eyes_squint = (
        rect(10, 14, 1, 1, "#111622", ox, oy)
        + rect(11, 13, 1, 1, "#111622", ox, oy)
        + rect(12, 14, 1, 1, "#111622", ox, oy)
        + rect(23, 14, 1, 1, "#111622", ox, oy)
        + rect(24, 13, 1, 1, "#111622", ox, oy)
        + rect(25, 14, 1, 1, "#111622", ox, oy)
    )

    # Cute w-smile with subtle pink center
    smile = (
        rect(15, 19, 1, 1, "#111622", ox, oy)
        + rect(17, 19, 2, 1, "#111622", ox, oy)
        + rect(20, 19, 1, 1, "#111622", ox, oy)
        + rect(16, 20, 1, 1, "#111622", ox, oy)
        + rect(19, 20, 1, 1, "#111622", ox, oy)
        + rect(17, 20, 2, 1, "#e86a5e", ox, oy)
    )

    # Deal-with-it pixel sunglasses
    shades = "".join([
        rect(4, 11, 28, 1, "#0d1117", ox, oy),
        rect(7, 12, 22, 1, "#0d1117", ox, oy),
        rect(7, 13, 9, 1, "#0d1117", ox, oy),
        rect(20, 13, 9, 1, "#0d1117", ox, oy),
        rect(8, 14, 7, 1, "#0d1117", ox, oy),
        rect(21, 14, 7, 1, "#0d1117", ox, oy),
        rect(9, 15, 5, 1, "#0d1117", ox, oy),
        rect(22, 15, 5, 1, "#0d1117", ox, oy),
        # crisp diagonal lens glints
        rect(9, 12, 1, 1, "#ffffff", ox, oy),
        rect(10, 12, 1, 1, "#b6d0ff", ox, oy),
        rect(10, 13, 1, 1, "#ffffff", ox, oy),
        rect(11, 13, 1, 1, "#b6d0ff", ox, oy),
        rect(11, 14, 1, 1, "#ffffff", ox, oy),
        rect(12, 14, 1, 1, "#b6d0ff", ox, oy),
        rect(22, 12, 1, 1, "#ffffff", ox, oy),
        rect(23, 12, 1, 1, "#b6d0ff", ox, oy),
        rect(23, 13, 1, 1, "#ffffff", ox, oy),
        rect(24, 13, 1, 1, "#b6d0ff", ox, oy),
        rect(24, 14, 1, 1, "#ffffff", ox, oy),
        rect(25, 14, 1, 1, "#b6d0ff", ox, oy),
    ])
    return body, nose, eyes_open, eyes_squint, smile, shades


def build_speech_bubble():
    # Pixel-stepped white bubble with pointer tail on the left
    frame = (
        '<rect x="208" y="94" width="180" height="100" fill="#111622"/>'
        '<rect x="204" y="98" width="188" height="92" fill="#111622"/>'
        '<rect x="200" y="156" width="8" height="20" fill="#111622"/>'
        '<rect x="196" y="162" width="8" height="12" fill="#111622"/>'
        '<rect x="192" y="166" width="6" height="6" fill="#111622"/>'
        '<rect x="212" y="98" width="172" height="92" fill="#ffffff"/>'
        '<rect x="208" y="102" width="180" height="84" fill="#ffffff"/>'
        '<rect x="204" y="158" width="8" height="14" fill="#ffffff"/>'
        '<rect x="200" y="164" width="6" height="6" fill="#ffffff"/>'
        '<rect x="196" y="168" width="4" height="2" fill="#ffffff"/>'
    )
    txt = (
        '<text x="298" y="126" text-anchor="middle" class="bubble-t" font-size="15">'
        '<tspan class="t1">hi, i\'m </tspan>'
        '<tspan class="t2" fill="#2d64f5">astitva</tspan>'
        '</text>'
        '<text x="298" y="150" text-anchor="middle" class="bubble-t" font-size="14.5">'
        '<tspan class="t3">founder </tspan>'
        '<tspan class="t4">&amp; builder</tspan>'
        '</text>'
        '<text x="298" y="174" text-anchor="middle" class="bubble-t" font-size="14.5">'
        '<tspan class="t5">at </tspan>'
        '<tspan class="t6">agvibe labs</tspan>'
        '</text>'
    )
    return frame + txt


def fetch_stats(token):
    query = """
    query($login: String!) {
      user(login: $login) {
        createdAt
        contributionsCollection {
          contributionCalendar {
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": USERNAME}}).encode(),
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "tiny-hamster-card",
        },
    )
    data = json.loads(urllib.request.urlopen(req, timeout=20).read())["data"]["user"]
    created = datetime.datetime.fromisoformat(data["createdAt"].replace("Z", "+00:00"))
    now = datetime.datetime.now(datetime.timezone.utc)
    age_days = max(1, (now - created).days)

    days = [
        d
        for w in data["contributionsCollection"]["contributionCalendar"]["weeks"]
        for d in w["contributionDays"]
    ]
    streak = 0
    for d in reversed(days):
        if d["contributionCount"] > 0:
            streak += 1
        elif streak == 0:
            continue
        else:
            break
    weekly = sum(d["contributionCount"] for d in days[-7:])
    return weekly, streak, age_days


def render_svg(weekly, streak, age_days):
    is_active = weekly > 0
    if not is_active:
        love_filled = 1
    else:
        love_filled = min(10, max(3, round(3 + (weekly / 50) * 7)))

    love_rects = "".join(
        f'<rect x="{576 + i * 14}" y="207" width="10" height="10" '
        f'fill="{"#4493f8" if i < love_filled else "#1e293b"}"/>'
        for i in range(10)
    )

    sky_floor = build_sky_and_floor()
    pellets = build_pellets()
    sm_ox, sm_oy = SX + 28 * PX, SY + 45 * PX
    sm_sleep = rle_rects(SMALL_SLEEP, sm_ox, sm_oy)
    sm_awake = rle_rects(SMALL_AWAKE, sm_ox, sm_oy)
    body, nose, eyes_open, eyes_squint, smile, shades = build_big_hamster_parts()
    bubble = build_speech_bubble()

    if is_active:
        scene = f"""
        <g class="pellets">{pellets}</g>
        <g class="sm-sleep">{sm_sleep}
          <text x="{sm_ox + 60}" y="{sm_oy - 6}" class="mono zzz">z</text>
        </g>
        <g class="sm-awake">{sm_awake}</g>
        <g class="hero">
          <g class="bob">
            {body}{nose}{smile}
            <g class="eye-open">{eyes_open}</g>
            <g class="eye-squint">{eyes_squint}</g>
            <g class="shades">{shades}</g>
          </g>
        </g>
        <g class="bubble">{bubble}</g>
        """
        mood_svg = (
            '<text x="576" y="104" class="val mood-sleep">sleepy</text>'
            '<text x="576" y="104" class="val mood-happy">happy</text>'
        )
    else:
        scene = f"""
        <g>{pellets}</g>
        <g class="sleep-idle">{sm_sleep}
          <text x="{sm_ox + 60}" y="{sm_oy - 6}" class="mono zzz-idle">z</text>
        </g>
        """
        mood_svg = '<text x="576" y="104" class="val">sleepy</text>'

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs>
    <clipPath id="stageClip">
      <rect x="{SX}" y="{SY}" width="{SW}" height="{SH}"/>
    </clipPath>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
      .title {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 11px; fill: #6e7681; letter-spacing: 0.9px; }}
      .lbl {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 11px; fill: #6e7681; letter-spacing: 0.6px; }}
      .val {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 13.5px; fill: #e6edf3; font-weight: 600; }}
      .note {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 12px; fill: #8b949e; }}
      .bubble-t {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-weight: 700; fill: #111622; }}
      .zzz {{ font-size: 14px; font-weight: 700; fill: #cfe0ff; }}
      .zzz-idle {{ font-size: 14px; font-weight: 700; fill: #cfe0ff; animation: zfloat 1.8s steps(2) infinite; }}

      @keyframes twA {{ 0%, 60% {{ opacity: 1; }} 61%, 100% {{ opacity: 0.3; }} }}
      @keyframes twB {{ 0%, 40% {{ opacity: 0.35; }} 41%, 100% {{ opacity: 1; }} }}
      @keyframes zfloat {{ 0% {{ transform: translateY(0); opacity: 0.9; }} 100% {{ transform: translateY(-10px); opacity: 0.2; }} }}
      @keyframes pellets {{ 0%, 17% {{ opacity: 1; }} 18%, 100% {{ opacity: 0; }} }}
      @keyframes smSleep {{ 0%, 9% {{ opacity: 1; }} 10%, 100% {{ opacity: 0; }} }}
      @keyframes smAwake {{
        0%, 9% {{ opacity: 0; transform: translateY(0); }}
        10% {{ opacity: 1; transform: translateY(-4px); }}
        14% {{ opacity: 1; transform: translateY(0); }}
        17% {{ opacity: 1; transform: translateY(-4px); }}
        18%, 100% {{ opacity: 0; }}
      }}
      @keyframes hero {{
        0%, 17% {{ opacity: 0; transform: translateY(16px); }}
        18% {{ opacity: 1; transform: translateY(6px); }}
        20%, 97% {{ opacity: 1; transform: translateY(0); }}
        98%, 100% {{ opacity: 0; }}
      }}
      @keyframes bob {{
        0%, 49% {{ transform: translateY(0); }}
        50%, 100% {{ transform: translateY(-3px); }}
      }}
      @keyframes eyeOpen {{
        0%, 27% {{ opacity: 1; }}
        28%, 33% {{ opacity: 0; }}
        34%, 100% {{ opacity: 1; }}
      }}
      @keyframes eyeSquint {{
        0%, 27% {{ opacity: 0; }}
        28%, 33% {{ opacity: 1; }}
        34%, 100% {{ opacity: 0; }}
      }}
      @keyframes shadesDrop {{
        0%, 34% {{ opacity: 0; transform: translateY(-36px); }}
        35% {{ opacity: 1; transform: translateY(-28px); }}
        38% {{ opacity: 1; transform: translateY(2px); }}
        40%, 97% {{ opacity: 1; transform: translateY(0); }}
        98%, 100% {{ opacity: 0; }}
      }}
      @keyframes bubbleIn {{
        0%, 19% {{ opacity: 0; transform: translateY(6px); }}
        21%, 97% {{ opacity: 1; transform: translateY(0); }}
        98%, 100% {{ opacity: 0; }}
      }}
      @keyframes t1 {{ 0%, 22% {{ opacity: 0; }} 23%, 97% {{ opacity: 1; }} 98%, 100% {{ opacity: 0; }} }}
      @keyframes t2 {{ 0%, 26% {{ opacity: 0; }} 27%, 97% {{ opacity: 1; }} 98%, 100% {{ opacity: 0; }} }}
      @keyframes t3 {{ 0%, 38% {{ opacity: 0; }} 39%, 97% {{ opacity: 1; }} 98%, 100% {{ opacity: 0; }} }}
      @keyframes t4 {{ 0%, 42% {{ opacity: 0; }} 43%, 97% {{ opacity: 1; }} 98%, 100% {{ opacity: 0; }} }}
      @keyframes t5 {{ 0%, 47% {{ opacity: 0; }} 48%, 97% {{ opacity: 1; }} 98%, 100% {{ opacity: 0; }} }}
      @keyframes t6 {{ 0%, 51% {{ opacity: 0; }} 52%, 97% {{ opacity: 1; }} 98%, 100% {{ opacity: 0; }} }}
      @keyframes moodSleep {{ 0%, 9% {{ opacity: 1; }} 10%, 100% {{ opacity: 0; }} }}
      @keyframes moodHappy {{ 0%, 9% {{ opacity: 0; }} 10%, 97% {{ opacity: 1; }} 98%, 100% {{ opacity: 0; }} }}

      .tw1 {{ animation: twA 2.4s steps(1) infinite; }}
      .tw2 {{ animation: twB 3.1s steps(1) infinite; }}
      .pellets {{ animation: pellets 10s steps(1) infinite; }}
      .sm-sleep {{ animation: smSleep 10s steps(1) infinite; }}
      .sm-awake {{ animation: smAwake 10s steps(1) infinite; }}
      .hero {{ animation: hero 10s linear infinite; }}
      .bob {{ animation: bob 1.4s steps(1) infinite; }}
      .eye-open {{ animation: eyeOpen 10s steps(1) infinite; }}
      .eye-squint {{ animation: eyeSquint 10s steps(1) infinite; }}
      .shades {{ animation: shadesDrop 10s linear infinite; }}
      .bubble {{ animation: bubbleIn 10s linear infinite; }}
      .t1 {{ animation: t1 10s steps(1) infinite; }}
      .t2 {{ animation: t2 10s steps(1) infinite; }}
      .t3 {{ animation: t3 10s steps(1) infinite; }}
      .t4 {{ animation: t4 10s steps(1) infinite; }}
      .t5 {{ animation: t5 10s steps(1) infinite; }}
      .t6 {{ animation: t6 10s steps(1) infinite; }}
      .mood-sleep {{ animation: moodSleep 10s steps(1) infinite; }}
      .mood-happy {{ animation: moodHappy 10s steps(1) infinite; }}
    </style>
  </defs>

  <rect width="{W}" height="{H}" rx="6" fill="#0d1117"/>
  <text x="{SX}" y="26" class="title">TINY HAMSTER</text>

  <g clip-path="url(#stageClip)">
    {sky_floor}
    {scene}
  </g>
  <rect x="{SX}" y="{SY}" width="{SW}" height="{SH}" fill="none" stroke="#303d5e" stroke-width="1.5"/>

  <text x="446" y="104" class="lbl">MOOD</text>
  {mood_svg}

  <text x="446" y="132" class="lbl">FED THIS WEEK</text>
  <text x="576" y="132" class="val">{weekly} contributions</text>

  <text x="446" y="160" class="lbl">STREAK</text>
  <text x="576" y="160" class="val">{streak} days</text>

  <text x="446" y="188" class="lbl">AGE</text>
  <text x="576" y="188" class="val">{age_days} days</text>

  <text x="446" y="216" class="lbl">LOVE</text>
  <g>{love_rects}</g>

  <text x="446" y="264" class="note">it hoards my commits</text>
  <text x="446" y="283" class="note">no commits, it naps</text>
</svg>
"""
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(svg)


def main():
    token = os.environ.get("GH_TOKEN", "").strip()
    if "--seed" in sys.argv or not token:
        render_svg(weekly=12, streak=3, age_days=250)
        return
    try:
        weekly, streak, age_days = fetch_stats(token)
        render_svg(weekly, streak, age_days)
    except Exception as exc:
        print(f"warn: stats fetch failed ({exc}); keeping seed fallback", file=sys.stderr)
        if not os.path.exists(OUT_PATH):
            render_svg(weekly=12, streak=3, age_days=250)


if __name__ == "__main__":
    main()
