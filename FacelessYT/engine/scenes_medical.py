"""
Medical-explainer scene library — original SVG anatomy, rendered via Chromium.

Why SVG and not stock: the 3D medical animation this format normally runs on is
premium licensed content (SciePro / Scientific Animations tier). Drawing it
ourselves costs $0, carries no licence, no attribution and no claim risk, and
renders natively at 2160x3840. See MEDICAL_SHORT_FORMAT.md.

The 3D read comes from SVG filters, not from geometry:
  feTurbulence + feDiffuseLighting  -> lobular fat surface
  anisotropic feTurbulence + feDisplacementMap -> muscle fibre striation
  feSpecularLighting -> wet organ sheen
Chromium renders all of these correctly; that is why the renderer is a browser.

Every scene returns a complete <svg> string in a 1080x1920 viewBox. The build
script rasterises at deviceScaleFactor 2 for a 2160x3840 master.
"""
from __future__ import annotations

import math
import random

W, H = 1080, 1920

# ---------------------------------------------------------------- palette

PAL = {
    "void":      "#000000",
    "clinical":  "#071018",
    "muscle_hi": "#c8323f",
    "muscle":    "#9b1c2b",
    "muscle_lo": "#5e0f1a",
    "fascia":    "#f2e8d8",
    "fat_hi":    "#ffe14d",
    "fat":       "#f2c211",
    "fat_lo":    "#c78f06",
    "bone":      "#f4efe4",
    "lung":      "#e78d99",
    "lung_lo":   "#b45a68",
    "blood":     "#c0212f",
    "vein":      "#3f5fb0",
    "o2":        "#4fd8e8",
    "co2":       "#ff8a4c",
    "skin":      "#e8b48f",
    "skin_lo":   "#b97d59",
    "ink":       "#ffffff",
}


# ---------------------------------------------------------------- filters

def _defs(seed: int = 7) -> str:
    """Shared gradient + filter bank. Seeded so re-runs are byte-identical."""
    return f"""
<defs>
  <linearGradient id="gMuscle" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0"   stop-color="{PAL['muscle_hi']}"/>
    <stop offset="0.55" stop-color="{PAL['muscle']}"/>
    <stop offset="1"   stop-color="{PAL['muscle_lo']}"/>
  </linearGradient>
  <linearGradient id="gFat" x1="0.2" y1="0" x2="0.8" y2="1">
    <stop offset="0"   stop-color="{PAL['fat_hi']}"/>
    <stop offset="0.6" stop-color="{PAL['fat']}"/>
    <stop offset="1"   stop-color="{PAL['fat_lo']}"/>
  </linearGradient>
  <radialGradient id="gLung" cx="0.4" cy="0.35" r="0.8">
    <stop offset="0"   stop-color="#f6b3bd"/>
    <stop offset="0.6" stop-color="{PAL['lung']}"/>
    <stop offset="1"   stop-color="{PAL['lung_lo']}"/>
  </radialGradient>
  <radialGradient id="gSkin" cx="0.35" cy="0.3" r="0.85">
    <stop offset="0" stop-color="#f3cdaa"/>
    <stop offset="1" stop-color="{PAL['skin_lo']}"/>
  </radialGradient>
  <radialGradient id="gVign" cx="0.5" cy="0.45" r="0.75">
    <stop offset="0"    stop-color="#000" stop-opacity="0"/>
    <stop offset="0.65" stop-color="#000" stop-opacity="0.15"/>
    <stop offset="1"    stop-color="#000" stop-opacity="0.85"/>
  </radialGradient>

  <!-- lobular subcutaneous fat: bumpy, waxy, lit from upper-left -->
  <filter id="fFat" x="-12%" y="-12%" width="124%" height="124%">
    <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="4"
                  seed="{seed}" result="n"/>
    <feDiffuseLighting in="n" lighting-color="{PAL['fat_hi']}" surfaceScale="7"
                       diffuseConstant="1.05" result="lit">
      <feDistantLight azimuth="228" elevation="58"/>
    </feDiffuseLighting>
    <feComposite in="lit" in2="SourceGraphic" operator="in" result="tex"/>
    <feBlend in="SourceGraphic" in2="tex" mode="multiply"/>
  </filter>

  <!-- muscle fibre: turbulence stretched along the fibre axis, then displaced -->
  <filter id="fFibre" x="-8%" y="-8%" width="116%" height="116%">
    <feTurbulence type="fractalNoise" baseFrequency="0.006 0.5" numOctaves="3"
                  seed="{seed + 3}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="7"
                       xChannelSelector="R" yChannelSelector="G"/>
  </filter>

  <!-- wet organ sheen -->
  <filter id="fSheen" x="-10%" y="-10%" width="120%" height="120%">
    <feGaussianBlur in="SourceAlpha" stdDeviation="9" result="b"/>
    <feSpecularLighting in="b" surfaceScale="4" specularConstant="0.62"
                        specularExponent="22" lighting-color="#ffffff" result="s">
      <fePointLight x="300" y="200" z="380"/>
    </feSpecularLighting>
    <feComposite in="s" in2="SourceAlpha" operator="in" result="s2"/>
    <feComposite in="SourceGraphic" in2="s2" operator="arithmetic"
                 k1="0" k2="1" k3="1" k4="0"/>
  </filter>

  <filter id="fSoft"><feGaussianBlur stdDeviation="14"/></filter>
  <filter id="fGlow" x="-60%" y="-60%" width="220%" height="220%">
    <feGaussianBlur stdDeviation="16" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>"""


def _frame(body: str, bg: str = PAL["void"], seed: int = 7, vignette: bool = True) -> str:
    vg = f'<rect width="{W}" height="{H}" fill="url(#gVign)"/>' if vignette else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}">{_defs(seed)}'
            f'<rect width="{W}" height="{H}" fill="{bg}"/>{body}{vg}</svg>')


# ---------------------------------------------------------------- helpers

def _mirror(inner: str) -> str:
    """Draw one half, get the other free. Guarantees anatomical symmetry."""
    return f'{inner}<g transform="translate({W},0) scale(-1,1)">{inner}</g>'


