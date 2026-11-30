# EV Battery Module — Thermal Design & Validation

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-1.24+-013243?logo=numpy&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-3.7+-11557C)
![ANSYS](https://img.shields.io/badge/ANSYS-2026_R1-FFB71B?logo=ansys&logoColor=black)
![Fusion 360](https://img.shields.io/badge/Fusion_360-CAD-E8601C)
![License](https://img.shields.io/badge/license-MIT-green)

A full thermal design workflow for a 15-cell Li-ion battery module, starting from first principles in Python and ending with finite element validation in ANSYS.

---

## Results at a glance

| Metric | Value | Limit | Status |
|--------|-------|--------|--------|
| Peak temperature (ANSYS FEA) | 42.2 °C | < 45 °C design target (60 °C hard limit) | ✅ PASS |
| Temperature gradient (ΔT) | 1.4 °C | < 5 °C | ✅ PASS |
| Max surface heat flux | 8054 W/m² | — | — |
| Python prediction (lumped, 6 cooled faces) | 38.3 °C | — | ✅ PASS |
| Python prediction (lumped, same 5 faces as FEA) | 41.3 °C | — | ✅ PASS |
| Model agreement | 10 % → 2 % once boundary conditions match | ≤ ±15 % | ✅ |

---

## Project overview

The module houses 15 × 21700 cylindrical Li-ion cells in a 3 × 5 grid inside an Aluminium 6061-T6 enclosure. At a 2C discharge rate each cell dissipates 2 W (I²R), giving a total heat load of 30 W. The project answers one question: what is the least cooling hardware that keeps every cell below a 45 °C design target (chosen for cell life; 60 °C is the hard limit)?

The workflow has four phases:

1. **Python thermal analysis**: analytical sizing, cooling strategy selection, transient response
2. **ISO engineering drawing**: three orthographic views with full dimensioning
3. **Fusion 360 CAD**: parametric housing with 15 cylindrical cell pockets
4. **ANSYS Steady-State Thermal FEA**: 3D validation with boundary conditions

---

## Module specifications

| Parameter | Value |
|-----------|-------|
| Cell format | 21700 Li-ion (cylindrical) |
| Arrangement | 3 × 5 grid (15 cells) |
| Housing material | Aluminium 6061-T6 |
| Module dimensions | 71 × 117 × 76 mm |
| Cell diameter / height | 21 mm / 70 mm |
| Pitch (centre to centre) | 23 mm |
| Pocket depth | 73 mm (3 mm floor) |
| Outer wall / web between pockets | 2 mm |
| Thermal conductivity (k) | 160 W/mK |

---

## Thermal analysis (Python)

### Heat generation

```
Q_cell = I² × R = 10² × 0.020 = 2 W per cell
Q_total = 15 × 2 = 30 W
```

### Required convection coefficient

```
h_required = Q / (A_eff × ΔT_max)
           = 30 / (0.04519 m² × 20 °C)
           = 33.2 W/m²K
```

### Cooling strategy comparison

| Cooling Method | h (W/m²K) | T_max (°C) | Status |
|----------------|-----------|------------|--------|
| Natural convection | 10 | 91.4 | ❌ FAIL |
| **Forced air (selected)** | **50** | **38.3** | **✅ PASS** |
| Liquid cooling | 500 | 26.3 | ✅ PASS |

Forced air at h = 50 W/m²K gives a 6.7 °C margin to the 45 °C design target in the lumped model (2.8 °C in the FEA).

### Biot number check

```
Bi = h × L_c / k = 50 × (0.021/6) / 160 = 0.0011
```

Bi << 0.1, so the lumped capacitance model is valid.

### Thermal time constants

| Scenario | τ (min) |
|----------|---------|
| Natural convection | 62.7 |
| Forced air | 12.5 |
| Liquid cooling | 1.3 |

---

## CAD model (Fusion 360)

Housing built as a parametric solid body with 15 cylindrical cell pockets.

**Workflow:**
1. Extrude solid box, 71 × 117 × 76 mm
2. Sketch 15 circles (Ø21 mm) on top face: 3 × 5 grid at 23 mm pitch, first centre at 12.5 mm from each outer wall
3. Extrude Cut 73 mm deep, leaving a 3 mm structural floor
4. No shell operation needed. The 2 mm outer wall and the 2 mm webs between pockets come from the 23 mm pitch and 12.5 mm edge distance

---

## ANSYS FEA setup

| Setting | Value |
|---------|-------|
| Analysis type | Steady-State Thermal |
| Solver | ANSYS 2026 R1 |
| Material | Aluminium Alloy NL (k = 160 W/mK, ρ = 2700 kg/m³, Cp = 875 J/kgK) |
| Heat Flow BC | 30 W total, applied to 15 pocket cylindrical surfaces |
| Convection BC | h = 50 W/m²K on 5 outer faces (top face open) |
| Mesh type | Tetrahedral |

### FEA results

```
T_max  =  42.2 °C  (centre column cells, hottest)
T_min  =  40.8 °C  (corner cells, cooled from two sides)
ΔT     =   1.4 °C  ← well within 5 °C limit
```

Max heat flux 8054 W/m² appears at the base of the centre column pockets, where the conduction path to a cooled face is longest.

---

## Design review (revision B, in progress)

Checking the design after the FEA turned up three things to change:

1. **Required cooling was under-estimated.** With the open top face, the honest requirement is h ≥ 41 W/m²K, not 33. The fan (h = 50) still passes, with 2.8 °C margin in the FEA.
2. **No assembly clearance.** The pockets are Ø21.0 mm, the same as the nominal cell. Worst-case radial stack with cell +0.10, pocket ±0.05 and position 0.05 mm gives −0.125 mm (interference). A Ø21.4 mm pocket gives +0.075 mm worst case; webs drop from 2.0 to 1.6 mm. See `tolerance_stack.py`.
3. **The clearance is an air gap.** Next step: fill it with thermally conductive potting, model it as a contact resistance, and re-run the FEA with the 1.6 mm webs.

---

## Repository structure

```
ev-battery-module/
├── battery_thermal.py             # Main Python analysis (172 lines)
├── tolerance_stack.py             # Cell-to-pocket clearance stack-up (revision B)
├── EBM_Engineering_Drawing.svg    # ISO 2D drawing — vector format
├── EBM_Engineering_Drawing.html   # ISO 2D drawing — web embed
├── Code_Explained_EBM_Thermal.pdf # 16-page code walkthrough
├── EBM_Portfolio_Report.pdf       # Portfolio summary (this project)
└── README.md
```

---

## Running the Python analysis

**Requirements:**

```bash
pip install numpy matplotlib
```

**Run:**

```bash
python battery_thermal.py
```

The script outputs:

- Required convection coefficient (h_req)
- Temperature for three cooling strategies
- Biot number validation
- Thermal time constants (τ) for each strategy
- Matplotlib plots: cooling comparison bar chart, transient response curves

---

## Engineering decisions

**Why forced air and not liquid cooling?**
Liquid cooling gets down to 26.3 °C but adds a pump, cold plate, coolant and seals for a 30 W load. Forced air at 38.3 °C meets the 45 °C design target with one fan, so it is the simpler choice for a module running at 2C.

**Why Al 6061-T6?**
High thermal conductivity (160 W/mK), good machinability for the pocket features, and enough strength for automotive vibration loads. The 2 mm walls and webs and the 3 mm floor are machinable from billet.

**Python vs ANSYS: where did the 10 % gap come from?**
The Python model cooled all 6 faces (A = 0.0452 m²); the FEA left the top face open (A = 0.0369 m²). With the same 5 faces the lumped model gives 25 + 30/(50 × 0.0369) = 41.3 °C, 2 % from the FEA. The rest is the 1.4 °C conduction spread inside the block, which a single lumped temperature cannot show. Matching boundary conditions first would have caught this earlier.

---

## Skills demonstrated

- Heat transfer theory: Newton's Law of Cooling, Joule heating, Biot number, lumped capacitance
- Python: numerical modelling, NumPy, Matplotlib, structured output
- CAD: Fusion 360 parametric design, Extrude Cut operations, tolerancing for real assembly
- FEA: ANSYS Steady-State Thermal, mesh generation, boundary condition setup, result interpretation
- Engineering drawing: ISO orthographic projection across three views, GD&T callouts

---

## Author

**Bapu Manu**
M.Eng. Student · SRH Berlin
bapumanu14@gmail.com

---

*Part of an EV/automotive engineering portfolio targeting graduate and junior roles in battery systems, thermal management, and structural simulation.*
