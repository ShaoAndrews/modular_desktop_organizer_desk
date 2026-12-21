# Modular Desktop Organizer Console V2 (`modular_desktop_organizer_desk`)

3D-printable modular desktop organizer console (**800 × 138 × 102.5 mm**, White + Vitality Orange `#FF6A1A`) designed in Blender (`model.py`) and verified/sliced for **Bambu Lab H3C / X2D (0.4 mm nozzle)** with **0 supports**, **5 build plates**, and **100% industrial M3 countersunk screw + hexagonal anti-rotation nut pocket fastening** (zero glue, completely flush exterior, zero keyboard sag).

![Hero Desktop Render](handoff/hero_desk_render.png)

## What's New in V2 (Industrial M3 Fastener & Anti-Sag Rebuild)

- **100% Flush M3 Countersunk Screw + Hex Nut Fastening**: Replaces glue & loose dovetail keys with `90°` countersunk holes (`Ø 6.2–6.4 mm`, sub-flush) and `AF 5.70 mm` hexagonal anti-rotation nut pockets across all seams, rear plates, cradles, pillars, and docks.
- **Slope-Aligned Hagibis Retractable Cartridge (`retractable_case`)**: Internal cavity tilted `21.15°` parallel to the `68.85°` front slope — eliminates corner dead space and sits the Type-C plug flush at the front exit; rear-bolted to `mod_1_left` via `2× M3×12`.
- **True-Flush Blueendless Triangular Hub (`mod_5_hub` + `hub_rear_plate`)**: Re-contoured `3.5 mm` front window seats the silver aluminum port face flush at `n = 0.0 mm`; rear clamping plate bolts solidly via `4× M3×14` + `bridge_back_4`.
- **Four-Legged Zero-Sag Keyboard Support (`kb_stand_l/r` + `front_pillar_l/r`)**:
  - Twin `60 mm` wide `19°` keyboard cradles bolted to `M2/M4` top plates (`4× M3×14`), max height **`180.9 mm`** (`+9.1 mm` clear below `190 mm` monitor bottom);
  - **Twin removable M3 front load pillars** (`front_pillar_l/r`, installed after sliding the HP soundbar in, bolted top & bottom via `4× M3×18`) + **twin hidden rear load pillars** + **`8 mm` solid outer end walls** eliminate any front overhang sag or long-term PLA creep.
- **68.85° Sloped-Flush Bottom Bridges (`bridge_bot_1..4`)**: Front edges beveled strictly at `68.85°` to sit 100% flush with the main sloped bezel.
- **M3-Bolted Anti-Pull Apple Watch Dock (`watch_dock`)**: Locked to `mod_1_left` with `2× M3×12` flush countersunk screws, plus 3 micro-interference circular grip ribs (`Ø 27.40 mm` inscribed) and a `3.3 mm` rear strain-relief cable pinch so one-handed watch removal never lifts the charger.

## Integrated Devices (6-in-1)

| Position | Integrated Device / Function | Key Fit & Geometry |
|---|---|---|
| **M1 Left Lower** | 2×3 Sloped-Front Drawer + Fused Orange Handle | Unified `68.85°` front slope, `0.20 mm` slide fit |
| **M1 Right Bay** | Hagibis Retractable Type-C Cable (`55 × 51 × 25 mm`) | Slope-aligned orange cartridge (`21.15°`), rear-bolted with `2× M3×12` |
| **M1 Left Top** | Zokd PGBC01 Apple Watch Charger (`Ø 27.6 × 5.9 mm`) | M3-bolted `watch_dock` (`2× M3×12`), 3 grip ribs + `3.3 mm` cable pinch, `0.5 mm` proud charging face |
| **M2–M4 Center Bay** | HP RGB Soundbar (`500 × 80 × 80 mm`) | `502 mm` inner bay, rear stop bar (`y = 118 mm`), centered `90 mm` rounded top finger notch |
| **M2 & M4 Top** | `370 × 150 × 35 mm` Mechanical Keyboard | Twin bolted `60 mm` `19°` cradles (`4× M3×14`) + twin removable front load pillars (`4× M3×18`) + twin hidden rear pillars |
| **M5 Front & Top** | Blueendless USB 3.2 Triangular Hub (`L = 119 mm`) + LISEN W122 25W Wireless Charger (`Ø 68 × 16 mm`) | True-flush `68.85°` bezel clamped by M3-bolted `hub_rear_plate` (`4× M3×14`); W122 deep-recessed with bottom cooling vent & rear USB-C channel |

