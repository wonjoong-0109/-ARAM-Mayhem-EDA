"""팀의 비식별 전적과 판정 완료 역할을 이용한 조합 분석. Python 3.10 이상."""
from collections import Counter, defaultdict
from pathlib import Path
import csv, math, statistics as st

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)
def read(file):
    with (ROOT / file).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))
def save(file, header, rows):
    with (OUT / file).open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(header.split('|'))
        writer.writerows(rows)

roles = ['AP 딜러','AD 딜러','AP 브루저','AD 브루저','탱커','서포터','하이브리드']
games = {a['game']:a for a in read('games.csv')}
rows = read('players.csv')
assert len(games)==913 and sum(int(a['accounts']) for a in games.values())==1077
assert len(rows)==len({(a['game'],a['side'],a['champion']) for a in rows})==8580
assert Counter(a['review'] for a in rows)=={'기존 유지':8422,'수동 분류':157,'보류':1}
# 전투와 증강 기록이 없는 참가자가 있는 경기는 두 팀 모두 제외
inactive={a['game'] for a in rows if all(int(a[j])==0 for j in
          ['kills','deaths','assists','damage','taken','minions','augments'])}
assert inactive=={k for k,a in games.items() if a['status']=='활동 기록 없음'}
assert {a['game'] for a in rows}=={k for k,a in games.items() if a['status'] in ('포함','활동 기록 없음')}
members=defaultdict(list)
for a in rows:
    if a['game'] not in inactive:
        assert a['role'] in roles
        members[a['game'],a['side']].append(a)

teams={}
for (i,s),p in members.items():
    assert len(p)==5 and len(set(a['result'] for a in p))==1
    dur=float(games[i]['minutes'])
    def total(j,people=p):return sum(int(a[j]) for a in people)
    dealers=[a for a in p if a['role'] in roles[:2]]
    k=tuple(sum(a['role']==z for a in p) for z in roles)
    teams[i,s]=dict(i=i,s=s,k=k,w=int(p[0]['result']=='승'),dur=dur,patch=games[i]['patch'],
        de=total('deaths'),dpm=total('damage')/dur,depm=total('deaths')/dur,
        dlde=total('deaths',dealers)/dur,dldpm=total('damage',dealers)/dur,
        su='/'.join(a['champion'] for a in p if a['role']=='서포터'),
        manual=sum(a['review']=='수동 분류' for a in p))
def opp(x):return teams[x['i'],'레드' if x['s']=='블루' else '블루']
by=defaultdict(list)
allx=list(teams.values())
for x in allx:
    y=opp(x)
    assert x['w']+y['w']==1 and sum(x['k'])==5
    for j in ['de','dpm','depm']:x['diff'+j]=x[j]-y[j]
    by[x['k']].append(x)
def wins(g):return sum(a['w'] for a in g)
def wr(g):return wins(g)/len(g)
def stat(g):return [len(g),wins(g),len(g)-wins(g),100*wr(g)]
def vec(g,j):return [a[j] for a in g]
def mean(g,j):return st.mean(vec(g,j))
def std(g,j):return st.stdev(vec(g,j))
def label(k):return ' · '.join(z+' '+str(c) for z,c in zip(roles,k) if c)
def ranked(n):return sorted([k for k in by if len(by[k])>=n],key=lambda k:(-wr(by[k]),-len(by[k]),k))
def grouped(g,fn):
    d=defaultdict(list)
    for x in g:d[fn(x)].append(x)
    return d
assert len(allx)==1712 and wins(allx)==856 and len(by)==194
keys=ranked(30)
k1,k2=keys[:2]
A=by[k1]
assert k1==(2,2,0,0,0,1,0) and stat(A)[:3]==[31,21,10]
W,L=[x for x in A if x['w']],[x for x in A if not x['w']]
fives=[(2,2,0,0,0,1,0),(2,2,0,1,0,0,0),(2,2,0,0,1,0,0),(2,2,1,0,0,0,0),(2,2,0,0,0,0,1)]
names=['서포터','AD 브루저','탱커','AP 브루저','하이브리드']
def split_stats(g):
    return [v for j in ('dur','de','dpm','depm','dldpm','dlde') for v in (mean(g,j),st.median(vec(g,j)),std(g,j))]
def rates(n):return st.correlation([len(by[k]) for k in ranked(n)],[wr(by[k]) for k in ranked(n)])
# 같은 경기에서 두 팀이 같은 조합이면 1승 1패가 고정되므로 단독 등장 경기만 검정
solo=[x for x in A if opp(x)['k']!=k1]
n=len(solo); tail=min(wins(solo),n-wins(solo))
p0=min(1,2*sum(math.comb(n,j) for j in range(tail+1))/2**n)
def swap(a,b):
    # 경기별 부호 반전을 이용해 두 조합의 승률 차이에 대한 양측 확률 계산
    u,v=len(a),len(b)
    contrib=Counter()
    for x in a+b:
        contrib[x['i']]+=(v if x['k']==a[0]['k'] else -u)*(2*x['w']-1)
    observed=abs(sum(contrib.values()))
    ways=Counter({0:1})
    for val in contrib.values():
        new=Counter()
        for z,count in ways.items():
            new[z+val]+=count
            new[z-val]+=count
        ways=new
    return sum(c for z,c in ways.items() if abs(z)>=observed)/sum(ways.values())
