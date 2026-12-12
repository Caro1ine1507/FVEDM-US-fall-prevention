# FVEDM Replication Materials

Replication package for the manuscript:

> **A System Dynamics Simulation of Prevention Interventions for Fall Incidence and Direct Medical Spending Among Older Adults in the United States From 2025 to 2045**  
> *Authors:* Fenglin Sun, Peng Nie, Zhaowen Ma, and Shiyong Liu\*  
> *Target journal:* *BMC Geriatrics*  
> *Corresponding author:* Prof. Shiyong Liu (`liushiyong@bnu.edu.cn`)

This repository contains the Vensim V13.3 MODE211 system dynamics model used in each experiment, processed model inputs, experiment definitions, archived text exports, historical verification tables, and zero-dependency Python verification scripts.

## Repository Structure

| Study analysis | Directory | Principal data and outputs |
| --- | --- | --- |
| Reference burden and baseline for prevention comparisons (Experiment 1) | `simulation/no-additional-intervention` | `P5O_MAIN_DATA.dat` and `RESULTS/P5O_MAIN_SENS.tab`. The same directory contains the Low, High, and Zero migration burden runs. |
| Coverage and performance feedback (Experiment 2) | `simulation/feedback` | Four `P5M_*_DATA.dat` files and the corresponding quarterly `RESULTS/*_Finals.tab` exports. All four runs evaluate the representative B3 optimal allocation (`configuration code = 11810`); `P5M_H0F0_Finals.tab` also retains one auxiliary verification record (`50001`). |
| Shared-budget allocation and within-age replacement (Experiments 3A–3B) | `simulation/budget-allocation` | Four `P5L_M*_DATA.dat` files and corresponding `RESULTS/*_SENS_FINAL.tab` outputs. `P5L_M0_FILE_SAMPLE.tab` identifies the 4,255 nationwide candidates; `PAIR_MATCH.tsv` and `LOCAL_FAMILY.tsv` identify the within-age comparisons. |
| Migration scenarios with intervention (Experiment 4) | `simulation/migration-with-intervention` | `MIG_Low`, `MIG_High`, and `MIG_Zero` annual DAT inputs, common `P5N_4255_FILE_SAMPLE.tab`, and corresponding 121-point `.tab.xz` exports (including terminal values). The `P5L_M0` result provides the Main intervention comparator. |
| Historical verification (2015–2022) | `validation` | Population compared against US Census Bureau July 1 estimates and reconstructed nonfatal fall flows based on historical age-sex rates and Census population. |
| Verification and analysis scripts | `scripts` | Standard-library Python scripts that reproduce all baseline, frontier, substitution, Kitagawa decomposition, and migration robustness tables directly from archived exports. |

## Intervention Code Mapping

Inside the Vensim `.mdl` model files, `.tab` exports, and Python scripts, the four modeled community fall prevention programs are indexed as follows:

| Internal code | Community intervention |
| --- | --- |
| `C01` | Otago Exercise Programme |
| `C02` | Tai Chi: Moving for Better Balance |
| `C03` | Stepping On |
| `C04` | Home Hazard Removal Program (HARP) |

## Running the Vensim Model

> **Model identity note:** All four `simulation/*/model_v13_3_MODE211_FINAL_JOINT_SEARCH.mdl` copies contain **identical mathematical equations, parameters, and structure**; the small byte differences across folders reflect only Vensim's trailing session metadata referencing each experiment's local `.vdf`, `.vsc`, and `.lst` filenames.

Open the `.mdl` file in the relevant directory in Vensim (with Sensitivity features enabled). Convert the corresponding `.dat` file to a `.vdf` data source with `Dat2VDF`. Select that single `.vdf` data source and the matching `.vsc`, leave the Changes list clear, and load the supplied `.lst` file. Each `.vsc` references the paired `*_FILE_SAMPLE.tab` file; if needed, point it to the local copy of that sample. For the migration comparison with intervention, use `P5N_4255.vsc` and `Phase5L_save.lst` for all three inputs.

Export sensitivity results using the **Down** orientation. Use final time only for the budget-allocation runs, and retain all 121 saved quarterly time points for the migration-with-intervention, feedback, and no-additional-intervention runs. The archived text exports in `RESULTS/` provide reference outputs for comparison.

## Source Data and Units

Population projection inputs derive from the US Census Bureau 2023 National Population Projections, and historical population estimates derive from US Census Vintage 2020 and Vintage 2024 Population Estimates. Fall incidence, mortality, and direct medical unit cost inputs derive from CDC WISQARS. Intervention effect and delivery cost sources are cited in the manuscript and Additional file 1 (Tables S1–S31). The `.dat` files contain inputs as used in the simulation. Total direct medical spending and net public-payer savings represent separate model outcomes in undiscounted constant 2024 US dollars. Quarterly outputs can contain annualized flows; check column labels and the corresponding table or figure note before aggregating.

- US Census Bureau 2023 National Population Projections: https://www.census.gov/data/datasets/2023/demo/popproj/2023-popproj.html
- CDC WISQARS: https://wisqars.cdc.gov/

## Recalculating Results From Archived Exports

Run these commands from the repository root with **Python 3.10+** (tested with Python 3.13.5). No external Python packages are required:

```bash
python scripts/no_intervention.py
python scripts/feedback_and_validation.py
python scripts/budget_and_substitution.py
python scripts/migration_decomposition.py
python scripts/migration_rescreen.py
```

- `no_intervention.py` verifies all 2015–2045 no-additional-intervention population and fall burden milestones across Main, Low, High, and Zero migration trajectories.
- `feedback_and_validation.py` verifies Experiment 2 quarterly willingness and coverage dynamics under B3 (`configuration code = 11810`, matching Fig. 3 and Supplementary Table S27), writes `outputs/feedback_stratum_summary.csv`, and audits the 2015–2022 historical validation CSVs.
- `budget_and_substitution.py` writes optimal allocation frontier and equal-budget substitution tables under `outputs/phase5l_analysis/`.
- `migration_decomposition.py` writes the 2045 population size, age-sex composition, and within-stratum Kitagawa components to `outputs/migration_decomposition.csv`.
- `migration_rescreen.py` verifies migration frontier membership and fixed-allocation differences across all 4,255 candidates. The three `P5N` exports are stored as lossless `.tab.xz` archives and read directly.

Supplementary Table S19 documents candidate construction and sequential Kitagawa formulas. Nationwide screening maximizes cumulative averted nonfatal fall cases and cumulative net public-payer savings within each budget tier, retaining tied candidate IDs at reported export precision. Within-age substitution comparisons hold the national budget, age-group budget weights, and other age groups' program selections and participation fixed.

## Integrity Manifest, Citation, and License

`SHA256_MANIFEST.csv` lists all archived repository files, byte sizes, and SHA-256 checksums using paths relative to the repository root. Machine-readable citation metadata is provided in [`CITATION.cff`](CITATION.cff). This repository is released under the [MIT License](LICENSE).