# ---------------------------------------------------------------- body shell
#
# A figure built from floating ellipses reads as a robot. The fix is one
# continuous silhouette per half, mirrored, used as a clip path — every muscle
# and fat layer is then painted *inside* the body outline, so no seams show and
# the edge stays anatomical.

# Right half of a standing figure, centre line at x=540. Head -> shoulder ->
# arm -> flank -> outer leg -> foot -> inner leg -> crotch -> close at centre.
_HALF_BODY = (
    "M540,80 C602,80 640,142 640,204 C640,258 618,300 590,316 "
    "C584,334 582,348 582,360 C656,374 738,404 786,454 "
    "C830,500 842,564 836,632 C830,716 818,790 804,866 "
    "C794,930 786,976 778,1020 C772,1056 754,1070 738,1060 "
    "C724,1050 722,1026 726,994 C734,916 742,842 748,772 "
    "C750,728 746,696 736,668 C728,642 720,610 714,576 "
    "C704,668 708,760 704,838 C700,900 710,958 722,1016 "
    "C734,1084 738,1170 732,1268 C726,1368 712,1444 700,1508 "
    "C692,1572 684,1646 678,1710 C674,1772 670,1818 666,1852 "
    "C664,1876 648,1886 624,1884 C598,1882 586,1868 586,1842 "
    "C586,1762 582,1658 578,1556 C574,1452 568,1372 562,1290 "
    "C556,1196 548,1104 542,1022 L540,1022 Z"
)

# Same idea, seen from the front: slightly narrower flank, wider quadriceps.
_HALF_BODY_A = (
    "M540,80 C600,80 638,142 638,204 C638,258 616,300 588,316 "
    "C582,334 580,348 580,360 C652,374 732,404 780,454 "
    "C824,500 836,564 830,632 C824,716 812,790 798,866 "
    "C788,930 780,976 772,1020 C766,1056 748,1070 732,1060 "
    "C718,1050 716,1026 720,994 C728,916 736,842 742,772 "
    "C744,728 740,696 730,668 C722,642 714,610 708,576 "
    "C696,672 700,764 696,842 C692,904 702,962 714,1020 "
    "C728,1092 736,1178 730,1276 C724,1376 710,1448 698,1512 "
    "C690,1576 682,1648 676,1712 C672,1774 668,1820 664,1854 "
    "C662,1878 646,1888 622,1886 C596,1884 584,1870 584,1844 "
    "C584,1764 580,1660 576,1558 C572,1454 566,1374 560,1292 "
    "C554,1198 548,1106 542,1024 L540,1024 Z"
)


def _shell(path: str, cid: str) -> str:
    """
    clipPath from the mirrored silhouette, so callers can paint inside it.

    NB: a <g> is not a legal clipPath child — Chromium silently drops it, which
    leaves half the body unclipped. The mirror transform therefore goes on the
    <path> itself, which *is* legal.
    """
    return (f'<clipPath id="{cid}">'
            f'<path d="{path}"/>'
            f'<path d="{path}" transform="translate({W},0) scale(-1,1)"/>'
            f'</clipPath>')


def _blob(cx: float, cy: float, rx: float, ry: float, rot: float = 0) -> str:
    return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" transform="rotate({rot:.1f} {cx:.1f} {cy:.1f})"/>'


def _pair(dx: float, cy: float, rx: float, ry: float, rot: float = 0) -> str:
    """
    Left+right blob written in ONE coordinate space — never via _mirror.

    feDiffuseLighting is not mirror-safe: under scale(-1,1) the surface normal's
    x-component flips, N·L goes negative across most of the shape and the diffuse
    term clamps to black. Anything carrying #fFat must be emitted this way. It is
    also the physically honest choice — one key light across the whole body.
    """
    cx = W / 2
    return _blob(cx - dx, cy, rx, ry, rot) + _blob(cx + dx, cy, rx, ry, -rot)


def _striations(x: float, y: float, w: float, h: float, n: int,
                colour: str, op: float, rot: float = 0) -> str:
    """Thin fibre lines across a muscle belly — reads as striation at 4K."""
    out = []
    for i in range(n):
        f = (i + 0.5) / n
        px = x + w * f
        out.append(f'<path d="M{px:.1f},{y:.1f} Q{px + w * 0.06:.1f},{y + h / 2:.1f} '
                   f'{px:.1f},{y + h:.1f}" fill="none" stroke="{colour}" '
                   f'stroke-width="{1.6 + 1.4 * math.sin(f * math.pi):.2f}" stroke-opacity="{op}"/>')
    g = "".join(out)
    return f'<g transform="rotate({rot} {x + w / 2:.1f} {y + h / 2:.1f})">{g}</g>' if rot else g


def _follow_card(sub: str = "how your body actually works") -> str:
    """Closing CTA chip. Shared by every topic's final shot — the card is part
    of the format, not of any one video."""
    cx = W / 2
    return f"""
    <g transform="translate({cx - 430},1330)">
      <rect width="860" height="168" rx="46" fill="#ffffff" opacity="0.97"/>
      <circle cx="96" cy="84" r="54" fill="{PAL['co2']}" opacity="0.14"/>
      <circle cx="96" cy="84" r="54" fill="none" stroke="{PAL['co2']}" stroke-width="7"/>
      <text x="96" y="102" font-family="Fredoka" font-weight="700" font-size="52"
            fill="#14202b" text-anchor="middle">+</text>
      <text x="182" y="74" font-family="Fredoka" font-weight="700" font-size="48"
            fill="#14202b">Follow for more</text>
      <text x="182" y="128" font-family="Nunito" font-weight="600" font-size="36"
            fill="#6b7a88">{sub}</text>
    </g>
    """


def _bone(x1: float, y1: float, x2: float, y2: float, w: float,
          fill: str = None) -> str:
    """
    A long bone: shaft with round caps, plus slightly wider epiphyses at each
    end. Two circles and a stroked line read as bone far better than a rect.
    """
    f = fill or PAL["bone"]
    return (f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" '
            f'stroke="{f}" stroke-width="{w:.0f}" stroke-linecap="round"/>'
            f'<circle cx="{x1:.0f}" cy="{y1:.0f}" r="{w * 0.62:.0f}" fill="{f}"/>'
            f'<circle cx="{x2:.0f}" cy="{y2:.0f}" r="{w * 0.66:.0f}" fill="{f}"/>')


