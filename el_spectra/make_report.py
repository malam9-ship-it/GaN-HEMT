"""Build EL_report.pdf from the per-sample figures (run plot_spectra.py first)."""
import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, ListFlowable, ListItem, PageBreak,
                                Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

HERE = os.path.dirname(os.path.abspath(__file__))
F = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", F + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DV-B", F + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DV-B", italic="DV", boldItalic="DV-B")
INK, MUTED, LINE = colors.HexColor("#191919"), colors.HexColor("#666666"), colors.HexColor("#d0d0d0")
S = lambda n, **k: ParagraphStyle(n, **{**dict(fontName="DV", fontSize=9.5, leading=13.5, textColor=INK), **k})
body, small = S("b"), S("s", fontSize=8, leading=11, textColor=MUTED)
h1 = S("h1", fontName="DV-B", fontSize=18, leading=23)
h2 = S("h2", fontName="DV-B", fontSize=12, leading=16, spaceBefore=8, spaceAfter=4)
cell, head = S("c", fontSize=8.5, leading=11), S("ch", fontName="DV-B", fontSize=8.5, leading=11)
J = lambda v: f"{v} A/cm<super>2</super>"
P = Paragraph
W = landscape(letter)[0] - 1.2 * inch

def bullets(items):
    return ListFlowable([ListItem(P(t, body), spaceAfter=3) for t in items],
                        bulletType="bullet", bulletFontSize=7, bulletOffsetY=-2, leftIndent=14)

def table(rows, widths):
    t = Table([[P(c, head if i == 0 else cell) for c in r] for i, r in enumerate(rows)],
              colWidths=[w * W for w in widths], repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, 0), 1, INK), ("LINEBELOW", (0, 1), (-1, -1), .5, LINE),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 4),
                           ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return t

def fig(sample, width):
    p = os.path.join(HERE, f"{sample}_EL.png")
    w, h = ImageReader(p).getSize()
    return Image(p, width=width, height=width * h / w)

