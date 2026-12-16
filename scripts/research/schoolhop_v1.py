import json,glob,os,re,math,csv,collections,openpyxl
from statistics import NormalDist
N=NormalDist()
S=json.load(open('states.json')); ab2f={v['abbr']:f for f,v in S.items()}
def num(s):
    s=(s or '').strip(); m=re.match(r'^([\d.]+)\s*-\s*([\d.]+)$',s)
    if m: return (float(m.group(1))+float(m.group(2)))/2
    try: return float(s)
    except: return None
# 1. district test proficiency, all districts
D={}
for fn in [f for f in glob.glob('raw/edc/all/*.json') if not f.endswith('VT.json')]+['raw/edc/VT_school.json']:
    st=os.path.basename(fn)[:2]; seen=set(); agg=collections.defaultdict(lambda:[0.0,0.0,[] ,'',''])
    for r in json.load(open(fn)):
        k=(r['NCESDistrictID'],r.get('NCESSchoolID',''),r['Subject'],r['GradeLevel'])
        if k in seen: continue
        seen.add(k); pc=num(r['ProficientOrAbove_percent'])
        if pc is None: continue
        if pc>1: pc/=100
        a=agg[r['NCESDistrictID']]; a[3]=r['DistName']; a[4]=r['DistCharter']; tt=num(r['StudentSubGroup_TotalTested'])
        if tt: a[0]+=tt; a[1]+=tt*pc
        else: a[2].append(pc)
    for lea,(n,p,ps,name,ch) in agg.items():
        if not lea: continue
        rate=p/n if n else (sum(ps)/len(ps) if ps else None)
        if rate is None: continue
        D[lea]=dict(state=st,name=name,charter=ch,tested=n,prof=rate)
# NYC: its 32 geographic (community school) districts are ranked as districts in their own right (decision Dec 16, 9:31 am)
# 2. state test proficiency (tested-weighted over districts) and NAEP 2024 % proficient
SP={st:sum(v['tested']*v['prof'] for v in D.values() if v['state']==st)/max(1,sum(v['tested'] for v in D.values() if v['state']==st)) for st in {v['state'] for v in D.values()}}
NA=collections.defaultdict(list)
for fn in glob.glob('raw/state/naep_ap_*.json'):
    for x in json.load(open(fn))['result']: NA[x['jurisdiction']].append(x['value']/100)
NAEP={k:sum(v)/len(v) for k,v in NA.items()}
clip=lambda x:min(max(x,0.005),0.995)
for v in D.values():
    st=v['state']
    if st in NAEP and SP.get(st):
        z=N.inv_cdf(clip(v['prof']))-N.inv_cdf(clip(SP[st])); v['naep_equiv']=N.cdf(N.inv_cdf(clip(NAEP[st]))+z)
# 3. students per teacher and spending for all districts
T={};E={}
for r in csv.DictReader(open('raw/ccd/ccd_lea_059_2425_l_1a_073025.csv',encoding='latin-1')):
    if r['STAFF']=='Teachers': 
        x=num(r['STAFF_COUNT'])
        if x and x>0: T[r['LEAID']]=x
for r in csv.DictReader(open('raw/ccd/ccd_lea_052_2425_l_1a_073025.csv',encoding='latin-1')):
    if r['TOTAL_INDICATOR'].startswith('Education Unit Total'):
        x=num(r['STUDENT_COUNT'])
        if x and x>0: E[r['LEAID']]=x
ws=openpyxl.load_workbook('raw/finance/elsec24.xlsx',read_only=True).active; it=ws.iter_rows(values_only=True); h=next(it); ix={k:i for i,k in enumerate(h)}
F={}
for r in it:
    if r[ix['NCESID']] and (r[ix['V33']] or 0)>0 and (r[ix['TCURELSC']] or 0)>0: F[r[ix['NCESID']]]=r[ix['TCURELSC']]*1000/r[ix['V33']]
for l,v in D.items():
    if l in T and l in E and E[l]>=50: v['ratio']=E[l]/T[l]
    if l in F: v['spend']=F[l]; v['spend_adj']=F[l]/(S[ab2f[v['state']]]['price_level_2025_us100']/100)