# ================================================================ SCENES

def hook_posterior_fat(seed: int = 7) -> str:
    """
    THE HOOK. Posterior figure, muscle exposed, saturated yellow subcutaneous
    fat loaded onto glutes / hips / thighs. Pure black. Must read as a *body*
    inside 200ms — that is the entire job of this frame.

    Everything is painted inside the mirrored silhouette clip, so the muscle
    bellies and fat pads never break the body outline.
    """
    cx = W / 2
    clip = _shell(_HALF_BODY, "cBack")

    # ---- muscle bed: fills the whole shell, then bellies are modelled on top
    bed = (f'<path d="{_HALF_BODY}" fill="url(#gMuscle)" filter="url(#fFibre)"/>')

    bellies = f"""
    <g fill="{PAL['muscle_hi']}" opacity="0.55" filter="url(#fFibre)">
      {_blob(cx - 170, 452, 118, 74, -16)}      <!-- trapezius -->
      {_blob(cx - 246, 512, 62, 104, -10)}      <!-- deltoid -->
      {_blob(cx - 148, 640, 104, 158, -6)}      <!-- latissimus -->
      {_blob(cx - 262, 716, 44, 132, -6)}       <!-- triceps -->
      {_blob(cx - 150, 1250, 84, 190, -3)}      <!-- hamstring -->
      {_blob(cx - 146, 1560, 66, 138, -2)}      <!-- gastrocnemius -->
    </g>
    <g fill="{PAL['muscle_lo']}" opacity="0.5">
      {_blob(cx - 106, 556, 44, 190, -4)}       <!-- paraspinal groove -->
      {_blob(cx - 196, 596, 34, 120, -12)}
    </g>
    {_striations(cx - 268, 400, 180, 240, 15, PAL['fascia'], 0.26, -14)}
    {_striations(cx - 232, 1130, 180, 320, 17, PAL['fascia'], 0.20, -3)}
    {_striations(cx - 200, 1470, 120, 250, 12, PAL['fascia'], 0.17, -2)}
    """

    spine = (f'<path d="M{cx},368 L{cx},1000" stroke="{PAL["fascia"]}" stroke-width="18" '
             f'stroke-opacity="0.5" fill="none"/>'
             + "".join(f'<ellipse cx="{cx}" cy="{382 + i * 36}" rx="{17 + 6 * math.sin(i / 3):.1f}" '
                       f'ry="13" fill="{PAL["bone"]}" opacity="0.55"/>' for i in range(17)))

    # ---- THE FAT. Saturated, lobular, unmistakable. This is the hook.
    fat = f"""
    <g fill="url(#gFat)" filter="url(#fFat)">
      {_pair(148, 1046, 168, 178, -4)}     <!-- gluteal pad -->
      {_pair(186, 894, 120, 108, -14)}     <!-- flank / love handle -->
      {_pair(150, 1232, 128, 150, -3)}     <!-- posterior thigh -->
      {_pair(154, 1386, 100, 98, -2)}      <!-- lower thigh taper -->
      {_pair(124, 806, 96, 84, -10)}       <!-- lower back roll -->
    </g>
    """
    # soft inner shading so the pads look loaded, not pasted on
    fat_shade = f"""
    <g fill="{PAL['fat_lo']}" opacity="0.28" filter="url(#fSoft)">
      {_pair(148, 1120, 150, 96, -4)}
      {_pair(150, 1300, 112, 72, -3)}
    </g>
    """
    rim = (f'<path d="{_HALF_BODY}" fill="none" stroke="{PAL["fascia"]}" '
           f'stroke-width="3" stroke-opacity="0.30"/>')

    inner = _mirror(bed) + _mirror(bellies) + spine + fat + fat_shade
    body = f'{clip}<g clip-path="url(#cBack)">{inner}</g>{_mirror(rim)}'
    return _frame(body, PAL["void"], seed)


def anterior_fat(seed: int = 11) -> str:
    """Anterior figure on a clinical field — the poster counterpoint to the hook."""
    cx = W / 2
    clip = _shell(_HALF_BODY_A, "cFront")
    bed = f'<path d="{_HALF_BODY_A}" fill="url(#gMuscle)" filter="url(#fFibre)"/>'

    bellies = f"""
    <g fill="{PAL['muscle_hi']}" opacity="0.55" filter="url(#fFibre)">
      {_blob(cx - 116, 520, 104, 92, 8)}        <!-- pectoral -->
      {_blob(cx - 236, 506, 58, 104, 12)}       <!-- deltoid -->
      {_blob(cx - 258, 700, 42, 126, 6)}        <!-- biceps -->
      {_blob(cx - 132, 1244, 92, 196, 3)}       <!-- quadriceps -->
      {_blob(cx - 140, 1556, 62, 132, 2)}       <!-- tibialis -->
    </g>
    {_striations(cx - 212, 430, 158, 210, 12, PAL['fascia'], 0.24, 12)}
    {_striations(cx - 216, 1130, 168, 300, 15, PAL['fascia'], 0.19, 3)}
    """
    abs_ = "".join(
        f'<rect x="{cx - 92 + col * 96}" y="{700 + row * 76}" width="84" height="64" rx="20" '
        f'fill="{PAL["muscle_hi"]}" opacity="0.6" filter="url(#fFibre)"/>'
        for row in range(3) for col in range(2))

    fat = f"""
    <g fill="url(#gFat)" filter="url(#fFat)">
      {_pair(122, 918, 152, 138, 4)}       <!-- abdominal apron -->
      {_pair(190, 826, 96, 100, 10)}       <!-- flank -->
      {_pair(138, 1228, 116, 156, 3)}      <!-- anterior thigh -->
      {_pair(116, 578, 88, 70, 6)}         <!-- chest pad -->
    </g>
    """
    rim = (f'<path d="{_HALF_BODY_A}" fill="none" stroke="{PAL["fascia"]}" '
           f'stroke-width="3" stroke-opacity="0.35"/>')
    inner = _mirror(bed) + _mirror(bellies) + abs_ + fat
    body = f'{clip}<g clip-path="url(#cFront)">{inner}</g>{_mirror(rim)}'
    return _frame(body, "#0b1a24", seed)


