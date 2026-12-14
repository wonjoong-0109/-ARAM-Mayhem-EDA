"""공개 엑셀에서 경기 선별과 역할 분류를 다시 수행하고 제출한 CSV와 대조한다."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import sys
import openpyxl
from classify import CANDIDATES, WAIT, classify, read

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reproduced"
STATS = dict(zip(
    ("kills","deaths","assists","damage","physical","magic","true_damage","taken","minions","augments"),
    ("킬","데스","어시스트","챔피언 피해량","물리 피해","마법 피해","고정 피해","받은 피해량","미니언","증강 수")
))


def tables(path):
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        rows = book["참가 기록"].iter_rows(min_row=4, values_only=True)
        header = next(rows)
        groups = defaultdict(list)
        for line in rows:
            r = dict(zip(header, line))
            groups[r["경기"]].append(r)
    finally:
        book.close()
    return groups


def process(groups):
    manual = {(r["game"], r["side"], r["champion"]): r["role"]
              for r in read(ROOT / "classification/manual.csv")}
    games, players, log = [], [], []
    for game, group in sorted(groups.items()):
        assert Counter(p["진영"] for p in group)=={"블루":5,"레드":5}
        r = group[0]
        mins = r["시간(분)"]
        if any(p["다시하기"] for p in group):
            status = "다시하기"
        elif mins < 9:
            status = "8분대 조기 종료(서렌 추정)" if mins >= 8 else "8분 이전 종료"
        else:
            status = "포함"
            for p in sorted(group, key=lambda t: (t["진영"], t["챔피언"])):
                side, champ = p["진영"], p["챔피언"]
                stats = {key:p[title] for key,title in STATS.items()}
                items = [p[f"아이템{i}"] or "" for i in range(1,7)]
                old, auto, rule = classify(champ, items, stats["physical"], stats["magic"])
                role, review = auto, "기존 유지"
                if auto == WAIT:
                    role = manual.pop((game, side, champ))
                    review = "보류" if role == WAIT else "수동 분류"
                log.append(dict(game=game, side=side, champion=champ, initial=old,
                                auto_role=auto, rule=rule, review=review, role=role))
                players.append(dict(game=game, side=side, champion=champ, result=p["결과"],
                                    role=role, review=review, auto_role=auto, rule=rule,
                                    candidate=" / ".join(CANDIDATES[champ]), source_account=p["수집 계정"],
                                    **stats, **{f"item{i}":v for i,v in enumerate(items,1)}))
                if not any(stats[k] for k in ("kills","deaths","assists","damage","taken","minions","augments")):
                    status = "활동 기록 없음"
        games.append(dict(game=game, patch=r["패치"], minutes=mins,
                          accounts=sum(p["수집 계정"] for p in group), status=status))
    if manual:
        raise ValueError("대상과 일치하지 않은 수동 검토 기록이 있습니다.")
    return games, players, log


def write(name, rows):
    path = OUT / name
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    return path


def main():
    path = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT / "collection/matches.xlsx"
    games, players, log = process(tables(path))
    OUT.mkdir(exist_ok=True)
    write("steps.csv", log)
    print("초기 보류", sum(r["initial"]==WAIT for r in log),
          "수동 검토 대상", sum(r["auto_role"]==WAIT for r in log))
    for name, rows in [("games.csv", games), ("players.csv", players)]:
        actual = read(write(name, rows))
        reference = read(ROOT / name)
        if actual != reference:
            bad = sum(x!=y for x,y in zip(actual,reference))+abs(len(actual)-len(reference))
            raise ValueError(f"{name} 순서 또는 값이 다른 행 {bad}건")
        print(f"{name} {len(rows):,}행 전체 일치")


if __name__ == "__main__":
    main()
