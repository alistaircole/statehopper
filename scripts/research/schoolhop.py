import json
W={'tests':50,'grad':20,'absence':10,'ratio':10,'spend':10}
clamp=lambda x:max(1.0,min(10.0,x))
t=json.load(open('towns.json'))
for r in t:
    sd=r['school_district']; parts={}; notes=[]
    T=sd.get('tests_grades3_8',{})
    if T.get('pct_proficient') is not None and T.get('state_pct_proficient'):
        d=T['pct_proficient']-T['state_pct_proficient']; parts['tests']=(clamp(5.5+d/3.6),f"{T['pct_proficient']}% passed vs {T['state_pct_proficient']}% statewide")
    C=sd.get('ccd_2024_25')
    if C: rr=C['students_per_teacher']/C['state_students_per_teacher']; parts['ratio']=(clamp(5.5+(1-rr)*20),f"{C['students_per_teacher']} students per teacher vs {C['state_students_per_teacher']}")
    F=sd.get('finance_fy2024')
    if F: s=F['current_spending_per_pupil']/F['state_per_pupil']; parts['spend']=(clamp(5.5+(s-1)*15),f"${F['current_spending_per_pupil']:,} per student vs ${F['state_per_pupil']:,}")
    wsum=sum(W[k] for k in parts)
    if 'tests' not in parts: sd['schoolhop']=dict(score=None,reason='No test results'); continue
    sc=sum(W[k]*v[0] for k,v in parts.items())/wsum
    above=sum(1 for k,v in parts.items() if v[0]>5.5)
    sd['schoolhop']=dict(score=round(sc,1),score_display=int(round(sc)),measures_used=list(parts),weights_used=wsum,above_state_on=f"{above} of {len(parts)}",components={k:round(v[0],1) for k,v in parts.items()},explain={k:v[1] for k,v in parts.items()},version='v0 provisional (graduation rate and chronic absence still to come)')
json.dump(t,open('towns.json','w'),indent=0)
s=sorted([(r['school_district']['schoolhop']['score'],r['town'],r['state']) for r in t if r['school_district']['schoolhop']['score'] is not None])
import collections
print('n',len(s),'dist',collections.Counter(int(round(x[0])) for x in s))
print('top',s[-8:]); print('bottom',s[:8])
