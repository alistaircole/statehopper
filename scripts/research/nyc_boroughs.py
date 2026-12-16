# Replace New York City with its five boroughs (Alistair, December 16, 2026, 9:31 am ET).
# Each borough is a county: population (Census PEP 2024), ACS 2020-24 (county), 2024 vote (MIT county),
# NOAA nClimDiv county climate, FEMA NRI county ratings. Distances come from compute_distances.py.
import json,csv,collections
B=[  # name, county fips, county name, lat, lon, coords note, setting, community school districts
 ('Manhattan','36061','New York County',40.7549,-73.9840,'Midtown point (chosen by StateHopper)','city',[1,2,3,4,5,6]),
 ('Brooklyn','36047','Kings County',40.6782,-73.9442,'Center of the borough (chosen by StateHopper)','city',list(range(13,24))+[32]),
 ('Queens','36081','Queens County',40.7282,-73.7949,'Center of the borough (chosen by StateHopper)','city',list(range(24,31))),
 ('Bronx','36005','Bronx County',40.8448,-73.8648,'Center of the borough (chosen by StateHopper)','city',list(range(7,13))),
 ('Staten Island','36085','Richmond County',40.5795,-74.1502,'Center of the borough (chosen by StateHopper)','suburb',[31])]
t=json.load(open('towns.json'))
i=[n for n,r in enumerate(t) if r['state']=='New York' and r['town']=='New York']
if not i: raise SystemExit('New York City already split')
i=i[0]; nyc=t[i]
pop={}
for r in csv.DictReader(open('raw/sub-est2024.csv',encoding='latin-1')):
    if r['SUMLEV']=='050' and r['STATE']=='36': pop['36'+r['COUNTY']]=(int(r['ESTIMATESBASE2020']),int(r['POPESTIMATE2024']))
acs=json.load(open('raw/nyc_borough_acs5_2024.json'))
vote=json.load(open('raw/county/county2024_summary.json'))
nri=json.load(open('raw/fema/nri_county_ratings.json'))
TXT={'VH':'Very high','RH':'Relatively high','RM':'Relatively moderate','RL':'Relatively low','VL':'Very low','NA':'Not applicable','NR':'No rating'}
LOW={'RL','VL','NA'}
def clim(co):
    out={}
    for fn,key,f in [('raw/noaa/tmax.txt','july_avg_high_f',lambda v:v[6]),('raw/noaa/tmin.txt','jan_avg_low_f',lambda v:v[0]),('raw/noaa/pcpn.txt','annual_precip_in',sum)]:
        vals=[f([float(x) for x in l[11:].split()]) for l in open(fn) if l[:5]=='30'+co[2:] and 1991<=int(l[7:11])<=2020]
        assert len(vals)==30,(co,fn,len(vals)); out[key]=round(sum(vals)/30,1)
    return dict(out,area_fips=co,source='NOAA NCEI nClimDiv county data, 1991-2020 averages')
new=[]
for name,f,cn,la,lo,note,setting,csd in B:
    b,p=pop[f]; v=vote[f]; h=nri[f]
    m={k:nyc['must_haves'][k] for k in ('no_state_income_tax','no_state_tax_on_social_security')}
    m.update(low_hurricane_risk=h[1] in LOW,low_wildfire_risk=h[2] in LOW,low_flood_risk=h[3] in LOW and h[4] in LOW)
    new.append(dict(state='New York',town=name,census_name=(f'{cn} (the Bronx, New York City)' if name=='Bronx' else f'{cn} (the borough of {name}, New York City)'),sumlev='050',state_fips='36',place='00000',cousub='00000',
        geoid=f,pop2024=p,change_2020_24=round((p-b)/b*100,1),kind='big city',setting=setting,lat=la,lon=lo,coords_note=note,
        borough_of='New York City',community_school_districts=csd,county_fips=f,county_name=cn,
        acs_2020_24=acs[f],county_vote_2024=dict(dem_pct=round(v['dem']/v['total']*100,1),rep_pct=round(v['rep']/v['total']*100,1),total_votes=v['total'],area=cn),
        climate_1991_2020=clim(f),
        hazards=dict(source='FEMA National Risk Index, December 2025 (county)',overall=TXT[h[0]],hurricane=TXT[h[1]],wildfire=TXT[h[2]],coastal_flood=TXT[h[3]],inland_flood=TXT[h[4]]),
        must_haves=m,
        school_district=dict(leaid='3620580',name='New York City Department of Education',type='unified',finance_fy2024=nyc['school_district']['finance_fy2024'],
            note='New York City is one school system with 32 community school districts; elementary schools are zoned by address, most middle schools and all high schools are chosen by application')))
t[i:i+1]=new
json.dump(t,open('towns.json','w'),indent=0)
o=json.load(open('sheet_order.json')); j=o.index(['New York','New York']); o[j:j+1]=[['New York',b[0]] for b in B]
json.dump(o,open('sheet_order.json','w'))
print(len(t),len(o))
for r in new: print(r['town'],r['pop2024'],r['change_2020_24'],r['acs_2020_24']['median_rent'],r['county_vote_2024'],r['climate_1991_2020']['july_avg_high_f'],r['hazards']['coastal_flood'],r['must_haves'])
