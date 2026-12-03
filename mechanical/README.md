# Canonical v2.0 assembly

`assembly.json` records tool-neutral dimensions, transforms and assumptions.
The active pipeline contains no alternate PCB candidates. Power and carrier
come from the exact committed submodule revisions; the metering repository
remains pinned at `9230d0efbb124c0492c8161200cb30ad9d554fdd`.

The shortened power board uses four R1 mm corners; the carrier uses four
R2 mm corners and retains all four sides of its isolation slot. Connector
datums and electrical routing are preserved. The power R2 trial was rejected
because it reduced the IN2- copper-to-edge clearance.

## What the animation establishes

The carrier attaches from below to the unchanged metering riser; the combined
pair then enters the power-board PCI socket. The complete set is rotated and
inserted from the rear without its Nano-Fit plugs, which are attached only
after seating. Base, clip, guards and cover are removed during insertion.
The separate seated image restores those enclosure pieces illustratively.
Mating trajectories are explanatory, not verified connector engagement paths.

The controller is an installed LOLIN S3 Mini Pro module with integrated TFT,
not a redesigned fourth PCB. Its 25.4 x 34.3 mm outline is represented by
bounding geometry. PCB thickness, display/USB height, underside parts and
the 2.5 mm seated header gap need measurement. Two exported 6.6 mm socket
bodies are replaced **only in the visualization** by shorter proxies.
The inherited carrier pinout has not been qualified for S3 electrical use.
Following the user's physical observation, the carrier and module are
shifted together 4.5 mm left and 7.075 mm down from the earlier provisional
assembly. With the assumed 2.5 mm short-header gap and 2 mm TFT proxy, the
TFT top is flush with the metering PCB top and the module lies to its left.
These dimensions are an illustrative starting datum, not measurements;
the taller USB proxy may project above the meter. No PCB is modified.
Meter and carrier datums, connector seating and the assumed short-header
gap still require physical measurement. The fit-test connector pair selected
below has a manufacturer-stated **3.94 mm** nominal board gap, not 2.5 mm;
it has not been incorporated into these renders or collision checks.
Molex specifies 3.95 mm mated height for the 53290/52418 family, but the
connector pair mounts perpendicular boards; do not subtract that dimension
from the assembly's vertical height without a verified mating drawing and
PCB reference planes.
Carrier J1's schematic/STEP specify **53290-1080** while its footprint is
named for **53253-1070** (Micro-Latch); the meter uses **52418-1010**.
The 53290 drawing identifies the 52418 series as its mate, but the footprint,
model offsets, installed parts and pin engagement have not been reconciled.
This mismatch prevents treating the rendered connector seat as authoritative.
[53290 drawing](https://docs.rs-online.com/9e1e/0900766b80f757d7.pdf)

The prior higher datum allowed the carrier and meter PCB solids to overlap.
The lower-left model eliminates that modeled PCB-to-PCB intersection. The
two inherited connector solids still intersect slightly; some may represent
intended mating contacts, but model offsets and the actual mating parts are
unverified. Do not treat this geometry as a connector fit approval.

At the 20-degree / -28 mm sample with -3 degrees of riser allowance, the
earlier carrier/body overlap was 1.952 mm^3; the adjusted carrier has no
overlap at that sample. The unchanged metering PCB still overlaps the
uncut body by 0.041 mm^3, and later poses have additional contacts. This is
not a collision-free insertion or a comparison against the actual cut enclosure.

The meter/carrier/module group is allowed up to 3 degrees of rigid rotation
about the riser datum. At a 31 mm lever arm this corresponds to approximately
1.62 mm lateral travel. This is not a strain, solder-joint, socket-retention
or fatigue model. The illustrated allowance returns to zero at the nominal seat.

**The animation is not a clear-path result.** It continues after the first
sampled intersection so the complete nominal motion can be understood.
Red geometry denotes computed BRep overlap with the uncut enclosure body;
yellow rings locate contacts. Volumes are sums across groups, not a Boolean
union or a clearance-distance measurement. Samples are not a continuous sweep.
The user reports a fitting enclosure with bottom cuts; no guessed cuts have
been subtracted from the vendor CAD.

`fit-report.json` records every sampled pose, first contact, per-group overlap,
source commits/PCB hashes, vendor-model hashes and legacy meter model aliases.
Enclosure checks are skipped during the outside `carrier` and `meter`
mating phases; their zero overlap values are placeholders, not clearance tests.
`publication-manifest.json` records checksums, media sizes, timing and successful
decoding of every GIF/MP4 frame.

## Reproduce on Windows

Requirements: KiCad 10 with its standard STEP library, FreeCAD Python with
`Part`/`Mesh`, Blender, normal Python with Pillow, and FFmpeg. Tools are not
downloaded automatically. Keep generated geometry outside the repository.

Obtain the enclosure STEP from the manufacturer link in `assembly.json` and
the supplied Molex `1053081208` receptacle STEP. The pipeline requires their
reviewed SHA-256 hashes and does not redistribute either vendor asset.
Do not silently substitute a different vendor file.

Initialize the pinned submodules. If intentionally changing their revisions,
validate/commit the board repositories and stage the corresponding parent
gitlinks before exporting. The exporter rejects uncommitted PCB changes or
an unexpected metering revision and runs fresh ERC/DRC/parity checks on the
two updated canonical projects.

```powershell
git submodule update --init --recursive
$cache = "$env:TEMP\din-v2-assembly"
$frames = "$env:TEMP\din-v2-frames"
& 'C:\Program Files\FreeCAD 0.19\bin\python.exe' -B .\mechanical\build_assembly.py `
  --cache $cache --enclosure-step 'C:\CAD\hbdmb4770.step' `
  --molex-step 'C:\CAD\1053081208-user.stp'
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b --threads 4 `
  --python .\mechanical\render_assembly.py -- --cache $cache --output $frames
python -B .\mechanical\publish_assembly.py --cache $cache --frames $frames `
  --ffmpeg 'C:\Tools\ffmpeg.exe'
```

Only the old metering board's model references are rebased in a cache copy:
legacy SSOP, 0402/0603 passives and crystal models use current KiCad package
equivalents. Its local Molex model is resolved from the unchanged submodule.
PCB geometry, footprints, electrical files and submodule pin are not edited.
Package equivalents are visual proxies, not verified manufacturer models.

## Actual-size cardboard template

[`renders/pcb-fit-templates-1to1.pdf`](renders/pcb-fit-templates-1to1.pdf) is one
A4 portrait page with four actual-size board drawings. The three canonical
KiCad PCBs are plotted as vector outlines, fabrication/silkscreen markings,
pad/drill positions and courtyards. Blue back-side geometry is projected
through the board, not a separate mirrored underside template. Fit power J4
and meter J5 on their recorded back sides. U4 is the carrier's inherited
WeMos module footprint; this does not qualify the S3 pinout or seating.
The S3 drawing comes from the
[manufacturer V1.0.0 dimensions](https://www.wemos.cc/en/latest/_static/files/dim_s3_mini_pro_v1.0.0.pdf),
including its stepped outline and mounting holes. It is a dimension view,
not a front component-placement plot: use the actual S3 module or measured
TFT, USB and underside blocks.

The generator upgrades the legacy meter format only in a cache copy.
Stale dimension annotations and zero-length Edge.Cuts marks are excluded
from plotting copies; canonical boards and submodule revisions are untouched.
[`renders/pcb-fit-templates-1to1.json`](renders/pcb-fit-templates-1to1.json)
records source commits/hashes and dimensions measured from the final PDF's
vector paths. Page count, A4 size, all four outlines and both ruler lengths
are checked automatically; printer calibration still needs physical measurement.

Print **Actual size / 100%**, disabling fitting, shrinking and borderless
enlargement. Check the horizontal AND vertical 50 mm rulers with a vernier
before cutting the centre of the bold outlines and the internal carrier slot.
Do not cut component bodies or courtyards. Bond the sheet to 1.4/1.6 mm card
and measure the completed paper/glue/card laminate, not just the bare card.
Attach real connectors and large components or measured dummy blocks on the
correct sides, including underside projections, seated gaps and cable bends.
Follow the assembly sequence printed on the sheet, adding Nano-Fit cable plugs
only after enclosure insertion. Record contacts, stack height, actual enclosure
cuts and connector seats with measurements and photographs.

This is an **unpowered geometry trial**. Do not force connectors. Cardboard
flexibility cannot validate the assumed FR4/riser give, socket retention,
electrical pin compatibility, isolation or product safety.

Reproduce with normal Python, KiCad 10 and an externally downloaded copy of
the manufacturer dimension PDF. Python packages: `reportlab>=4,<5`, `svglib`
and `pymupdf`. Dependencies are not installed or downloaded by the script.

```powershell
python -B .\mechanical\print_fit_templates.py `
  --cache "$env:TEMP\din-cardboard-templates" `
  --s3-dimensions 'C:\CAD\dim_s3_mini_pro_v1.0.0.pdf'
```

## Fit-test parts and DigiKey import

The equivalent [Mouser import list](fit-test-mouser.csv) is described
[below](#mouser-import); use one list or the other, not both as separate
complete orders.

[`fit-test-digikey.csv`](fit-test-digikey.csv) is a **one-set**, unpowered
mechanical-test shopping list, not a production BOM. In
[DigiKey My Lists](https://www.digikey.com/en/mylists/), upload the CSV and map
`DigiKey Part Number` and `Quantity` if prompted. Review matches, packaging,
lead times, price, region and quantities before adding to a cart. Multiply
quantities for additional independent sets; the 20 Nano-Fit contacts provide
16 positions plus four spares. **The riser-to-isolator connector quantities
are one each required for the mockup, not DigiKey's minimum order quantities:**
the selected Marketplace offers require 100 and 150 respectively. An import
may reject or increase those quantities. Review those lines before checkout;
the one-piece Mouser alternatives below avoid the checked DigiKey minimums.
Prices and stock can change. No order has been
placed. In the 2026-12-03 DigiKey API check, the specified J1 header and F1
fuse were out of stock; check backorders and lead times before checkout.
The low-profile Mill-Max socket and header had 73 and 79 pieces respectively
in stock, with a one-piece minimum. Other listed main-file parts had stock at
the time checked.

| Qty | Board / purpose | Manufacturer part | DigiKey number |
|---:|---|---|---|
| 2 | Power J3/J5: 8-position right-angle Nano-Fit PCB headers | Molex `1053141108` | [WM16909-ND](https://www.digikey.com/en/products/detail/molex/1053141108/7693190) |
| 2 | J3/J5 cable-side 8-position housings, for insertion after seating | Molex `1053081208` | [WM14964-ND](https://www.digikey.com/en/products/detail/molex/1053081208/6131606) |
| 20 | Nano-Fit tin crimp sockets, 20-22 AWG | Molex `1053002100` | [WM16864CT-ND](https://www.digikey.com/en/products/detail/molex/1053002100/7693143) |
| 1 | Power J4: PCIe x1 36-position socket; fit on the **back** | Amphenol `10018784-10210TLF` | [609-2029-ND](https://www.digikey.com/en/products/detail/amphenol-cs-fci/10018784-10210TLF/1002344) |
| 1 | Power J1: six-position right-angle terminal header | Phoenix `1759059` | [277-1099-ND](https://www.digikey.com/en/products/detail/phoenix-contact/1759059/260467) |
| 1 | Mating six-position terminal plug | Phoenix `1757051` | [277-1015-ND](https://www.digikey.com/en/products/detail/phoenix-contact/1757051/260383) |
| 1 | Power J2: two-position JST SR/SH battery header | JST `BM02B-SRSS-TB` | [455-1788-1-ND](https://www.digikey.com/en/products/detail/jst-sales-america-inc/BM02B-SRSS-TB/926694) |
| 1 | J2 mating housing | JST `SHR-02V-S-B` | [455-1377-ND](https://www.digikey.com/en/products/detail/jst-sales-america-inc/SHR-02V-S-B/759866) |
| 1 | JST SH pre-crimped 6-inch socket-to-socket wire; cut in half for two mock leads | JST `ASSHSSH28K152` | [455-3076-ND](https://www.digikey.com/en/products/detail/jst-sales-america-inc/ASSHSSH28K152/6009452) |
| 1 | Power U5: isolated DC/DC module, bulky-part fit | RECOM `ROE-0505S` | [945-1655-5-ND](https://www.digikey.com/en/products/detail/recom-power/ROE-0505S/3461632) |
| 1 | Power F1: radial resettable fuse, bulky-part fit | Bel Fuse `0ZRE0012FF1C` | [5923-0ZRE0012FF1C-ND](https://www.digikey.com/en/products/detail/bel-fuse-inc/0ZRE0012FF1C/1560205) |
| 1 needed | Meter riser J5: 10-position right-angle receptacle, fit on the **back** | Molex `0524181010` | [2266-524181010-23-ND](https://www.digikey.com/en/products/detail/molex/0524181010/481106) (Marketplace minimum 100) |
| 1 needed | Isolator/carrier J1: mating 10-position vertical header; footprint review required | Molex `0532901080` | [2266-532901080-23-ND](https://www.digikey.com/en/products/detail/molex/0532901080/917592) (Marketplace minimum 150) |
| 2 | Carrier U4: experimental low-profile 1x8 socket, one per row | Mill-Max `315-47-108-41-004000` | [ED10364-ND](https://www.digikey.com/en/products/detail/mill-max-manufacturing-corp/315-47-108-41-004000/8575757) |
| 2 | S3 interface: mating low-profile 1x8 round-pin header | Mill-Max `335-10-108-00-160000` | [ED10376-ND](https://www.digikey.com/en/products/detail/mill-max-manufacturing-corp/335-10-108-00-160000/7746843) |

Molex identifies `1053081208` as a mate of `1053141108`; the
[manufacturer product information](https://www.molex.com/zh-cn/products/part-detail/1053141108)
also specifies the header for a 1.6 mm board. These tin contacts are for
20-22 AWG wire; actual wire diameter and bend radius must match the eventual
cable. Molex identifies hand tool `638275600` for specified wire types. The
housing alone is sufficient to check unlaced plug envelope and latch access;
use representative wires when checking cable clearance. JST pre-crimped lead
is a fit-test aid, not a validated battery cable or polarity.

**Riser-to-isolator connector:** The main CSV now includes both 2 mm pitch,
10-position parts: the meter J5 right-angle receptacle `0524181010` and
the isolator/carrier J1 vertical header `0532901080`. The
[53290 manufacturer drawing](https://docs.rs-online.com/9e1e/0900766b80f757d7.pdf)
identifies 52418 as its mate. They connect perpendicular boards; their
3.95 mm mated-height specification is not a vertical assembly height.

On the 2026-12-03 check the DigiKey Marketplace minimums were 100 receptacles
and 150 headers. For a single pair, Mouser listed
[538-52418-1010](https://www.mouser.com/ProductDetail/Molex/52418-1010?qs=nDwhpid8gJZv7jcQaDLS%2Fw%3D%3D)
and [538-53290-1080](https://www.mouser.com/ProductDetail/Molex/53290-1080?qs=9BfFgGvh7CfGA4%2FeN%252Bow9g%3D%3D),
both with a one-piece minimum and stock at the time checked. Verify the
current region, availability and checkout quantities. The legacy
[`fit-test-digikey-board-mate-review.csv`](fit-test-digikey-board-mate-review.csv)
contains the **same two lines**; do not import both files as separate orders.

Carrier J1's footprint is named for the different `53253-1070` series even
though its schematic/model call for `53290-1080`. Compare the purchased
parts with the printed pads and measured mating seat; footprint, model
offsets and installed connector engagement remain unverified.

**S3 low-profile pair:** The [Mill-Max 315/335 family mating
specification](https://www.mill-max.com/products/new/super-low-profile-interconnect-sockets)
gives a **3.94 mm nominal PCB-to-PCB gap**, not the render's assumed 2.5 mm.
That is 1.44 mm more than the proxy, so the existing render does not prove
fit with these parts. This is not a verified halving of the previous mated
stack: the old Samtec pair's seated gap was not measured. The 315 socket's
overall above-board height is 2.11 mm versus 5.08 mm for the old CES socket,
and the 335 header's insulator is 1.27 mm versus 2.54 mm for the old TSW.
The socket's 2.11 mm height includes projecting metal, not just plastic.

The [315 family drawing](https://www.mill-max.com/sites/default/files/external/catalog/2018-03/045.2M.pdf)
includes the selected `-47` plating: gold-flash internal contacts and tin
shell; the 335 header has gold-plated mating pins. These are **a matched
pair**, not interchangeable with the Samtec square pins: the socket accepts
0.38-0.56 mm round leads and the matching header has 0.457 mm round pins.
The [header drawing](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8900/335-10-108-00-160000.pdf)
shows a 3.18 mm mating pin, 2.64 mm solder tail and 0.559 mm mounting hole.
The socket drawing shows a 0.74 mm diameter, 2.08 mm long solder tail.
Use two parallel 1x8 strips at the carrier U4 row spacing of 22.86 mm.

This selection is for the unpowered cardboard experiment only. The socket
family is specified for boards up to 1.57 mm thick, while the carrier PCB
is nominally 1.60 mm. Its U4 drills are 1.016 mm, larger than the socket
tail; the header's recommended hole is 0.559 mm and the S3 hole dimensions
and underside clearance have not been verified. Measure the physical parts,
board holes, seating and laminate thickness; do not assume production solder
joint or footprint compatibility. Do not mix the 315 socket with the TSW
0.635 mm square pins, trim pins to force fit, or infer electrical pin
compatibility. The carrier schematic still specifies the original Samtec
socket; a production change requires a footprint, thickness, solderability,
pinout, plating-life and 3D-fit review.

The power J1 schematic calls for `1759059`, while the footprint identifies a
different Phoenix series; check the header body, pitch, orientation, pins
and footprint against the physical part.

### Mouser import

[`fit-test-mouser.csv`](fit-test-mouser.csv) contains the same 15 items and
one-set quantities as the DigiKey list, using Mouser part numbers. In
[Mouser FORTE](https://au.mouser.com/en/help/tools/how-to-create-a-new-bom),
upload the CSV and map `Mouser Part Number` and `Quantity` to the appropriate
fields; review the returned manufacturer part, packaging, price and quantity
before ordering. No order has been placed.

The Nano-Fit contacts use **538-105300-2100-LP**, the loose-piece offer with
a checked minimum of one, so the list requests 20 rather than a 15,000-piece
reel or 100-piece cut strip. The two riser connectors are **538-52418-1010**
and **538-53290-1080**, each with a checked minimum of one. In Mouser API
checks on 2026-12-02 and 2026-12-03, the JST board header
**306-BM02BSRSSTBLFSNP** and pre-crimped lead **306-ASSHSSH28K152** showed
zero stock; check current local availability, packaging and lead times, or
source those exact parts elsewhere. The API results may be cached, and
stock and terms change by region and over time. Do not silently substitute
an unverified connector. All mechanical and electrical cautions above apply
equally to this list.

**Not included in the distributor CSVs:** one actual
[LOLIN S3 Mini Pro](https://www.wemos.cc/en/latest/s3/s3_mini_pro.html)
with integrated TFT (obtain separately or use a measured dummy); one Hi-Link
`HLK-PM01` for power U4 (obtain separately, or make an accurately measured
dummy; manufacturer nominal envelope **34.8 x 20.5 x 15 mm**); representative
wires, glue, card, and tools. Do not substitute a different converter and
assume its mechanical fit. Use the existing modified enclosure, or separately
order [Bud DMB-4770](https://www.digikey.com/en/products/detail/bud-industries/DMB-4770/2499326)
and [DMB-4770-CC clear cover](https://www.digikey.com/en/products/detail/bud-industries/DMB-4770-CC/2486209).
The current three PCBs use Nano-Fit rather than board-mounted stereo jacks;
if testing the external stereo adapter leads, source and measure those
separately. Do not connect real CTs, a battery, or mains to this mockup.

## Remaining physical and safety gates

Measure the actual enclosure cuts, socket seating, S3 underside clearances
and assembled stack height with a vernier. Verify Nano-Fit receptacle
engagement, J1 part/model identity and wire bending/retention. The power
board's manually soldered insulated sense link also needs physical validation.
Keep all CT burden branches permanent while servicing sense connections.

Configured ERC/DRC/parity passes are electrical-CAD checks, **not** isolation,
SELV, mains safety, mechanical fit or manufacturing approval. The existing
power circuit must not be treated as an approved SELV design.

## Fit-improvement priorities

1. Measure the PCI depth, carrier connector seat, short-header gap and actual
   cut enclosure. Re-model the seated stack before changing a PCB.
2. Examine carrier edges near the first contact and trim only after checking
   copper-to-edge, connector support, isolation slot and creepage.
3. If power-board space is the remaining constraint, investigate 0402 burden
   packages as an optimization, not a direct height fix. Each 2.4 ohm burden
   dissipates about 6 mW at 50 mA RMS; verify overload, pulse rating,
   derating, precision and solderability before changing the current 0603
   parts or rerouting. Keep every CT burden permanently connected.
4. Consider connector placement or a measured enclosure cut only after
   checking the plug mating direction, cable bend and retention. Keep the
   present Nano-Fit system where practical.
