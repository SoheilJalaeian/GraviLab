# Gravity and Spaceflight Adaptation Predictor Across Planetary Gravities

**Project roadmap · 10 weeks · One researcher · CPU-only laptop**

**First question** — Under the same lighting schedule, which *Arabidopsis thaliana* lines are predicted to maintain root and shoot growth closest to their own onboard 1 g controls at lunar and Martian gravity?

**First deliverable** — A reproducible table and figure comparing the Moon, Mars, an onboard 1 g reference and illustrative higher-gravity worlds. Each result names the plant line, trait, exposure window, evidence source, uncertainty and whether the value was measured, interpolated or withheld.

**First decision** — Does knowing gravity improve predictions over simply using the matched 1 g growth measurement? If it does not, publish the baseline and explain where new measurements would be informative.

## 1. Scientific scope and contribution

Spaceflight experiments have already measured plant responses at fractional gravity. The opportunity is to test how well those measurements predict a **gravity level omitted from training**, then translate that test into a habitat research question. A model that reproduces familiar data points may still fail between them.

Start with one species and two traits. This keeps the units, exposure windows and controls comparable. Here, **adaptation** means short-term preservation of a measured function under a defined exposure. Seedling growth alone cannot establish evolutionary adaptation, reproductive success, edible yield or long-term survival.

| Research question | Evidence needed | Decision the answer supports |
|---|---|---|
| How stable is root elongation across gravity levels? | Growth in millimetres over a shared interval and a matched 1 g control | Prioritize gravity conditions for root-zone imaging in a habitat study |
| Does the same pattern hold for shoots? | Shoot growth under the same conditions | Decide whether shoot measurements can stand in for root measurements |
| Does lighting change which line appears most stable? | Each line observed under comparable light schedules | Identify comparisons that require separate lighting controls |
| Do molecular responses coincide with changes in growth? | Comparable RNA summaries with explicit sample provenance | Identify hypotheses for follow-up and detect disagreement between evidence types |
| Does the result transfer to another experiment or species? | Independent observations of the same endpoint | Decide whether the predictor can be used beyond its original study |

The project compares gravity **inside a controlled habitat**. It holds other conditions fixed for each query. Surface radiation, pressure, atmospheric composition, soil, water delivery and day length require separate evidence.

## 2. Scenario definitions

