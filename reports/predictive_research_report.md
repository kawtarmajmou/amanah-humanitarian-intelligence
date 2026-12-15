# AMANAH — An AI-Driven Geospatial Framework for Predicting Socioeconomic Vulnerability and Assessing Climate-Related Humanitarian Risks in Morocco

Created by **Kawtar Majmou**. Research project · Artificial Intelligence ·
Climate Resilience · Humanitarian Action.

**Research question:** Can historical socioeconomic and climate data help
identify Moroccan communes at increased risk of humanitarian vulnerability?

## Scientific design (what we claim, and what we do not)

- Two census snapshots (2014, 2024) give ~1,503 commune outcomes, not
  36,000 independent labels. We estimate 2024 vulnerability from earlier
  information and evaluate against actual HCP 2024 indicators.
- Validation is **spatially grouped by province** (GroupKFold), so
  neighbouring communes do not leak between training and test sets.
- Earthquakes are **exposure**, never predicted. Hazard, exposure,
  vulnerability and response capacity are kept separate.
- 2025–2027 outputs are **risk scenarios**, not forecasts.

## Data

| Dataset | Years | Source |
|---|---|---|
| Commune socioeconomic indicators | 2014 + 2024 | HCP RGPH (CC BY 4.0) |
| Regional climate sequences | 2000–2024 | Open-Meteo archive (ERA5-based), 12 region capitals |
| Earthquakes M4+ | 2000–2024 | USGS (343 events; 22 M5+, 4 M6+) |

Commune codes harmonised with the 2014–2024 crosswalk; names alone are not
used as identifiers. 1,286 communes have matched 2014 commune-level
indicators and enter the predictive models; all 1,503 are scored for 2024.

## Model comparison (spatial GroupKFold by province)

Target: 2024 vulnerability index. Inputs: 2014 HCP indicators + 2000–2023
climate sequences/aggregates.

| Model | MAE | RMSE | R² |
|---|---:|---:|---:|
| Ridge (linear baseline) | 0.0443 | 0.0584 | 0.708 |
| Random Forest | **0.0412** | **0.0551** | **0.739** |
| XGBoost | 0.0415 | 0.0557 | 0.733 |
| LSTM (temporal experiment) | 0.0476 | 0.0627 | 0.663 |

Honest result: tree ensembles beat the LSTM at this sample size, as
expected. The LSTM remains an experimental temporal model; more labelled
years would be needed for it to compete.

## Case study: Fès-Meknès

194 communes; 65 Critical/High priority in 2024. Highest: Talzemt (0.603),
Tainaste (0.598), Brarha and El Gouzate (0.569) — urgent needs dominated by
water, sanitation, livelihoods and education access. Mean annual
precipitation at Fès 2000–2024: 504 mm; driest years 2005 (322 mm) and
2017 (327 mm). Preparedness implication: water/sanitation investment plus
livelihood support in the highest-ranked rural communes, verified locally.

## Limitations

Regional (capital-point) climate, not commune-level CHIRPS/ERA5-Land
extraction yet; vulnerability index weights are published and transparent
but normative; no commune-level poverty target integrated yet (HCP
2004–2014 poverty file is the next addition); response-capacity indicators
(health facilities, emergency services) not yet included.
