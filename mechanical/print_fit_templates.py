"""Create one A4 actual-size sheet for an unpowered cardboard assembly trial."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[1]
S3_URL = "https://www.wemos.cc/en/latest/_static/files/dim_s3_mini_pro_v1.0.0.pdf"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_pdf(path, boards):
    import pymupdf
    from reportlab.lib.units import mm

    document = pymupdf.open(path)
    if len(document) != 1:
        raise ValueError("Template must have exactly one page")
    page = document[0]
    if abs(page.rect.width / mm - 210) > 0.01 or abs(page.rect.height / mm - 297) > 0.01:
        raise ValueError("Template page is not A4")
    paths = page.get_drawings()
    measured = {}
    for name, board in boards.items():
        x, y, width, height = board["page_outline_rect_mm"]
        expected = pymupdf.Rect(x * mm, y * mm, (x + width) * mm, (y + height) * mm)
        tolerance = 0.01 * mm
        search = expected + (-tolerance, -tolerance, tolerance, tolerance)
        pen = 0.72 if name == "s3" else 0.2 * mm
        outlines = [item["rect"] for item in paths
                    if item["color"] == (0, 0, 0) and item["width"] is not None
                    and abs(item["width"] - pen) < 0.001
                    and search.contains(item["rect"])]
        if not outlines:
            raise ValueError("No printed cut geometry for " + name)
        actual = pymupdf.Rect(
            min(item.x0 for item in outlines), min(item.y0 for item in outlines),
            max(item.x1 for item in outlines), max(item.y1 for item in outlines))
        if any(abs(a - b) > tolerance for a, b in zip(actual, expected)):
            raise ValueError("Printed outline is misplaced or rescaled: " + name)
        measured[name] = [actual.width / mm, actual.height / mm]
    ruler_lengths = []
    for item in paths:
        for segment in item["items"]:
            if segment[0] == "l":
                a, b = segment[1:]
                length = abs(b.x - a.x) + abs(b.y - a.y)
                if (a.x == b.x or a.y == b.y) and abs(length / mm - 50) < 0.001:
                    ruler_lengths.append("vertical" if a.x == b.x else "horizontal")
    if not {"horizontal", "vertical"}.issubset(ruler_lengths):
        raise ValueError("Missing actual-size calibration rulers")
    return measured


def extract_board(source, output):
    import pcbnew

    board = pcbnew.LoadBoard(str(source))
    edges = [edge for edge in board.GetDrawings() if edge.GetLayer() == pcbnew.Edge_Cuts]
    if not edges:
        raise ValueError("PCB has no Edge.Cuts")
    bounds = []
    for edge in edges:
        if edge.GetShapeStr() == "Line":
            start, end = edge.GetStart(), edge.GetEnd()
            if start == end:
                continue
            bounds.append([
                pcbnew.ToMM(min(start.x, end.x)), pcbnew.ToMM(min(start.y, end.y)),
                pcbnew.ToMM(max(start.x, end.x)), pcbnew.ToMM(max(start.y, end.y)),
            ])
            continue
        if edge.GetShapeStr() != "Arc":
            raise ValueError("Unsupported cutting primitive: " + edge.GetShapeStr())
        box = edge.GetBoundingBox()
        half_stroke = pcbnew.ToMM(edge.GetWidth()) / 2
        bounds.append([
            pcbnew.ToMM(box.GetX()) + half_stroke,
            pcbnew.ToMM(box.GetY()) + half_stroke,
            pcbnew.ToMM(box.GetRight()) - half_stroke,
            pcbnew.ToMM(box.GetBottom()) - half_stroke,
        ])
    left = min(box[0] for box in bounds)
    top = min(box[1] for box in bounds)
    right = max(box[2] for box in bounds)
    bottom = max(box[3] for box in bounds)
    data = {
        "outline_mm": [
            left, top, right - left, bottom - top,
        ],
        "back_parts": [
            {"reference": part.GetReference(), "value": part.GetValue()}
            for part in board.GetFootprints() if part.GetLayer() == pcbnew.B_Cu
        ],
    }
    output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    for item in list(board.GetDrawings()):
        is_zero_edge = (
            item.GetClass() == "PCB_SHAPE" and item.GetLayer() == pcbnew.Edge_Cuts
            and item.GetShapeStr() == "Line" and item.GetStart() == item.GetEnd())
        if item.GetClass().startswith("PCB_DIM_") or is_zero_edge:
            board.Remove(item)
    pcbnew.SaveBoard(str(output.with_suffix(".kicad_pcb")), board)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--s3-dimensions", type=Path)
    parser.add_argument("--output", type=Path,
                        default=ROOT / "mechanical" / "renders" / "pcb-fit-templates-1to1.pdf")
    parser.add_argument("--kicad-bin", type=Path,
                        default=Path(r"C:\Program Files\KiCad\10.0\bin"))
    parser.add_argument("--extract", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.extract:
        extract_board(args.extract, args.output)
        return
    if not args.s3_dimensions:
        parser.error("--s3-dimensions is required")

    import pymupdf
    from reportlab.graphics import renderPDF
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas
    from svglib.svglib import svg2rlg

    args.cache.mkdir(parents=True, exist_ok=True)
    config = json.loads((ROOT / "mechanical" / "assembly.json").read_text())
    sheet = args.cache / "template-base.pdf"
    pdf = canvas.Canvas(str(sheet), pagesize=(210 * mm, 297 * mm))
    pdf.setTitle("DIN v2.0 - four PCB actual-size cardboard fit templates")
    pdf.setAuthor("DIN Rail EnergyMonitor")

    def text(x, y, value, size=8, bold=False):
        pdf.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        pdf.drawString(x * mm, y * mm, value)

    text(12, 283, "DIN v2.0 | four-PCB cardboard fit test | SCALE 1:1", 13, True)
    text(12, 276, "A4 portrait. Print ACTUAL SIZE / 100%. Disable Fit, Shrink and borderless enlargement.", 9)
    text(12, 270, "Measure BOTH 50 mm rulers before cutting. Cut the centre of Edge.Cuts, including isolation slots.")
    text(12, 264, "Bond paper to 1.4 / 1.6 mm card; measure the final laminated thickness. All mockups UNPOWERED.")
    text(12, 258, "Bold black = cuts; black = front; blue = back projected (NOT mirrored). Do NOT cut courtyards.")

    panels = {
        "power": (15, 192, "1  Power PCB", "Front | keep Nano-Fit / PCI socket and large-part envelopes"),
        "meter": (115, 192, "2  Meter PCB - unchanged", "Front | retain PCI fingers and mating connector"),
        "host": (15, 115, "3  Isolated carrier PCB", "Front | cut internal isolation slot; fit connector / headers"),
    }
    receipts = {}
    for name, (left, bottom, title, note) in panels.items():
        source = ROOT / config["boards"][name]["source"]
        repo = source.parent
        commit = subprocess.check_output(
            ["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
        blob = subprocess.check_output(
            ["git", "-C", str(repo), "rev-parse", "HEAD:" + source.name], text=True).strip()
        working_blob = subprocess.check_output(
            ["git", "-C", str(repo), "hash-object", "--path", source.name, str(source)],
            text=True).strip()
        if working_blob != blob:
            raise ValueError("PCB differs from its committed source: " + str(source))
        plot_source = source
        version = re.search(r"\(version\s+(\d+)\)", source.read_text())
        if version is None:
            raise ValueError("Cannot read PCB format version")
        if int(version[1]) < 20200000:
            plot_source = args.cache / (name + "-modern.kicad_pcb")
            shutil.copyfile(source, plot_source)
            subprocess.run([
                str(args.kicad_bin / "kicad-cli.exe"), "pcb", "upgrade", str(plot_source),
            ], check=True)
        metadata = args.cache / (name + ".json")
        subprocess.run([
            str(args.kicad_bin / "python.exe"), "-B", str(Path(__file__).resolve()),
            "--cache", str(args.cache), "--extract", str(plot_source), "--output", str(metadata),
        ], check=True)
        data = json.loads(metadata.read_text())
        plot_source = metadata.with_suffix(".kicad_pcb")
        svg = args.cache / (name + "-template.svg")
        subprocess.run([
            str(args.kicad_bin / "kicad-cli.exe"), "pcb", "export", "svg",
            "--output", str(svg), "--layers", "Edge.Cuts,F.Fab,F.SilkS,F.CrtYd",
            "--black-and-white", "--sketch-pads-on-fab-layers", "--mode-single",
            "--page-size-mode", "1", "--exclude-drawing-sheet", "--scale", "1", str(plot_source),
        ], check=True)
        drawing = svg2rlg(str(svg))
        if drawing is None:
            raise ValueError("Cannot read KiCad SVG")
        x, y, width, height = data["outline_mm"]
        panel_width = 95 if name != "meter" else 80
        if width > panel_width - 5 or height > 54:
            raise ValueError("PCB will not fit the fixed actual-size page panel")
        text(left, bottom + 61, title, 10, True)
        text(left, bottom + 56, "%.2f x %.2f mm | %s" % (width, height, commit[:8]), 8)
        pdf.saveState()
        clip = pdf.beginPath()
        overhang = 10 if name != "meter" else 5
        clip.rect((left - overhang) * mm, (bottom - 5) * mm,
                  (panel_width + overhang) * mm, 57 * mm)
        pdf.clipPath(clip, stroke=0)
        renderPDF.draw(drawing, pdf, (left - x) * mm,
                       bottom * mm - drawing.height + (y + height) * mm)
        back_svg = args.cache / (name + "-back-template.svg")
        subprocess.run([
            str(args.kicad_bin / "kicad-cli.exe"), "pcb", "export", "svg",
            "--output", str(back_svg), "--layers", "B.Fab,B.SilkS,B.CrtYd",
            "--black-and-white", "--sketch-pads-on-fab-layers", "--mode-single",
            "--page-size-mode", "1", "--exclude-drawing-sheet", "--scale", "1", str(plot_source),
        ], check=True)
        from reportlab.lib.colors import HexColor

        back_drawing = svg2rlg(str(back_svg))
        if back_drawing is None:
            raise ValueError("Cannot read back-side SVG")

        def blue_shapes(shape):
            for attr in ("strokeColor", "fillColor"):
                if getattr(shape, attr, None) is not None:
                    setattr(shape, attr, HexColor("#3065a8"))
            for child in getattr(shape, "contents", []):
                blue_shapes(child)

        blue_shapes(back_drawing)
        renderPDF.draw(back_drawing, pdf, (left - x) * mm,
                       bottom * mm - back_drawing.height + (y + height) * mm)
        cuts_svg = args.cache / (name + "-cuts.svg")
        subprocess.run([
            str(args.kicad_bin / "kicad-cli.exe"), "pcb", "export", "svg",
            "--output", str(cuts_svg), "--layers", "Edge.Cuts",
            "--black-and-white", "--mode-single", "--page-size-mode", "1",
            "--exclude-drawing-sheet", "--scale", "1", str(plot_source),
        ], check=True)
        cuts = svg2rlg(str(cuts_svg))
        if cuts is None:
            raise ValueError("Cannot read cutting outlines")

        def bold_cuts(shape):
            if getattr(shape, "strokeColor", None) is not None:
                shape.strokeWidth = 0.2
            for child in getattr(shape, "contents", []):
                bold_cuts(child)

        bold_cuts(cuts)
        renderPDF.draw(cuts, pdf, (left - x) * mm,
                       bottom * mm - cuts.height + (y + height) * mm)
        pdf.restoreState()
        text(left, bottom - 8, note, 6.6)
        back_large = [part["reference"] for part in data["back_parts"]
                      if part["reference"].startswith(("J", "U", "T", "JW"))]
        if back_large:
            text(left, bottom - 13, "Fit on BACK: " + ", ".join(back_large), 7, True)
        if name == "host":
            text(53, 137, "CUT INTERNAL SLOT", 7, True)
            text(53, 132, "Under projected module body.", 6.6)
            text(53, 126, "U4 is the inherited WeMos footprint;", 6.6)
            text(53, 121, "S3 mounting / pinout need checking.", 6.6)
        receipts[name] = {
            "source": str(source.relative_to(ROOT)), "commit": commit,
            "pcb_sha256": sha256(source), "committed_git_blob": blob, **data,
            "page_outline_rect_mm": [left, 297 - bottom - height, width, height],
        }

    text(115, 176, "4  LOLIN S3 Mini Pro", 10, True)
    text(115, 171, "25.4 x 34.3 mm | manufacturer V1.0.0", 8)
    text(115, 108, "Vendor dimension view; NOT a front component plot.", 6.6)
    text(115, 103, "Use actual module or measured TFT / USB / underside blocks.", 6.6)
    text(12, 85, "DRY RUN", 10, True)
    instructions = [
        "Fit real connectors and bulky parts or measured dummy blocks on their correct sides; include underside height.",
        "Attach carrier / S3 below the meter; insert this pair into the power PCI socket OUTSIDE the enclosure.",
        "Tip the complete set into your cut enclosure WITHOUT Nano-Fit cable plugs; connect those only after seating.",
        "Check cover, clips, latches, cable bend / access and removal. Mark contacts; measure and photograph the seated stack.",
        "Card flex is not FR4 validation. Do not force connectors; no electrical, isolation or manufacturing approval is implied.",
    ]
    for index, line in enumerate(instructions):
        text(12, 79 - 5 * index, line, 7.5)
    text(12, 48, "S3 source: wemos.cc/en/latest/s3/s3_mini_pro.html | vendor outline / pad positions, not proxy geometry.", 7)
    pdf.setLineWidth(0.2 * mm)
    pdf.line(15 * mm, 33 * mm, 65 * mm, 33 * mm)
    pdf.line(190 * mm, 20 * mm, 190 * mm, 70 * mm)
    for tick in range(0, 51, 10):
        pdf.line((15 + tick) * mm, 31 * mm, (15 + tick) * mm, 35 * mm)
        pdf.line(188 * mm, (20 + tick) * mm, 192 * mm, (20 + tick) * mm)
    text(15, 24, "50 mm horizontal", 8, True)
    text(144, 17, "50 mm vertical", 8, True)
    pdf.showPage()
    pdf.save()

    vendor = pymupdf.open(args.s3_dimensions)
    if len(vendor) != 1:
        raise ValueError("Expected one manufacturer dimension page")
    paths = vendor[0].get_drawings()
    left_edge = paths[440]["items"][0]
    right_edge = paths[442]["items"][0]
    bottom_edge = paths[447]["items"][0]
    top_edge = paths[449]["items"][0]
    if not all(edge[0] == "l" for edge in (left_edge, right_edge, bottom_edge, top_edge)):
        raise ValueError("Manufacturer drawing structure changed")
    vendor_width = (right_edge[1].x - left_edge[1].x) / mm
    vendor_height = (bottom_edge[1].y - top_edge[1].y) / mm
    if abs(vendor_width - 25.4) > 0.01 or abs(vendor_height - 34.3) > 0.01:
        raise ValueError("Manufacturer drawing is not actual size")
    document = pymupdf.open(sheet)
    destination = pymupdf.Rect(115 * mm, 128 * mm,
                              115 * mm + vendor[0].rect.width,
                              128 * mm + vendor[0].rect.height)
    document[0].show_pdf_page(destination, vendor, 0)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    document.save(args.output, garbage=4, deflate=True)
    receipts["s3"] = {
        "source_url": S3_URL, "source_sha256": sha256(args.s3_dimensions),
        "outline_size_mm": [vendor_width, vendor_height],
        "page_outline_rect_mm": [
            115 + left_edge[1].x / mm, 128 + top_edge[1].y / mm,
            vendor_width, vendor_height,
        ],
        "view": "manufacturer dimension view, not front component plot",
    }
    manifest = {
        "page_size_mm": [210, 297], "page_count": 1, "scale": 1,
        "pdf_sha256": sha256(args.output), "boards": receipts,
        "calibration_rulers_mm": {"horizontal": 50, "vertical": 50},
        "verified_printed_outline_sizes_mm": verify_pdf(args.output, receipts),
    }
    args.output.with_suffix(".json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