def fat_cells(seed: int = 13, packed: float = 1.0) -> str:
    """
    Cross-section: skin, dermis, then a bed of adipocytes.
    `packed` shrinks the cells — the same scene at 1.0 and 0.62 shows depletion.
    """
    rnd = random.Random(seed)
    epi = f"""
    <rect x="0" y="360" width="{W}" height="92" fill="#f0d3bd"/>
    <rect x="0" y="452" width="{W}" height="150" fill="#e9b9c6"/>
    <g stroke="#c98fa2" stroke-width="5" fill="none" opacity="0.75">
      {''.join(f'<path d="M{i * 96},452 q28,58 6,150" />' for i in range(12))}
    </g>
    <g stroke="#6d4632" stroke-width="7" opacity="0.5">
      {''.join(f'<path d="M{60 + i * 128},360 l{rnd.randint(-18, 18)},-86"/>' for i in range(9))}
    </g>
    """
    cells, y = [], 640
    row = 0
    while y < H + 130:
        step = 132 if row % 2 == 0 else 148
        x = -40 + (0 if row % 2 == 0 else 62)
        while x < W + 90:
            r = (54 + rnd.random() * 26) * packed
            cells.append(
                f'<circle cx="{x:.0f}" cy="{y + rnd.randint(-12, 12)}" r="{r:.1f}" '
                f'fill="url(#gFat)" stroke="{PAL["fat_lo"]}" stroke-width="3" filter="url(#fFat)"/>')
            x += step
        y += 118
        row += 1
    return _frame(epi + "".join(cells), "#f7e9c8", seed, vignette=True)


def artery_plaque(seed: int = 17) -> str:
    """Longitudinal artery, yellow plaque narrowing the lumen."""
    wall = f"""
    <rect x="150" y="0" width="780" height="{H}" fill="#d9748a"/>
    <rect x="150" y="0" width="780" height="{H}" fill="none" stroke="#8f3c50" stroke-width="16"/>
    <rect x="222" y="0" width="636" height="{H}" fill="#b8455f" opacity="0.55"/>
    """
    plaque = f"""
    <g fill="url(#gFat)" filter="url(#fFat)">
      <path d="M222,0 C300,320 240,520 320,760 C250,1050 320,1300 250,1920 L222,1920 Z"/>
      <path d="M858,0 C790,300 850,540 770,820 C846,1120 780,1380 846,1920 L858,1920 Z"/>
    </g>
    """
    flow = "".join(
        f'<ellipse cx="{540 + (i % 5 - 2) * 44}" cy="{90 + i * 132}" rx="26" ry="17" '
        f'fill="{PAL["blood"]}" opacity="0.85" filter="url(#fGlow)"/>' for i in range(14))
    return _frame(wall + plaque + flow, "#3a1420", seed)


def lungs(seed: int = 19, co2: bool = True) -> str:
    """Trachea + bronchial tree + lungs. CO2 motes rising when co2=True."""
    cx = W / 2
    trachea = f"""
    <rect x="{cx - 46}" y="250" width="92" height="330" rx="34" fill="#f0c6cc"/>
    <g stroke="#d29aa4" stroke-width="9" fill="none">
      {''.join(f'<path d="M{cx - 44},{278 + i * 36} h88"/>' for i in range(9))}
    </g>
    """
    lung_half = f"""
    <path d="M{cx - 60},560 C{cx - 300},600 {cx - 372},900 {cx - 330},1230
             C{cx - 300},1420 {cx - 150},1440 {cx - 74},1330 Z"
          fill="url(#gLung)" filter="url(#fSheen)"/>
    <g stroke="#a84d5c" stroke-width="7" fill="none" opacity="0.55">
      <path d="M{cx - 70},620 C{cx - 160},700 {cx - 200},900 {cx - 190},1150"/>
      <path d="M{cx - 150},760 l-80,60 M{cx - 178},900 l-92,44 M{cx - 192},1040 l-84,52"/>
    </g>
    """
    diaphragm = (f'<path d="M{cx - 340},1360 Q{cx},1560 {cx + 340},1360" fill="none" '
                 f'stroke="{PAL["muscle"]}" stroke-width="34" stroke-linecap="round" opacity="0.9"/>')
    motes = ""
    if co2:
        rnd = random.Random(seed)
        motes = "".join(
            f'<circle cx="{cx + rnd.randint(-150, 150)}" cy="{250 - rnd.randint(0, 230)}" '
            f'r="{7 + rnd.random() * 13:.1f}" fill="{PAL["co2"]}" opacity="{0.35 + rnd.random() * 0.5:.2f}" '
            f'filter="url(#fGlow)"/>' for i in range(26))
    ribs = "".join(
        f'<path d="M{cx - 30},{560 + i * 105} C{cx - 260},{540 + i * 105} '
        f'{cx - 350},{660 + i * 105} {cx - 320},{760 + i * 105}" fill="none" '
        f'stroke="{PAL["bone"]}" stroke-width="17" opacity="0.30" stroke-linecap="round"/>'
        for i in range(6))
    body = f'{_mirror(ribs)}{trachea}{_mirror(lung_half)}{diaphragm}{motes}'
    return _frame(body, PAL["clinical"], seed)


def alveoli(seed: int = 23) -> str:
    """Alveolar sacs with a capillary net — the gas-exchange close-up."""
    rnd = random.Random(seed)
    sacs = []
    for i in range(30):
        x, y = rnd.randint(-60, W + 60), rnd.randint(-40, H + 40)
        r = 88 + rnd.random() * 96
        sacs.append(f'<circle cx="{x}" cy="{y}" r="{r:.0f}" fill="url(#gLung)" '
                    f'opacity="0.93" filter="url(#fSheen)"/>')
        sacs.append(f'<circle cx="{x - r * 0.28:.0f}" cy="{y - r * 0.3:.0f}" r="{r * 0.3:.0f}" '
                    f'fill="#ffd9df" opacity="0.35" filter="url(#fSoft)"/>')
    caps = "".join(
        f'<path d="M{rnd.randint(-50, W)},{rnd.randint(0, H)} q{rnd.randint(-190, 190)},'
        f'{rnd.randint(-190, 190)} {rnd.randint(-330, 330)},{rnd.randint(-330, 330)}" '
        f'fill="none" stroke="{PAL["blood"]}" stroke-width="{6 + rnd.random() * 9:.1f}" '
        f'opacity="0.55" stroke-linecap="round"/>' for _ in range(26))
    return _frame("".join(sacs) + caps, "#2b0d14", seed)