# 3b. graduation rate (ACGR, 2022-23) and chronic absence (2022-23), ED Data Express
def grad_val(s):
    s=s.strip().rstrip('%')
    m=re.match(r'^(\d+)-(\d+)$',s)
    if m: return (float(m.group(1))+float(m.group(2)))/2
    m=re.match(r'^>=(\d+)$',s)
    if m: return (float(m.group(1))+100)/2
    m=re.match(r'^<=?(\d+)$',s)
    if m: return float(m.group(1))/2
    try: return float(s)
    except: return None
G={};A={}
for r in csv.DictReader(open('raw/ed/grad/grad_all_years.csv',encoding='utf-8-sig')):
    if r['School Year']=='2022-2023' and r['Subgroup']=='All Students in LEA':
        x=grad_val(r['Value'])
        if x is not None: G[r['NCES LEA ID']]=dict(rate=x,text=r['Value'],cohort=num(r['Denominator']))
for r in csv.DictReader(open('raw/ed/abs2223/x/SY2223_DG814PCT_LEA_082724.csv',encoding='utf-8-sig')):
    x=num(r['NUMERIC_VALUE'])
    if x is not None and r['SUBGROUP']=='ALLLEA': A[r['LEAID']]=x
AR={r['LEAID']:r for r in csv.DictReader(open('raw/ed/abs2223/x/SY2223_DG814PCT_LEA_082724.csv',encoding='utf-8-sig'))}
GR={r['NCES LEA ID']:r for r in csv.DictReader(open('raw/ed/grad/grad_all_years.csv',encoding='utf-8-sig')) if r['School Year']=='2022-2023'}
# Graduation for towns whose district stops before high school: use the high school district the town's teens attend.
# Vermont reports graduation by supervisory union/district.
FEEDER={'0635590':'0635600',  # Santa Cruz City Elementary -> Santa Cruz City High
 '0406300':'0406330',  # Phoenix Elementary -> Phoenix Union High
 '4701260':'4704530',  # Franklin Special -> Williamson County
 '4703150':'4703690',  # Murfreesboro City -> Rutherford County
 '1714460':'1714490',  # Evanston CCSD 65 -> Evanston Twp HSD 202
 '3402700':'3409090',  # Cape May City -> Lower Cape May Regional
 '3004560':'3004590','3018570':'3018540','3003870':'3003900','3027740':'3027790',  # Montana elementary -> high school districts
 '3306030':'3305820',  # Rye NH -> Portsmouth (Rye tuitions to Portsmouth High)
 '2500043':'2507380',  # Up-Island Regional -> Martha's Vineyard Regional
 '5002820':'5099915','5000410':'5000406','5000431':'5099948'}  # Vermont -> supervisory district/union
t0=json.load(open('towns.json')); town_leas={r['school_district']['leaid']:r['school_district']['name'] for r in t0}
for k in FEEDER:
    if k not in town_leas: print('FEEDER key not a town district (check id):',k)
for l,v in D.items():
    src=l if l in G else FEEDER.get(l)
    if src in G: v['grad']=G[src]['rate']; v['grad_text']=G[src]['text']; v['grad_from']=None if src==l else GR[src]['LEA']
    if l in A: v['absent']=A[l]
# 4. universe and percentiles
U={l:v for l,v in D.items() if v['charter']!='Yes' and v['tested']>=30 or (v['tested']==0 and v['charter']!='Yes')}
def pct_rank(vals,x,higher_better=True):
    vals=sorted(vals); import bisect
    lo=bisect.bisect_left(vals,x); hi=bisect.bisect_right(vals,x); r=(lo+hi)/2/len(vals)
    return r if higher_better else 1-r
