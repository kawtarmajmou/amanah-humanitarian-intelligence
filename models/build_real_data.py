"""Build AMANAH real-data commune vulnerability table from HCP RGPH 2024.

Install the open data package first: pip install morocco-communes
Data: Haut-Commissariat au Plan (HCP), RGPH 2024, CC BY 4.0.
"""
import gzip,csv,json
from pathlib import Path
import morocco_communes as _mc
base=Path(_mc.__file__).resolve().parent/'data'
root=Path.home()/'workspace/github-projects/amanah-humanitarian-intelligence'
def read(p):
 with gzip.open(p,'rt',encoding='utf-8') as f: return list(csv.DictReader(f))
communes=read(base/'attributes/communes.csv.gz')
regions={r['code']:r['name_fr'] for r in read(base/'attributes/regions.csv.gz')}
people={r['code']:r for r in read(base/'indicators/people.csv.gz') if r['level']=='commune' and r['area']=='total' and r['sex']=='all'}
house={r['code']:r for r in read(base/'indicators/households.csv.gz') if r['level']=='commune' and r['area']=='total'}
def num(r,k):
 v=r.get(k) if r else None
 try: return float(v) if v not in (None,'') else None
 except: return None
rows=[]
for c in communes:
 p=people.get(c['code']); h=house.get(c['code'])
 if not p or not h: continue
 vals={
  'no_running_water': 100-num(h,'amenities_running_water') if num(h,'amenities_running_water') is not None else None,
  'unsafe_wastewater': num(h,'wastewater_other'),
  'unemployment': num(p,'labour_unemployment_rate'),
  'illiteracy': num(p,'illiteracy_rate_10_plus'),
  'disability': num(p,'disability_prevalence'),
  'dependent_age_share': sum(num(p,k) or 0 for k in ['age_0_4','age_5_9','age_10_14','age_65_69','age_70_74','age_75_plus']),
  'precarious_dwelling': (num(h,'dwelling_type_basic_or_slum') or 0)+(num(h,'dwelling_type_other') or 0),
  'crowding_people_per_room': num(h,'households_people_per_room'),
  'distance_paved_road_km': num(h,'households_distance_to_paved_road_km'),
 }
 # scale to 0-1; disability /10, crowding /3, distance /20 capped
 scaled={
  'no_running_water': vals['no_running_water']/100 if vals['no_running_water'] is not None else None,
  'unsafe_wastewater': vals['unsafe_wastewater']/100 if vals['unsafe_wastewater'] is not None else None,
  'unemployment': vals['unemployment']/100 if vals['unemployment'] is not None else None,
  'illiteracy': vals['illiteracy']/100 if vals['illiteracy'] is not None else None,
  'disability': min(vals['disability']/10,1) if vals['disability'] is not None else None,
  'dependent_age_share': vals['dependent_age_share']/100,
  'precarious_dwelling': vals['precarious_dwelling']/100,
  'crowding': min(vals['crowding_people_per_room']/3,1) if vals['crowding_people_per_room'] is not None else None,
  'road_distance': min(vals['distance_paved_road_km']/20,1) if vals['distance_paved_road_km'] is not None else None,
 }
 weights={'no_running_water':.18,'unsafe_wastewater':.12,'unemployment':.14,'illiteracy':.14,'disability':.08,'dependent_age_share':.10,'precarious_dwelling':.10,'crowding':.07,'road_distance':.07}
 avail={k:v for k,v in scaled.items() if v is not None}
 score=sum(avail[k]*weights[k] for k in avail)/sum(weights[k] for k in avail)
 drivers=sorted(avail,key=lambda k:avail[k]*weights[k],reverse=True)[:3]
 needs=[]
 if vals['no_running_water'] is not None and vals['no_running_water']>=40: needs.append('water')
 if vals['unsafe_wastewater'] is not None and vals['unsafe_wastewater']>=40: needs.append('sanitation')
 if vals['unemployment'] is not None and vals['unemployment']>=25: needs.append('livelihoods')
 if vals['illiteracy'] is not None and vals['illiteracy']>=40: needs.append('education access')
 if vals['precarious_dwelling']>=20: needs.append('shelter')
 if vals['distance_paved_road_km'] is not None and vals['distance_paved_road_km']>=5: needs.append('access / transport')
 level='Critical' if score>=.55 else 'High' if score>=.45 else 'Medium' if score>=.35 else 'Monitor'
 rows.append({
  'code':c['code'],'commune':c['name_fr'],'commune_ar':c['name_ar'],'region':regions.get(c['region_code'],c['region_code']),
  'type':c['type'],'population_2024':c['population_2024'],'households_2024':c['households_2024'],
  **{k:(round(v,2) if v is not None else '') for k,v in vals.items()},
  'vulnerability_score':round(score,3),'priority_level':level,'urgent_needs':'; '.join(needs),'main_drivers':'; '.join(drivers),
  'indicators_used':len(avail)})
