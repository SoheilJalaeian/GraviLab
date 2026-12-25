# Model card · ISS seedling growth 1.0

## Intended decision

Choose conditions for independent chamber imaging. All outcomes are means of 48-hour increments in millimetres under directional light after 96 hours of initial growth. The response is short-term functional preservation relative to an onboard reference. Do not use the model for safety decisions, survival, yield or an unseen species.

## Evidence and design

[Vandenbrink et al. (2016), Tables 1 and 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5748516/) provide 54 root and 54 shoot means from the same design. The six gravity groups include orbital microgravity and five onboard centrifuge groups. The shared flight series includes two sets of runs. Cassette-level membership, run-specific means and within-run covariance are unavailable. Illumination varies by cassette position. Actual g depends on radius. These effects can be confounded with genotype, light, run and nominal acceleration. A nominal label is not a calibrated per-plant exposure.

The paper reports no significant overall difference between microgravity and 1 g for growth. That comparison differs from predicting four omitted interior gravities. The results below cannot establish causal gravity effects.

## Validation

| Trait | Copy control | Linear | Ridge | Ridge with interactions | Selected | Bias | Worst miss |
|---|---:|---:|---:|---:|---|---:|---:|
| Root | 0.639 | 0.505 | 0.544 | 0.542 | B1 | −0.104 | 1.562 |
| Shoot | 0.474 | 0.397 | 0.368 | 0.385 | M1 | −0.010 | 1.034 |

Errors are in mm. Each of the four folds omits nine means per trait. M1 beats B1 in three shoot folds and loses at 0.5 g. Neither regression improves on B1 for roots. The selected retention errors are 44.7 and 35.6 percentage points respectively. Large misses for phyB under the combined light treatment occur at 0.8 g in roots and 0.1 g in shoots. No run-level or external validation is available. The chosen models' results are subject to selection optimism.

## Uncertainty

The 2.5th and 97.5th percentiles come from 1,000 fixed-seed normal perturbations. Model specification stays fixed. An exact linear operator maps every simulated training vector to its refitted predictions. Each control is drawn once for each trait and iteration and reused for all its ratios. Perturbations are independent by default. The alternative shares a standard normal term within a line and light across gravity levels, including the reference. Root and shoot draws remain separate. Do not compare their difference as a joint outcome.

Three reported SEs exceeded their own means. Their raw strings are retained. No inferred corrections enter the observed dataset. Sensitivity simulations alone use the median available SE of that trait in the relevant training data. A second run doubles that assumed scale. A further analysis excludes these rows from training and scoring. The estimates with this assumption are flagged. Six damaged count fields are left missing. No count is used to infer a variance.

Only **8 of 36** omitted means for each selected method fell within the reported intervals. These ranges omit model discrepancy, unknown clustering, measurement error in held-out outcomes and between-flight effects. They are unsuitable as predictive limits. Independent and correlated scenarios, the ±5% shift of all partial-gravity coordinates and weighting variants are separate stress tests. The shifts are hypothetical and have no assigned probability. They are not instrument calibration claims.

## Interpretation

Red-light Ler roots interpolate to 1.604 mm at the Moon and 1.718 mm at Mars versus 1.63 mm onboard. At Mars both pairwise deviation differences favor Ler in the primary draws, but their intervals include zero with the positive gravity shift. The best point estimate varies by light and trait. Pairwise intervals have no multiplicity adjustment, and several endpoints are near zero difference. No reliable overall winner emerges.

The unsmoothed control is used for all reported percentages. A small denominator can magnify deviations. Increased elongation need not be beneficial. Removing the nominal orbital endpoint reverses the ordering of B1 and M1 on the three supported shoot folds. This sensitivity also changes which test levels are included.

## Unanswered questions

RNA from the same flights cannot independently validate growth. A comparison with OSD-314 mixes ecotype and ground control differences. OSD-480 evaluates orientation. Ground seedling lengths at 2 and 6 g were measured from germination in darkness. Extrapolation beyond onboard 1 g is disabled. No suitable independent flight cohort was identified in the targeted screen. Collect replicate runs at the requested levels with shared imaging windows and paired rotational controls before claims about habitat performance.
