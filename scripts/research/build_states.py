import json, csv, collections
R='raw/state/'
FIPS={}
acs=json.load(open(R+'acs1_2024.json')); h=acs[0]
S={}
for row in acs[1:]:
    d=dict(zip(h,row)); f=d['state']
    if f=='72': continue
    S[f]=dict(fips=f,name=d['NAME'],median_household_income=int(d['B19013_001E']),median_home_value=int(d['B25077_001E']),median_rent=int(d['B25064_001E']),
      poverty_rate=round(int(d['B17001_002E'])/int(d['B17001_001E'])*100,1),median_age=float(d['B01002_001E']))
sub=json.load(open(R+'acs1_subject_2024.json')); h=sub[0]
for row in sub[1:]:
    d=dict(zip(h,row))
    if d['state'] in S: S[d['state']]['uninsured_rate']=float(d['S2701_C05_001E']); S[d['state']]['bachelors_or_higher_25plus']=float(d['S1501_C02_015E'])
# population & migration
for r in csv.DictReader(open('raw/nst-est2024-alldata.csv',encoding='latin-1')):
    f=r['STATE'].zfill(2)
    if r['SUMLEV']=='040' and f in S:
        p20=int(r['ESTIMATESBASE2020']); p24=int(r['POPESTIMATE2024'])
        S[f].update(population_2024=p24,population_change_2020_24_pct=round((p24-p20)/p20*100,1),
          net_domestic_migration_2021_24=sum(int(r[f'DOMESTICMIG{y}']) for y in (2021,2022,2023,2024)))
# RPP
for r in csv.DictReader(open(R+'SARPP_STATE_2008_2025.csv',encoding='latin-1')):
    g=r['GeoFIPS'].strip().strip('"').strip(); 
    if len(g)!=5: continue
    f=g[:2]
    if f in S and r['LineCode'].strip()=='1': S[f]['price_level_2025_us100']=float(r['2025'])
    if f in S and r['LineCode'].strip()=='3': S[f]['housing_price_level_2025_us100']=float(r['2025'])
# unemployment latest
lat={}
for line in open(R+'la_states.txt'):
    p=line.split('\t')
    if len(p)<4 or not p[0].strip().endswith('03') or not p[0].startswith('LASST'): continue
    f=p[0].strip()[5:7]; y=int(p[1]) if p[1].strip().isdigit() else 0; m=p[2].strip()
    if m=='M13' or not m.startswith('M') or p[3].strip() in ('-',''): continue
    k=(y,int(m[1:]))
    if f in S and (f not in lat or k>lat[f][0]): lat[f]=(k,float(p[3]))
for f,(k,v) in lat.items(): S[f]['unemployment_rate']=v; S[f]['unemployment_month']=f'{k[0]}-{k[1]:02d}'
# hospitals
ab2f={}
for r in csv.DictReader(open('raw/2024_Gaz_place_national.txt'),delimiter='\t'):
    ab2f[r['USPS'].strip()]=r['GEOID'][:2]
cnt=collections.defaultdict(lambda:[0,0,0])
for r in csv.DictReader(open(R+'hospitals.csv',encoding='utf-8-sig')):
    f=ab2f.get(r['State'])
    if not f or f not in S: continue
    rt=r['Hospital overall rating']
    if rt.isdigit():
        cnt[f][0]+=1; cnt[f][1]+=int(rt); cnt[f][2]+= int(rt)>=4
for f,(n,s,g) in cnt.items(): S[f].update(hospitals_rated=n,hospital_avg_stars=round(s/n,2),hospitals_4_5_star_pct=round(g/n*100,1))
json.dump(S,open('states.json','w'),indent=1)
print(len(S)); import itertools
for f in ['37','12','25','11','08']: print(json.dumps(S[f]))
missing=collections.Counter(k for v in S.values() for k in ['price_level_2025_us100','unemployment_rate','hospital_avg_stars','population_2024','uninsured_rate'] if k not in v); print('missing',missing)
