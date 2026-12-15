# Predictive Modelling of Socioeconomic Vulnerability and Climate-Related Humanitarian Risk at Commune Level: Evidence from Morocco

**Kawtar Majmou** — AMANAH research project

## Abstract
We assess socioeconomic vulnerability for all 1,503 Moroccan communes using
HCP RGPH 2024 census indicators, and test whether 2014 indicators plus
2000–2023 regional climate sequences can estimate the 2024 composite
vulnerability index. With spatially grouped validation by province on 1,286
matched communes, Random Forest performs best (MAE 0.0412, R² 0.739),
followed by XGBoost, Ridge and an LSTM temporal experiment. Results are
experimental and await independent reproduction.

## Research problem
Can historical socioeconomic and climate data identify communes at increased
risk of humanitarian vulnerability, to support fair preparedness planning?

## Data and methodology
HCP RGPH 2014/2024 commune indicators (CC BY 4.0), codes harmonised via the
2014–2024 crosswalk; regional climate 2000–2024; USGS earthquake exposure.
The 2024 target is a transparent weighted composite index (water 18%,
wastewater 12%, unemployment 14%, illiteracy 14%, disability 8%, dependent
age 10%, precarious dwelling 10%, crowding 7%, road distance 7%). Inputs use
only 2014 indicators and climate to 2023: no 2024 leakage. Uncertainty
intervals are estimate ±0.071 (1.28 × RMSE), 82.9% empirical coverage.

## Predictive model comparison
Ridge MAE 0.0443 R² 0.708 · Random Forest 0.0412 / 0.739 · XGBoost 0.0415 /
0.733 · LSTM 0.0476 / 0.663. Tree ensembles beat the LSTM at this sample
size; two census snapshots give ~1,503 outcomes, not 36,000 labels.

## Spatial analysis and Fès-Meknès case study
Highest composite scores: Taghzout 0.627 nationally; in Fès-Meknès (194
communes, 65 Critical/High) Talzemt 0.603, Tainaste 0.598, Brarha and
El Gouzate 0.569. These are composite index scores, not field assessments;
local validation is required before operational claims.

## Ethical considerations
Hazard, exposure, vulnerability and response capacity are separated.
Earthquakes are exposure, never predicted.

## Limitations and future work
Regional climate resolution (commune CHIRPS next), normative index weights,
no response-capacity indicators yet, HCP 2004–2014 poverty integration and
SHAP explainability planned.