def molecule(seed: int = 29, kind: str = "fat") -> str:
    """
    Triglyceride (kind='fat') vs the CO2 + H2O it becomes (kind='out').
    The visual payoff for 'carbon, hydrogen and oxygen, locked together'.
    """
    rnd = random.Random(seed)
    haze = "".join(
        f'<circle cx="{rnd.randint(0, W)}" cy="{rnd.randint(0, H)}" r="{rnd.randint(4, 15)}" '
        f'fill="{PAL["o2"]}" opacity="{0.08 + rnd.random() * 0.20:.2f}"/>' for _ in range(70))

    def atom(x, y, r, col):
        return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" filter="url(#fGlow)"/>'
                f'<circle cx="{x - r * 0.3:.0f}" cy="{y - r * 0.32:.0f}" r="{r * 0.3:.0f}" '
                f'fill="#fff" opacity="0.55"/>')

    cx, cy = W / 2, H / 2
    if kind == "fat":
        # Triglyceride: glycerol backbone on the left, three zig-zag fatty-acid
        # chains running right. The kink is what makes it read as a lipid.
        bx = cx - 330
        parts = [f'<path d="M{bx},{cy - 300} V{cy + 300}" stroke="{PAL["fascia"]}" '
                 f'stroke-width="13" opacity="0.7"/>']
        for i in range(3):
            y0 = cy - 300 + i * 300
            pts, px, py = [], bx, y0
            for k in range(9):                      # zig-zag carbon chain
                px += 78
                py = y0 + (34 if k % 2 == 0 else -34)
                pts.append((px, py))
            d = f"M{bx},{y0} " + " ".join(f"L{x:.0f},{yy:.0f}" for x, yy in pts)
            parts.append(f'<path d="{d}" fill="none" stroke="{PAL["fascia"]}" '
                         f'stroke-width="11" opacity="0.62" stroke-linejoin="round"/>')
            parts.append(atom(bx, y0, 34, PAL["co2"]))          # ester oxygen
            for k, (x, yy) in enumerate(pts):
                parts.append(atom(x, yy, 27 if k < 8 else 32, PAL["fat"]))
        body = "".join(parts)
    else:
        parts = []
        for j, (ox, oy) in enumerate([(-250, -280), (170, -120), (-160, 250), (240, 330)]):
            parts.append(atom(cx + ox, cy + oy, 46, PAL["co2"]))
            parts.append(atom(cx + ox - 88, cy + oy, 28, PAL["o2"]))
            parts.append(atom(cx + ox + 88, cy + oy, 28, PAL["o2"]))
            parts.append(f'<path d="M{cx + ox - 88},{cy + oy} H{cx + ox + 88}" '
                         f'stroke="{PAL["fascia"]}" stroke-width="10" opacity="0.6"/>')
        for j, (ox, oy) in enumerate([(-60, -30), (300, 80), (-300, 60)]):
            parts.append(atom(cx + ox, cy + oy, 34, PAL["o2"]))
        body = "".join(parts)
    return _frame(haze + body, "#04121c", seed)


def sweat_skin(seed: int = 31) -> str:
    """Macro skin with beading sweat — the 'sweat is only water' beat."""
    rnd = random.Random(seed)
    base = f'<rect width="{W}" height="{H}" fill="url(#gSkin)"/>'
    pores = "".join(
        f'<circle cx="{rnd.randint(0, W)}" cy="{rnd.randint(0, H)}" r="{rnd.randint(3, 9)}" '
        f'fill="{PAL["skin_lo"]}" opacity="0.28"/>' for _ in range(320))
    creases = "".join(
        f'<path d="M{rnd.randint(-100, W)},{rnd.randint(0, H)} l{rnd.randint(120, 400)},'
        f'{rnd.randint(-90, 90)}" stroke="{PAL["skin_lo"]}" stroke-width="{2 + rnd.random() * 4:.1f}" '
        f'opacity="0.25" fill="none"/>' for _ in range(40))
    drops = []
    for _ in range(34):
        x, y = rnd.randint(30, W - 30), rnd.randint(60, H - 60)
        r = 20 + rnd.random() * 48
        drops.append(
            f'<ellipse cx="{x}" cy="{y}" rx="{r:.0f}" ry="{r * 1.16:.0f}" fill="#cfe9f7" '
            f'opacity="0.62" filter="url(#fSheen)"/>'
            f'<ellipse cx="{x - r * 0.28:.0f}" cy="{y - r * 0.4:.0f}" rx="{r * 0.26:.0f}" '
            f'ry="{r * 0.2:.0f}" fill="#fff" opacity="0.9"/>')
    return _frame(base + pores + creases + "".join(drops), PAL["skin"], seed, vignette=True)


def scale_myth(seed: int = 37) -> str:
    """
    A bathroom scale — the 'moves the number, not your fat' beat.

    Composition sits above y=1040: the one-word captions occupy roughly
    y 1090-1180, and anything drawn there collides with them.
    """
    cx = W / 2
    return _frame(f"""
    <rect x="{cx - 330}" y="560" width="660" height="450" rx="56" fill="#1d242c"/>
    <rect x="{cx - 300}" y="590" width="600" height="390" rx="40" fill="#2b343e"/>
    <rect x="{cx - 232}" y="668" width="464" height="210" rx="24" fill="#0a0f14"/>
    <text x="{cx}" y="830" font-family="Fredoka" font-weight="700" font-size="150"
          fill="{PAL['o2']}" text-anchor="middle" letter-spacing="6">-1.4</text>
    <text x="{cx}" y="940" font-family="Nunito" font-weight="700" font-size="50"
          fill="#6d7c8a" text-anchor="middle">KG  OF  WATER</text>
    <ellipse cx="{cx}" cy="1058" rx="360" ry="44" fill="#000" opacity="0.5" filter="url(#fSoft)"/>
    """, "#0d141b", seed)


