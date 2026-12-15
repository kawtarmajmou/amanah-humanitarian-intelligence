"""AMANAH predictive research: estimate 2024 commune vulnerability from
2014 HCP indicators + 2000-2023 regional climate sequences.

Honest design: two census snapshots give ~1,503 commune outcomes, not
36,000 independent labels. Validation is spatially grouped by province.
Earthquakes are exposure only; this system does not predict earthquakes.
Created by Kawtar Majmou.
"""
import csv, gzip, json, math
from pathlib import Path
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor

ROOT = Path(__file__).resolve().parents[1]

def read_gz(path):
    with gzip.open(path, 'rt', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def num(row, key):
    v = row.get(key) if row else None
    try:
        return float(v) if v not in (None, '') else np.nan
    except ValueError:
        return np.nan

def main():
    import morocco_communes as mc
    base = Path(mc.__file__).resolve().parent / 'data'
    communes = read_gz(base / 'attributes/communes.csv.gz')
    cross = {r['code_2024']: r['code_2014'] for r in read_gz(base / 'crosswalk/2014-2024.csv.gz')}
    people14 = {r['code']: r for r in read_gz(base / 'indicators2014/people.csv.gz')
                if r['level'] == 'commune' and r['area'] == 'total' and r['sex'] == 'all'}
    house14 = {r['code']: r for r in read_gz(base / 'indicators2014/households.csv.gz')
               if r['level'] == 'commune' and r['area'] == 'total'}
    target = {r['code']: r for r in csv.DictReader((ROOT / 'data/morocco_commune_vulnerability_2024.csv').open(encoding='utf-8'))}
    climate = list(csv.DictReader((ROOT / 'data/region_climate_2000_2024.csv').open(encoding='utf-8')))
    seq = {}
    for r in climate:
        if int(r['year']) <= 2023:
            seq.setdefault(r['region_code'], []).append(
                [float(r['annual_precipitation_mm']) / 500.0,
                 float(r['mean_daily_tmax_c']) / 40.0,
                 float(r['days_tmax_40c_plus']) / 100.0])
    for k in seq:
        seq[k] = np.array(sorted(seq[k], key=lambda x: x[0]) if False else seq[k], dtype=np.float32)

    rows, X, groups, seqs = [], [], [], []
    for c in communes:
        code14 = cross.get(c['code'], c['code'])
        p, h, t = people14.get(code14), house14.get(code14), target.get(c['code'])
        if not p or not h or not t:
            continue
        dep = sum(num(p, k) or 0 for k in ['age_0_4','age_5_9','age_10_14','age_65_69','age_70_74','age_75_plus'])
        feats = [
            100 - num(h, 'amenities_running_water'), num(h, 'wastewater_other'),
            num(p, 'labour_unemployment_rate'), num(p, 'illiteracy_rate_10_plus'),
            num(p, 'disability_prevalence'), dep,
            (num(h, 'dwelling_type_basic_or_slum') or 0) + (num(h, 'dwelling_type_other') or 0),
            num(h, 'households_people_per_room'), num(h, 'households_distance_to_paved_road_km'),
            num(p, 'education_none'), num(h, 'amenities_electricity'),
            math.log1p(float(c['population_2014'] or 0)),
            1.0 if c['type'] == 'rural' else 0.0,
        ]
        clim = seq[c['region_code']]
        clim_feats = [clim[:,0].mean(), clim[:,0].std(), clim[-5:,0].mean(),
                      clim[:,1].mean(), clim[:,2].mean(), clim[-5:,2].mean()]
        X.append(feats + clim_feats)
        seqs.append(clim)
        groups.append(c['province_code'])
        rows.append({'code': c['code'], 'commune': c['name_fr'], 'region': t['region'],
                     'province_code': c['province_code'],
                     'actual_2024_score': float(t['vulnerability_score'])})
    X = np.array(X, dtype=np.float64)
    y = np.array([r['actual_2024_score'] for r in rows])
    groups = np.array(groups)
    seqs = np.stack(seqs)
    print(f'communes modelled: {len(rows)}; features: {X.shape[1]}; climate steps: {seqs.shape[1]}')

    models = {
        'Ridge (linear baseline)': make_pipeline(SimpleImputer(strategy='median'), StandardScaler(), Ridge(alpha=1.0)),
        'Random Forest': make_pipeline(SimpleImputer(strategy='median'),
                                       RandomForestRegressor(n_estimators=400, min_samples_leaf=3, n_jobs=-1, random_state=42)),
        'XGBoost': make_pipeline(SimpleImputer(strategy='median'),
                                 XGBRegressor(n_estimators=500, max_depth=4, learning_rate=0.04,
                                              subsample=0.85, colsample_bytree=0.85, random_state=42, n_jobs=-1)),
    }
    gkf = GroupKFold(n_splits=5)
    results, preds = {}, {}
    for name, model in models.items():
        pred = np.zeros_like(y)
        for tr, te in gkf.split(X, y, groups):
            model.fit(X[tr], y[tr]); pred[te] = model.predict(X[te])
        preds[name] = pred
        results[name] = {'MAE': round(float(mean_absolute_error(y, pred)), 4),
                         'RMSE': round(float(math.sqrt(mean_squared_error(y, pred))), 4),
                         'R2': round(float(r2_score(y, pred)), 4)}
        print(name, results[name])

    # LSTM temporal experiment: climate sequence + static 2014 features
    import torch
    from torch import nn
    torch.manual_seed(42)
    static = np.nan_to_num(X[:, :13], nan=np.nanmedian(X[:, :13], axis=0))
    static = (static - static.mean(0)) / (static.std(0) + 1e-9)
    class Net(nn.Module):
        def __init__(self):
            super().__init__()
            self.lstm = nn.LSTM(3, 24, batch_first=True)
            self.head = nn.Sequential(nn.Linear(24 + 13, 32), nn.ReLU(), nn.Dropout(0.2), nn.Linear(32, 1))
        def forward(self, s, x):
            _, (h, _) = self.lstm(s)
            return self.head(torch.cat([h[-1], x], dim=1)).squeeze(1)
    pred = np.zeros_like(y)
    for tr, te in gkf.split(X, y, groups):
        net = Net(); opt = torch.optim.AdamW(net.parameters(), lr=2e-3, weight_decay=1e-3)
        S = torch.tensor(seqs); A = torch.tensor(static, dtype=torch.float32); Y = torch.tensor(y, dtype=torch.float32)
        for epoch in range(120):
            net.train(); opt.zero_grad()
            loss = nn.functional.mse_loss(net(S[tr], A[tr]), Y[tr])
            loss.backward(); opt.step()
        net.eval()
        with torch.no_grad():
            pred[te] = net(S[te], A[te]).numpy()
    preds['LSTM (temporal experiment)'] = pred
    results['LSTM (temporal experiment)'] = {
        'MAE': round(float(mean_absolute_error(y, pred)), 4),
        'RMSE': round(float(math.sqrt(mean_squared_error(y, pred))), 4),
        'R2': round(float(r2_score(y, pred)), 4)}
    print('LSTM', results['LSTM (temporal experiment)'])

    best = min(results, key=lambda k: results[k]['MAE'])
    with (ROOT / 'data/model_estimates_2024.csv').open('w', newline='', encoding='utf-8') as f:
        fields = list(rows[0]) + [f'estimate_{k.split()[0].lower()}' for k in preds] + ['best_model']
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for i, r in enumerate(rows):
            w.writerow({**r, **{f'estimate_{k.split()[0].lower()}': round(float(v[i]), 4) for k, v in preds.items()},
                        'best_model': best})
    (ROOT / 'reports/model_results.json').write_text(json.dumps(
        {'communes': len(rows), 'validation': 'GroupKFold by province (spatial)',
         'target': '2024 vulnerability index from HCP RGPH 2024',
         'inputs': '2014 HCP indicators + 2000-2023 regional climate sequences',
         'results': results, 'best_model_by_MAE': best}, indent=2), encoding='utf-8')
    print('best:', best)

if __name__ == '__main__':
    main()
