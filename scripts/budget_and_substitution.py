from pathlib import Path
from collections import Counter,defaultdict
from decimal import Decimal as D
import csv
p=Path(__file__).resolve().parents[1]/'simulation/budget-allocation'
o=Path('outputs/phase5l_analysis')
o.mkdir(parents=True,exist_ok=True)
def read(f):
    with f.open(encoding='utf-8-sig',newline='') as s:
        return list(csv.DictReader(s,delimiter='\t'))
def write(name,rows):
    with (o/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerows(rows)
metrics=['cumulative nonfatal fall cases avoided by prevention','cumulative net public payer budget saving','cumulative intervention expenditure']
group=['cumulative avoided nonfatal fall cases by group','cumulative net public payer budget saving by group','cumulative intervention expenditure by group']
ages=['A65 69','A70 74','A75 79','A80 84','A85P']
sex=['Male','Female']
def total(r):
    return tuple(D(r[k]) for k in metrics)
def ageval(r,a):
    return tuple(sum(D(r[f'{k}[{a},{s}]']) for s in sex) for k in group)
def front(pool, val):
    ordered=sorted(pool,key=lambda i:val(i)[:2],reverse=True)
    best=None; out=[]
    for i in ordered:
        h,f=val(i)[:2]
        if best is None or f>best[1]:
            best=(h,f);out.append(i)
        elif (h,f)==best:out.append(i)
    return sorted(out)
def cls(dh,df):
    if dh==df==0:return 'tie'
    if dh>=0 and df>=0:return 'win'
    if dh<=0 and df<=0:return 'loss'
    return 'tradeoff'
def plus(x,y):
    return tuple(a-b for a,b in zip(x,y))
c='joint search configuration code'
expected={int(D(x[c])):int(D(x['joint search budget code'])) for x in read(p/'P5L_M0_FILE_SAMPLE.tab')}
family=read(p/'LOCAL_FAMILY.tsv')
pairs=read(p/'PAIR_MATCH.tsv')
single=defaultdict(set)
for x in family:
    if x['kind']=='single':single[x['anchor_id'],x['age'],x['p1']].add(int(x['candidate_id']))
audit=[['scenario','records','max_end_overspend']]
frontrows=[['scenario','budget','candidate','cases','net_savings','spending','age','projects_q','budget_share']]
detail=[['scenario','budget','anchor','age','pair','q1','q2','pair_id','single_project','single_id','delta_cases','delta_net_savings','delta_spending','result']]
summary=[['scenario','match_wins','match_losses','match_tradeoffs','match_ties','beats_all_8','dominated_by_any_of_8','other_nondominated']]
runs={}
for m in range(4):
    rows=read(p/f'RESULTS/P5L_M{m}_SENS_FINAL.tab')
    sample={int(D(r[c])):r for r in read(p/f'P5L_M{m}_FILE_SAMPLE.tab')}
    rs={int(D(x[c])):x for x in rows}
    assert len(rows)==len(rs)==4255 and rs.keys()==expected.keys()
    assert all(D(r['portfolio input validation error count'])==0 and D(r['joint search scenario code'])==m and D(r['joint search budget code'])==expected[i] for i,r in rs.items())
    fields=[k for k in next(iter(sample.values())) if 'programme' in k or 'age budget weight' in k or 'annual budget cap' in k]
    maxdelta={k:max(abs(D(r[k])-D(sample[i][k])) for i,r in rs.items()) for k in fields}
    assert all(v==0 for k,v in maxdelta.items() if 'programme' in k)
    audit.append([m,len(rows),max(D(r['annual public budget overspend']) for r in rows)])
    runs[m]=rs
    vals={i:total(r) for i,r in rs.items()}
    av={(i,a):ageval(r,a) for i,r in rs.items() for a in ages}
    print('AUDIT',m,audit[-1],max(v for k,v in maxdelta.items() if 'age budget weight' in k))
    for b in range(1,5):
        pool=[i for i in rs if expected[i]==b]
        ft=front(pool,vals.__getitem__)
        assert len(ft)==(16,4,4,16)[b-1]
        assert ft[0]==(10004,11417,11810,12086)[b-1]
        if m==0:
            cases,savings,_=vals[ft[0]]
            assert round(cases)==(73272,122050,280729,666193)[b-1]
            assert round(savings/D("1e9"),2)==tuple(map(D,("1.48","2.41","5.65","13.77")))[b-1]
        fa=front(pool,lambda i:tuple(sum(av[i,a][k] for a in ages) for k in range(2)))
        print('FRONT',m,b,ft,'age-sum',fa)
        for i in ft:
            r=rs[i]
            for a in ages:
                ps=' '.join(f'{q}:{r[f"joint search programme participation[{a},{q}]"]}' for q in ['C01','C02','C03','C04'] if D(r[f'joint search programme selection[{a},{q}]'])==1)
                share=sum(D(r[f'normalized age sex budget allocation share[{a},{s}]']) for s in sex)
                frontrows.append([m,b,i,*vals[i],a,ps,share])
            if i==ft[0]:print('REP',m,b,i,tuple(map(str,vals[i])),[(x[-3],x[-2],str(x[-1])) for x in frontrows[-5:]])
    ctr=Counter(); envelope=Counter(); both=Counter(); interesting=[]
    for x in pairs:
        i=int(x['pair_id']); a=x['age']
        match=[int(x['matched_q_single_p1']),int(x['matched_q_single_p2'])]
        options=set().union(*(single[x['anchor_id'],a,x[j]] for j in ['p1','p2']))
        assert len(options)==8
        assert set(match)<=options
        fixed_fields = [k for k in fields if 'programme' not in k or f'[{a},' not in k]
        assert all(D(sample[i][k])==D(sample[j][k])
                   for j in options | {int(x['anchor_id'])} for k in fixed_fields)
        for j,project,q in zip(match, (x['p1'],x['p2']), (x['q1'],x['q2'])):
            key=f'joint search programme participation[{a},{project}]'
            assert D(sample[i][key])==D(sample[j][key])==D(q)
        diff=[plus(av[i,a],av[j,a]) for j in match]
        for j,project,d in zip(match,[x['p1'],x['p2']],diff):
            tag=cls(*d[:2]);ctr[tag]+=1
            detail.append([m,x['budget'],x['anchor_id'],a,x['p1']+'+'+x['p2'],x['q1'],x['q2'],i,project,j,*d,tag])
        unrestricted_deltas=[plus(av[i,a],av[j,a]) for j in options]
        assert any(dh<0 and df<0 for dh,df,_ in unrestricted_deltas)
        signs=[cls(*delta[:2]) for delta in unrestricted_deltas]
        z='loss' if 'loss' in signs else 'win' if set(signs)=={'win'} else 'nondominated'
        envelope[z]+=1
        if z!='loss':interesting.append((i,a,x['p1']+x['p2'],x['budget'],z))
    assert sum(ctr.values())==6720 and ctr['win']==(2940,2670,3150,2600)[m]
    assert ctr['loss']==6720-ctr['win'] and envelope=={'loss':3360}
    print('PAIRS',m,dict(ctr),dict(envelope),interesting[:12])
    summary.append([m,*[ctr[k] for k in ('win','loss','tradeoff','tie')],*[envelope[k] for k in ('win','loss','nondominated')]])
for m in range(1,4):
    rs=runs[m]
    print('DELTA',m,[(str(min(ds)),str(max(ds))) for k in range(3) for ds in [[total(rs[i])[k]-total(runs[0][i])[k] for i in rs]]])
for n,rr in [('audit',audit),('frontier',frontrows),('pair_comparisons',detail),('pair_summary',summary)]:
    write(n+'.csv',rr)
