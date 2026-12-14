"""팀의 판정표에서 다시 구현한 역할 분류. 입력에 승패, 경기 번호, 최종 역할을 쓰지 않는다."""
import csv
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
AP, AD = "AP 딜러", "AD 딜러"
AB, DB = "AP 브루저", "AD 브루저"
T, S, H, WAIT = "탱커", "서포터", "하이브리드", "보류"
ROLES = (AP, AD, AB, DB, T, S, H)
EVOLVED = {"무라마나":"마나무네", "대천사의 포옹":"대천사의 지팡이",
           "종말의 겨울":"혹한의 손길", "악곡의 왕관":"속삭이는 머리띠"}


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


CANDIDATES = {r["champion"]: r["candidate"].split(" / ") for r in read(HERE / "candidates.csv")}
GEAR = {r["item"]: r for r in read(HERE.parent / "item_groups.csv")}
CORES = defaultdict(lambda: defaultdict(set))
FEATURES = defaultdict(lambda: defaultdict(set))
for row in read(HERE / "cores.csv"):
    name, tag = row["champion"], row["role"]
    build = frozenset(row["items"].split("|"))
    for item in build:
        FEATURES[name][item].add(tag)
    if len(build) >= 3:
        CORES[name][build].add(tag)


def match(name, items):
    owned = {EVOLVED.get(x, x) for x in items}
    matches = [(len(b), roles) for b, roles in CORES[name].items() if b <= owned]
    size = max((n for n, _ in matches), default=0)
    top, unique, any_role = set(), set(), set()
    for n, roles in matches:
        any_role.update(roles)
        if n == size:
            top.update(roles)
            if len(roles) == 1:
                unique.update(roles)
    signs = {next(iter(tags)) for x, tags in FEATURES[name].items() if len(tags)==1 and x in owned}
    return size, top, unique, any_role, signs


def counts(items, column):
    count = Counter(GEAR[item][column] for item in items if item)
    count.pop("제외", None)
    return count, sum(count.values())


def first(name, items, magic_share, matched):
    """단일 후보, 특징 장비, 코어 조합, 기존 아이템 다수 기준을 적용한다."""
    tags = CANDIDATES[name]
    if len(tags) == 1:
        return tags[0]
    if name == "올라프":
        return DB
    c, n = counts(items, "original_group")
    major = next((role for role in ROLES if c[role] >= 2 and c[role]*2 > n), None)
    damage = AP if magic_share > .6 else AD if magic_share < .4 else WAIT
    size, top, unique, hits, signs = matched
    bag = set(items)
    if name == "케일":
        a = len(bag & {"경계","마법사의 최후","몰락한 왕의 검","크라켄 학살자"})
        h = len(bag & {"그림자불꽃","내셔의 이빨","라바돈의 죽음모자","황혼과 새벽"})
        if a and h:
            return H
        if max(a,h) >= 2:
            return AD if a > h else H
    if name == "신 짜오":
        h = bag & {"스태틱의 단검","균열 생성기","내셔의 이빨"}
        b = bag & {"갈라진 하늘","월식","칠흑의 양날 도끼","스테락의 도전"}
        if (h and b) or H in hits:
            return H
        if DB in hits:
            return DB
        if {"스태틱의 단검","황혼과 새벽"} <= bag:
            return H
        if len(b) >= 2:
            return DB
    if name in {"잭스","쉬바나"} and (len(hits)>1 or len(signs)>1):
        return H
    if name in {"바드","볼리베어"} and len(hits)>1:
        return H
    if name == "브라이어" and major == AD:
        return AD
    if size:
        if len(top) == 1:
            return next(iter(top))
        return damage if set(tags)=={AP,AD} else WAIT
    if set(tags) == {AP,AD}:
        if major in tags:
            return WAIT if damage not in {major, WAIT} else major
        return damage
    if major:
        return major if major in tags else WAIT
    if n >= 3:
        for dealer, bruiser in [(AP,AB),(AD,DB)]:
            if bruiser in tags and c[dealer] and c[T] and c[dealer]+c[bruiser]+c[T]==n:
                return bruiser
        if H in tags and c[AP] and c[AD] and c[AP]+c[AD]+c[H]==n:
            return H
    return WAIT


def refine(name, items, p, old, matched):
    """판정 방법 시트의 우선순위. 조건을 처음 충족한 규칙에서 멈춘다."""
    tags = CANDIDATES[name]
    size, top, unique, hits, signs = matched
    c, n = counts(items, "group")
    if name=="올라프":
        return DB, "01 올라프 고정"
    if n < 2:
        return old, "02 근거 부족·기존 유지"
    if len(unique) > 1:
        return H, "03 서로 다른 최장 조합"
    if c[AP] and c[AD] and ((c[AP]+c["AP 보조"]>=2 and c[AD]+c["AD 보조"]>=2)
                            or (c[H] and .4<=p<=.6)):
        return H, "04 AP·AD 혼합"
    strong = [t for t in ROLES if c[t]>=2]
    if old==WAIT and not size and len(strong)==2 and (T not in strong or S in strong) and c[strong[0]]==c[strong[1]]:
        return H, "04b 두 성향 동수 혼합"
    if old == H:
        return H, "05 기존 혼합 근거"
    for role in (AP,AD,AB,DB,T,S):
        if c[role]>=3 and 3*c[role]>=2*n:
            return role, "06 한 성향 3개 이상·⅔ 이상"
    if old!=WAIT:
        return old, "07 기존 판정 유지"
    ap = c[AP]+c[AB]+c["AP 보조"]
    ad = c[AD]+c[DB]+c["AD 보조"]
    sides = [(AP,AB,ap,ad,c["AD 보조"],p),(AD,DB,ad,ap,c["AP 보조"],1-p)]
    for d,b,a,opp,other_aux,ratio in sides:
        if c[d]>=2 and a>=3 and 3*a>=2*n and not (opp+c[b]+c[T]+c[S]+c[H]) and ratio>.6:
            return d, ("06b AP 보조·피해 일치" if d==AP else "06c AD 보조·피해 일치")
    if H in tags and c[H] and (c[AP]+c[AD]+c[AB]+c[DB]>=2 or (ap and ad)):
        return H, "07b 총검·추가 공격 근거"
    if c[S]>=2 and 2*c[S]>=n and c[S]>max(c[T],ap,ad):
        return S, "08 지원 장비 우세"
    if c[T]>=2 and 2*c[T]>n:
        return T, "09 방어 장비 과반"
    for d,b,a,opp,other_aux,ratio in sides:
        if c[b]>=2 and a>=3 and 2*a>n and opp==other_aux==1 and not (c[S]+c[T]+c[H]):
            return b, "09b 브루저·보조 우세"
        if opp+c[S]+c[H]:
            continue
        if c[b]>=2 and 2*c[b]>=n and c[b]>c[d]:
            return b, "10 브루저 장비 우세"
        if n>=3 and a+c[T]==n and a and c[T] and 2*c[T]<=n and (c[b] or c[T]>=2 or b in tags):
            return b, "11 공격·방어 혼합"
        if not c[T] and c[d]>=2 and 2*c[d]>n:
            return d, "12 공격 장비 과반"
        if a==n and not c[b] and c[d] and d in tags and b not in tags:
            return d, "13 단일 공격 계열"
    return WAIT, ("15 판정 근거 경합" if size else "16 뚜렷한 근거 부족")


def classify(name, items, physical, magic):
    p = magic / (physical+magic) if physical+magic else .5
    matched = match(name, items)
    old = first(name, items, p, matched)
    auto, rule = refine(name, items, p, old, matched)
    return old, auto, rule
