# Methodology

## Approach

Each community receives a vulnerability score between 0 and 1: a weighted
sum of hazard exposure, water and healthcare access deficits, poverty,
displacement, infrastructure damage, food insecurity and shelter damage.
Weights are published in the model code so rankings can be reproduced,
debated and adjusted with humanitarian partners.

Urgent needs are flagged with explicit thresholds (for example water access
below 40%). Priority levels are Critical, High, Medium and Monitor.

## Why not a black-box model first?

In humanitarian settings, explainability is a safety feature. A transparent
score that field staff can challenge is more responsible than a complex model
trained on incomplete data. Machine learning can be added later for tasks
such as damage detection from imagery, with human verification.

## Limitations

- Sample data is synthetic; real deployment requires verified sources.
- Weights reflect judgement and must be validated with local partners.
- Community averages hide household-level differences.
- Scores must never be the sole basis for aid eligibility.

## Real-data index (2024)

Components and weights: no running water 18%, unsafe wastewater 12%,
unemployment 14%, illiteracy 14%, disability prevalence 8% (scaled /10),
dependent-age share 10%, precarious dwelling 10%, crowding 7% (people per
room /3, capped), distance to paved road 7% (/20 km, capped; rural communes).
Missing components are excluded and weights renormalised; `indicators_used`
records coverage per commune. Source: HCP RGPH 2024 (CC BY 4.0), processed
tables via the open morocco-communes dataset.
