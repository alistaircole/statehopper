import json,csv,io,urllib.request,urllib.parse,re,time,concurrent.futures as cf,os
os.makedirs('raw/edc/all',exist_ok=True)
S=json.load(open('states.json')); abbrs=sorted(v['abbr'] for v in S.values())
def get(p):
    u='https://api.eddatacenter.org/api/data/4.0/rows?'+urllib.parse.urlencode(p)
    for i in range(4):
        try: return urllib.request.urlopen(u,timeout=600).read().decode()
        except Exception as e: err=e; time.sleep(5*(i+1))
    print('FAIL',p,err); return ''
def job(a):
    out=[]
    for subj in ('ela','math'):
        for g in ('G03','G04','G05','G06','G07','G08'):
            txt=get(dict(state=a,year=2025,data_level='District',subject=subj,grade=g,student_group='All Students',format='csv',limit=10000))
            rows=list(csv.DictReader(io.StringIO(txt)))
            if len(rows)>=10000: print('LIMIT HIT',a,subj,g)
            out+= [ {k:r[k] for k in ('NCESDistrictID','DistName','Subject','GradeLevel','StudentSubGroup','StudentSubGroup_TotalTested','ProficientOrAbove_percent','DistCharter','DistType')} for r in rows if r['StudentSubGroup']=='All Students']
    json.dump(out,open(f'raw/edc/all/{a}.json','w'))
    return a,len(out)
with cf.ThreadPoolExecutor(6) as ex:
    for a,n in ex.map(job,abbrs): print(a,n,end='; ',flush=True)
