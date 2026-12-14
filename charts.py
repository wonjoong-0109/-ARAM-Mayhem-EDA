"""보고서의 도표를 results에 저장한다. 한글 글꼴이 필요하다."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from analysis import *
import random
if os.getenv('KOREAN_FONT'):
    fm.fontManager.addfont(os.environ['KOREAN_FONT'])
    plt.rcParams['font.family']=fm.FontProperties(fname=os.environ['KOREAN_FONT']).get_name()
else:
    found=next((s for s in ['Malgun Gothic','AppleGothic','NanumGothic','Noto Sans CJK KR','Noto Sans CJK JP'] if s in {a.name for a in fm.fontManager.ttflist}),None)
    if not found:raise RuntimeError('KOREAN_FONT 환경변수에 한글 글꼴 파일의 경로를 지정하세요.')
    plt.rcParams['font.family']=found
C='#006D65';N='#122F48';G='#536E83';GRID='#DCE6EA';F='#E1F1ED';O='#AC5127'
plt.rcParams.update({'font.size':11,'text.color':N,'axes.labelcolor':G,'axes.unicode_minus':False,'xtick.color':G,'ytick.color':G})
def clean(ax):
    for sp in ax.spines.values():sp.set_visible(False)
    ax.tick_params(length=0,pad=6)
def finish(fig,file):
    fig.savefig(OUT/(file+'.png'),dpi=240,facecolor='white')
    plt.close(fig)
# 표지의 점 하나는 한 조합을 의미한다.
fig,ax=plt.subplots(figsize=(8,2.9));fig.subplots_adjust(0,0,1,1);ax.axis('off')
ax.set(xlim=(-1.6,19),ylim=(-1,8))
most_common=max(by,key=lambda k:len(by[k]))
assert len(by[most_common])==102
for j,k in enumerate(sorted(by,key=lambda k:-len(by[k]))):
    a,b=j%20,j//20
    ax.scatter(a-.13*b,7.35-.84*b,s=96 if k==most_common else 66 if k in keys else 35,
       color=O if k==most_common else C if k in keys else '#BACFDA',edgecolors='none')
finish(fig,'cover')
fig,ax=plt.subplots(figsize=(8,4.35))
fig.subplots_adjust(.105,.165,.97,.94)
clean(ax);ax.set(xlim=(25,108),ylim=(34,73),xticks=[30,40,50,60,70,80,90,100],yticks=[40,50,60,70],xlabel='조합 등장 횟수(팀)')
ax.text(0,1.03,'승률(%)',transform=ax.transAxes,fontsize=10,color=G)
ax.grid(axis='y',color=GRID);ax.axhline(50,color=G,ls='--',lw=1,zorder=1)
for k in keys:
    xx,yy=len(by[k]),wr(by[k])*100
    ax.scatter(xx,yy,s=108 if k in (k1,fives[2]) else 61,c=C if k==k1 else O if k==fives[2] else '#829DB2',edgecolors='white',linewidths=.7,zorder=3)
for x,y,t,c in [(33.5,67.7,'승률 1위   31팀 · 67.7%',C),(73,44.8,'등장 1위   102팀 · 48.0%',O)]:
    ax.text(x,y,t,color=c,va='center',weight='bold')
finish(fig,'frequency')
fig,ax=plt.subplots(figsize=(8,3.18));fig.subplots_adjust(.015,.02,.985,.99)
ax.set(xlim=(0,100),ylim=(-.45,4.7));ax.axis('off')
for i,(s,k) in enumerate(sorted(zip(names,fives),key=lambda pair:-wr(by[pair[1]]))):
    g=by[k];y=4-i;cl=C if i==0 else '#7993AB'
    ax.text(.5,y,s,va='center',weight='bold')
    ax.barh(y,51,left=17,height=.40,color='#EBF1F4')
    ax.barh(y,51*wr(g),left=17,height=.40,color=cl)
    ax.text(78,y,f'{wr(g)*100:.1f}%',ha='right',va='center',weight='bold',color=C if i==0 else N)
    ax.text(99.8,y,f'{len(g)}팀 중 {wins(g)}승',ha='right',va='center',color=G,fontsize=10)
for a in (0,.5,1):ax.text(17+51*a,4.49,f'{int(a*100)}%',ha='center',fontsize=9,color=G)
finish(fig,'fifth')
fig,axs=plt.subplots(2,2,figsize=(8,5.42))
fig.subplots_adjust(.085,.105,.99,.91,wspace=.30,hspace=.62)
rng=random.Random(31)
for ax,(val,title) in zip(axs.flat,[('dpm','팀 분당 피해량'),('depm','팀 분당 데스(회)'),('dur','경기 시간(분)'),('diffde','상대 대비 팀 데스 차이(회)')]):
    clean(ax);ax.grid(axis='y',color=GRID,lw=.7)
    ax.set_title(title,loc='left',fontsize=11.5,color=N,weight='bold',pad=8)
    if val=='diffde':ax.axhline(0,color=G,ls='--',lw=1)
    for i,(g,clr,fc) in enumerate([(W,C,F),(L,O,'#F9EBE4')],1):
        a=vec(g,val)
        ax.boxplot(a,positions=[i],widths=.42,showfliers=False,patch_artist=True,boxprops=dict(facecolor=fc,edgecolor=clr),medianprops=dict(color=clr,linewidth=2),whiskerprops=dict(color=clr),capprops=dict(color=clr))
        ax.scatter([i+rng.uniform(.245,.40) for _ in a],a,c=clr,s=11,alpha=.70,zorder=4)
    ax.set_xticks([1,2],['승리 21팀','패배 10팀']);ax.set_xlim(.55,2.56);ax.tick_params(labelsize=9.2)
finish(fig,'outcomes')
# 17개 조합을 높은 승률부터 표시한다.
fig,ax=plt.subplots(figsize=(8,7.3));fig.subplots_adjust(.003,.01,.997,.998)
ax.set(xlim=(0,100),ylim=(-.65,17.9));ax.axis('off')
for i,(x,t) in enumerate([(0,'조합별 역할과 인원(명)'),(58,'승 / 패'),(79,'승률 기준선 50%'),(99.5,'승률')]):
    ax.text(x,17.4,t,ha=['left','right','center','right'][i],fontsize=10,weight='bold',color=G)
for i,k in enumerate(keys):
    y=16-i;g=by[k];a=wr(g)*100;cl=C if a>=50 else '#8096AD'
    if k in (k1,fives[2]):ax.axhspan(y-.49,y+.49,color=F if k==k1 else '#FDF1E8')
    ax.text(.25,y,label(k),va='center',fontsize=9.6,color=N,weight='bold' if i==0 else 'normal')
    ax.text(58,y,f'{wins(g)} / {len(g)-wins(g)}',va='center',ha='right',fontsize=10)
    ax.barh(y,a*.33,left=62.5,height=.45,color=cl)
    ax.text(99.7,y,f'{a:.1f}%',va='center',ha='right',color=N,weight='bold' if i==0 else 'normal',fontsize=10.4)
ax.plot([79,79],[-.45,16.73],color=N,lw=.85,ls='--')
finish(fig,'ranking')

# 본문에 사용하는 조합, 수집, 장비, 역할군, 서포터, 승리 팀 비교 그림
from matplotlib.patches import Rectangle
def paper(height):
    fig=plt.figure(figsize=(8,height/72))
    a=fig.add_axes([0,0,1,1]); a.set(xlim=(0,576),ylim=(height,0));a.axis('off')
    return fig,a
def mark(x,y,t,fs=11,cl=N,b=False,ha='left'):
    ax.text(x,y,str(t),fontsize=fs,color=cl,fontweight='bold' if b else 'normal',
            ha=ha,va='center',linespacing=1.10)
def cell(x,y,w,h,color):
    ax.add_patch(Rectangle((x,y),w,h,fc=color,ec='none'))
def rule(x,y,w):ax.plot([x,x+w],[y,y],color='#CEDBDD',lw=.8)
def link_arrow(x,y,dx):
    ax.annotate('',xy=(x+dx,y),xytext=(x,y),arrowprops=dict(arrowstyle='-|>',color='#849997',lw=1.2))
slate='#536D87';ap='#54568B';ad='#345C7B';soft='#ECF1F4'
fig,ax=paper(124)
mark(1,12,'구분',10,G,True)
mark(250,12,'팀 구성  (한 칸에 한 명)',10,G,True,'center')
mark(466,12,'승패',10,G,True,'right');mark(573,12,'승률',10,G,True,'right')
rule(1,24,573)
for y,k,name,color in [(49,k1,'승률 1위',C),(98,most_common,'등장 1위',O)]:
    group=by[k]
    mark(1,y,name,11,color,True)
    people=[role for role,num in zip(roles,k) for _ in range(num)]
    assert len(people)==5 and people[:4]==['AP 딜러']*2+['AD 딜러']*2
    for i,role in enumerate(people):
        x=79+68*i
        cell(x,y-16,64,32,['#F0EFF7','#F0EFF7','#EBF2F6','#EBF2F6',color][i])
        mark(x+32,y,role,10.8,[ap,ap,ad,ad,'white'][i],True,'center')
    mark(489,y,f'{wins(group)}승 {len(group)-wins(group)}패',10.5,N,False,'right')
    mark(573,y,f'{100*wr(group):.1f}%',14,color,True,'right')
rule(1,73,573)
finish(fig,'lineups')

# 수집 단계와 집계 단위를 나란히 보여 준다.
fig,ax=paper(109)
stages=[('전적 조회','11개 계정','팀원 4개 · 지인 7개'),('계정별 저장',f"{sum(int(x['accounts']) for x in games.values()):,}건",'JSON 파일'),
        ('경기 번호 대조',f'{len(games)}경기','중복 기록 제거'),('분석 대상 확정',f'{len(allx)//2}경기',f'{len(allx):,}팀 · {len(allx)*5:,}건')]
for j,(a,b,c) in enumerate(stages):
    x=68+j*146
    mark(x,16,a,10.5,G,False,'center')
    ax.scatter(x,38,s=59,fc=C if j==3 else slate,ec='none')
    if j<3:link_arrow(x+7,38,130)
    mark(x,63,b,15,C if j==3 else N,True,'center')
    mark(x,87,c,10.2,G,False,'center')
finish(fig,'collection')

# 종료 시점 아이템 슬롯을 원래 순서대로 표시한다.
items={a['item']:a['group'] for a in read('item_groups.csv')}
fig,ax=paper(136)
shade={'AP 딜러':('#F0EFF8',ap),'탱커':('#E0F1EA',C),'제외':('#F1F2F2','#656E75')}
for pos,key,leg in [(60,'AP 딜러','AP 딜러 장비'),(194,'탱커','탱커 장비'),(302,'제외','판정 제외')]:
    cell(pos,7,10,10,shade[key][1]);mark(pos+15,12,leg,10,G)
mark(527,12,'최종 역할',10,G,True,'center')
for y,game in [(51,'G0554'),(105,'G0862')]:
    p=next(a for a in rows if a['game']==game and a['champion']=='말파이트')
    mark(1,y,game,10.4,N,True)
    for j in range(6):
        item=p['item'+str(j+1)]
        back,ink=shade[items[item]];x=55+j*68
        cell(x,y-21,65,42,back);cell(x,y-21,65,2.2,ink)
        item=item.replace('라바돈의 죽음모자','라바돈의\n죽음모자').replace('우글렛의 마녀 모자','우글렛의\n마녀 모자').replace('란두인의 예언','란두인의\n예언').replace('공허의 지팡이','공허의\n지팡이').replace('마법사의 신발','마법사의\n신발').replace('방출의 마법봉','방출의\n마법봉')
        mark(x+32.5,y+1,item,10,ink,False,'center')
    link_arrow(466,y,22);mark(530,y,p['role'],11.8,shade[p['role']][1],True,'center')
finish(fig,'builds')

# 표와 막대를 한 그림에 통합한다.
fig,ax=paper(237)
for x,h in [(1,'역할군'),(93,'참가 기록 비중'),(306,'비중(%)'),(388,'참가(건)'),(486,'팀당 평균(명)'),(574,'표준편차(명)')]:
    mark(x,12,h,10,G,True,'left' if x<100 else 'right')
rule(1,26,573)
for i,j in enumerate([1,0,4,3,2,5,6]):
    v=[x['k'][j] for x in allx];pct=sum(v)*100/(len(allx)*5)
    y=41+25*i;clr=[ap,ad,slate,slate,slate,C,slate][j]
    mark(1,y,roles[j],10.7,N,True)
    cell(93,y-5.6,165*pct/35,11.2,clr)
    for x,t in [(306,f'{pct:.1f}'),(388,f'{sum(v):,}'),(486,f'{st.mean(v):.2f}'),(574,f'{st.stdev(v):.2f}')]:
        mark(x,y,t,10.7,N,False,'right')
rule(1,205,573)
for x,t in [(1,'합계'),(306,'100.0'),(388,f'{len(allx)*5:,}'),(486,'5.00'),(574,'0.00')]:
    mark(x,221,t,10.5,N,True,'left' if x==1 else 'right')
finish(fig,'distribution')

# 승리 1팀은 채운 원, 패배 1팀은 빈 원으로 그린다.
fig,ax=paper(178)
for x,t,col in [(389,'승리',C),(453,'패배',O)]:
    ax.scatter(x,12,s=54,fc=col if col==C else 'white',ec=col,lw=1.4)
    mark(x+11,12,t,10,G)
mark(1,12,'등장 횟수순   /   점 한 개는 한 팀',10,G,True)
rule(1,25,573)
d=grouped(A,lambda g:g['su'])
for i,champ in enumerate(sorted(d,key=lambda c:(-len(d[c]),c))):
    g=d[champ];x=1+(i//6)*297;y=40+24*(i%6)
    mark(x,y,champ,10.6,N,i==0)
    for j in range(len(g)):
        won=j<wins(g)
        ax.scatter(x+98+15*j,y,s=66,fc=C if won else 'white',ec=C if won else O,lw=1.4)
    mark(x+268,y,f'{wins(g)}승 {len(g)-wins(g)}패',10.4,C if i==0 else N,i==0,'right')
ax.plot([283,283],[32,172],lw=.8,color=GRID)
finish(fig,'supporters')

# 비교 집단은 1위 조합이 어느 쪽에도 등장하지 않은 경기의 승리 팀이다.
other_w=[a for a in allx if a['w'] and a['i'] not in set(vec(A,'i'))]
assert len(other_w)==826 and len(W)==21
fig,ax=paper(127)
for x,t in [(1,'승리 팀 기준'),(281,'상대보다 데스가 적음'),(478,'상대보다 피해량이 높음')]:
    mark(x,13,t,10.5,G,True,'left' if x==1 else 'center')
rule(1,27,573)
for i,(g,name,color) in enumerate([(W,'1위 조합',C),(other_w,'1위 조합이 없는 경기',slate)]):
    y=51+49*i
    mark(1,y,name+'  ('+str(len(g))+'팀)',10.6,N,True)
    for x,n in [(191,sum(v['diffde']<0 for v in g)),(389,sum(v['diffdpm']>0 for v in g))]:
        cell(x,y-4,110,10,soft);cell(x,y-4,110*n/len(g),10,color)
        mark(x+183,y,f'{100*n/len(g):.1f}%',11.7,color,True,'right')
        mark(x,y+16,f'{len(g)}팀 중 {n}팀',9.6,G)
finish(fig,'win_comparison')