def stat_card(value: str, label: str, seed: int = 41) -> str:
    """The 84% payoff card. Biggest number in the video, on the biggest beat."""
    cx = W / 2
    rnd = random.Random(seed)
    motes = "".join(
        f'<circle cx="{rnd.randint(0, W)}" cy="{rnd.randint(0, H)}" r="{rnd.randint(4, 20)}" '
        f'fill="{PAL["co2"]}" opacity="{0.10 + rnd.random() * 0.30:.2f}" filter="url(#fGlow)"/>'
        for _ in range(46))
    # Ring centred at 0.36H, not 0.44H: at 0.44 the label landed inside the
    # caption band (y~1090-1180) and the two fought each other on screen.
    cy = H * 0.36
    ring = (f'<circle cx="{cx}" cy="{cy:.0f}" r="330" fill="none" stroke="{PAL["co2"]}" '
            f'stroke-width="26" stroke-dasharray="{2 * math.pi * 330 * 0.84:.0f} 9999" '
            f'transform="rotate(-90 {cx} {cy:.0f})" stroke-linecap="round" filter="url(#fGlow)"/>'
            f'<circle cx="{cx}" cy="{cy:.0f}" r="330" fill="none" stroke="#ffffff" '
            f'stroke-width="26" opacity="0.10"/>')
    return _frame(f"""
    {motes}{ring}
    <text x="{cx}" y="{cy + 62:.0f}" font-family="Fredoka" font-weight="700" font-size="230"
          fill="#fff" text-anchor="middle">{value}</text>
    <text x="{cx}" y="{cy + 214:.0f}" font-family="Nunito" font-weight="700" font-size="52"
          fill="{PAL['co2']}" text-anchor="middle" letter-spacing="2">{label}</text>
    """, "#05121a", seed)


def energy_ladder(seed: int = 43) -> str:
    """Blood sugar -> glycogen -> fat. Three tanks draining left to right."""
    cx = W / 2
    rows = [("BLOOD SUGAR", 0.10, PAL["o2"]), ("GLYCOGEN", 0.42, "#7ee081"), ("FAT", 0.92, PAL["fat"])]
    out = []
    for i, (name, fill, col) in enumerate(rows):
        y = 620 + i * 300
        out.append(f'<rect x="{cx - 380}" y="{y}" width="760" height="150" rx="42" '
                   f'fill="#101c26" stroke="#22394a" stroke-width="6"/>')
        out.append(f'<rect x="{cx - 380}" y="{y}" width="{760 * fill:.0f}" height="150" rx="42" '
                   f'fill="{col}" filter="url(#fGlow)"/>')
        out.append(f'<text x="{cx - 350}" y="{y + 96}" font-family="Fredoka" font-weight="700" '
                   f'font-size="62" fill="#fff">{name}</text>')
    return _frame("".join(out), "#050e15", seed)


def torso_cta(seed: int = 47) -> str:
    """
    Closing shot: lean, defined torso. The aspirational payoff the reference
    ends on — the replay graph rises through this, so it earns the loop.

    Reuses the anterior silhouette, scaled up and pushed off-frame so the
    torso alone fills the shot — same trick as a camera move on a real body.
    """
    cx = W / 2
    clip = _shell(_HALF_BODY_A, "cTorso")
    # Frame the torso block x[240..840] y[420..~1490] to fill 1080x1920.
    zoom = 'transform="translate(-432,-756) scale(1.8)"'

    skin = f'<path d="{_HALF_BODY_A}" fill="url(#gSkin)" filter="url(#fSheen)"/>'
    define = f"""
    <g fill="{PAL['skin_lo']}" opacity="0.34" filter="url(#fSoft)">
      {''.join(f'<rect x="{cx - 92 + c * 96}" y="{700 + r * 76}" width="84" height="62" rx="20"/>'
               for r in range(3) for c in range(2))}
      {_blob(cx - 118, 556, 96, 74, 8)}
      {_blob(cx + 118, 556, 96, 74, -8)}
      {_blob(cx - 196, 520, 54, 92, 12)}
      {_blob(cx + 196, 520, 54, 92, -12)}
    </g>
    <path d="M{cx},640 v420" stroke="{PAL['skin_lo']}" stroke-width="9" opacity="0.42"/>
    <path d="M{cx - 210},672 q210,86 420,0" fill="none" stroke="{PAL['skin_lo']}"
          stroke-width="8" opacity="0.34"/>
    """
    inner = f'<g {zoom}><g clip-path="url(#cTorso)">{_mirror(skin)}{define}</g></g>'
    return _frame(f'{clip}{inner}{_follow_card()}', "#070d13", seed)


def runner(seed: int = 53) -> str:
    """Motion beat. Running silhouette against a warm field — the 'human' cut."""
    cx = W / 2
    sky = f"""
    <defs><linearGradient id="gSky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffc978"/><stop offset="0.45" stop-color="#ef7a44"/>
      <stop offset="1" stop-color="#3d1730"/></linearGradient></defs>
    <rect width="{W}" height="{H}" fill="url(#gSky)"/>
    <circle cx="{cx + 130}" cy="760" r="210" fill="#ffe6a8" opacity="0.9" filter="url(#fGlow)"/>
    <rect x="0" y="1330" width="{W}" height="{H - 1330}" fill="#25102a"/>
    <ellipse cx="{cx}" cy="1340" rx="{W}" ry="30" fill="#25102a"/>
    """
    # Mid-stride: lead knee high, trail leg extended, opposite arms driving.
    fig = f"""
    <g fill="#150913">
      <circle cx="{cx + 34}" cy="560" r="62"/>
      <path d="M{cx + 74},616 C{cx + 104},700 {cx + 92},806 {cx + 52},884
               C{cx + 6},900 {cx - 40},880 {cx - 34},812
               C{cx - 20},716 {cx + 8},640 {cx + 30},612 Z"/>
      <path d="M{cx + 70},650 L{cx + 214},706 L{cx + 246},772 L{cx + 196},790
               L{cx + 150},736 L{cx + 40},702 Z"/>
      <path d="M{cx - 26},664 L{cx - 168},598 L{cx - 232},632 L{cx - 208},690
               L{cx - 140},672 L{cx - 18},726 Z"/>
      <path d="M{cx + 40},872 C{cx + 96},934 {cx + 150},1004 {cx + 140},1080
               C{cx + 132},1140 {cx + 82},1160 {cx + 46},1128
               C{cx + 10},1092 {cx - 10},986 {cx - 16},900 Z"/>
      <path d="M{cx + 132},1092 C{cx + 176},1128 {cx + 214},1170 {cx + 206},1214
               L{cx + 128},1216 L{cx + 92},1150 Z"/>
      <path d="M{cx - 22},892 C{cx - 96},972 {cx - 176},1082 {cx - 214},1188
               C{cx - 232},1244 {cx - 180},1276 {cx - 142},1240
               C{cx - 92},1190 {cx - 26},1058 {cx + 14},966 Z"/>
      <path d="M{cx - 214},1216 L{cx - 288},1256 L{cx - 268},1310 L{cx - 168},1276 Z"/>
    </g>
    """
    return _frame(sky + fig, "#3d1730", seed, vignette=True)