W={'tests':50,'grad':20,'absent':10,'ratio':10,'spend':10}
by_state=collections.defaultdict(list)
for l,v in U.items(): by_state[v['state']].append(l)
nat={'tests':[v['naep_equiv'] for v in U.values() if 'naep_equiv' in v],'ratio':[v['ratio'] for v in U.values() if 'ratio' in v],'spend':[v['spend_adj'] for v in U.values() if 'spend_adj' in v],'grad':[v['grad'] for v in U.values() if 'grad' in v],'absent':[v['absent'] for v in U.values() if 'absent' in v]}
for st,ls in by_state.items():
    loc={'tests':[U[l]['prof'] for l in ls],'ratio':[U[l]['ratio'] for l in ls if 'ratio' in U[l]],'spend':[U[l]['spend'] for l in ls if 'spend' in U[l]],'grad':[U[l]['grad'] for l in ls if 'grad' in U[l]],'absent':[U[l]['absent'] for l in ls if 'absent' in U[l]]}
    for l in ls:
        v=U[l]; cs={};cn={}
        cs['tests']=pct_rank(loc['tests'],v['prof']); 
        if 'naep_equiv' in v: cn['tests']=pct_rank(nat['tests'],v['naep_equiv'])
        if 'ratio' in v and len(loc['ratio'])>1: cs['ratio']=pct_rank(loc['ratio'],v['ratio'],False); cn['ratio']=pct_rank(nat['ratio'],v['ratio'],False)
        if 'spend' in v and len(loc['spend'])>1: cs['spend']=pct_rank(loc['spend'],v['spend']); cn['spend']=pct_rank(nat['spend'],v['spend_adj'])
        if 'grad' in v and len(loc['grad'])>1: cs['grad']=pct_rank(loc['grad'],v['grad']); cn['grad']=pct_rank(nat['grad'],v['grad'])
        if 'absent' in v and len(loc['absent'])>1: cs['absent']=pct_rank(loc['absent'],v['absent'],False); cn['absent']=pct_rank(nat['absent'],v['absent'],False)
        v['comp_state']=sum(W[k]*x for k,x in cs.items())/sum(W[k] for k in cs)
        if 'tests' in cn: v['comp_nat']=sum(W[k]*x for k,x in cn.items())/sum(W[k] for k in cn)
        v['parts_state']=cs; v['parts_nat']=cn
# final percentile of composite
for st,ls in by_state.items():
    vals=[U[l]['comp_state'] for l in ls]
    for l in ls: U[l]['pct_state']=pct_rank(vals,U[l]['comp_state'])
natvals=[v['comp_nat'] for v in U.values() if 'comp_nat' in v]
for v in U.values():
    if 'comp_nat' in v: v['pct_nat']=pct_rank(natvals,v['comp_nat'])
score=lambda p:max(1,min(10,math.ceil(p*10))) if p is not None else None
def topbottom(p):
    if p is None: return None
    q=round((1-p)*100)
    return f"Top {max(1,q)}%" if p>=0.5 else f"Bottom {max(1,round(p*100))}%"
t=json.load(open('towns.json')); miss=[]
VER='v1 (tests 50, graduation 20, absence 10, students per teacher 10, spending 10)'
def block(v,ps,pn,st):
    return dict(version=VER,grad_rate_2022_23=v.get('grad_text'),grad_rate_from=v.get('grad_from'),chronic_absence_pct_2022_23=v.get('absent'),
        in_state=dict(score=score(ps),percentile=round(ps*100,1),label=topbottom(ps),districts_ranked=len(by_state[st])),
        national=dict(score=score(pn),percentile=round(pn*100,1) if pn is not None else None,label=topbottom(pn),districts_ranked=len(natvals)),
        test_pass_rate=round(v['prof']*100,1),state_test_pass_rate=round(SP[st]*100,1),naep_equivalent_pass_rate=round(v['naep_equiv']*100,1) if 'naep_equiv' in v else None,
        parts_in_state={k:round(x*100) for k,x in v['parts_state'].items()},parts_national={k:round(x*100) for k,x in v['parts_nat'].items()})
# NYC community school districts: number -> LEA id
CSD={}
for l,v in U.items():
    if v['state']=='NY' and v['name'].upper().startswith('NYC GEOG DIST'):
        CSD[int(re.search(r'(\d+)',v['name']).group(1))]=l