s = [P("Electroluminescence of three UV emitter samples", h1),
     P("20261205BAE, 20261204ALE and 20261205ALC. Measured 22 December 2026.", small),
     P("Summary", h2),
     bullets([
        "<b>20261204ALE is the brightest sample</b>, emitting at 279–284 nm. Two of its three devices saturate the "
        f"detector at {J(125)}.",
        f"<b>20261205BAE emits at 298–303 nm.</b> At {J(125)} it gains extra emission on the short-wavelength side, near 281 nm.",
        "<b>20261205ALC has two separate peaks</b>, at 256–261 nm and 293–302 nm. Their balance varies between devices.",
        "<b>The drive current for the 20261205ALC scans was not recorded.</b> No current dependence should be drawn from them."]),
     P("Devices measured", h2),
     table([["Sample", "Device", f"Peak at {J(62.5)}", f"Peak at {J(125)}", "Net peak counts", "Peak ratio, 125 / 62.5"],
            ["20261205BAE", "R3C4", "300.5 nm", "298.3 nm", "5,800 → 14,200", "2.5×"],
            ["20261205BAE", "R5C1", "301.3 nm", "303.2 nm", "4,800 → 9,400", "2.0×"],
            ["20261204ALE", "C3R7", "284.2 nm", "saturated", "19,200 → over 64,000", "over 3.3×"],
            ["20261204ALE", "R3C2", "280.1 nm", "saturated", "17,900 → over 64,000", "over 3.5×"],
            ["20261204ALE", "C5R7", "279.9 nm", "279.0 nm (current inferred)", "690 → 6,800", "9.8×"],
            ["20261205ALC", "R3C4, R3C5, R3C6", "current not recorded", "current not recorded", "see page 4", "not determined"]],
           [.14, .17, .17, .2, .18, .14]),
     Spacer(1, 6),
     P(f"Drive currents were 25 and 50 mA. Current density assumes uniform injection under the full 200 × 200 µm pad "
       f"(4 × 10<super>-4</super> cm<super>2</super>). Ratios assume the integration time and alignment did not change "
       "within each pair. Wavelengths are good to about ±1 nm.", small),
     PageBreak(),

     P("20261205BAE: about 300 nm, with a growing short-wavelength side", h1), Spacer(1, 4),
     fig("20261205BAE", 7.6 * inch), Spacer(1, 4),
     bullets([
        f"<b>R3C4</b> broadens from 21 to 29 nm (full width at half maximum) at {J(125)}. Its area from 240 to 320 nm rises 3.0×, more than the 2.5× rise in peak height.",
        f"<b>R5C1</b> has a shoulder near 281 nm that grows about 3× while the main peak grows 2.0×.",
        "One possible cause is carriers filling higher-energy states, or a second well or layer, at higher current. "
        "The 2 nm main-peak shifts are close to the reading error and go in opposite directions."]),
     PageBreak(),

     P("20261204ALE: brightest, about 280 nm", h1), Spacer(1, 4),
     fig("20261204ALE", W), Spacer(1, 4),
     bullets([
        f"<b>C3R7 and R3C2</b> are similar in brightness at {J(62.5)}. At {J(125)} the detector clips from about 272 to 288 nm "
        "(dashed), so the true peak height and position are unknown.",
        f"<b>C5R7</b> is about 26× dimmer than the other two at {J(62.5)}, then rises 9.8×. A leakage path that takes most of the "
        "current at low drive would explain this, but so would a poor probe contact.",
        "Light rises faster than current in all three devices, as expected when defect recombination limits efficiency at low drive.",
        "The signal is rising again at 340 nm in C3R7 and R3C2. The source lies outside the measured range."]),
     PageBreak(),

     P("20261205ALC: two peaks", h1), Spacer(1, 4),
     fig("20261205ALC", W), Spacer(1, 4),
     table([["Device", "Scan", "Short peak", "Net counts", "Long peak", "Net counts", "Short / long"],
            ["R3C4", "23", "260.5 nm", "2,570", "299.6 nm", "1,470", "1.7"],
            ["R3C4", "24", "256.1 nm", "1,610", "301.5 nm", "2,130", "0.8"],
            ["R3C5", "25", "255.8 nm", "3,200", "297.2 nm", "1,970", "1.6"],
            ["R3C5", "26", "256.1 nm", "3,140", "298.3 nm", "2,030", "1.5"],
            ["R3C6", "27", "256.1 nm", "4,000", "294.1 nm", "930", "4.3"],
            ["R3C6", "28", "256.0 nm", "3,710", "293.4 nm", "1,050", "3.5"]],
           [.12, .1, .16, .14, .16, .14, .18]),
     Spacer(1, 5),
     bullets([
        "<b>The current labels in the figure are assumed</b> from measurement order. The paired scans of R3C5 and of R3C6 nearly "
        "overlap, which looks more like repeats at one current than a doubling.",
        "From R3C4 to R3C6 the long peak weakens and moves to shorter wavelength.",
        "The short peak shows that some carriers recombine in a higher-energy region. The layer structure is needed to identify it."]),
     PageBreak(),

     P("Data quality and next steps", h1),
     P("How the data was obtained", h2),
     bullets([
        "Spectra were traced from photographs of the SynerJY screen (HORIBA iHR320) after correcting the camera angle. "
        "They are not the instrument's raw data. Expect about ±1 nm and a few percent in counts.",
        "The traced data was projected back onto all 16 photographs and follows every curve. Axis tick marks not used for "
        "calibration agree within 0.5 nm and 0.5% of full scale.",
        "In the two saturated scans one pixel is about 120 counts, so their weak features are uncertain by a few hundred counts.",
        "The dark offset, about 640 counts in most scans, was subtracted and light smoothing applied. "
        "The spectra are not corrected for instrument response.",
        "Narrow spikes at 325 nm (BAE R3C4, scan 09) and 289 nm (ALC R3C4, scan 23) were removed as likely cosmic rays.",
        f"For ALE C3R7 at {J(125)}, handwriting covered parts of the curve between about 315 and 340 nm. Those parts are interpolated.",
        f"ALE C5R7 at {J(125)} (scan 20) had no current written on it. It was inferred from its paired 25 mA scan."]),
     P("Recommended next steps", h2),
     bullets([
        "<b>Confirm the drive current</b> for 20261205ALC scans 23–28.",
        "<b>Export the raw spectra</b> from SynerJY and replace the traced data before fitting or publication.",
        f"<b>Repeat ALE C3R7 and R3C2 at {J(125)}</b> with at least 4× shorter integration time.",
        "<b>Measure I–V curves</b>, including reverse bias, starting with ALE C5R7, to test for leakage.",
        "<b>Sweep the current</b> at fixed integration time on all three samples to find where efficiency peaks, "
        "and whether the 256 nm peak in ALC grows with drive.",
        "<b>Extend the scan beyond 340 nm</b> to identify the rising signal in ALE."])]

def foot(c, d):
    c.setFont("DV", 7.5); c.setFillColor(MUTED)
    c.drawRightString(landscape(letter)[0] - .6 * inch, .35 * inch, f"Page {d.page}")
    c.drawString(.6 * inch, .35 * inch, "EL spectra: 20261205BAE, 20261204ALE, 20261205ALC")

SimpleDocTemplate(os.path.join(HERE, "EL_report.pdf"), pagesize=landscape(letter), leftMargin=.6 * inch, rightMargin=.6 * inch,
                  topMargin=.5 * inch, bottomMargin=.6 * inch, title="Electroluminescence of three UV emitter samples",
                  ).build(s, onFirstPage=foot, onLaterPages=foot)