# ---------------------------------------------------------- topic 2: joints
#
# Added for the knuckle-cracking Short. Three new drawing functions; everything
# else that video needs (stat cards, gas molecules, skin macro, follow card,
# and the whole build/caption/audio path) was reused unchanged.

# Finger geometry: (mcp_x, mcp_y, tip_x, tip_y, phalanx count).
# The hand sits high in the frame so the caption band (y 1040-1230) falls on
# the empty wrist area rather than across the knuckles.
_FINGERS = [
    (415, 840, 368, 322, 3),    # index
    (505, 822, 488, 276, 3),    # middle
    (596, 832, 618, 316, 3),    # ring
    (674, 866, 720, 412, 3),    # little
]
_THUMB = (336, 1004, 208, 742, 2)
_CARPAL = (528, 1016)


def hand_skeleton(seed: int = 59, glow: bool = True, cta: bool = False) -> str:
    """
    THE HOOK for topic 2. Hand skeleton, metacarpophalangeal joints lit.
    Those lit rings are the knuckles the whole video is about.
    """
    rnd = random.Random(seed)
    soft = (f'<g fill="{PAL["skin"]}" opacity="0.10" filter="url(#fSoft)">'
            f'<ellipse cx="{_CARPAL[0]}" cy="900" rx="235" ry="290"/>'
            + "".join(f'<ellipse cx="{(mx + tx) / 2:.0f}" cy="{(my + ty) / 2:.0f}" '
                      f'rx="52" ry="{abs(my - ty) / 2 + 40:.0f}"/>'
                      for mx, my, tx, ty, _ in _FINGERS)
            + '</g>')

    bones, joints = [], []
    for mx, my, tx, ty, n in list(_FINGERS) + [_THUMB]:
        bones.append(_bone(_CARPAL[0] + (mx - _CARPAL[0]) * 0.18, _CARPAL[1] + 120,
                           mx, my, 30))                       # metacarpal
        for k in range(n):
            a = k / n
            b = (k + 1) / n
            x1, y1 = mx + (tx - mx) * a, my + (ty - my) * a
            x2, y2 = mx + (tx - mx) * b, my + (ty - my) * b
            bones.append(_bone(x1, y1, x2, y2, 26 - k * 4))   # phalanges
            if k:
                joints.append((x1, y1, 15))
        joints.append((mx, my, 26))                           # the MCP itself

    carpals = "".join(
        f'<ellipse cx="{_CARPAL[0] + rnd.randint(-78, 78)}" cy="{_CARPAL[1] + 92 + rnd.randint(-26, 42)}" '
        f'rx="{26 + rnd.random() * 14:.0f}" ry="{22 + rnd.random() * 12:.0f}" '
        f'fill="{PAL["bone"]}" opacity="0.9" transform="rotate({rnd.randint(-40, 40)} '
        f'{_CARPAL[0]} {_CARPAL[1]})"/>' for _ in range(8))

    lit = ""
    if glow:
        lit = "".join(
            f'<circle cx="{mx}" cy="{my}" r="52" fill="none" stroke="{PAL["co2"]}" '
            f'stroke-width="9" opacity="0.9" filter="url(#fGlow)"/>'
            f'<circle cx="{mx}" cy="{my}" r="52" fill="{PAL["co2"]}" opacity="0.16"/>'
            for mx, my, *_ in _FINGERS)

    caps = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{PAL["fascia"]}" '
                   f'opacity="0.55"/>' for x, y, r in joints)
    body = soft + carpals + "".join(bones) + caps + lit
    return _frame(body + (_follow_card() if cta else ""), "#050c14", seed)