def audit():
    # 경기별로 계정 수와 양 팀 참가 기록을 대조한다.
    sources=Counter(a['game'] for a in rows if int(a['source_account']))
    assert all(sources[i]==int(games[i]['accounts']) for i in {a['game'] for a in rows})
    status=Counter(a['status'] for a in games.values())
    assert all((float(a['minutes'])<9)==(a['status'] in ['다시하기','8분 이전 종료','8분대 조기 종료(서렌 추정)']) for a in games.values())
    out=[]
    def put(category,key,value):out.append([category,key,value])
    for j,n in sorted(Counter(int(a['accounts']) for a in games.values()).items()):
        put('경기당 수집 계정 수',str(j)+'개',n)
    for key,n in status.items():put('경기 선별',key,n)
    for key,n in sorted(Counter(x['patch'] for x in allx if x['s']=='블루').items()):put('패치별 경기 수',key,n)
    put('수동 검토','기존 후보 외 역할 선택',sum(a['review']=='수동 분류' and a['role'] not in a['candidate'].split(' / ') for a in rows))
    put('챔피언','최종 표본의 종류',len({a['champion'] for a in rows if a['game'] not in inactive}))
    for j,z in enumerate(roles):put('해당 역할 포함 팀',z,sum(x['k'][j]>0 for x in allx))
    put('30회 이상','팀 수',sum(len(by[k]) for k in keys))
    put('30회 이상','승리 팀 수',sum(wins(by[k]) for k in keys))
    put('1위 조합','탱커 조합과의 직접 대결',sum(opp(x)['k']==fives[2] for x in A))
    put('1위 조합','양 팀 모두 1위 조합인 경기',(len(A)-len(solo))//2)
    put('1위 조합','단독 등장 승리 팀',wins(solo))
    put('1위 조합','단독 등장 경기',len(solo))
    other=[x for x in allx if x['w'] and x['i'] not in set(vec(A,'i'))]
    put('1위 조합 없는 경기','전체',len(other))
    put('1위 조합 없는 경기','승리 팀이 상대보다 적은 데스',sum(x['diffde']<0 for x in other))
    broad=[x for x in allx if sum(x['k'][:2])==4 and x['k'][5]==1]
    put('4딜러 1서포터','전체',len(broad))
    put('4딜러 1서포터','승리 팀',wins(broad))
    save('audit.csv','집계 구분|항목|건수',out)
    basics=[]
    for name,j,g in [('경기 시간(분)','dur',[x for x in allx if x['s']=='블루']),('팀 데스(회)','de',allx),('팀 분당 데스(회)','depm',allx),('팀 분당 피해량','dpm',allx)]:
        a=vec(g,j)
        basics.append([name,len(a),st.mean(a),st.stdev(a),st.median(a),min(a),max(a)])
    save('basics.csv','지표|건수|평균|표준편차|중앙값|최소|최대',basics)

def export():
    audit()
    save('teams.csv','경기|팀|승|조합|시간|팀 데스|분당 피해|분당 데스|상대 조합|상대 대비 데스 차이|상대 대비 분당 피해 차이',
        [[x['i'],x['s'],x['w'],label(x['k']),x['dur'],x['de'],x['dpm'],x['depm'],label(opp(x)['k']),x['diffde'],x['diffdpm']] for x in allx])
    header='등장|승|패|승률(%)'
    save('compositions.csv','조합|'+header+'|경기 수|30회 이상',[[label(k),*stat(by[k]),len(set(vec(by[k],'i'))),len(by[k])>=30] for k in ranked(1)])
    save('limits.csv','최소 횟수|조합 수|1위|'+header+'|피어슨 r',[[m,len(ranked(m)),label(ranked(m)[0]),*stat(by[ranked(m)[0]]),rates(m)] for m in [20,30,40]])
    save('roles.csv','역할|참가|비율(%)|팀당 평균|표준편차',[[z,sum(v),sum(v)/85.6,st.mean(v),st.stdev(v)] for j,z in enumerate(roles) for v in [[x['k'][j] for x in allx]]])
    subs=[('1위 전체',A),('1위 승리',W),('1위 패배',L),('전체 팀',allx)]+[(s,by[k]) for s,k in zip(names,fives)]
    save('summary.csv','구분|'+header+'|'+'|'.join(j+' '+h for j in ['시간','데스','분당 피해','분당 데스','딜러 분당 피해','딜러 분당 데스'] for h in ['평균','중앙값','표준편차']),[[s,*stat(g),*split_stats(g)] for s,g in subs])
    checks=[['50% 대비',p0,''],['2위 대비',swap(A,by[k2]),'']]
    for s,k in zip(names[1:],fives[1:]):
        pv=swap(A,by[k]);checks.append([s,pv,min(1,pv*4)])
    save('tests.csv','비교|양측 p값|4개 비교 보정값',checks)
    group_rows=[]
    for s,fn in [('시간',lambda x:'15분 미만' if x['dur']<15 else '15~20분 미만' if x['dur']<20 else '20분 이상'),('상대 탱커 유무',lambda x:bool(opp(x)['k'][4])),('서포터',lambda x:x['su']),('분당 피해 및 데스',lambda x:(x['diffdpm']>0,x['diffde']<0)),('소라카 포함',lambda x:x['su']=='소라카')]:
        group_rows.extend([s,q,*stat(g)] for q,g in grouped(A,fn).items())
    save('conditions.csv','항목|구분|'+header,group_rows)
    print('856경기 / 1,712팀 / 194개 조합',label(k1),stat(A))
if __name__=='__main__':export()