assert len(CSD)==32,len(CSD)
NY=by_state['NY']; ny_comp=[U[l]['comp_state'] for l in NY]
loc_ny={'ratio':[U[l]['ratio'] for l in NY if 'ratio' in U[l]],'tests':[U[l]['prof'] for l in NY],'grad':[U[l]['grad'] for l in NY if 'grad' in U[l]],'absent':[U[l]['absent'] for l in NY if 'absent' in U[l]]}
def borough(nums):
    ls=[CSD[n] for n in nums]; tt=sum(U[l]['tested'] for l in ls)
    v=dict(prof=sum(U[l]['tested']*U[l]['prof'] for l in ls)/tt,tested=tt)
    v['naep_equiv']=N.cdf(N.inv_cdf(clip(NAEP['NY']))+N.inv_cdf(clip(v['prof']))-N.inv_cdf(clip(SP['NY'])))
    co=sum(num(GR[l]['Denominator']) for l in ls); v['grad']=sum(num(GR[l]['Denominator'])*G[l]['rate'] for l in ls)/co; v['grad_text']=f"{round(v['grad'])}%"
    v['absent']=round(100*sum(num(AR[l]['NUMERATOR']) for l in ls)/sum(num(AR[l]['DENOMINATOR']) for l in ls),1)
    v['ratio']=sum(E[l] for l in ls)/sum(T[l] for l in ls)
    cs=dict(tests=pct_rank(loc_ny['tests'],v['prof']),grad=pct_rank(loc_ny['grad'],v['grad']),absent=pct_rank(loc_ny['absent'],v['absent'],False),ratio=pct_rank(loc_ny['ratio'],v['ratio'],False))
    cn=dict(tests=pct_rank(nat['tests'],v['naep_equiv']),grad=pct_rank(nat['grad'],v['grad']),absent=pct_rank(nat['absent'],v['absent'],False),ratio=pct_rank(nat['ratio'],v['ratio'],False))
    v['parts_state']=cs; v['parts_nat']=cn
    v['comp_state']=sum(W[k]*x for k,x in cs.items())/sum(W[k] for k in cs); v['comp_nat']=sum(W[k]*x for k,x in cn.items())/sum(W[k] for k in cn)
    return v,pct_rank(ny_comp,v['comp_state']),pct_rank(natvals,v['comp_nat'])
for r in t:
    sd=r['school_district']
    if r.get('borough_of'):
        v,ps,pn=borough(r['community_school_districts'])
        sd['tests_grades3_8']=dict(pct_proficient=round(v['prof']*100,1),tested=round(v['tested']),state_pct_proficient=round(SP['NY']*100,1),school_year=['2024-25'],
            source='Education Data Center (Brown University), State Assessment Data Repository v4.0, ODC-By 1.0',note=f"The borough's community school districts combined")
        sd['ccd_2024_25']=dict(students=round(sum(E[CSD[n]] for n in r['community_school_districts'])),teachers_fte=round(sum(T[CSD[n]] for n in r['community_school_districts']),1),students_per_teacher=round(v['ratio'],1),source='NCES Common Core of Data, 2024-25 (community school districts combined)')
        sd['schoolhop']=block(v,ps,pn,'NY'); sd['schoolhop']['note']="Borough score: its community school districts' test results, graduation, absence and students per teacher combined, then ranked against every district. Spending isn't published for each NYC district, so NYC scores leave spending out."
        sd['community_school_districts']=[]
        for n in r['community_school_districts']:
            u=U[CSD[n]]; b=block(u,u['pct_state'],u.get('pct_nat'),'NY')
            sd['community_school_districts'].append(dict(district=n,leaid=CSD[n],in_state=b['in_state'],national=b['national'],test_pass_rate=b['test_pass_rate'],students_per_teacher=round(u['ratio'],1) if 'ratio' in u else None,
                grad_rate_2022_23=b['grad_rate_2022_23'],chronic_absence_pct_2022_23=b['chronic_absence_pct_2022_23']))
        continue
    l=sd['leaid']; v=U.get(l)
    if not v: miss.append((r['town'],sd['name'])); continue
    sd['schoolhop']=block(v,v.get('pct_state'),v.get('pct_nat'),v['state'])
json.dump(t,open('towns.json','w'),indent=0)
json.dump({'state_test_pass_rate':SP,'naep_2024_avg_pct_proficient':NAEP},open('raw/edc/linking.json','w'),indent=1)
print('universe',len(U),'national ranked',len(natvals),'missing',miss)
for k in ['Cambridge','Park City','Chapel Hill','Decatur','Asheville','Boise','Austin','Memphis','Hartford','Dover','Manchester','Charleston','Morgantown','Huntington','Bozeman','Boston','Manhattan','Brooklyn','Queens','Bronx','Staten Island','Buffalo','Rochester']:
    for r in t:
        if r['town']==k and 'in_state' in r['school_district']['schoolhop']:
            h=r['school_district']['schoolhop']; print(k,r['state'][:2],'| state',h['in_state']['score'],h['in_state']['label'],'| nat',h['national']['score'],h['national']['label'],'| pass',h['test_pass_rate'],'naepEq',h['naep_equivalent_pass_rate'])