rows.sort(key=lambda r:r['vulnerability_score'],reverse=True)
for i,r in enumerate(rows,1): r['rank']=i
fields=['rank','code','commune','commune_ar','region','type','population_2024','households_2024','no_running_water','unsafe_wastewater','unemployment','illiteracy','disability','dependent_age_share','precarious_dwelling','crowding_people_per_room','distance_paved_road_km','vulnerability_score','priority_level','urgent_needs','main_drivers','indicators_used']
with (root/'data/morocco_commune_vulnerability_2024.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
# regional summary population-weighted
from collections import defaultdict
reg=defaultdict(list)
for r in rows: reg[r['region']].append(r)
lines=['# AMANAH Real-Data Assessment — Morocco 2024','',
'Created by **Kawtar Majmou**. Source: Haut-Commissariat au Plan (HCP), RGPH 2024 census indicators, reusable under CC BY 4.0. Processed commune tables via the open morocco-communes dataset (HCP data, CC BY 4.0).','',
f'Communes scored: **{len(rows)}** of 1,503. Score is a transparent weighted index (0–1); see `research/methodology.md`. It supports preparedness planning and must not be used alone for aid eligibility.','',
'## Highest-vulnerability communes','',
'| Rank | Commune | Region | Population | Score | Priority | Urgent needs |','|---:|---|---|---:|---:|---|---|']
for r in rows[:25]:
 lines.append(f"| {r['rank']} | {r['commune']} | {r['region']} | {int(float(r['population_2024'])):,} | {r['vulnerability_score']:.3f} | {r['priority_level']} | {r['urgent_needs'] or 'none flagged'} |")
lines+=['','## Regional summary (population-weighted mean score)','','| Region | Communes | Population | Mean score | Critical/High communes |','|---|---:|---:|---:|---:|']
summary=[]
for name,rs in reg.items():
 pop=sum(float(r['population_2024'] or 0) for r in rs)
 mean=sum(r['vulnerability_score']*float(r['population_2024'] or 0) for r in rs)/pop if pop else 0
 summary.append((mean,name,len(rs),pop,sum(1 for r in rs if r['priority_level'] in ('Critical','High'))))
for mean,name,n,pop,crit in sorted(summary,reverse=True):
 lines.append(f"| {name} | {n} | {int(pop):,} | {mean:.3f} | {crit} |")
lines+=['','## Interpretation','',
'High scores concentrate where several deprivations overlap: lack of running water, unsafe wastewater, illiteracy, unemployment and precarious housing. Preparedness should combine water/sanitation investment, livelihoods and access improvements, verified locally before any operational decision.']
(root/'reports/real_data_assessment_2024.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(len(rows),'communes')
for r in rows[:10]: print(r['rank'],r['commune'],r['region'],r['vulnerability_score'],r['priority_level'],r['urgent_needs'])
print('regions')
for s in sorted(summary,reverse=True): print(s)