Store acceleration as a multiple of standard Earth gravity. Use [NASA's Moon and Mars comparison](https://www.nasa.gov/wp-content/uploads/2025/12/acr25-wp-why-moon-and-mars-v2.pdf) for the destination values. Keep the target value separate from the gravity reported in each experiment.

| Scenario | Requested gravity | Treatment in the first release |
|---|---:|---|
| Orbital microgravity | µg | Preserve the source label. Use the published nominal 0 g only for plotting or a documented sensitivity analysis. |
| Moon | 0.166 g, approximately 0.16 g | Evaluate between the nominal 0.1 and 0.3 g growth groups. |
| Mars | 0.38 g | Evaluate between the nominal 0.3 and 0.5 g growth groups. |
| Earth reference | 1.00 g | Use onboard 1 g for flight comparisons. Display ground 1 g separately. |
| Illustrative super-Earth A | 1.50 g | Withhold the flight-model estimate. Check for a compatible ground centrifuge series. |
| Illustrative super-Earth B | 2.00 g | Show independent 2 g ground observations under their own protocol if suitable. |

For a specified exoplanet, use `g_relative = (mass / Earth_mass) / (radius / Earth_radius)^2` and record the source and uncertainty of both inputs. [NASA's overview of super-Earths](https://science.nasa.gov/exoplanets/super-earth/) explains why this category includes worlds with very different compositions. The two higher-gravity examples are hypothetical. Neither assumes a habitable surface.

## 3. Data acquisition in priority order

### A. Start with two published tables

[Vandenbrink et al. (2016), Tables 1 and 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5748516/) report root and shoot growth during 48 hours of directional light following 96 hours of initial growth. The tables cross three lines (Ler wild type, phyA and phyB), three light treatments (blue, red and red followed by blue) and six nominal gravity groups (µg, 0.1, 0.3, 0.5, 0.8 and 1 g).

This gives **up to 54 condition means per trait**. The two tables describe related outcomes in the same design. They do not provide 108 independent experiments. The authors reported no significant overall growth difference between microgravity and 1 g, which makes the simple baseline a serious competitor.

1. Transcribe the mean, standard error (SE) and reported sample count for each cell. Preserve the table, row, column and units. Use the [journal version](https://doi.org/10.1007/s00425-016-2581-8) to resolve extraction errors.
2. Check every value against the rendered table in a second pass. Never interpret significance letters as data or replace ambiguous error bars with zeros.
3. Make a coverage grid for each trait. Confirm that every line and light combination has a valid 1 g reference before calculating relative changes.
4. Keep the published nominal gravity groups until finer exposure data can be linked to the same growth measurements. Record any aggregation across runs.

### B. Add public NASA omics and independent phenotype evidence

| Source | What to retrieve first | Role and restriction |
|---|---|---|
| [OSD-251](https://osdr.nasa.gov/bio/repo/data/studies/OSD-251) and [fractional-gravity RNA study](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2019.01529/full) | Sample metadata and processed expression or contrast tables for blue-light seedlings | The paper groups samples near µg, 0.09, 0.18, 0.36, 0.57 and 0.99 g. Use these for molecular context. The grouping differs from the growth tables. |
| [OSD-480](https://osdr.nasa.gov/bio/repo/data/studies/OSD-480) and [root gravity-response study, Figure 2 and Table S1](https://pmc.ncbi.nlm.nih.gov/articles/PMC13016929/) | Sequencing metadata plus published root orientation results for Col-0 and pgm-1 | Build a second task for angle or responsiveness over 0.003–1 g. This study includes a 0.38 g condition. It cannot validate a growth prediction in millimetres. |
| [OSD-314](https://osdr.nasa.gov/bio/repo/data/studies/OSD-314) | Sample sheet, light treatment, tissue, control type and available summaries | Examine the reported 0.34 g centrifuge condition as a separate context. Keep differences in ecotype, light history and control environment visible. |
| [Manzano et al. (2012), Figure 1](https://doi.org/10.1007/s12217-012-9301-1) | Ground seedling and root lengths at 2 and 6 g, with rotational and external 1 g controls at two and four days | Start the high-gravity evidence table. Keep total length distinct from a 48-hour growth increment. Compare controls to expose apparatus effects. |

Use the [NASA OSDR download guide](https://science.nasa.gov/reference/osdr-faq/) to inspect each study's **Files** panel. Download metadata first, then the smallest relevant processed tables. Record accession, study version, retrieval date, file name, checksum, citation and reuse terms. Verify file availability before scheduling any analysis that depends on it. When only figures are available, prefer author-provided numbers, otherwise record digitization uncertainty and retain the figure coordinates.

### C. Search for independent comparisons

Search OSDR, PubMed and NASA's technical reports using combinations of `fractional gravity`, `partial gravity`, `centrifuge`, `hypergravity`, `root elongation`, `shoot growth` and species names. Log the query, date, screening outcome and reason for each exclusion.

Include a study in a quantitative comparison only when the endpoint, units, exposure interval, developmental stage, gravity and control can be established. Track experiment, payload, mission, run and publication separately. Two papers using the same flight samples belong to one evidence group. Keep simulated microgravity, real orbital microgravity, onboard centrifugation and ground centrifugation in separate categories.

## 4. Define the target before fitting

Fit one model for root growth and another for shoot growth. Let `y(g)` be the mean growth increment in millimetres for a fixed line, light treatment and interval. Let `c` be its matched 1 g mean.

| Quantity | Calculation | Interpretation |
|---|---|---|
| Predicted growth | `ŷ(g)` | Expected growth in mm over the study interval |
| Growth change | `ŷ(g) − c` | Signed change in mm |
| Growth retained | `100 × ŷ(g) / c` | 100% means the predicted growth matches the reference |
| Deviation from reference | `abs(growth retained − 100)` | Lower values indicate greater stability in percentage points |

Report absolute growth alongside stability. A line that grows very slowly at both gravities can appear highly stable. Increased elongation can also have different implications for roots and shoots. Do not combine them into one fitness score.

**Comparison rule.** Compare lines within one trait, light schedule, exposure window and platform. Rank by smallest predicted deviation only when uncertainty supports the ordering. For a pair of lines, calculate the difference in deviations in each joint uncertainty draw. If its 95% interval includes zero, report the comparison as unresolved. If a reference is missing, nonpositive or too uncertain to distinguish from zero, suppress the percentage and rank. With insufficient replication, present descriptive estimates only.

### Worked example for the first notebook

Use the Ler wild-type red-light row of [Table 1 in the authors’ full text](https://www.researchgate.net/publication/306029299_A_novel_blue-light_phototropic_response_is_revealed_in_roots_of_Arabidopsis_thaliana_in_microgravity). The reported root growth means at nominal 0.3, 0.5 and 1 g are 1.51, 2.03 and 1.63 mm. A straight line between the two nearest measurements gives the following **illustrative baseline**.

```text
Position of Mars between the two groups = (0.38 − 0.30) / (0.50 − 0.30) = 0.40
Interpolated root growth                = 1.51 + 0.40 × (2.03 − 1.51) = 1.718 mm
Growth retained                         = 100 × 1.718 / 1.63 ≈ 105.4%
```

This calculation checks units and interpolation logic. The extra decimals are for testing. The measurement errors and the gap between nominal and actual exposure still need to be propagated. A value above 100% does not establish a benefit on Mars.

## 5. Build the smallest useful dataset

| File | One row represents | Required fields |
|---|---|---|
| `sources.csv` | One source file or table | source_id, accession_or_doi, version, url, retrieved_on, checksum, reuse_terms |
| `conditions.csv` | One experimental condition | condition_id, experiment_id, mission, run, platform, species, line, tissue, stage, light_schedule, exposure_h, gravity_label, nominal_g, actual_g, control_id |
| `traits.csv` | One endpoint summary per condition | condition_id, trait, statistic, mean, unit, error_type, error_value, n, replicate_unit, source_id, locator, qc_flag |
| `omics.csv` | One molecular summary per contrast and gene set | contrast_id, matched_control, tissue, gene_set, annotation_version, genes_measured, score, source_id, match_quality |
| `predictions.csv` | One scenario, line, light and trait | target_g, estimate_mm, retained_pct, lower, upper, interval_type, evidence_status, support_range, model_version, source_ids, reason |

Use explicit missing values. Keep a separate mapping from contrast IDs to experimental conditions with the evidence for each match. Preserve means, SEs, standard deviations and confidence intervals as distinct quantities. Convert SE to standard deviation only where the independent sampling unit and count are documented.

**Automatic checks**

- [ ] All source and control IDs resolve. Every quantitative row has a unit, interval and source locator.
- [ ] No duplicate condition–trait pairs remain. Repeated time points and shared controls retain their group IDs.
- [ ] The initial grid has at most 54 means per trait. Every missing or excluded cell has a reason.
- [ ] Gravity values are nonnegative. Microgravity is distinguishable from missing gravity.
- [ ] Controls match on line, light, duration, platform and endpoint. Flag any unresolved run differences.
- [ ] No endpoint, derived ratio, post-exposure measurement or identifier that reveals the answer enters the predictor.

## 6. Model development and evaluation

### Candidate models

| Order | Model | Purpose |
|---|---|---|
| B0 | Predict the matched onboard 1 g mean for every gravity | Test whether gravity adds any useful information |
| B1 | Piecewise linear interpolation within line and light schedule | Establish a transparent local estimate within observed bounds |
| M1 | Ridge regression with gravity, gravity squared, line and light schedule | Share information across conditions while limiting complexity |
| M2 | Add regularized gravity-by-line and gravity-by-light terms | Test whether response curves vary by line or lighting |

Fit growth in mm. Use the observed reference only for B0 and for reporting relative outcomes after prediction. Start with equal weight per condition. Repeat with capped inverse-variance weights when SEs are credible. Use the same evaluation rows for model comparisons and report the number of unsupported queries separately.

### Validation plan

1. **Freeze the splits before model selection.** In turn, hold out all rows at 0.1, 0.3, 0.5 and 0.8 g across both traits, all lines and all light schedules. Keep the 1 g reference available because the intended query requires it. Use the nominal microgravity endpoint in this benchmark and repeat without it wherever the remaining levels still bracket the test point.
2. **Preserve independence.** Keep linked measurements together. If raw data become available, also hold out complete runs or cassettes. If only aggregate means exist, describe the result as within-study interpolation. Never randomly split seedlings from the same cassette across training and test data.
3. **Limit tuning.** Fit scaling and encoding on training rows only. Choose ridge penalties using inner gravity-group splits or fix them in advance when too few levels remain. Keep an independent compatible study untouched for a final transfer test.
4. **Score in physical units.** Report mean absolute error (MAE) in mm by trait and gravity, the equal-weight average across held-out levels, signed bias and the largest miss. Report retention error in percentage points separately. Highlight the 0.1, 0.3 and 0.5 g folds that matter most for the Moon and Mars.
5. **Decide whether to use a fitted model.** Prefer B0 if neither interpolation nor regression reduces average MAE. Prefer B1 if regression cannot improve on it. Promote regression only when it beats both baselines on average and improves on the better overall baseline in at least three of four folds. Treat this as a project decision rule, not a significance test. Show all fold errors.

### Uncertainty and limits

- With independent run-level data, resample runs and nested experimental units together and refit. With only published means and SEs, simulate plausible means from their reported sampling errors and repeat the entire calculation. Draw each shared control once per iteration.
- Start with 1,000 draws and a fixed seed. Report 2.5th and 97.5th percentiles as **sensitivity intervals** for the summary-data analysis. State assumptions about correlation and repeat with alternative plausible correlations. These intervals omit unknown between-study effects.
- Plot held-out residuals and check how often held-out means fall inside the reported intervals. Four interior gravity levels give limited evidence about calibration. Avoid claims about individual plants.
- Withhold numerical estimates outside the matching protocol's observed range, for missing bracketing data, or when a requested line or light schedule was never observed. Return a reason and the closest relevant evidence.

## 7. Add omics without leaking the outcome

1. Start with processed OSD-251 expression summaries. Choose a few predefined plant gene sets related to light response, cell-wall organization and cell division. Freeze the annotation version and gene lists before examining growth associations.
2. For each matched contrast, summarize the median signed log2 fold change and fraction of measured genes with a positive change. Record the denominator and missing genes. If only a significance-filtered list exists, use it for qualitative interpretation and skip these scores.
3. Plot the molecular response beside the growth curve with its own gravity coordinates. Check tissue, ecotype, exposure timing, run and control provenance. A nearby gravity value alone cannot establish a sample match.
4. Keep RNA collected after exposure in the interpretation analysis. For a future predictive comparison, admit only measurements available at forecast time, such as independently measured baseline profiles. Compare models with and without these features on identical held-out groups.
5. If molecular changes are large while growth remains stable, report the disagreement. Expression shifts alone do not establish tolerance or damage.

## 8. Aerospace deliverables

The [NASA Advanced Plant Habitat](https://science.nasa.gov/mission/advanced-plant-habitat/) uses controlled lighting and a root environment that supplies water, nutrients and oxygen. The project's practical output is a way to prioritize **what to measure next** in a controlled plant chamber.

| Finding | Habitat research action | Evidence still required |
|---|---|---|
| Root growth varies across gravity while shoot growth appears stable | Include root imaging alongside overhead imaging in the next comparison | Measurements of root distribution and water uptake |
| Predicted stability changes with light treatment | Compare matched light schedules before generalizing a line ranking | Independent run with documented light intensity and orientation |
| Lunar estimates have wider intervals than Martian estimates | Prioritize observations near 0.166 g and report the expected gap in precision | Independent partial-gravity measurements |
| Only high-g ground data exist | Present a separate centrifuge evidence panel | Comparable endpoint, duration and rotational control before transfer |

Each destination report should include a response curve with observed points and error bars, vertical markers for the requested gravities, the best baseline, held-out errors and a short interpretation. Use different symbols for observations and estimates. Leave unsupported regions blank and explain why. Plant growth data cannot quantify microbial contamination risk, habitat safety or life-support capacity.

## 9. Ten-week execution plan

Assume one researcher working roughly 8–10 hours per week. Complete the phenotype analysis even if processed RNA files are unavailable.

| Week | Work | Completion check |
|---:|---|---|
| 1 | Define the two endpoints, scenario values, comparison rule and exclusion criteria. Inspect source tables and NASA records. | Written analysis plan and source register with access status |
| 2 | Extract Tables 1 and 2. Check the units, SEs, counts and 1 g references twice. | Coverage grid and audited growth data |
| 3 | Implement input checks, control matching, plots and the worked interpolation example. | One reproducible figure and a passing calculation test |
| 4 | Freeze gravity folds and implement B0 and B1. | Error table for each trait and eligible fold |
| 5 | Fit M1 and M2. Compare error, bias and coverage with baselines. | Model choice recorded separately for each trait |
| 6 | Propagate uncertainty, vary weighting, inspect influential conditions and test withheld outputs. | Sensitivity report and comparison decisions |
| 7 | Build the OSD-251 molecular summary and review OSD-314 and OSD-480. | Evidence map listing exact, partial and unavailable matches |
| 8 | Screen independent studies and assemble the high-g panel. Attempt external evaluation only if endpoints align. | Transfer test or a documented explanation of missing evidence |
| 9 | Produce Moon, Mars, 1 g and high-g reports. Review interpretation for habitat research. | Every estimate traces to inputs, controls and validation results |
| 10 | Rebuild from a clean environment, verify citations and package the release. | Reproducible report, data dictionary, tests and model card |

**Four-week minimum release** — Publish the checked phenotype tables where permitted, the baseline comparison, a Moon–Mars figure and explicit high-gravity evidence gaps. This is a useful result even if the later regression models add no predictive value.

## 10. Laptop workflow and proposed repository

Use Python, pandas, NumPy, scikit-learn, Matplotlib and pytest. Use a notebook for exploration and small scripts for repeatable builds. Pin package versions and save the random seed, fold definitions and configuration with every release.

Target an 8 GB laptop with no GPU. Set an initial local data budget of 1 GB. Work with CSV summaries first. Read large processed tables in chunks and cache small derived tables as Parquet if needed. Skip raw sequencing reads and alignment. These are planning targets to verify on the first full run.

```text
ROADMAP.md
README.md
config/       scenarios.yaml, folds.yaml, analysis.yaml
data/         sources.csv, raw/, curated/, dictionary.md
src/          ingest.py, validate.py, fit.py, evaluate.py, report.py
tests/        test_controls.py, test_splits.py, test_scenarios.py
notebooks/    01_coverage.ipynb, 02_molecular_context.ipynb
reports/      figures/, predictions.csv, metrics.csv, model_card.md
```

Keep source files immutable. Commit scripts, small permitted summaries and source references. Document how to retrieve any data that cannot be redistributed.

## 11. Release criteria and next studies

- [ ] A fresh run recreates the audited tables, figures, evaluation metrics and scenario outputs from the documented inputs.
- [ ] The worked example returns 1.718 mm before rounding. A matched 1 g observation returns 100% retention. A missing or zero control never yields a percentage.
- [ ] Tests confirm that held-out gravity groups stay out of training and that a 1.5 g request cannot trigger extrapolation from a 0–1 g model.
- [ ] Each result identifies the endpoint, line, light schedule, control, gravity support, uncertainty method and source. Unsupported results include an explicit reason.
- [ ] The model card reports negative findings, baseline performance, data overlap, confounders, untested settings and appropriate use.

**Next studies, in order of evidentiary value**

1. **Independent validation.** Find another flight experiment with the same growth interval and controls. Measure the change in predictive error when transferring between experiments.
2. **Root orientation.** Use the OSD-480 companion paper to test a separate prediction of final root angle in degrees. If response counts are available, model the fraction of roots responding and report probability error. Keep orientation distinct from elongation.
3. **Higher gravity.** Assemble compatible ground studies with multiple gravity levels near 1–2 g. Fit a separate curve with rotational controls and repeat the held-out-level test before presenting a super-Earth estimate.
4. **More species.** Add a food crop only after finding shared endpoints, growth stages and control definitions across studies. Compare species within matched conditions first. Require a held-out-species evaluation before claiming predictions for an unseen crop.

The strongest first result is a clear answer to whether gravity improves predictions of either growth trait, together with a map of the measurements still needed for reliable planetary comparisons.
