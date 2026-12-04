# -*- coding: utf-8 -*-
"""Three-page plan: get paid to build the skills, then own the business.

Page 1 is the whole thing on one page. Pages 2 and 3 are the detail behind it.
Figures are the ones compiled in the research brief this was built from; the
footer says so, because salary bands and live postings move every month.
"""

import io

TOTAL_PAGES = 3

INK   = "#14372B"
BRASS = "#9A7B3F"
BLOOD = "#8C2F23"
RULE  = "#D9D6CC"
TEXT  = "#1C1B19"
MUTE  = "#6B6960"

FONTS = """
@font-face{font-family:Display;src:url(fonts/Gloock-Regular.ttf);font-weight:400}
@font-face{font-family:Body;src:url(fonts/Lora-Regular.ttf);font-weight:400;font-style:normal}
@font-face{font-family:Body;src:url(fonts/Lora-Italic.ttf);font-weight:400;font-style:italic}
@font-face{font-family:Body;src:url(fonts/Lora-Bold.ttf);font-weight:700;font-style:normal}
@font-face{font-family:Body;src:url(fonts/Lora-BoldItalic.ttf);font-weight:700;font-style:italic}
@font-face{font-family:UI;src:url(fonts/InstrumentSans-Regular.ttf);font-weight:400}
@font-face{font-family:UI;src:url(fonts/InstrumentSans-Bold.ttf);font-weight:700}
@font-face{font-family:Num;src:url(fonts/IBMPlexMono-Regular.ttf);font-weight:400}
@font-face{font-family:Num;src:url(fonts/IBMPlexMono-Bold.ttf);font-weight:700}
"""