## M3 Hardware BOM

| Application | Flat-Head Countersunk Screw | Qty | M3 Hex Nuts |
|---|---|---:|---:|
| 4× Back Locking Bridges (`bridge_back_1..4`) | `M3×12` | 16 | 16 |
| 4× Sloped-Flush Bottom Bridges (`bridge_bot_1..4`) | `M3×12` | 8 | 8 |
| Sloped Retractable Cable Cartridge (`retractable_case`) | `M3×12` | 2 | 2 |
| Apple Watch Dock (`watch_dock`) | `M3×12` | 2 | 2 |
| Hub Rear Clamping Plate (`hub_rear_plate`) | `M3×14` | 4 | 4 |
| Twin `19°` Keyboard Cradles (`kb_stand_l/r`) | `M3×14` | 4 | 4 |
| Twin Removable Front Load Pillars (`front_pillar_l/r`) | `M3×18` | 4 | 4 |
| **Total** | **`M3×12` ×28 · `M3×14` ×8 · `M3×18` ×4** | **40** | **40** |

## Rear View & Bottom-Rear Desk-Gap Cable Routing

All 5 modules include **6 bottom-rear U-shaped cable exits** (`52°` support-free peaked arches on `M1–M4` + full rear-bottom exit on `M5` & `hub_rear_plate`), allowing cables to drop straight into a desk cable gap without unplugging when lifting the console.

![Rear View with M3 Locking Bridges and Cable Exits](handoff/overview_rear.png)

## Print & Slice Summary (Bambu Lab H3C / X2D · 0.4 mm Nozzle)

- **Printable Parts**: **22 parts** (5 console modules, 8 M3 countersunk locking bridges, drawer + fused handle, sloped retractable cable cartridge, bolted hub rear plate, twin `60 mm` keyboard cradles, twin removable front load pillars, bolted Apple Watch dock)
- **Plates**: **5 plates** (4 pure single-color plates without wipe tower + 1 dual-color drawer plate)
- **Total Filament**: **`1541.21 g`**
- **Estimated Print Time**: **`33h 11m`** (`1991.0 min`)
- **Clearances & Verification**: All fit checks passed (`0.20 mm` slide fits), **`0` errors, `0` warnings, `0` supports required**

## Key Files

- **Ready-to-Slice 5-Plate 3MF**: [`handoff/modular_desktop_organizer_desk.3mf`](handoff/modular_desktop_organizer_desk.3mf)
- **Step-by-Step Assembly Video (MP4)**: [`handoff/assembly_video.mp4`](handoff/assembly_video.mp4)
- **3-Page Chinese Assembly Guide (PDF)**: [`handoff/Modular_Desk_Console_Assembly_Guide_ZH.pdf`](handoff/Modular_Desk_Console_Assembly_Guide_ZH.pdf)
- **Individual STLs (22 Parts)**: [`handoff/stl/`](handoff/stl/)
- **Interactive 3D Viewer**: [`handoff/view.html`](handoff/view.html)
- **Parametric Blender Source**: [`model.py`](model.py)
- **Guide, Render, Video & PDF Scripts**: [`guide_assets/render_guide.py`](guide_assets/render_guide.py), [`guide_assets/render_assembly_video.py`](guide_assets/render_assembly_video.py), [`guide_assets/build_guide_pdf.py`](guide_assets/build_guide_pdf.py)
