# AMANAH — Humanitarian Needs Assessment & Early Warning Platform

**AMANAH** (أمانة, "trust / responsibility") is an AI-for-good portfolio project that helps humanitarian organisations identify vulnerable communities, assess urgent needs and prioritise assistance fairly and transparently, with a focus on Morocco.

> **Data honesty:** The sample dataset in this repository is **synthetic and illustrative**. It does not represent real affected communities and must never be used for real aid decisions. The method is designed to be re-run on verified public data (for example HDX, OCHA, World Bank, INFORM) with sources and licences recorded.

## The problem

During floods, droughts, earthquakes and extreme heat, humanitarian teams face three problems: incomplete information about affected communities, difficulty identifying who needs urgent help first, and limited resources that must be distributed fairly.

## What AMANAH does

1. **Vulnerability scoring** — a transparent weighted score per community from hazard exposure, access to water/healthcare, poverty, displacement and infrastructure damage.
2. **Needs assessment** — flags urgent needs across food, water, shelter, healthcare and sanitation.
3. **Early warning risk** — combines hazard exposure and vulnerability into a preparedness priority level.
4. **Fair aid prioritisation** — ranks communities by urgency with an explanation for every rank, never a black box.
5. **Multilingual information** — key messages in Arabic, French and English.

## Responsible AI principles

- The system **supports** human decision-makers; it never decides aid eligibility alone.
- Every score is explainable: weights are published in `models/vulnerability_model.py`.
- No personal data is collected or stored in this prototype.
- Missing data is flagged, never silently filled with estimates.
- Fairness check: rankings are reviewed for regional bias before use.

## Repository structure

```text
data/sample_community_data.csv   Synthetic illustrative community data
models/vulnerability_model.py    Transparent scoring, needs and prioritisation logic
app/dashboard.py                 Streamlit dashboard (optional dependency)
app/messages.py                  Arabic / French / English humanitarian messages
research/methodology.md          Method, research questions and limitations
research/ethical_considerations.md
reports/sample_assessment.md     Generated sample assessment report
tests/test_model.py              Unit tests
```

## How to run

```bash
python3 models/vulnerability_model.py
python3 -m pytest tests/        # or: python3 tests/test_model.py
streamlit run app/dashboard.py  # optional, needs: pip install streamlit
```

The core model uses only the Python standard library.

## Research questions

1. Can data-driven vulnerability assessment help identify communities requiring urgent assistance?
2. How can AI support needs assessment without introducing discrimination?
3. How can digital tools improve transparency and fairness of aid distribution?
4. What happens when humanitarian data is incomplete or unreliable?

## Author

Kawtar Majmou — B.Eng. Software Engineering, Sichuan University
Portfolio: https://kawtar-majmou.netlify.app
GitHub: https://github.com/kawtarmajmou
LinkedIn: https://www.linkedin.com/in/kawtar-majmou-064786204/

## Real-data version (Morocco, 2024)

AMANAH now runs on **real data**: HCP RGPH 2024 census indicators for all
**1,503 communes** of Morocco, reusable under CC BY 4.0.

- `data/morocco_commune_vulnerability_2024.csv` — every commune scored and ranked
- `reports/real_data_assessment_2024.md` — highest-vulnerability communes and regional summary
- `app/index.html` — searchable dashboard of the top 100 communes
- `models/build_real_data.py` — reproducible pipeline (`pip install morocco-communes`)

Created by **Kawtar Majmou**.

## Predictive research version

**AMANAH — An AI-Driven Geospatial Framework for Predicting Socioeconomic
Vulnerability and Assessing Climate-Related Humanitarian Risks in Morocco**

Estimate 2024 commune vulnerability from 2014 HCP indicators + 2000–2023
climate sequences; spatially grouped validation by province; Ridge, Random
Forest, XGBoost and an LSTM temporal experiment compared honestly
(Random Forest best: MAE 0.0412, R² 0.739). Earthquakes are exposure only —
AMANAH does not predict earthquakes. Full report:
`reports/predictive_research_report.md`.

## Reproduce the results

```bash
pip install -r requirements.txt
python models/build_real_data.py
python models/train_predictive_models.py
```

Expected output: 1,286 communes; Random Forest MAE 0.0412, RMSE 0.0551,
R² 0.7394 (spatial GroupKFold by province). Humanitarian recommendations
in the dashboard are indicative, not field-verified.
