# Builds schools.csv (the Sheet's Schools tab) from towns.json, in sheet_order.json order.
import csv,json
t={(r['state'],r['town']):r for r in json.load(open('towns.json'))}
order=json.load(open('sheet_order.json'))
sea={r['STATE_NAME']:r['NUMERIC_VALUE'] for r in csv.DictReader(open('raw/ed/abs2223/x/SY2223_DG814PCT_SEA_082724.csv',encoding='utf-8-sig'))}
old={(r['State'],r['Town']):r['Notes'] for r in csv.DictReader(open('schools.csv'))} if True else {}
H=['State','Town','School district','SchoolHop in state (1-10)','In state','SchoolHop national (1-10)','Nationally',
 'Grade 3-8 reading and math: % passing state tests (2025)','State % passing','National-equivalent % passing (adjusted with NAEP)',
 'High school graduation rate (2022-23)','Chronic absence: % of students missing 10%+ of school days (2022-23)','State chronic absence %',
 'Students per teacher (2024-25)','State students per teacher','Spending per student (FY2024)','State spending per student','Notes']
state_ratio={}
for r in t.values():
    c=r['school_district'].get('ccd_2024_25')
    if c and c.get('state_students_per_teacher'): state_ratio[r['state']]=c['state_students_per_teacher']
rows=[H]
for st,tn in order:
    r=t[(st,tn)]; sd=r['school_district']; h=sd['schoolhop']; c=sd.get('ccd_2024_25') or {}; f=sd.get('finance_fy2024') or {}
    notes=[]
    base=old.get((st,tn),'') or ''
    if base and not base.startswith('Graduation rate is for'): notes.append(base.split(' Graduation rate is for')[0])
    if h.get('grad_rate_from'): notes.append(f"Graduation rate is for {h['grad_rate_from']}, where the town's teens go to high school.")
    name=sd['name']
    if r.get('borough_of'):
        ds=sd['community_school_districts']
        name=f"NYC Department of Education: community school district{'s' if len(ds)>1 else ''} {', '.join(str(d['district']) for d in ds)}"
        notes=["Borough score combines its community school districts. Spending is citywide and isn't in NYC scores. By district (in state / nationally): "+'; '.join(f"{d['district']}: {d['in_state']['score']} {d['in_state']['label']} / {d['national']['score']} {d['national']['label']}" for d in ds)+". Elementary schools are zoned by address; most middle schools and all high schools are by application."]
    rows.append([st,tn,name,h['in_state']['score'],h['in_state']['label'],h['national']['score'],h['national']['label'],
        h['test_pass_rate'],h['state_test_pass_rate'],h['naep_equivalent_pass_rate'],h['grad_rate_2022_23'] or '',h['chronic_absence_pct_2022_23'],sea.get(st.upper(),''),
        c.get('students_per_teacher',''),state_ratio.get(st,''),f.get('current_spending_per_pupil',''),f.get('state_per_pupil',''),' '.join(notes)])
csv.writer(open('schools_new.csv','w',newline='')).writerows(rows)
print(len(rows)-1)
