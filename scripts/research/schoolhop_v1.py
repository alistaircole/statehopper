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
# NYC: combine geographic districts under 3620580
nyc=[l for l,v in D.items() if v['state']=='NY' and v['name'].startswith('NYC GEOG DIST')]
n=sum(D[l]['tested'] for l in nyc); p=sum(D[l]['tested']*D[l]['prof'] for l in nyc)
for l in nyc: D.pop(l)
D['3620580']=dict(state='NY',name='New York City Department of Education',charter='No',tested=n,prof=p/n)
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
# 4. universe and percentiles
U={l:v for l,v in D.items() if v['charter']!='Yes' and v['tested']>=30 or (v['tested']==0 and v['charter']!='Yes')}
def pct_rank(vals,x,higher_better=True):
    vals=sorted(vals); import bisect
    lo=bisect.bisect_left(vals,x); hi=bisect.bisect_right(vals,x); r=(lo+hi)/2/len(vals)
    return r if higher_better else 1-r
W={'tests':50,'ratio':10,'spend':10}
by_state=collections.defaultdict(list)
for l,v in U.items(): by_state[v['state']].append(l)
nat={'tests':[v['naep_equiv'] for v in U.values() if 'naep_equiv' in v],'ratio':[v['ratio'] for v in U.values() if 'ratio' in v],'spend':[v['spend_adj'] for v in U.values() if 'spend_adj' in v]}
for st,ls in by_state.items():
    loc={'tests':[U[l]['prof'] for l in ls],'ratio':[U[l]['ratio'] for l in ls if 'ratio' in U[l]],'spend':[U[l]['spend'] for l in ls if 'spend' in U[l]]}
    for l in ls:
        v=U[l]; cs={};cn={}
        cs['tests']=pct_rank(loc['tests'],v['prof']); 
        if 'naep_equiv' in v: cn['tests']=pct_rank(nat['tests'],v['naep_equiv'])
        if 'ratio' in v and len(loc['ratio'])>1: cs['ratio']=pct_rank(loc['ratio'],v['ratio'],False); cn['ratio']=pct_rank(nat['ratio'],v['ratio'],False)
        if 'spend' in v and len(loc['spend'])>1: cs['spend']=pct_rank(loc['spend'],v['spend']); cn['spend']=pct_rank(nat['spend'],v['spend_adj'])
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
for r in t:
    sd=r['school_district']; l=sd['leaid']; v=U.get(l)
    if not v: miss.append((r['town'],sd['name'])); continue
    ps,pn=v.get('pct_state'),v.get('pct_nat')
    sd['schoolhop']=dict(version='v1 provisional (graduation rate and chronic absence still to come)',
        in_state=dict(score=score(ps),percentile=round(ps*100,1),label=topbottom(ps),districts_ranked=len(by_state[v['state']])),
        national=dict(score=score(pn),percentile=round(pn*100,1) if pn is not None else None,label=topbottom(pn),districts_ranked=len(natvals)),
        test_pass_rate=round(v['prof']*100,1),state_test_pass_rate=round(SP[v['state']]*100,1),naep_equivalent_pass_rate=round(v['naep_equiv']*100,1) if 'naep_equiv' in v else None,
        parts_in_state={k:round(x*100) for k,x in v['parts_state'].items()},parts_national={k:round(x*100) for k,x in v['parts_nat'].items()})
json.dump(t,open('towns.json','w'),indent=0)
json.dump({'state_test_pass_rate':SP,'naep_2024_avg_pct_proficient':NAEP},open('raw/edc/linking.json','w'),indent=1)
print('universe',len(U),'national ranked',len(natvals),'missing',miss)
for k in ['Cambridge','Park City','Chapel Hill','Decatur','Asheville','Boise','Austin','Memphis','Hartford','Dover','Manchester','Charleston','Morgantown','Huntington','Bozeman','Boston']:
    for r in t:
        if r['town']==k and 'in_state' in r['school_district']['schoolhop']:
            h=r['school_district']['schoolhop']; print(k,r['state'][:2],'| state',h['in_state']['score'],h['in_state']['label'],'| nat',h['national']['score'],h['national']['label'],'| pass',h['test_pass_rate'],'naepEq',h['naep_equivalent_pass_rate'])
