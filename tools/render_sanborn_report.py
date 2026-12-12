#!/usr/bin/env python3
"""Render the Highland Sanborn source comparison and review report.

The illustrations are analytical crops from the acquired LOC scans. They are
not image-generated reconstructions. Report figures use native JPEG pixels;
they do not imply that the unrectified source panels share a metric scale.

Usage:
    /usr/bin/python3 tools/render_sanborn_report.py --figures-only
    /usr/bin/python3 tools/render_sanborn_report.py

Report generation reads the measured validation JSON and final review renders.
No report accuracy values are hard-coded or inferred from fit residuals.
"""

from __future__ import annotations

import argparse
import io
import json
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle


ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "research/sanborn_highland"
RAW = RESEARCH / "raw"
OUT = ROOT / "examples/highland_sanborn_review"
FIG = OUT / "illustrations"
FONT_PATH = Path("/usr/share/fonts/truetype/dejavu")
INK = "#173239"
MUTED = "#506569"
TEAL = "#217C83"
GOLD = "#B27632"
PAPER = "#F7F5F0"
PALE = "#E7EEEC"
LINE = "#CED8D4"

SOURCES = [
    ("LOC19", "Library of Congress | Los Angeles, vol. 10, 1919",
     "https://www.loc.gov/item/sanborn00656_021/",
     "Native sheets 1019 and 1048. Original source state; not a 1939 survey."),
    ("LOC50", "Library of Congress | corrected through November 1950",
     "https://www.loc.gov/item/sanborn00656_059/",
     "Native sheets 1019 and 1048. Individual pasteover dates unresolved."),
    ("MS", "MapSnap | California index and source annotation pages",
     "https://mapsnap.org/runs/v1.3/states/ca",
     "Volume IDs sanborn00656_021 and sanborn00656_059; selected annotations retained locally."),
    ("LC-DATA", "Library of Congress | Sanborn data documentation",
     "https://data.labs.loc.gov/sanborn/README.html",
     "Explains pasted corrections and the online collection's public-domain status."),
    ("W1", "Brissel v. City of Los Angeles | 11 February 1936",
     "https://law.justia.com/cases/california/court-of-appeal/2d/11/700.html",
     "Contemporaneous opinion describes widening from 70 to 100 feet, 15 feet per side."),
    ("W2", "LAPL | Highland Avenue dedication banner, 1937",
     "https://tessa2.lapl.org/digital/collection/photos/id/36808",
     "Herman Schultheis; order 00097462. Catalog dates dedication to 13 October 1937."),
    ("W3", "LAPL | Sheila Darcy cuts ribbon, 1937",
     "https://tessa2.lapl.org/digital/collection/photos/id/36797",
     "Herman Schultheis; order 00097456. Independent record of the dedication event."),
    ("H01", "Huntington | Hollywood Boulevard at Highland, 1937",
     "https://www.huntington.org/collections/lib-p15150coll2-18029",
     "photCL_555_06_1964. Supports identities and broad relationships before the target."),
    ("H03", "LAPL | Hollywood Boulevard at night, circa 1938",
     "https://tessa2.lapl.org/digital/collection/photos/id/36468",
     "Order 00102125. Theatre-sign close-up; no whole-street dimensional inference."),
    ("NPS", "National Register | Hollywood Boulevard district, 1985",
     "https://npgallery.nps.gov/GetAsset/236d3254-47ee-4b31-9045-c2999cc465f2",
     "NRIS 85000704. PDF pages 17-21 and 27-28 corroborate construction and alteration histories."),
    ("LA-C", "City of Los Angeles | official street centerline service",
     "https://maps.lacity.org/arcgis/rest/services/Core/Street_Information/MapServer/9",
     "Official intersections. Selected source records and manual image picks are retained with the controls."),
    ("LA-P", "Los Angeles County | official assessor parcel service",
     "https://public.gis.lacounty.gov/public/rest/services/LACounty_Cache/LACounty_Parcel/MapServer/0",
     "Modern parcel corroboration; not proof that 1919 boundaries survived widening unchanged."),
    ("KEY50", "LOC | corrected Volume 10 key and correction record",
     "https://tile.loc.gov/image-services/iiif/service:gmd:gmd436m:g4364m:g4364lm:g4364lm_g00656195010:00656_10_1950-0000b/info.json",
     "Native key halves retained. Roof-line height and street-width semantics; no 1939 height transfer."),
    ("BANK29PLAN", "Bank ground-floor plan | 1929-attributed reproduction",
     "https://commons.wikimedia.org/wiki/File:Hollywood_First_National_Building_ground_floor_plan.png",
     "Recovered native crop supports broad shape/chamfer; no dimensions or graphic scale. Full issue unread."),
    ("CITYINV_EXP", "City | designated resources in the Hollywood CPA",
     "https://planning.lacity.gov/eir/Hollywood_CPU/Deir/files/Appendix%20L%20Designated%20Resources%20in%20the%20Hollywood%20CPA.pdf",
     "Inspected Appendix L: PDF pages 29, 30 and 42. Modern address groups, not 1939 tenant proof."),
    ("PICK1938_CAT", "LAPL | Pickwick Bookshop catalog history",
     "https://tessa2.lapl.org/digital/collection/photos/id/125211/",
     "Order 00071477. Photograph is 1972; retrospective catalog states a 1938 Hollywood opening."),
    ("TH1938A", "LAPL | Hollywood Theatre marquee, 1938",
     "https://tessa2.lapl.org/digital/collection/photos/id/87025",
     "Order 00014704. Pylon, neon marquee and entrance reference; no rear-wall or metric evidence."),
    ("TH1938B", "LAPL | Hollywood Theatre facade, 1938",
     "https://tessa2.lapl.org/digital/collection/photos/id/108558",
     "Order 00063858. Complementary facade view at 6764. Catalog remodel history differs from NPS."),
    ("CITYENT_EXP", "City | entertainment-industry historic context",
     "https://planning.lacity.gov/odocument/e212fb26-95d8-48e5-b7a9-a60958f33b09/7.3_Commercial_Properties_Associated_with_the_Entertainment_Industry_1908-1980.pdf",
     "PDF page 17 locates Embassy Club at 6773; inspected passage does not date exact tenure."),
    ("LOC_SYMBOLS", "LOC | Interpreting Sanborn Maps",
     "https://guides.loc.gov/fire-insurance-maps/sanborn-interpreting",
     "Story/basement notation and corrected-edition chronology; checked against the volume-specific key."),
]


