import json,csv,io,urllib.request,urllib.parse,re,time
def get(p):
    u='https://api.eddatacenter.org/api/data/4.0/rows?'+urllib.parse.urlencode(p)
    for i in range(4):
        try: return list(csv.DictReader(io.StringIO(urllib.request.urlopen(u,timeout=300).read().decode())))
        except Exception as e: time.sleep(3)
    return []
def num(s):
    s=(s or '').strip()
    m=re.match(r'^([\d.]+)\s*-\s*([\d.]+)$',s)
    if m: return (float(m.group(1))+float(m.group(2)))/2
    try: return float(s)
    except: return None
def prof(rows,level):
    n=p=0; k=0; ps=[]
    for r in rows:
        if r['DataLevel']!=level or r['StudentSubGroup']!='All Students' or r['Subject'] not in ('ela','math') or r['GradeLevel'] not in ('G03','G04','G05','G06','G07','G08'): continue
        pc=num(r['ProficientOrAbove_percent'])
        if pc is None: continue
        if pc>1: pc=pc/100
        tt=num(r['StudentSubGroup_TotalTested'])
        if tt: n+=tt; p+=tt*pc
        else: ps.append(pc)
    if n: return round(p/n*100,1), int(n)
    if ps: return round(sum(ps)/len(ps)*100,1), 0
    return None,0
t=json.load(open('towns.json')); SP=json.load(open('raw/edc/state_prof.json'))
s=get(dict(state='NH',year=2025,data_level='State',student_group='All Students',format='csv',limit=10000)); SP['NH']['pct_proficient']=prof(s,'State')[0]
json.dump(SP,open('raw/edc/state_prof.json','w'),indent=1)
nyc=get(dict(state='NY',year=2025,data_level='District',student_group='All Students',format='csv',limit=100000))
boro=('New York County','Kings County','Bronx County','Queens County','Richmond County')
nycrows=[r for r in nyc if r['DistName'].startswith('NYC GEOG DIST') and r['DistCountyName'] in boro]
ab={'Arizona':'AZ','New Hampshire':'NH','Vermont':'VT','Wyoming':'WY','New York':'NY'}
for r in t:
    T=r['school_district']['tests_grades3_8']; st=ab.get(r['state'])
    if T['pct_proficient'] is not None and r['state']!='New Hampshire': continue
    if r['town']=='New York' and r['state']=='New York':
        v=prof(nycrows,'District'); T['note']='New York City: all 32 geographic districts'
    else:
        rows=get(dict(state=st,year=2025,nces_district_id=r['school_district']['leaid'],student_group='All Students',format='csv',limit=10000))
        v=prof(rows,'District')
        if v[0] is None: v=prof(rows,'School'); T['note']='Built from school-level results'
        if v[1]==0 and v[0] is not None: T['note']=(T.get('note','')+'; counts suppressed, simple average of grade results').strip('; ')
    T['pct_proficient'],T['tested']=v; T['state_pct_proficient']=SP[st]['pct_proficient']
    print(r['town'],r['state'],v,T['state_pct_proficient'],T.get('note',''))
json.dump(t,open('towns.json','w'),indent=0)
print('still missing',[r['town'] for r in t if r['school_district']['tests_grades3_8']['pct_proficient'] is None])
