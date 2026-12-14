"""초기 mayhem_recent.py의 통계 계산, 중복 처리, CSV·엑셀 저장 부분.
클라이언트 접속 없이 합성 경기 한 건으로 실행한다. 보고서 분석은 analysis.py에서 시작한다.
"""
import csv
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

KST = timezone(timedelta(hours=9))
RARITY = {"kSilver": "실버", "kGold": "골드", "kPrismatic": "프리즘", 0: "실버", 1: "골드", 2: "프리즘"}


# ---------- 3. 한 선수의 한 경기 기록 ----------
def player_row(g, p, slot, is_me, champs, augs, unknown_augs):
    s = p["stats"]
    team = [q for q in g["participants"] if q["teamId"] == p["teamId"]]
    team_kills = sum(q["stats"].get("kills", 0) for q in team) or 1
    team_dmg = sum(q["stats"].get("totalDamageDealtToChampions", 0) for q in team) or 1
    dur_min = g.get("gameDuration", 0) / 60 or 1
    row = {
        "game_id": g["gameId"],
        "game_start": datetime.fromtimestamp(g["gameCreation"] / 1000, KST).strftime("%Y-%m-%d %H:%M:%S"),
        "game_end": datetime.fromtimestamp(g["gameCreation"] / 1000 + g.get("gameDuration", 0), KST)
                    .strftime("%Y-%m-%d %H:%M:%S"),
        "duration_min": round(dur_min, 2),
        "patch": ".".join(str(g.get("gameVersion", "")).split(".")[:2]),
        "team": "블루" if p["teamId"] == 100 else "레드",
        "slot": slot,                         # 블루1~5, 레드1~5 (다른 사람 이름은 저장하지 않음)
        "is_me": int(is_me),
        "champion": champs.get(p["championId"], p["championId"]),
        "win": int(bool(s.get("win"))),
        "kills": s.get("kills", 0),
        "deaths": s.get("deaths", 0),
        "assists": s.get("assists", 0),
        "kda": round((s.get("kills", 0) + s.get("assists", 0)) / max(s.get("deaths", 0), 1), 2),
        "kill_participation": round((s.get("kills", 0) + s.get("assists", 0)) / team_kills, 3),
        "dmg_to_champs": s.get("totalDamageDealtToChampions", 0),
        "dmg_per_min": round(s.get("totalDamageDealtToChampions", 0) / dur_min, 1),
        "team_dmg_share": round(s.get("totalDamageDealtToChampions", 0) / team_dmg, 3),
        "dmg_taken": s.get("totalDamageTaken", 0),
        "dmg_mitigated": s.get("damageSelfMitigated", 0),
        "heal": s.get("totalHeal", 0),
        "gold_per_min": round(s.get("goldEarned", 0) / dur_min, 1),
        "champ_level": s.get("champLevel", ""),
        "largest_multikill": s.get("largestMultiKill", 0),
    }
    # 증강: 이름에 'ugment'가 들어간 모든 칸을 찾아 저장 (칸 이름이 바뀌어도 놓치지 않게)
    aug_cols = sorted(k for k in s if "ugment" in k and s[k])
    for n, k in enumerate(aug_cols, 1):
        aid = s[k]
        if aid in augs:
            name, rarity = augs[aid]
        else:
            name, rarity = str(aid), ""
            unknown_augs.add(aid)
        row[f"augment{n}"] = name
        row[f"augment{n}_tier"] = RARITY.get(rarity, rarity)
        row[f"augment{n}_id"] = aid
    row["n_augments"] = len(aug_cols)
    return row, any("ugment" in k for k in s)

# ---------- 4. 저장 (한글 엑셀, 이어 붙이기) ----------
KOREAN = {
    "game_id": "경기 번호", "game_start": "시작 시각", "game_end": "종료 시각",
    "duration_min": "게임 시간(분)", "patch": "패치", "team": "팀", "slot": "자리", "is_me": "나",
    "champion": "챔피언", "win": "결과", "kills": "킬", "deaths": "데스", "assists": "어시스트",
    "kda": "KDA", "kill_participation": "킬 관여율", "dmg_to_champs": "챔피언 딜량",
    "dmg_per_min": "분당 딜량", "team_dmg_share": "팀 내 딜 비중", "dmg_taken": "받은 피해",
    "dmg_mitigated": "감소시킨 피해", "heal": "회복량", "gold_per_min": "분당 골드",
    "champ_level": "레벨", "largest_multikill": "최대 연속킬", "n_augments": "증강 수",
}


def korean_name(col):
    m = re.fullmatch(r"augment(\d+)(_tier|_id)?", col)
    if m:
        return f"증강{m.group(1)}" + {"_tier": " 등급", "_id": " 번호", None: ""}[m.group(2)]
    return KOREAN.get(col, col)


def ordered_cols(rows):
    cols = []
    for r in rows:
        for k in r:
            if k not in cols:
                cols.append(k)
    base = [c for c in cols if not c.startswith("augment") and c != "n_augments"]
    nums = sorted({int(re.match(r"augment(\d+)", c).group(1)) for c in cols if re.match(r"augment\d+", c)})
    augs = [c for n in nums for c in (f"augment{n}", f"augment{n}_tier", f"augment{n}_id") if c in cols]
    return base + augs + (["n_augments"] if "n_augments" in cols else [])


