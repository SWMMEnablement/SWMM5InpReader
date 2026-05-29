# SWMM5InpReader

A lightweight **Streamlit** app that reads an **SWMM5 `.INP` file** and lets you inspect **one column at a time** for selected INP sections — a quick, focused way to sanity-check subcatchments, conduits, junctions, and other section data without opening a full modeling GUI.

**Live app:** [replit.com/@robertdickinson/SWMM5InpReader](https://replit.com/@robertdickinson/SWMM5InpReader)

---

## What it does

SWMM5 input files are plain text, organized into bracketed sections like `[SUBCATCHMENTS]`, `[CONDUITS]`, `[JUNCTIONS]`, `[XSECTIONS]`, etc. Each section is essentially a fixed-width / whitespace-delimited table.

SWMM5InpReader:

- Parses the chosen `.INP` file.
- Lets you pick a section (e.g., `CONDUITS`).
- Lets you pick a **single column** within that section (e.g., `Length`, `Roughness`, `MaxDepth`).
- Displays that column — ideal for spot-checking distributions, finding outliers, or comparing values across elements.

It's intentionally narrow: one section, one column, one clean view at a time.

---

## Why

When you're cleaning up or QA-ing a SWMM5 model, you often want to:

- See *just* the roughness values across all conduits.
- Scan invert elevations for junctions.
- Pick out outlier subcatchment widths or % imperviousness values.
- Compare a single attribute between two model versions.

Full GUI tools (SWMM5, ICM InfoWorks, PCSWMM) are great but heavy for that one task. This app is the column-slicer companion.

---

## Features

- **`.INP` file upload / load** — point the app at a SWMM5 input file.
- **Section picker** — choose from the standard SWMM5 INP sections present in the file.
- **Column picker** — select a single attribute column to focus on.
- **One-column view** — render the chosen column for inspection.
- **Streamlit UI** — runs in the browser, no installation for end users when hosted on Replit.

---

## Tech stack

| Layer    | Technology |
|----------|------------|
| Language | Python 3 |
| UI       | Streamlit (`app.py`) |
| Config   | `pyproject.toml` + `uv.lock` (uv-managed deps) |
| Theming  | `.streamlit/` config |
| Hosting  | Replit (`.replit` config) |

---

## Repository structure

```text
SWMM5InpReader/
├── app.py                # Main Streamlit application
├── .streamlit/           # Streamlit theme / server config
├── attached_assets/      # Visuals / logos / sample assets
├── pyproject.toml        # Python project & dependencies
├── uv.lock               # Locked dependency versions (uv)
├── replit.md             # Replit project notes
└── .replit               # Replit run/deploy configuration
```

---

## Getting started

### Prerequisites

- Python 3.9+
- [`uv`](https://github.com/astral-sh/uv) (recommended) or `pip`

### Clone the repo

```bash
git clone https://github.com/SWMMEnablement/SWMM5InpReader.git
cd SWMM5InpReader
```

### Install dependencies

With uv (matches `uv.lock`):

```bash
uv sync
```

Or with pip:

```bash
pip install streamlit
# plus any additional packages used in app.py
```

### Run the app

```bash
streamlit run app.py
```

Then open the printed local URL in your browser.

---

## Usage

1. Launch the app.
2. Upload (or select) your SWMM5 `.INP` file.
3. Choose an INP **section** (e.g., `CONDUITS`, `SUBCATCHMENTS`, `JUNCTIONS`).
4. Choose a **column** within that section.
5. Inspect the values — scan for outliers, missing data, or unexpected ranges.
6. Repeat for other sections / columns as needed.

---

## Roadmap / ideas

- **Histograms & summary stats** — add a quick distribution view per column.
- **Compare mode** — load two INP files and diff a single column side-by-side.
- **Export** — download the selected column as CSV.
- **Geometry-aware sections** — special handling for `[COORDINATES]`, `[VERTICES]`, `[POLYGONS]`.
- **Validation hints** — flag negative slopes, zero lengths, unrealistic Manning's n, etc.
- **Multi-column view** — optional opt-in for showing 2–3 columns together.

---

## About

Part of the **SWMMEnablement** organization — a set of small, focused tools for working with SWMM5 hydraulic models. Built by **Robert Dickinson** as a quick utility for the day-to-day modeling workflow.

## License

MIT
