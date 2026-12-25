# Field guide

CSV files are UTF-8 with a header. NA denotes missing or inapplicable values. Empty text in a reason field means there was no warning. Gravity is relative to Earth. A blank actual gravity is unknown. µg is an orbital condition. Zero is the paper's nominal coordinate only.

## Evidence and joins

| File | Key and interpretation |
|---|---|
| sources.csv | source_id identifies an archive, reference or compact input. checksum is SHA-256 of the local file_name. original_name identifies the upstream archive for derived records. version refers to the source. |
| evidence.csv | Experiment, mission, hardware, run resolution, measurement and reason for use. SG1 and SG2 overlap the RNA work. |
| raw/growth_cells.csv and author_check.csv | One table, light-by-line row and gravity column, numbered from one. count_token preserves the text after the equals sign. printed_count preserves the full manuscript count label. |
| curated/conditions.csv | One condition_id per line, light schedule and nominal gravity. SG-r-c encodes source row and gravity column. control_id points to column six of the same row. |
| curated/traits.csv | Join by condition_id and use trait to select the matched control. mean is the increment in mm. error_value is a usable SE in mm, printed_se the source value. n is a readable reported count. It cannot establish independent runs. qc_flag explains blanks. |
| raw/samples*.csv and curated/groups*.csv | Selected ISA metadata per sample and counts grouped by factors and available runs. Samples are sequencing records. |
| raw/sets.csv and effects.csv | Frozen direct GO membership by TAIR identifier and signed log2 contrasts relative to the NASA flight 1G class. |
| curated/omics.csv | One contrast_id and gene set. score is median signed log2 fold change. fraction_positive uses measured genes only. Missing genes are recorded relative to the frozen annotated set. g_plot uses zero for orbital plotting. |
| curated/contrast_map.csv | Pipe-separated RNA sample and reference IDs. Exact phenotype IDs intentionally missing because the reported groups differ. |
| curated/orientation.csv | One line and g per published Welch comparison with 1 g. t is signed, df is fractional degrees of freedom, p is the published two-sided probability and p_recomputed checks transcription. |
| raw/angle_pixels.csv | Page pixel locations of fitted curves and anchor rows for response probabilities zero and one. |
| reports/responsiveness.csv | Approximate probability from published curves. reading_tolerance is a digitization allowance, separate from sampling error. |
| reports/ground.csv | Table 1 comparison codes per age. NS means the paper reported no significant difference. Root-specific pairwise codes and exact heights are unavailable. |

## Model outputs under reports

- predictions.csv contains one line, trait, light schedule and scenario per row. target_g is the requested fraction. control_mm and control_id identify the matched reference. inputs lists contributing condition IDs for the same trait. source_ids joins sources.csv. The selected method and release appear in model and model_version. bracket_g gives local neighbors, while support_range refers to the whole matched nominal series. A regression can use cells beyond the local neighbors.
- estimate_mm, change_mm, lower and upper are millimetres. retained_pct, retained_low and retained_high are percentages. deviation_pp is the absolute departure from 100 in percentage points. interval_type identifies the method. assumed_se flags propagation of an ambiguous error using an assumed scale. Withheld rows provide a reason and no estimate.
- sensitivity.csv repeats the same keys by variant. primary uses equal weights, correlated shares within-group noise, double_SE doubles the missing-error scale, verified removes suspect SE rows, weighted uses that subset with capped inverse variance for ridge, no_micro omits the orbital endpoint and g_minus5 or g_plus5 rescales only partial coordinates by 0.95 or 1.05.
- pairwise.csv compares left deviation minus right deviation in percentage points. A negative interval favors the left line. An interval spanning zero is unresolved. No combined fitness score is defined.
- metrics.csv contains one trait, validation variant, model and held_out_g. n counts scored cells. unsupported includes exclusions under the variant. summary.csv averages by eligible level with equal weights and takes the maximum largest_mm. A zero-size fold has blank metrics. residuals.csv uses predicted minus measured in mm. coverage compares held-out means to refitted sensitivity intervals. decisions.csv records primary fold-mean errors, the better baseline and final method.
- coverage.csv is a source-quality grid, separate from statistical interval coverage. configuration.txt preserves YAML settings. checksums.csv lists file digests excluding itself.
