# Modular Desktop Organizer Console (`modular_desktop_organizer_desk`)

3D-printable modular desktop organizer console (**784 × 138 × 98 mm**, White + Vitality Orange `#FF6A1A`) designed in Blender (`model.py`) and verified/sliced for **Bambu Lab H3C / X2D (0.4 mm nozzle)** with **0 supports**, **0 hardware fasteners required**, and **5 build plates**.

![Hero Desktop Render](handoff/hero_desk_render.png)

## Integrated Devices (6-in-1)

| Position | Integrated Device / Function | Key Fit & Geometry |
|---|---|---|
| **M1 Left Lower** | 2×3 Sloped-Front Drawer + Fused Orange Handle | Unified `68.85°` front slope, `0.20 mm` slide fit |
| **M1 Right Bay** | Hagibis Retractable Type-C Cable (`55 × 51 × 25 mm`) | Dedicated orange sloped cartridge with Type-C pull slot |
| **M1 Left Top** | Zokd PGBC01 Apple Watch Charger (`Ø 27.6 × 5.9 mm`) | Flat-printed `watch_dock` (`Ø 28.0 × 5.4 mm` true circle + hidden rear cable channel) |
| **M2–M4 Center Bay** | HP RGB Soundbar (`490 × 78 × 78 mm`) | `502 mm` inner bay, rear stop bar, centered `90 mm` rounded top finger notch for 3 touch buttons |
| **M2 & M4 Top** | `370 × 150 × 35 mm` Mechanical Keyboard | Twin snap-in **`60 mm` wide `20°` tilted cradles** (`kb_stand_l`, `kb_stand_r`); max height **`179.2 mm`** (`+10.8 mm` clear below `190 mm` monitor bottom) |
| **M5 Front & Top** | Blueendless USB 3.2 Triangular Hub (`L = 119 mm`) + LISEN W122 25W Active-Cooled Wireless Charger (`Ø 68 × 16 mm`) | Rear-loaded flush `68.85°` bezel clamped by orange `hub_rear_plate`; W122 deep-recessed `12.5 mm` (`+3.5 mm` camera clearance) with bottom fan vent & hidden rear USB-C channel |

## Bottom-Rear Desk-Gap Cable Routing

All 5 modules include **6 bottom-rear U-shaped cable exits** (`52°` support-free peaked arches on `M1–M4` + full rear-bottom exit on `M5` & `hub_rear_plate`), supporting both straddling a desk cable gap and flat rear routing without unplugging cables when lifting the console.

![Rear View with Bottom-Rear Cable Exits](handoff/overview_rear.png)

## Print & Slice Summary (Bambu Lab H3C / X2D · 0.4 mm Nozzle)

- **Printable Parts**: **20 parts** (5 console modules, 8 interlocking dovetail keys, drawer + fused handle, retractable cable cartridge, hub rear clamping plate, twin `60 mm` keyboard cradles, Apple Watch dock)
- **Plates**: **5 plates** (4 pure single-color plates without wipe tower + 1 dual-color drawer plate)
- **Total Filament**: **`1276.35 g`**
- **Estimated Print Time**: **`27h 37m`** (`1656.8 min`)
- **Clearances & Verification**: All **29** fit checks passed (`0.10 mm` snug dovetails, `0.20 mm` sliding parts), `0` errors, `0` warnings, **0 supports required**

## Key Files

- **Ready-to-Slice 5-Plate 3MF**: [`handoff/modular_desktop_organizer_desk.3mf`](handoff/modular_desktop_organizer_desk.3mf)
- **3-Page Chinese Assembly Guide (PDF)**: [`handoff/Modular_Desk_Console_Assembly_Guide_ZH.pdf`](handoff/Modular_Desk_Console_Assembly_Guide_ZH.pdf)
- **Individual STLs (20 Parts)**: [`handoff/stl/`](handoff/stl/)
- **Interactive 3D Viewer**: [`handoff/view.html`](handoff/view.html)
- **Parametric Blender Source**: [`model.py`](model.py)
- **Guide Render & PDF Build Scripts**: [`guide_assets/render_guide.py`](guide_assets/render_guide.py), [`guide_assets/build_guide_pdf.py`](guide_assets/build_guide_pdf.py)