CSS = FONTS + """
@page{size:Letter;margin:0.34in 0.4in}
*{box-sizing:border-box}
body{font:400 11pt/1.25 Body,Georgia,serif;color:%(TEXT)s;margin:0;background:#fff;
     -webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{page-break-after:always;position:relative;height:735pt;padding-bottom:14pt}
.page:last-child{page-break-after:auto}
.page+.page{page-break-before:always;break-before:page}

h1{font:400 20.5pt/1.04 Display,Georgia,serif;color:%(INK)s;margin:0 0 3pt;letter-spacing:-.25pt}
h2{font:400 12.6pt/1.1 Display,Georgia,serif;color:%(INK)s;margin:6pt 0 3pt;
   padding-bottom:2.2pt;border-bottom:.8pt solid %(INK)s}
h3{font:700 9.6pt/1.2 UI,Arial,sans-serif;color:%(INK)s;margin:6pt 0 2pt;letter-spacing:.2pt}
p{margin:0 0 4.5pt}
em,i{font-style:italic}

.kicker{font:700 7.5pt/1 UI,Arial,sans-serif;letter-spacing:2.4pt;text-transform:uppercase;
        color:%(BRASS)s;margin:0 0 5pt}
.sub{font:400 italic 10.6pt/1.22 Body,Georgia,serif;color:%(MUTE)s;margin:0 0 5pt}
.rule{height:2.5pt;background:%(INK)s;margin:4pt 0 6pt}

table{width:100%%;border-collapse:collapse;font-size:8.5pt;margin:4pt 0 6pt}
th{font:700 7pt/1.2 UI,Arial,sans-serif;text-transform:uppercase;letter-spacing:.7pt;
   text-align:left;background:%(INK)s;color:#fff;padding:3.5pt 6pt;vertical-align:bottom}
th.n{text-align:right}
td{padding:2.6pt 6pt;border-bottom:.5pt solid %(RULE)s;vertical-align:top;line-height:1.26}
td.n{text-align:right;font:400 8.4pt Num,monospace;white-space:nowrap}
td.role{font-weight:700;color:%(INK)s;width:23%%}
tr.tot td{font-weight:700;background:#EEF1EC;border-top:1pt solid %(INK)s;
          border-bottom:1pt solid %(INK)s}

.box{border:.9pt solid %(INK)s;background:#F4F6F2;padding:5pt 8pt;margin:4.5pt 0;
     font-size:10.1pt;line-height:1.21}
.box.warn{border-color:%(BLOOD)s;background:#FBF3F2}
.box.gold{border-color:%(BRASS)s;background:#FCF8EF}
.box h3{margin-top:0}
.box p:last-child{margin-bottom:0}

.grid3{display:flex;gap:9pt;margin:5pt 0 4pt}
.grid3>div{flex:1;border-top:2.5pt solid %(INK)s;padding:4pt 0 0}
.grid3>div.red{border-top-color:%(BLOOD)s}
.lbl{font:700 7pt/1.2 UI,Arial,sans-serif;letter-spacing:1.1pt;text-transform:uppercase;
     color:%(MUTE)s;margin-bottom:2pt}
.big{font:400 18pt/1 Display,Georgia,serif;color:%(INK)s;letter-spacing:-.4pt}
.big.red{color:%(BLOOD)s}
.small{font-size:7.7pt;line-height:1.19;color:#4A4842}

.pull{font:400 italic 10.7pt/1.22 Body,Georgia,serif;color:%(INK)s;
      border-left:2.5pt solid %(BRASS)s;padding:1pt 0 1pt 10pt;margin:5pt 0 4pt}

.cols{column-count:2;column-gap:14pt;column-rule:.5pt solid %(RULE)s;font-size:10.1pt}
.cols p{margin:0 0 3.2pt;line-height:1.165;text-align:justify;hyphens:auto;orphans:2;widows:2}
.cols h2{margin:5.5pt 0 2.5pt;break-after:avoid;font-size:11.4pt;padding-bottom:1.8pt}
.cols h2:first-child{margin-top:0}
.cols h3{break-after:avoid;margin:4.2pt 0 1.2pt;font-size:9.1pt}
.cols .box,.cols .pull,.cols table{break-inside:avoid}
.cols li{break-inside:avoid;margin-bottom:2.2pt;line-height:1.165;text-align:left}
.cols table{font-size:8pt;margin:3pt 0 4.5pt}
.cols td{padding:2.1pt 5pt}
.cols td.n{font-size:7.9pt}
.cols .box{font-size:9.7pt;padding:5pt 8pt;margin:4pt 0}
.cols ul,.cols ol{margin:0 0 4pt;padding-left:12pt}
.cols .src{font-size:7pt;margin:0 0 3pt}
.pay4{display:flex;gap:8pt;margin:3pt 0 2pt}
.pay4>div{flex:1;border-top:2pt solid %(INK)s;padding:3.5pt 0 0}
.pay4>div.bridge{border-top-color:%(BLOOD)s}
.pay4 .t{font:700 7.4pt/1.18 UI,Arial,sans-serif;color:%(INK)s;min-height:17pt}
.pay4 .v{font:700 11.4pt/1 Num,monospace;color:%(INK)s;margin-top:2pt}
.pay4 .v.bad{color:%(BLOOD)s}
.trio{display:flex;gap:9pt;margin:4pt 0 2pt}
.trio>div{flex:1;border-top:.9pt solid %(RULE)s;padding:4pt 0 0}
.trio .who{font:700 8.3pt/1.15 UI,Arial,sans-serif;color:%(INK)s;margin-bottom:1.5pt}
.trio .mid{font:700 6.8pt/1 UI,Arial,sans-serif;letter-spacing:1.1pt;text-transform:uppercase;color:%(BRASS)s;margin-bottom:2.5pt}
.trio .tx{font-size:7.7pt;line-height:1.2;color:#4A4842}
.rail{border-left:2.5pt solid %(BLOOD)s;background:#FBF3F2;padding:3.2pt 9pt;
      margin:4pt 0 3pt;font-size:9.2pt;line-height:1.19}
.rail b.h{font:700 7.4pt UI,Arial,sans-serif;letter-spacing:1.1pt;text-transform:uppercase;color:%(BLOOD)s}
.band{margin:0 0 4pt}
.band h2{margin-top:0}
.band table{font-size:8pt;margin:2.5pt 0 0}
.band td{padding:2.1pt 6pt}
.band .src{margin:2.5pt 0 0}
.band .num{font:700 7.6pt Num,monospace;color:%(BRASS)s}
.pull b{font-style:normal;font-family:UI,Arial,sans-serif;font-size:9.4pt;letter-spacing:.2pt}
.fit td{padding:2.6pt 7pt;font-size:9pt}
.fit td.role{width:21%%}
.fit td.mid{width:19%%;font-weight:700;color:%(BRASS)s;font-family:UI,Arial,sans-serif;font-size:7.6pt;letter-spacing:.5pt;text-transform:uppercase}

ol,ul{margin:0 0 6pt;padding-left:14pt}
li{margin-bottom:2.4pt;line-height:1.25}
li b{color:%(INK)s}

.phase{display:flex;gap:7pt;margin:5pt 0 4pt}
.phase>div{flex:1;border:.8pt solid %(RULE)s;border-top:2.5pt solid %(INK)s;padding:5pt 7pt 6pt}
.phase .ph{font:700 6.8pt/1 UI,Arial,sans-serif;letter-spacing:1.2pt;text-transform:uppercase;
           color:%(BRASS)s;margin-bottom:3pt}
.phase .wh{font:400 12pt/1.05 Display,Georgia,serif;color:%(INK)s;margin-bottom:3pt}
.phase .tx{font-size:7.6pt;line-height:1.2;color:#4A4842}

.tag{font:700 6.8pt/1 UI,Arial,sans-serif;letter-spacing:1pt;text-transform:uppercase;
     color:#fff;background:%(INK)s;padding:2pt 5pt;display:inline-block;margin-bottom:3pt}
.tag.b{background:%(BRASS)s}
.tag.r{background:%(BLOOD)s}

.src{font-size:7.4pt;line-height:1.2;color:%(MUTE)s;margin:2pt 0 0}
.u{font:400 7.4pt Num,monospace;color:%(INK)s;word-break:break-all}

.foot{position:absolute;bottom:0;left:0;right:0;font:400 7pt UI,Arial,sans-serif;
      color:#A09E95;border-top:.5pt solid %(RULE)s;padding-top:3pt;
      display:flex;justify-content:space-between}
.foot b{color:%(INK)s;letter-spacing:1.4pt}
""" % dict(TEXT=TEXT, INK=INK, BRASS=BRASS, BLOOD=BLOOD, RULE=RULE, MUTE=MUTE)


def foot(n):
    return ('<div class="foot"><span><b>THE BUILD-AND-OWN PLAN</b> &nbsp; New York City'
            '</span><span>Comp bands and postings as compiled December 2026 &mdash; '
            'verify live before relying on them</span>'
            '<span>{} / {}</span></div>').format(n, TOTAL_PAGES)