def pilfont(size: int, bold: bool = False):
    return ImageFont.truetype(str(FONT_PATH / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), size)


def make_figures() -> dict[str, Path]:
    FIG.mkdir(parents=True, exist_ok=True)
    specs = [
        ("A", "1919", "1019", "NORTH FRONTAGE", (300, 6250, 3300, 8000),
         "Low corner bank; sparse eastern frontage"),
        ("B", "1950", "1019", "NORTH FRONTAGE", (300, 6250, 3300, 8000),
         "Tower bank and Toberman group; pasteovers visible"),
        ("C", "1919", "1048", "SOUTH FRONTAGE", (300, 270, 3700, 2050),
         "Four-story corner; theatre; Hotel Glidden area"),
        ("D", "1950", "1048", "SOUTH FRONTAGE", (300, 270, 3700, 2050),
         "Low bank; deeper theatre rear; later Drake label"),
    ]
    width, height = 3600, 2560
    im = Image.new("RGB", (width, height), PAPER)
    d = ImageDraw.Draw(im)
    d.text((85, 48), "Hollywood / Highland: four source states", font=pilfont(60, True), fill=INK)
    d.text((87, 132), "Los Angeles Volume 10  |  Native Library of Congress scans  |  North is toward the top",
           font=pilfont(30), fill=MUTED)
    left, top, gap, panel_w, panel_h = 85, 222, 72, 1679, 1025
    manifest = {"figure": "source_comparison_four_panel.png",
                "method": "Native-pixel crops; no rectification; each image fitted without distortion.",
                "warning": "Panels are not a common metric scale. Corrected 1019 inset is excluded.", "panels": []}
    result = {}
    for i, (letter, year, sheet, side, box, summary) in enumerate(specs):
        x = left + (i % 2) * (panel_w + gap)
        y = top + (i // 2) * (panel_h + 65)
        d.rounded_rectangle((x, y, x + panel_w, y + panel_h), 12, fill="white", outline=LINE, width=3)
        d.rounded_rectangle((x + 20, y + 18, x + 96, y + 94), 10, fill=TEAL if year == "1919" else GOLD)
        d.text((x + 42, y + 27), letter, font=pilfont(45, True), fill="white")
        title = f"{year if year == '1919' else 'Corrected to Nov. 1950'}  /  Sheet {sheet}"
        d.text((x + 122, y + 20), title, font=pilfont(40, True), fill=INK)
        d.text((x + 124, y + 73), side, font=pilfont(24, True), fill=MUTED)
        source = RAW / f"{year}_{sheet}.jpg"
        native = Image.open(source).convert("RGB")
        crop = native.crop(box)
        path = FIG / f"source_{year}_{sheet}_frontage.png"
        crop.save(path)
        result[f"{year}_{sheet}"] = path
        thumb = crop.copy()
        thumb.thumbnail((panel_w - 40, 790), Image.Resampling.LANCZOS)
        px = x + (panel_w - thumb.width) // 2
        py = y + 132 + (790 - thumb.height) // 2
        im.paste(thumb, (px, py))
        d.text((x + 25, y + panel_h - 74), summary, font=pilfont(29), fill=INK)
        manifest["panels"].append({"panel": letter, "source": str(source.relative_to(ROOT)),
                                   "source_state": year, "sheet": sheet, "native_size_px": native.size,
                                   "crop_box_px": box, "north_up": True})
    d.text((87, 2454), "Unrectified source excerpts. Panel scales differ. Boxed off-site inset on revised 1019 is excluded.",
           font=pilfont(29), fill=MUTED)
    d.text((87, 2501), "A terminal correction date does not date every patch. Adjacent-sheet numbers in the margins are not this panel's sheet identifier.",
           font=pilfont(26), fill=MUTED)
    path = FIG / "source_comparison_four_panel.png"
    im.save(path)
    (FIG / "source_comparison_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    result["four_panel"] = path
    result["expansion"] = make_expansion_figure()
    return result


def make_expansion_figure() -> Path:
    """Illustrate exactly the three newly proposed northern source regions."""
    traces = json.loads((RESEARCH / "north_footprints_pixels.json").read_text())
    features = {f["id"]: f for f in traces["features"]}
    split = json.loads((RESEARCH / "expansion_split_footprints_pixels.json").read_text())
    features.update({f["id"]: f for f in split["features"]})
    source = Image.open(RAW / "1950_1019.jpg").convert("RGB")
    im = Image.new("RGB", (1800, 1020), PAPER)
    d = ImageDraw.Draw(im)
    d.text((28, 20), "Three new northern review components", font=pilfont(42, True), fill=INK)
    d.text((30, 76), "Corrected sheet 1019 | 1950 source state | January 1939 transfer remains provisional",
           font=pilfont(24), fill=MUTED)
    panels = [
        ((25, 120, 900, 800), (1230, 7160, 1825, 7545),
         [("A", "n50_frontage_6765_6773_region", (1350, 7295))], "6765-6773 frontage region"),
        ((950, 120, 825, 800), (2900, 6685, 3440, 7600),
         [("B", "n50_mccadden_east_corner", (3035, 6970)),
          ("C", "n50_store_6743", (3265, 6970))], "6745-6747 corner and 6743 retail shell"),
    ]
    manifest = {"source": "research/sanborn_highland/raw/1950_1019.jpg",
                "native_size_px": list(source.size), "panels": [],
                "warning": "Separate crop scales. A's orange edge is a review cutoff, not a verified rear wall."}
    for (x, y, w, h), box, parts, heading in panels:
        d.rounded_rectangle((x, y, x+w, y+h), 10, fill="white", outline=LINE, width=2)
        d.text((x+18, y+15), heading, font=pilfont(27, True), fill=INK)
        crop = source.crop(box)
        cd = ImageDraw.Draw(crop)
        for label, fid, badge in parts:
            ring = [(px-box[0], py-box[1]) for px, py in features[fid]["pixel_ring"]]
            cd.line(ring, fill="#087C9A", width=5, joint="curve")
            if label == "A":
                for start, end in zip(ring[:3], ring[1:4]):
                    dx, dy = end[0]-start[0], end[1]-start[1]
                    length = (dx*dx+dy*dy)**0.5
                    steps = max(1, int(length/12))
                    for j in range(0, steps, 2):
                        lo, hi = j/steps, min((j+1)/steps, 1)
                        cd.line([(start[0]+dx*lo, start[1]+dy*lo),
                                 (start[0]+dx*hi, start[1]+dy*hi)], fill="#E39724", width=6)
            bx, by = badge[0]-box[0], badge[1]-box[1]
            cd.rounded_rectangle((bx-24, by-24, bx+24, by+24), 6, fill=INK)
            cd.text((bx-12, by-19), label, font=pilfont(30, True), fill="white")
        fit_h = 590 if len(parts) == 1 else 730
        crop.thumbnail((w-36, fit_h), Image.Resampling.LANCZOS)
        px, py = x+(w-crop.width)//2, y+58+(fit_h-crop.height)//2
        im.paste(crop, (px, py))
        if len(parts) == 1:
            d.text((x+22, y+680), "Orange dashes: provisional rear cutoff", font=pilfont(25, True), fill=GOLD)
            d.text((x+22, y+724), "Deep factory envelope is not admitted for 1939.", font=pilfont(23), fill=MUTED)
        manifest["panels"].append({"crop_box_px": box, "feature_ids": [p[1] for p in parts]})
    d.text((30, 950), "Blue traces follow source regions. Preserve separate shells, recesses and the disclosed cutoff.",
           font=pilfont(25), fill=MUTED)
    d.text((30, 988), "These panels use different scales; no metric dimensions are inferred from this illustration.",
           font=pilfont(21), fill=MUTED)
    path = FIG / "expansion_north_source_regions.png"
    im.save(path)
    (FIG / "expansion_source_manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    return path


class Report:
    def __init__(self, path: Path):
        pdfmetrics.registerFont(TTFont("ReviewSans", str(FONT_PATH / "DejaVuSans.ttf")))
        pdfmetrics.registerFont(TTFont("ReviewSansBold", str(FONT_PATH / "DejaVuSans-Bold.ttf")))
        pdfmetrics.registerFont(TTFont("ReviewSerif", str(FONT_PATH / "DejaVuSerif.ttf")))
        pdfmetrics.registerFontFamily("ReviewSans", normal="ReviewSans", bold="ReviewSansBold")
        self.w, self.h = landscape(A4)
        self.c = canvas.Canvas(str(path), pagesize=(self.w, self.h), pageCompression=1)
        self.c.setTitle("Highland Sanborn comparison | January 1939 review hypothesis")
        self.c.setAuthor("Alexandrine California prototype research")
        self.page_no = 0

    def rect(self, x, y, w, h, fill=PALE, stroke=None, radius=0):
        self.c.setFillColor(colors.HexColor(fill))
        if stroke:
            self.c.setStrokeColor(colors.HexColor(stroke))
        self.c.roundRect(x, self.h-y-h, w, h, radius, fill=1, stroke=int(bool(stroke)))

    def text(self, s, x, y, size=11, color=INK, bold=False):
        self.c.setFillColor(colors.HexColor(color))
        self.c.setFont("ReviewSansBold" if bold else "ReviewSans", size)
        self.c.drawString(x, self.h-y-size, s)

    def para(self, s, x, y, w, size=11.3, color=INK, leading=None, max_h=None, bold=False):
        style = ParagraphStyle("p", fontName="ReviewSansBold" if bold else "ReviewSans",
                               fontSize=size, leading=leading or size*1.42,
                               textColor=colors.HexColor(color), alignment=TA_LEFT,
                               spaceAfter=0, splitLongWords=True)
        p = Paragraph(s, style)
        _, h = p.wrap(w, 1000)
        if max_h is not None and h > max_h + .1:
            raise ValueError(f"Paragraph exceeds allocated height ({h:.1f}>{max_h}): {s[:80]}")
        p.drawOn(self.c, x, self.h-y-h)
        return h

    def image(self, path, x, y, w, h, border=True):
        if not Path(path).is_file():
            raise FileNotFoundError(path)
        img = Image.open(path)
        ratio = min(w/img.width, h/img.height)
        iw, ih = img.width*ratio, img.height*ratio
        ix, iy = x+(w-iw)/2, y+(h-ih)/2
        # Keep full source crops as standalone artifacts; embed a 240 dpi review
        # image so the illustrated PDF remains convenient to open and share.
        review=img.convert("RGB")
        review.thumbnail((round(iw*240/72),round(ih*240/72)),Image.Resampling.LANCZOS)
        stream=io.BytesIO()
        if "checks" in Path(path).name:
            review.save(stream,format="PNG",optimize=True)
        else:
            review.save(stream,format="JPEG",quality=93,optimize=True)
        stream.seek(0)
        self.c.drawImage(ImageReader(stream), ix, self.h-iy-ih, iw, ih, mask="auto")
        if border:
            self.c.setStrokeColor(colors.HexColor(LINE)); self.c.setLineWidth(.5)
            self.c.rect(ix, self.h-iy-ih, iw, ih, fill=0, stroke=1)
        return ix, iy, iw, ih

    def start(self, tag, title, subtitle=None):
        if self.page_no:
            self.c.showPage()
        self.page_no += 1
        self.rect(0, 0, self.w, self.h, PAPER)
        self.text("ALEXANDRINE CALIFORNIA", 36, 20, 8.5, TEAL, True)
        self.text(tag.upper(), 590, 20, 8.5, MUTED, True)
        self.text(title, 36, 47, 25, INK, True)
        if subtitle:
            self.para(subtitle, 37, 85, self.w-74, 10, MUTED, max_h=32)
        self.c.setStrokeColor(colors.HexColor(LINE)); self.c.setLineWidth(.6)
        self.c.line(36, 35, self.w-36, 35)
        self.text("JANUARY 1939  /  REVIEW HYPOTHESIS  /  12 DECEMBER 2026", 36, self.h-26, 7.4, MUTED)
        self.text(f"{self.page_no:02d}", self.w-52, self.h-28, 10, TEAL, True)

    def table(self, rows, widths, x, y, font=10, padding=7, max_h=None):
        cellstyle = ParagraphStyle("cell", fontName="ReviewSans", fontSize=font,
                                  leading=font*1.34, textColor=colors.HexColor(INK))
        headstyle = ParagraphStyle("head", parent=cellstyle, fontName="ReviewSansBold",
                                  textColor=colors.white)
        content = [[Paragraph(str(v), headstyle if i == 0 else cellstyle) for v in row]
                   for i, row in enumerate(rows)]
        t = Table(content, colWidths=widths, hAlign="LEFT")
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(INK)),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor(PALE)]),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), padding),
            ("RIGHTPADDING", (0, 0), (-1, -1), padding),
            ("TOPPADDING", (0, 0), (-1, -1), padding),
            ("BOTTOMPADDING", (0, 0), (-1, -1), padding),
            ("LINEBELOW", (0, 0), (-1, -1), .4, colors.HexColor(LINE)),
        ]))
        _, h = t.wrap(1000, 1000)
        if max_h is not None and h > max_h:
            raise ValueError(f"Table exceeds height: {h:.1f}>{max_h}")
        t.drawOn(self.c, x, self.h-y-h)
        return h

    def save(self):
        self.c.save()


