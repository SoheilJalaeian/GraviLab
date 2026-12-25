# GraviLab

How much do seedling roots and shoots grow at a fraction of Earth's gravity? GraviLab uses 108 published means from the International Space Station to explore 48 hours of *Arabidopsis thaliana* growth across six gravity levels, three plant lines and three light schedules.

**[Download the latest release](https://github.com/SoheilJalaeian/GraviLab/releases/latest)** · [Scenario estimates](reports/predictions.csv) · [Model card](reports/model_card.md) · [Field guide](data/dictionary.md) · [License](LICENSE)

## Try it offline

Download the GraviLab ZIP from the release assets, extract it and open [`reports/dashboard.html`](reports/dashboard.html) in a browser. Choose **Research report** to open [`reports/index.html`](reports/index.html). Both files run offline without Python. Keep them together so the links work.

Try **Mars**, **Ler** and **Red**. The estimated root growth at 0.38 g is **1.72 mm**, interpolated between the ISS measurements at 0.3 and 0.5 g. Select either measured point on the chart to see how the estimate compares.

[![GraviLab showing the Mars gravity scenario, a seedling illustration and the root and shoot response curves](docs/dashboard.png)](https://github.com/SoheilJalaeian/GraviLab/releases/latest)

## Explore the dashboard

- Choose a destination, plant line and light schedule. Set gravity with the slider, enter a value in g or click the response chart. **Play sweep** animates the gravity axis. The experiment measured growth over a fixed 48 hours.
- Switch between growth in millimetres and growth retained relative to the matched onboard 1 g mean. The chart shows measured points and fitted curves separately. A query at a measured level returns the observation.
- Expand **Advanced settings** for mass and radius in Earth units, the eight sensitivity analyses and model selection for each trait. **Reset** restores the study models and the Mars, Ler, red-light example.
- **Comparison** shows all three lines and their sensitivity ranges. For Moon and Mars it also compares how closely each pair matches its controls. **Validation** shows errors at held-out gravities. **Export CSV** saves results for the current view.

The numbers describe *Arabidopsis thaliana* growth in a controlled ISS experiment. The Moon and Mars estimates interpolate nominal centrifuge gravities. No plants in these tables grew on a planetary surface. The planet and seedling illustrations are schematic. The dashboard withholds predictions outside the supported range, including above 1 g.

## Main result

Holding out complete gravity levels reduced mean absolute error from **0.639 to 0.505 mm for roots** and **0.474 to 0.368 mm for shoots** compared with copying the 1 g mean. Uncertainty from the published SEs alone captured only 8 of 36 omitted means for each selected method. Plan independent measurements before selecting lines. No compatible independent validation series was established by the targeted search.

## Run locally

Tested on Windows with Python 3.14.0 and a CPU. Run from the project directory. No activation or execution-policy change is required. The `src.report` command rebuilds both HTML files, including the dashboard’s embedded model weights, sensitivity draws and illustrations.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.report
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m src.query 0.38 --line Ler --light Red --trait root
.\.venv\Scripts\python.exe -m src.query 1.5 --line phyA --light "Red then blue" --trait shoot
```

On Unix use the environment's bin/python. Once dependencies are installed the analysis runs offline. The query accepts Ler, phyA and phyB under Blue, Red or Red then blue. Zero requests the published orbital group. At an observed level it returns the measurement. For a new supported level it uses the selected model. The reference is always the line's own 1 g observation. Outside the observed range it returns a reason. Run the report first after changing any settings. The report discussion and model card describe the frozen release and need editorial review if inputs or settings change.

Two optional notebooks use the same environment in any Jupyter frontend. The separate browser checks require Playwright and installed Chrome. Run `python tests/browser_check.py` in an environment with those tools to test the controls and compare dashboard results with every row of `reports/sensitivity.csv`. The default suite requires neither.

## Data and reproducibility

- [Analysis plan](config/plan.md) and YAML files specify scenarios, model decisions and uncertainty. [The original roadmap](ROADMAP.md) is unchanged.
- [Source register](data/sources.csv) links the exact files and compact extracts with SHA-256 digests. The release includes the rows marked compact. Full paper copies, third-party archives and sequencing reads are excluded. [Acquisition notes](data/acquisition.md) cover optional re-extraction and licensing.
- [Evidence map](data/evidence.csv) and [screening log](data/search_log.csv) identify overlapping flight studies and reasons for exclusion. [Coverage](reports/coverage.csv) shows every audited cell.
- [Metrics](reports/metrics.csv), [residuals](reports/residuals.csv), [summary](reports/summary.csv) and [choices](reports/decisions.csv) document the held-out tests. [Sensitivity runs](reports/sensitivity.csv) and [joint comparisons](reports/pairwise.csv) expose fragile conclusions.
- [Molecular contrasts](data/curated/omics.csv), [root response](reports/responsiveness.csv), [orientation tests](data/curated/orientation.csv) and [ground comparisons](reports/ground.csv) are separate evidence streams. Missing numerical bar heights, angle means and response counts are explicitly documented.
- [Checksums](reports/checksums.csv) cover generated files and saved configuration. Numerical CSVs are the reference outputs. Font availability and operating system may change image bytes.

Use `python -m src.package` after building and testing to create `GraviLab-v1.0.0.zip` locally. The command checks source digests and includes only the compact inputs from the source register.

## Research boundaries

The analysis estimates short-term elongation under the named conditions. It cannot establish heritable adaptation, reproduction, crop performance, water uptake, radiation effects, habitat safety or life-support capacity. A future high-gravity model needs compatible rotational controls and multiple held-out levels. Crop transfer needs shared developmental stages and an independent species test. Neither requirement was met.

## License and citation

The [MIT License](LICENSE) covers GraviLab's original software and accompanying documentation. Third-party data and other third-party material retain their original terms. See the [source register](data/sources.csv) and [attribution notes](data/acquisition.md) for each extract, its origin and any transformations.

If you use GraviLab in research, cite the [software release](CITATION.cff), the [original growth study](https://doi.org/10.1007/s00425-016-2581-8) and any additional studies or NASA OSDR datasets you use.