def joint_section(seed: int = 61, stage: str = "sealed") -> str:
    """
    One knuckle in cross-section: metacarpal head above, phalanx base below,
    sealed capsule, synovial fluid between.

      sealed  — joint at rest, gas dissolved and invisible
      stretch — pulled apart, pressure falling
      cavity  — the cavity has snapped open; this is the sound

    Centred at y~700 so the capsule clears the caption band.
    """
    rnd = random.Random(seed)
    cx, cy = W / 2, 700
    gap = {"sealed": 54, "stretch": 122, "cavity": 196}[stage]
    top = cy - gap / 2
    bot = cy + gap / 2

    capsule = (f'<rect x="{cx - 322}" y="{top - 300}" width="644" height="{gap + 600:.0f}" '
               f'rx="200" fill="#2b4b58" opacity="0.5"/>'
               f'<rect x="{cx - 322}" y="{top - 300}" width="644" height="{gap + 600:.0f}" '
               f'rx="200" fill="none" stroke="{PAL["fascia"]}" stroke-width="12" '
               f'stroke-opacity="0.55"/>')

    fluid = (f'<rect x="{cx - 300}" y="{top - 30}" width="600" height="{gap + 60:.0f}" '
             f'rx="120" fill="#6fd6c8" opacity="0.30"/>')

    bone_up = (f'<path d="M{cx - 210},{top - 470} H{cx + 210} V{top - 150} '
               f'Q{cx + 210},{top} {cx},{top} Q{cx - 210},{top} {cx - 210},{top - 150} Z" '
               f'fill="{PAL["bone"]}" filter="url(#fSheen)"/>')
    bone_dn = (f'<path d="M{cx - 196},{bot + 470} H{cx + 196} V{bot + 150} '
               f'Q{cx + 196},{bot} {cx},{bot + 34} Q{cx - 196},{bot} {cx - 196},{bot + 150} Z" '
               f'fill="{PAL["bone"]}" filter="url(#fSheen)"/>')
    cart = (f'<path d="M{cx - 210},{top - 150} Q{cx + 210},{top + 26} {cx + 210},{top - 150}" '
            f'fill="#cfe9e4" opacity="0.85"/>'
            f'<path d="M{cx - 196},{bot + 150} Q{cx},{bot + 10} {cx + 196},{bot + 150}" '
            f'fill="#cfe9e4" opacity="0.85"/>')

    gas = "".join(
        f'<circle cx="{cx + rnd.randint(-250, 250)}" cy="{cy + rnd.randint(-int(gap / 2) - 20, int(gap / 2) + 20)}" '
        f'r="{5 + rnd.random() * 9:.1f}" fill="{PAL["o2"]}" opacity="0.75"/>'
        for _ in range(30 if stage != "cavity" else 12))

    burst = ""
    if stage == "cavity":
        burst = (f'<ellipse cx="{cx}" cy="{cy}" rx="176" ry="{gap * 0.42:.0f}" fill="#eaffff" '
                 f'opacity="0.95" filter="url(#fGlow)"/>'
                 f'<ellipse cx="{cx}" cy="{cy}" rx="252" ry="{gap * 0.62:.0f}" fill="none" '
                 f'stroke="#bff4ff" stroke-width="7" opacity="0.55"/>'
                 + "".join(
                     f'<line x1="{cx + math.cos(a) * 250:.0f}" y1="{cy + math.sin(a) * 90:.0f}" '
                     f'x2="{cx + math.cos(a) * 350:.0f}" y2="{cy + math.sin(a) * 130:.0f}" '
                     f'stroke="#bff4ff" stroke-width="8" stroke-linecap="round" opacity="0.7"/>'
                     for a in [i * math.pi / 6 for i in range(12)]))

    label = {"sealed": "SEALED CAPSULE", "stretch": "PRESSURE FALLING",
             "cavity": "CAVITY FORMS"}[stage]
    cap = (f'<text x="{cx}" y="{cy + 330:.0f}" font-family="Nunito" font-weight="700" '
           f'font-size="46" fill="{PAL["o2"]}" text-anchor="middle" '
           f'letter-spacing="3" opacity="0.85">{label}</text>')

    return _frame(capsule + fluid + bone_up + bone_dn + cart + gas + burst + cap,
                  "#071820", seed)


def hands_trial(seed: int = 67) -> str:
    """
    The Unger experiment: left hand cracked twice daily for 60+ years, right
    hand never. Two hands, one marked. The payoff number rides on stat_card.
    """
    def hand(ox: float, marked: bool) -> str:
        g = [f'<g transform="translate({ox},0)">']
        g.append(f'<ellipse cx="{_CARPAL[0]}" cy="880" rx="200" ry="250" '
                 f'fill="{PAL["skin"]}" opacity="0.20"/>')
        for mx, my, tx, ty, n in list(_FINGERS) + [_THUMB]:
            g.append(_bone(_CARPAL[0] + (mx - _CARPAL[0]) * 0.18, _CARPAL[1] + 90,
                           mx, my, 20))
            g.append(_bone(mx, my, tx, ty, 17))
        for mx, my, *_ in _FINGERS:
            col = PAL["co2"] if marked else "#4b6472"
            g.append(f'<circle cx="{mx}" cy="{my}" r="30" fill="{col}" '
                     f'opacity="{0.95 if marked else 0.55}"'
                     f'{" filter=\'url(#fGlow)\'" if marked else ""}/>')
        g.append("</g>")
        return "".join(g)

    # scale both hands down and sit them side by side, above the caption band
    left = f'<g transform="translate(-330,120) scale(0.58)">{hand(0, True)}</g>'
    right = f'<g transform="translate(230,120) scale(0.58)">{hand(0, False)}</g>'
    labels = f"""
    <text x="285" y="880" font-family="Fredoka" font-weight="700" font-size="46"
          fill="{PAL['co2']}" text-anchor="middle">CRACKED</text>
    <text x="285" y="936" font-family="Nunito" font-weight="600" font-size="34"
          fill="#8fa4b0" text-anchor="middle">twice a day, 60 years</text>
    <text x="840" y="880" font-family="Fredoka" font-weight="700" font-size="46"
          fill="#8fa4b0" text-anchor="middle">NEVER</text>
    <text x="840" y="936" font-family="Nunito" font-weight="600" font-size="34"
          fill="#8fa4b0" text-anchor="middle">control hand</text>
    <line x1="{W/2}" y1="300" x2="{W/2}" y2="960" stroke="{PAL['fascia']}"
          stroke-width="4" stroke-opacity="0.25" stroke-dasharray="14 18"/>
    """
    return _frame(left + right + labels, "#050c14", seed)


# ---------------------------------------------------------------- registry

SCENES = {
    "hook":       lambda s=7:  hook_posterior_fat(s),
    "anterior":   lambda s=11: anterior_fat(s),
    "fatcells":   lambda s=13: fat_cells(s, 1.0),
    "fatcells_lo": lambda s=13: fat_cells(s, 0.60),
    "artery":     lambda s=17: artery_plaque(s),
    "lungs":      lambda s=19: lungs(s, True),
    "lungs_calm": lambda s=19: lungs(s + 4, False),
    "alveoli":    lambda s=23: alveoli(s),
    "mol_fat":    lambda s=29: molecule(s, "fat"),
    "mol_out":    lambda s=29: molecule(s + 5, "out"),
    "sweat":      lambda s=31: sweat_skin(s),
    "scale":      lambda s=37: scale_myth(s),
    "ladder":     lambda s=43: energy_ladder(s),
    "torso":      lambda s=47: torso_cta(s),
    "runner":     lambda s=53: runner(s),
    "stat84":     lambda s=41: stat_card("84%", "EXHALED AS CO2", s),
}