def render_report(figures):
    """The measured-results adapter is filled once the root validation exists."""
    validation_path = RESEARCH / "transform_validation.json"
    if not validation_path.is_file():
        raise FileNotFoundError("Measured transform_validation.json is required; run --figures-only meanwhile.")
    validation = json.loads(validation_path.read_text())
    report = Report(OUT / "highland_sanborn_comparison.pdf")
    add_opening(report, figures)
    add_comparison(report, figures)
    add_chronology(report)
    add_transform_page(report, validation)
    add_expansion_page(report, figures)
    add_geometry_page(report, validation)
    add_scene_page(report, validation)
    add_limits_page(report)
    add_sources_page(report)
    report.save()


def add_opening(r, figures):
    r.start("01 / Decision brief", "A map-supported Highland prototype",
            "Historical evidence advances the footprint plan. January 1939 remains a documented reconstruction hypothesis.")
    r.rect(36, 132, 270, 388, INK, radius=8)
    r.para("JANUARY<br/>1939", 55, 149, 230, 31, "#FFFFFF", leading=36)
    r.para("Hollywood Boulevard<br/>at Highland Avenue", 56, 238, 230, 14, "#FFFFFF", leading=20)
    r.para("The 1919 and corrected-through-1950 maps bracket the target. Dated records determine which changes can be admitted before the target; their existence does not certify exact geometry.",
           56, 301, 230, 11.2, "#D8E8E5", max_h=123)
    r.para("Review scope: one intersection and approximately 150 m east. No January 1939 survey has been located.",
           56, 445, 230, 10.4, "#D8E8E5", max_h=65)
    r.image(figures["1950_1019"], 326, 132, 480, 245)
    r.para("Corrected sheet 1019: the named tower bank and Toberman frontage. Local dates and pasteovers must be interpreted individually. [LOC50]",
           326, 386, 480, 9, MUTED, max_h=36)
    cards = [
        ("KEEP SOURCE STATES", "1919 and 1950 outlines remain distinct; the review scene records its target-date assumptions."),
        ("USE THE WIDENING RECORD", "Highland's 100 ft / 30.48 m reservation predates 1939. The paved width remains provisional."),
        ("REVIEW THE PATCH", "Check the new footprints and measured control residuals before adopting the candidate scene."),
    ]
    for i, (head, body) in enumerate(cards):
        x = 326+i*163
        r.text(head, x, 438, 8.2, TEAL, True)
        r.para(body, x, 460, 148, 9.4, max_h=65)