def combine(old, new):
    # 같은 경기·같은 자리는 새 값으로, 나머지는 합쳐서 최신 판이 위로
    merged = {(str(r["game_id"]), r["slot"]): r for r in old}
    for r in new:
        merged[(str(r["game_id"]), r["slot"])] = r
    rows = sorted(merged.values(), key=lambda r: (not r["slot"].startswith("블루"), r["slot"]))  # 블루1~5, 레드1~5
    return sorted(rows, key=lambda r: (r["game_start"], str(r["game_id"])), reverse=True)        # 최신 판이 위로


def to_num(v):
    if isinstance(v, (int, float)) or v in ("", None):
        return v
    try:
        f = float(v)
        return int(f) if f.is_integer() and "." not in str(v) else f
    except ValueError:
        return v


def save_xlsx(path, all_rows, my_rows):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Font, PatternFill
        from openpyxl.utils import get_column_letter
    except ImportError:
        print("CSV만 저장했습니다. 엑셀 파일도 필요하면 python -m pip install openpyxl을 실행하세요.")
        return False
    wb = Workbook()
    wb.remove(wb.active)
    blue = PatternFill("solid", fgColor="DDEBF7")
    red = PatternFill("solid", fgColor="FCE4E4")
    me_fill = PatternFill("solid", fgColor="FFF2CC")
    for title, rows in [("전체 10명", all_rows), ("내 기록", my_rows)]:
        ws = wb.create_sheet(title)
        cols = ordered_cols(rows)
        ws.append([korean_name(c) for c in cols])
        for r in rows:
            out = []
            for c in cols:
                v = to_num(r.get(c, ""))
                if c in ("game_id", "patch"):
                    v = str(r.get(c, ""))                       # 8.48E+09 처럼 안 보이게 글자로
                elif c in ("game_start", "game_end") and v:
                    v = datetime.strptime(str(v), "%Y-%m-%d %H:%M:%S")
                elif c == "win":
                    v = "승" if str(v) == "1" else "패"
                elif c == "is_me":
                    v = "★" if str(v) == "1" else ""
                out.append(v)
            ws.append(out)
            if title == "전체 10명":
                fill = me_fill if str(r.get("is_me")) == "1" else (blue if r.get("team") == "블루" else red)
                for cell in ws[ws.max_row]:
                    cell.fill = fill
        for j, c in enumerate(cols, 1):
            letter = get_column_letter(j)
            head = ws.cell(1, j)
            head.font = Font(bold=True)
            head.alignment = Alignment(horizontal="center")
            width = {"game_id": 13, "game_start": 18, "game_end": 18, "champion": 12}.get(c)
            if width is None:
                width = 16 if c.startswith("augment") and not c.endswith(("_tier", "_id")) \
                    else max(9, len(korean_name(c)) * 2)
            ws.column_dimensions[letter].width = width
            fmt = {"game_start": "yyyy-mm-dd hh:mm", "game_end": "yyyy-mm-dd hh:mm",
                   "kill_participation": "0.0%", "team_dmg_share": "0.0%",
                   "dmg_to_champs": "#,##0", "dmg_taken": "#,##0", "dmg_mitigated": "#,##0", "heal": "#,##0"}.get(c)
            if fmt:
                for cell in ws[letter][1:]:
                    cell.number_format = fmt
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
    try:
        wb.save(path)
    except PermissionError:
        alt = path.replace(".xlsx", f"_{datetime.now():%H%M%S}.xlsx")
        wb.save(alt)
        print(f"  ※ {path}이(가) 엑셀에서 열려 있어서 {alt}로 저장했어요. 다음엔 엑셀을 닫고 실행하세요.")
    return True


def example():
    # 실전 기록과 혼동하지 않도록 가상의 경기와 챔피언 이름을 사용한다.
    game = dict(gameId="DEMO", gameCreation=0, gameDuration=900,
                gameVersion="0.0", queueId=2400, participants=[])
    for i in range(10):
        game["participants"].append(dict(
            participantId=i+1, teamId=100 if i<5 else 200, championId=i+1,
            stats=dict(win=i<5, kills=10-i, deaths=i+1, assists=3,
                       totalDamageDealtToChampions=15000+300*i, playerAugment1=1)))
    return game


def demo():
    out = Path(__file__).resolve().parent / "demo_output"
    out.mkdir(exist_ok=True)
    g = example()
    champs = {i: f"예시{i}" for i in range(1,11)}
    augs = {1: ("예시 증강", "kGold")}
    entries = []
    counters = {100: 0, 200: 0}
    for p in sorted(g["participants"], key=lambda q: (q["teamId"], q["participantId"])):
        team = p["teamId"]
        counters[team] += 1
        slot = ("블루" if team == 100 else "레드") + str(counters[team])
        row, _ = player_row(g, p, slot, p["participantId"] == 1, champs, augs, set())
        entries.append(row)
    # 한 경기의 데이터를 두 번 읽어도 같은 자리는 한 줄만 남는다.
    rows = combine(entries, entries)
    mine = [r for r in rows if r["is_me"]]
    assert len(rows) == 10 and len(mine) == 1
    for name, data in [("all.csv", rows), ("mine.csv", mine)]:
        with (out / name).open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=ordered_cols(data))
            writer.writeheader()
            writer.writerows(data)
    print("모의 경기 1건, 참가 기록 10건, 내 기록 1건 → collection/demo_output")
    save_xlsx(str(out / "demo.xlsx"), rows, mine)


if __name__ == "__main__":
    demo()
