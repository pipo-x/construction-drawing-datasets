# What is inside the open CAD files

A survey of every DWG and DXF file among the sources in this catalogue: 3,710 files (1,880 DWG and
1,830 DXF) from 13 sources, read on 12 October 2026.

The question was practical: if you hold the CAD file and not just a PDF, what can you count from it
by name? Objects from block names, lengths and areas from layer names.

The short answer: the method works, but most open CAD files are not plans, so there is little to
count.

## What the files are

| What the file is | Files |
|---|---:|
| Single symbol or part | 2,672 |
| Standard detail | 529 |
| Symbol library (defines symbols, places none) | 185 |
| Plan or layout drawing | 171 |
| Diagram or schematic | 89 |
| Nothing came through the converter | 40 |
| DWG could not be converted | 14 |
| DXF could not be read | 10 |
| **Total** | **3,710** |

Only **260 files are plans or diagrams**.

## Where the plans are

By source, counted from the survey's result file:

| Source | Plans | Diagrams |
|---|---:|---:|
| DoD fuel-system standard designs (WBDG) | 75 | 22 |
| LANL standard details and example drawings | 0 | 44 |
| Former Stag Brewery, Mortlake (London Datastore) | 28 | 0 |
| Autodesk AutoCAD sample files | 23 | 0 |
| Schependomlaan dataset | 17 | 0 |
| FPLAN-POLY | 16 | 0 |
| LibreCAD parts library | 10 | 0 |
| VA Standard Details PG-18-4 | 0 | 9 |
| LANL CAD Standards Manual symbols | 0 | 8 |
| NAVFAC CAD (WBDG) | 1 | 4 |
| CAD-Support-Files block library | 1 | 2 |
| **Total** | **171** | **89** |

The other two sources hold no plan and no diagram. Links and licences for the sources are in the
[README](README.md#cad-sources-dwg-dxf-ifc).

## What the plans hold

- The 260 plans and diagrams place 35,108 symbols. The name rules recognise 8,738 of them as
  objects (a door, a valve, a light fitting). Another 6,614 have a name that matches no rule.
- **Sprinklers:** only 2 files place sprinkler symbols (22 placements). 3 library files define 13
  sprinkler symbols, and 17 files only mention sprinklers in text. This collection holds almost no
  fire-services plans.
- **Where naming fails:** the 17 Schependomlaan MEP drawings put everything on a layer called
  `Standard`, in blocks called `COMPLEXOBJECT_n`. Nothing can be counted from names there. A CAD
  file is only as readable as its drafter's naming.

## How each file was read

1. **Convert** DWG to DXF with libredwg's `dwg2dxf`, in a sandbox with no network and a 180-second
   limit. The files are untrusted downloads. 1,866 of the 1,880 DWG files converted.
2. **Read** with ezdxf in recover mode, with fallbacks recorded per file.
3. **Walk** the drawing, going down into blocks.
   - Every placed block is recorded under its real name. Dynamic-block copies are resolved to the
     block they copy.
   - A block that is itself an object is counted once. What is inside it, such as a door's handle,
     is not counted again.
   - Lengths and areas are summed per layer.
4. **Name rules** map block and layer names to about 50 object types (sprinkler head, smoke
   detector, light fitting, WC, valve, door). The longest match wins. Tags, title blocks and arrows
   are kept out of every count.

**One outside check.** On Autodesk's `blocks_and_tables_-_imperial.dwg`, a direct read with ezdxf
gives 37 named receptacles plus 8 dynamic copies, 45 in all, and the survey says 45. Switches: 14
plus 6 is 20, and the survey says 20.

## Limits

- **40 files read as empty but are not.** libredwg decodes nothing in them. 27 of the 40 are in the
  LANL symbols set (AutoCAD 2000 files are among them). Another converter is the next thing to try.
- **Lengths assume the drawing is at 1:1.** They are in metres only when the file states its units.
- **Hatch areas are approximate.**
- **External references are not attached.** Content held in another file is missing from the count.
- **The rules read names only.** A block called `B12` on layer `0` is never guessed.

## What this does not check

- **"What the file is" is a rule's verdict, not a hand label.** Nobody checked the 3,710 verdicts
  one by one. One known miss: FPLAN-POLY holds 42 plans, and the survey called 16 of its files
  plans.
- **The counts were checked against a direct read on one file only** (the two counts above).
- **The survey code is not in this repository.** These are findings, not a tool you can rerun here.
- **It describes this collection**, 13 sources found in two days, not CAD files on the web at large.