def add_comparison(r, figures):
    r.start("02 / Native sources", "Four scans, two historical states",
            "The same district is compared in native page space. These illustration panels are not metric overlays.")
    panels = [
        ("A", "1919 / 1019 / NORTH", "1919_1019", "Low corner bank and sparse frontage. [LOC19]"),
        ("B", "CORRECTED TO NOV. 1950 / 1019 / NORTH", "1950_1019", "Tower bank and Toberman group; patches visible. [LOC50]"),
        ("C", "1919 / 1048 / SOUTH", "1919_1048", "Four-story corner; theatre; Hotel Glidden area. [LOC19]"),
        ("D", "CORRECTED TO NOV. 1950 / 1048 / SOUTH", "1950_1048", "Low bank; deeper theatre rear; later Drake name. [LOC50]"),
    ]
    for i, (letter, label, key, caption) in enumerate(panels):
        x=36+(i % 2)*394; y=124+(i//2)*204
        r.rect(x,y,375,197,"#FFFFFF",LINE,4)
        r.rect(x+8,y+8,20,20,TEAL if i%2==0 else GOLD,radius=3)
        r.text(letter,x+13,y+11,10,"#FFFFFF",True)
        r.text(label,x+36,y+12,8.4,INK,True)
        r.image(figures[key],x+8,y+34,359,140,border=False)
        r.para(caption,x+9,y+179,357,7.7,MUTED,max_h=14)
    r.para("North is toward the top. Panel scales differ. The boxed off-site inset on corrected 1019 is excluded. Adjacent-sheet numbers in margins identify a continuation, not the cropped sheet. No date is assigned to an individual pasteover from its appearance. [LOC19, LOC50, LC-DATA]",
           36,538,769,7.8,MUTED,leading=10,max_h=20)


def add_chronology(r):
    r.start("03 / January 1939", "Resolve dates before choosing a footprint",
            "Published and correction dates describe the source. Feature dates require separate evidence.")
    events = [("1919", "Base edition", "Highland 70 ft; low north bank; four-story southeast corner."),
              ("1929-1937", "Widening", "1929 ordinances; 1936 court record; 1937 dedication photographs."),
              ("JAN 1939", "Target", "Bank tower, low southeast bank, theatre and Christie supported."),
              ("NOV 1950", "Correction limit", "Later source state; Drake label and undated changes need filtering.")]
    for i,(date,title,body) in enumerate(events):
        x=36+i*195
        r.rect(x, 125, 183, 112, PALE, radius=5)
        r.text(date,x+12,138,13,TEAL,True)
        r.text(title,x+12,163,10.5,INK,True)
        r.para(body,x+12,183,159,9.2,max_h=48)
    rows = [
        ["Feature", "January 1939 decision", "Evidence and limit"],
        ["Northeast First National", "Admit tower and provisional corrected plan; exclude low 1919 predecessor.", "H01 (1937); LOC50's 1928 and local Jan. 1938 labels. Heights and exact patch dates remain open."],
        ["Southeast Bank of America", "Use a low bank mass; exclude four-story earlier state.", "NPS records conversion in 1935; H01 corroborates bank. Outline transfer remains provisional."],
        ["Hollywood Theatre", "Admit site/identity. Flag the corrected rear extension as undated.", "1938 photographs support facade. City list groups 6764/6766; remodel accounts differ. [TH1938A/B, CITYINV_EXP]"],
        ["Christie Hotel", "Admit hotel; use Christie name. Reject later Drake label.", "H01 and 1937 LAPL sign support Christie. Map's 1924 notation versus NPS 1922 date unresolved."],
        ["Toberman / Montmartre group", "Use component-specific provisional plans; exclude later upper stories.", "H01 and NPS support the group. NPS records mid-1950s additions to 6751 Hollywood."],
    ]
    h = r.table(rows,[154,289,326],36,256,font=9.3,padding=7,max_h=270)
    r.para("Highland: 100 ft = 30.48 m is a street reservation, not a curb-to-curb road measurement. The intended 15 ft / 4.572 m change on each side invalidates unchanged-edge assumptions for 1919 controls. [W1-W3]",
           36, 266+h, 769, 9.1, MUTED, max_h=30)


def add_transform_page(r, validation):
    chart = make_validation_chart(validation)
    r.start("04 / Independent spatial checks", "The 1950 north sheet needs a wider allowance",
            "Checks use separately acquired City intersections. They measure modern cartographic agreement, not surveyed January 1939 accuracy.")
    r.image(chart,36,128,353,172,border=False)
    r.text("METHOD AND INDEPENDENCE",411,129,10,TEAL,True)
    r.para("MapSnap control points were interpreted in projected Web Mercator and checked in UTM zone 11N metres. Canvas-to-JPEG pixel normalization is an explicit assumption. Corrected 1019 has just two main-panel Helmert controls along Hollywood; its off-site inset is excluded.",
           411,151,394,10.2,max_h=91)
    r.para("South: four City points fit a local affine; five withheld points test it, with the split fixed before fitting. North: no refit to checks. Some checks extend beyond the mask on the same main sheet. City checks share one modern reference lineage. [MS, LA-C]",
           411,238,394,9.5,max_h=66)
    rows=[["Sheet", "Original RMS / max", "Adopted placement", "Adopted checks RMS / max", "Review allowance"]]
    for s in validation["sheets"]:
        o=s["original_independent_checks"]; a=s["adopted_withheld_checks"]
        local=s["local_affine"]
        method="Local affine; 4 fit points" if local else "Projected MapSnap; no refit"
        rows.append([s["sheet_id"].replace("_"," / "),
                     f"{o['rmse_m']:.3f} / {o['max_m']:.3f} m<br/>(n={o['count']})",
                     method,
                     f"{a['rmse_m']:.3f} / {a['max_m']:.3f} m<br/>(n={a['count']})",
                     f"{s['uncertainty_m']:.0f} m; provisional"])
    th=r.table(rows,[105,175,174,195,120],36,316,font=8.9,padding=4,max_h=160)
    north=next(s for s in validation["sheets"] if s["sheet_id"]=="1950_1019")
    d=north["adopted_parcel_diagnostics"]
    fd=json.loads((RESEARCH/"followup/north_frontage/frontage_diagnostic_results.json").read_text())["summary"]
    r.para(f"<b>North frontage diagnostics remain separate from the distant checks.</b> {d['count']} correlated vertices of one bank parcel give {d['rmse_m']:.2f} / {d['max_m']:.2f} m RMS/max. {fd['count']} added Toberman frontage comparisons give {fd['radial_rmse_m']:.2f} / {fd['radial_max_m']:.2f} m. Wall/property correspondence is provisional; County points share a reference lineage. The <b>10 m allowance is unchanged</b>. [LA-P]",
           36,326+th,769,9.5,max_h=45)
    r.para("Original south statistics use nine points; adopted south statistics use five withheld points. These are different samples. The 5 m / 10 m working allowances are neither confidence intervals nor guaranteed bounds. Fit residuals are retained in the JSON and are not validation accuracy. Reported MapSnap results use this projected interpretation, not an exact Allmaps-browser replay.",
           36,523,769,8.2,MUTED,leading=11.2,max_h=34)


def make_validation_chart(validation):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    sheets=validation["sheets"]
    rmse=[s["adopted_withheld_checks"]["rmse_m"] for s in sheets]
    maxima=[s["adopted_withheld_checks"]["max_m"] for s in sheets]
    labels=[s["sheet_id"].replace("_"," / ")+f"  (n={s['adopted_withheld_checks']['count']})" for s in sheets]
    y=np.arange(len(sheets))
    fig,ax=plt.subplots(figsize=(6.7,3.25),dpi=250)
    fig.patch.set_facecolor(PAPER); ax.set_facecolor(PAPER)
    ax.barh(y,maxima,height=.5,color="#C5D3D0",label="Maximum")
    ax.barh(y,rmse,height=.5,color=[TEAL,TEAL,"#A85D40",TEAL],label="RMS")
    ax.set_yticks(y,labels,fontsize=10,color=INK)
    ax.set_xlim(0,11.8)
    ax.set_xlabel("Adopted placement: check disagreement (m)",fontsize=10,color=INK,labelpad=8)
    ax.invert_yaxis()
    ax.set_xticks([0,2,4,6,8,10]);ax.tick_params(axis="x",colors=MUTED,labelsize=9)
    ax.tick_params(axis="y",length=0)
    for i,(r,m) in enumerate(zip(rmse,maxima)):
        ax.text(m+.12,i,f"{r:.2f} / {m:.2f}",va="center",fontsize=9,color=INK)
    ax.spines[["top","right","left"]].set_visible(False)
    ax.spines["bottom"].set_color(LINE)
    ax.grid(axis="x",color=LINE,linewidth=.5,zorder=0);ax.set_axisbelow(True)
    ax.legend(loc="upper right",frameon=False,fontsize=9,ncol=2,bbox_to_anchor=(1.02,1.2))
    fig.subplots_adjust(left=.29,right=.95,top=.82,bottom=.24)
    p=FIG/"independent_control_checks.png";fig.savefig(p,dpi=250);plt.close(fig)
    return p


def add_expansion_page(r, figures):
    manifest=json.loads((RESEARCH/"evidence_build_manifest.json").read_text())
    dims={d["feature_id"]:d for d in manifest["dimensions"]}
    r.start("05 / Bounded expansion", "Three northern components add supported frontage",
            "Pre-target building histories support provisional infill. The later map still supplies a configuration hypothesis.")
    r.image(figures["expansion"],36,130,476,318,border=False)
    r.text("NEW COMPONENTS / PROVISIONAL ENVELOPES",537,130,9.4,TEAL,True)
    rows=[["Source region", "Envelope (m)"]]
    for fid,label in [("n50_frontage_6765_6773_region","A  6765-6773 region"),
                      ("n50_mccadden_east_corner","B  McCadden corner"),
                      ("n50_store_6743","C  6743 retail shell")]:
        d=dims[fid]
        rows.append([label,f"{d['envelope_short_m']:.1f} x {d['envelope_long_m']:.1f}"])
    th=r.table(rows,[164,104],537,155,font=9.0,padding=5,max_h=125)
    r.para("<b>A:</b> NPS records the office/retail building in 1928; the City groups 6765-6773. The rear cutoff is an explicit modeling limit, not a documented wall. <b>B + C:</b> NPS describes two buildings with 1917/1925/1936 dates. Pickwick's 1938 opening is a retrospective catalog statement. [NPS, CITYINV_EXP, PICK1938_CAT]",
           537,170+th,268,9.2,max_h=130)
    r.text("BANK CORNER REGION",537,410,9.5,TEAL,True)
    r.para("Upper masses now follow the printed corner-plan region. The key explains 70′ / 90′ / 183′ as later-source roof-line heights. They are <b>not adopted for January 1939</b>. The active 24 + 22 + 6 m stack remains synthetic; total 52 m. [KEY50, LOC50]",
           537,430,268,9.2,max_h=94)
    r.para("The shallow frontage region adds a reviewable street face while leaving the undated factory depth separate. Keep the two Pickwick-associated shells distinct; source dates do not resolve their exact 1939 tenant connection. Northern placement retains the 10 m working allowance.",
           36,458,476,9.7,max_h=72)
    r.para("South comparison refinements preserve two light wells at 6762-6756 and four notches at 6738-6728. Full-range temporal admission remains conditional. The earlier hotel name is Glidden; use a neutral address-range label for the unresolved target state.",
           36,537,769,8.4,MUTED,leading=10.8,max_h=23)


def add_geometry_page(r, validation):
    manifest=json.loads((RESEARCH/"evidence_build_manifest.json").read_text())
    r.start("06 / Supported QGIS geometry", "Trace the source, retain the uncertainty",
            "The QGIS project separates historical source states, the January 1939 candidates, modern controls and the scene placeholders.")
    r.image(OUT/"qgis_overview.png",36,127,476,385,border=False)
    r.text(f"{manifest['source_state_polygons']} SOURCE-STATE POLYGONS",537,130,10.5,TEAL,True)
    old=sum(d["source_sheet"].startswith("1919") for d in manifest["dimensions"])
    new=sum(d["source_sheet"].startswith("1950") for d in manifest["dimensions"])
    r.para(f"{old} earlier and {new} corrected polygons include one tower-plan region. {manifest['candidate_building_shells']} components are provisionally admitted. Three new envelopes are on page 5; the original seven are below.",
           537,153,268,10.4,max_h=60)
    names={"n50_bank_ground":"Northeast bank", "n50_toberman_west":"Toberman west",
           "n50_toberman_east":"Toberman east", "s50_bank_southeast":"Southeast bank",
           "s50_hollywood_theatre":"Hollywood Theatre", "s50_millers_envelope":"6740 commercial",
           "s50_christie_hotel":"Christie Hotel"}
    rows=[["Provisional trace", "Envelope (m)"]]
    for d in manifest["dimensions"]:
        if d["feature_id"] in names:
            rows.append([names[d["feature_id"]],f"{d['envelope_short_m']:.1f} x {d['envelope_long_m']:.1f}"])
    h=r.table(rows,[155,113],537,229,font=9.1,padding=6,max_h=219)
    r.para("Envelopes are minimum-area rectangles around transformed traces, not measured facade dimensions. Decimal display is computational precision. Position allowances are 10 m for corrected north and 5 m for the other sources.",
           537,239+h,268,9.1,MUTED,max_h=82)
    r.para("Rose outlines: provisional 1939 candidates. Dashed lines: nominal street reservations, not curbs. Raster sampling at 0.2 m does not imply 0.2 m positional accuracy. Full-size QGIS view, source attributes and the complete dimension table accompany this report.",
           36,525,769,9.0,MUTED,max_h=30)


def add_scene_page(r, validation):
    manifest=json.loads((RESEARCH/"evidence_build_manifest.json").read_text())
    scene=json.loads((ROOT/"data/highland_sanborn_review.json").read_text())
    candidate_image=OUT/"render.png"
    r.start("07 / Reviewable scene patch", "Compare the original massing with the candidate",
            "The source-backed change is in the horizontal plan. Every metric height and the detailed road surface remain explicit placeholders.")
    r.text("STAGE 0 / SYNTHETIC GEOMETRY",36,126,10,TEAL,True)
    r.text("SANBORN REVIEW / PROVISIONAL 1939",430,126,10,TEAL,True)
    r.image(ROOT/"docs/images/highland_overview.png",36,151,375,224)
    r.image(candidate_image,430,151,375,224)
    r.para("The December 11 baseline validated the pipeline. Its 29 primitives and landmark boxes did not claim measured historical dimensions.",
           36,384,375,9.5,MUTED,max_h=42)
    r.para(f"{manifest['candidate_building_shells']} source-derived building/frontage components replace generic boxes. The new shallow region has a disclosed cutoff. Open gaps omit unresolved geometry; they do not assert vacant land in 1939.",
           430,384,375,9.5,MUTED,max_h=42)
    r.image(OUT/"driver.png",36,441,185,108)
    r.text("REVIEW PATCH",241,439,9.5,TEAL,True)
    visible=[f for f in scene["features"] if not f.get("comparison_only",False)]
    surfaces=sum(f["kind"] in ["road","sidewalk"] for f in visible)
    synthetic_buildings=len(visible)-surfaces-manifest['candidate_building_shells']
    hidden_source=manifest["hidden_source_date_comparisons"]
    hidden_old=manifest["hidden_previous_review_options"]
    r.para(f"{manifest['scene_visible_features']} visible patch features: {manifest['candidate_building_shells']} candidate components, {synthetic_buildings} bank upper masses with inferred XY and synthetic Z, and {surfaces} surface placeholders. Hidden comparisons: {hidden_source} later-source shells plus {hidden_old} earlier synthetic bank options. Five Stage 0 ground/boundary objects are retained.",
           241,459,564,9.4,max_h=44)
    r.para("The chosen 20 m carriageway plus 5.24 m sidewalk on each side totals the supported 30.48 m reservation. That split is unmeasured. Curved curb returns, side streets, grade and period detailing are not established. The patch retains source/date/status fields and a base-scene hash; Unreal execution remains untested.",
           241,508,564,9.0,MUTED,max_h=43)


def add_limits_page(r):
    r.start("08 / Limits and next evidence", "Keep precision proportional to evidence",
            "A small spatial check residual cannot establish a building's date. A construction date cannot certify its dimensions.")
    rows = [
        ["Question", "What this pass supports", "Evidence still needed"],
        ["Street corridor", "Printed 100 ft widths; Highland widening completed before target.", "1937 as-built widening plans or curb surveys for pavement, sidewalks and corner returns."],
        ["Footprint dimensions", "Manual source traces transformed to a projected reference; source and status retained.", "Building permits, original measured plans and additional unchanged corners to check local distortion."],
        ["Bank tower", "1929-attributed crop recovered; broad shape/chamfer support, no scale. Key resolves later height labels.", "Complete 1929 issue or dimensioned elevation; establish target-date roof levels and widening relationship."],
        ["Theatre rear", "Both source states show the theatre, with a changed rear extent.", "Permit history or a dated roof view to place the extension before or after January 1939."],
        ["Vertical geometry", "Later-source 70′/90′/183′ labels are attributed separately; active bank total remains synthetic 52 m.", "Verify January 1939 applicability and exact roof-line scope; no uniform floor-height conversion."],
        ["Appearance and operation", "1938 theatre photos support pylon, marquee and entrance relationships.", "Calibrated facade dimensions, grade/curb evidence and a separate Unreal build, drive and performance test."],
    ]
    r.table(rows,[142,295,332],36,130,font=10,padding=9,max_h=325)
    r.rect(36, 472, 769, 62, INK, radius=5)
    r.para("Review status: publication and continued expansion were authorized on 12 December 2026. The source states and uncertainty flags remain explicit; unresolved geometry or chronology must not be promoted to measured fact.",
           51, 485, 739, 10.5, "#FFFFFF", max_h=43)


def add_sources_page(r):
    chunks=[SOURCES[:12], SOURCES[12:]]
    for page_index, sources in enumerate(chunks):
        r.start(f"{r.page_no+1:02d} / Audit trail {page_index+1} of 2", "Sources and reproducibility",
                "Caption IDs resolve to these clickable sources. Full URLs, provenance and feature decisions are retained in the repository.")
        per_col=6 if len(sources)>8 else 4
        step=65 if per_col==6 else 78
        for i, (sid, title, url, note) in enumerate(sources):
            col = i // per_col
            row = i % per_col
            x, y, w = 36+col*394, 128+row*step, 375
            r.para(f"<b>{sid}</b>  {escape(title)}", x, y, w, 8.8, max_h=25)
            displayed=url if len(url)<146 else "Direct source / metadata (exact URL linked and retained in the catalog)"
            r.para(f'<link href="{escape(url)}" color="{TEAL}">{escape(displayed)}</link>',
                   x, y+23, w, 7.5, leading=9.3, max_h=20)
            r.para(escape(note), x, y+43, w, 7.8, MUTED, leading=10, max_h=21)
        if page_index==0:
            r.para("Reproduce: <b>/usr/bin/python3 tools/render_sanborn_report.py</b>. Native crop boxes are in illustrations/source_comparison_manifest.json. Metric results are read from research/sanborn_highland/transform_validation.json. LOC Sanborn images are public domain; MapSnap annotations carry a separate ODbL notice. Linked institutional photo pixels are not redistributed here.",
                   36,524,769,7.5,MUTED,leading=10,max_h=30)
        else:
            r.rect(36,454,769,79,PALE,radius=5)
            r.para("<b>Expansion evidence package:</b> expansion_2026-12-12.md and candidate_decisions_expansion.csv separate dated facts from reconstruction assumptions. followup/edition_key/ retains both native key halves, metadata, crop coordinates and hashes. north_frontage_followup.md explains the unscaled bank-plan comparison and modern property diagnostics. The added frontage residuals are loaded from frontage_diagnostic_results.json; the original transform validation is unchanged.",
                   49,466,743,9.1,max_h=60)
            r.para("No source count, low residual or publication date converts the provisional January 1939 geometry into a measured historical survey.",
                   36,543,769,8.1,MUTED,leading=10,max_h=12)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figures-only", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    figures = make_figures()
    if not args.figures_only:
        render_report(figures)
    print(figures["four_panel"])
    if not args.figures_only:
        print(OUT / "highland_sanborn_comparison.pdf")


if __name__ == "__main__":
    main()
