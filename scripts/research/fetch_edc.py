import json,csv,io,urllib.request,urllib.parse,time,concurrent.futures as cf
meta=json.load(open('raw/edc/meta.json'))['states']
t=json.load(open('towns.json')); S=json.load(open('states.json')); f2a={f:v['abbr'] for f,v in S.items()}
def get(params):
    u='https://api.eddatacenter.org/api/data/4.0/rows?'+urllib.parse.urlencode(params)
    for i in range(4):
        try:
            with urllib.request.urlopen(u,timeout=180) as r: return list(csv.DictReader(io.StringIO(r.read().decode('utf-8'))))
        except Exception as e: err=e; time.sleep(3*(i+1))
    print('FAIL',params,err); return None
def year_for(st):
    ys=[int(y) for y in meta.get(st,[]) if int(y)<=2025]; return max(ys) if ys else None
def prof(rows):
    n=p=0; years=set()
    for r in rows or []:
        if r['Subject'] in ('ela','math') and r['GradeLevel'] in ('G03','G04','G05','G06','G07','G08') and r['StudentSubGroup']=='All Students':
            try: tt=float(r['StudentSubGroup_TotalTested']); pc=float(r['ProficientOrAbove_percent'])
            except: continue
            n+=tt; p+=tt*pc; years.add(r['SchYear'])
    return (round(p/n*100,1) if n else None, int(n), sorted(years))
states=sorted({f2a[r['geoid'][:2] if r['geoid']!='32082' else '12'] for r in t})
SP={}
def do_state(st):
    y=year_for(st); rows=get(dict(state=st,year=y,data_level='State',student_group='All Students',format='csv',limit=10000)); return st,y,prof(rows)
with cf.ThreadPoolExecutor(6) as ex:
    for st,y,p in ex.map(do_state,states): SP[st]=dict(year=y,pct_proficient=p[0],tested=p[1],sch_year=p[2])
def do_dist(r):
    st=f2a[r['school_district']['leaid'][:2]]; y=SP[st]['year']
    rows=get(dict(state=st,year=y,nces_district_id=r['school_district']['leaid'],student_group='All Students',format='csv',limit=10000))
    return r['state'],r['town'],prof([x for x in (rows or []) if x['DataLevel']=='District'])
D={}
with cf.ThreadPoolExecutor(6) as ex:
    for s,tn,p in ex.map(do_dist,t): D[(s,tn)]=p
for r in t:
    st=f2a[r['school_district']['leaid'][:2]]; p=D[(r['state'],r['town'])]
    r['school_district']['tests_grades3_8']=dict(pct_proficient=p[0],tested=p[1],state_pct_proficient=SP[st]['pct_proficient'],school_year=(p[2] or SP[st]['sch_year']),source='Education Data Center (Brown University), State Assessment Data Repository v4.0, ODC-By 1.0')
json.dump(t,open('towns.json','w'),indent=0); json.dump(SP,open('raw/edc/state_prof.json','w'),indent=1)
print('states',{k:(v['year'],v['pct_proficient']) for k,v in SP.items()})
print('missing',[(r['town'],r['state']) for r in t if r['school_district']['tests_grades3_8']['pct_proficient'] is None])
