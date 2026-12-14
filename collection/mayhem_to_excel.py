"""팀의 mayhem_to_excel.py에서 분석에 필요한 변환 규칙을 옮긴 오프라인 공개판.
입력은 실제 경기 번호와 플레이어 정보를 제거한 참가 기록이다.
"""
import csv
import re
from pathlib import Path
import xlsxwriter

ROOT = Path(__file__).resolve().parent
MAYHEM_QUEUES = {2400, 2450}
REMAKE_SECONDS = 300
STATS = [
    ("킬", "kills"), ("데스", "deaths"), ("어시스트", "assists"),
    ("챔피언 피해량", "totalDamageDealtToChampions"),
    ("물리 피해", "physicalDamageDealtToChampions"),
    ("마법 피해", "magicDamageDealtToChampions"),
    ("고정 피해", "trueDamageDealtToChampions"),
    ("받은 피해량", "totalDamageTaken"), ("미니언", "totalMinionsKilled"),
]


def read(file):
    with (ROOT / file).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def patch_of(game):
    m = re.match(r"(\d+)\.(\d+)", str(game.get("gameVersion") or ""))
    if not m:
        return None
    major, minor = int(m.group(1)), int(m.group(2))
    return (major + 10 if major < 20 else major), minor


def build_rows():
    names = {(r["kind"], r["id"]): r["name"] for r in read("names.csv")}
    for g in read("records.csv"):
        if int(g["queueId"]) not in MAYHEM_QUEUES:
            continue
        major, minor = patch_of(g)
        seconds = int(g["gameDuration"])
        remake = seconds < REMAKE_SECONDS or g["gameEndedInEarlySurrender"] == "1"
        row = {
            "경기": g["game"], "진영": {"100":"블루", "200":"레드"}[g["teamId"]],
            "챔피언": names["champion", g["championId"]], "결과": "승" if g["win"]=="1" else "패",
            "패치": f"{major}.{minor}", "시간(분)": round(seconds/60, 2),
            "큐 번호": int(g["queueId"]), "다시하기": int(remake), "수집 계정": int(g["source_account"])
        }
        row.update({title: int(g[key]) for title, key in STATS})
        row["증강 수"] = int(g["augments"])
        for i in range(6):
            item = g[f"item{i}"]
            row[f"아이템{i+1}"] = names["item", item] if item!="0" else ""
        yield row


def save_excel(path):
    rows = list(build_rows())
    with xlsxwriter.Workbook(path, {"strings_to_urls": False, "strings_to_formulas": False}) as wb:
        wb.set_properties({"title":"증강 칼바람 | 경기 선별 전 자료", "author":"턱시민박회장"})
        sheet = wb.add_worksheet("참가 기록")
        heads = list(rows[0])
        sheet.freeze_panes(4, 3)
        sheet.hide_gridlines(2)
        title = wb.add_format({"bold":True, "font_size":15, "font_color":"white", "bg_color":"#183B43", "valign":"vcenter"})
        info = wb.add_format({"font_color":"#244953", "bg_color":"#E7F3EF", "valign":"vcenter"})
        sheet.set_row(0, 35)
        sheet.merge_range("A1:I1", "  증강 칼바람    /    경기 선별 전 참가 기록", title)
        sheet.set_row(1, 24)
        sheet.merge_range("A2:I2", "  913경기  ·  참가 기록 9,130건  ·  경기 번호는 공개용 대체값  ·  수집 계정과 다시하기는 해당 시 1", info)
        sheet.set_row(2, 22)
        sheet.merge_range("A3:I3", "  피해량은 챔피언 대상이며 아이템은 경기 종료 시 보유한 장비다. 빈칸은 장비 없음으로 읽는다.", info)
        sheet.set_row(3, 25)
        sheet.autofilter(3, 0, len(rows)+3, len(heads)-1)
        widths = [12,11,20,10,10,12,12,13,13,9,10,13,18,15,15,15,16,11,11] + [26]*6
        headers = [wb.add_format({"bold":True,"bg_color":col,"font_color":"white","valign":"vcenter","align":"center"}) for col in ["#24564F","#315174","#655071"]]
        styles = [[wb.add_format({"bg_color":color,"font_color":"#1C3640","num_format":fmt}) for fmt in ("General","0.00","#,##0")] for color in ("#F0F6F5","#FFFFFF")]
        for j, key in enumerate(heads):
            sheet.set_column(j,j,widths[j])
            sheet.write(3,j,key,headers[0 if j<9 else 1 if j<19 else 2])
        for i, row in enumerate(rows):
            for j, value in enumerate(row.values()):
                sheet.write(i+4,j,value,styles[(i//10)%2][1 if j==5 else 2 if 12<=j<=16 else 0])
        sheet.set_landscape()
        sheet.repeat_rows(0,3)
        sheet.fit_to_pages(1,0)


if __name__ == "__main__":
    target = ROOT / "rebuilt.xlsx"
    save_excel(target)
    print("전적 변환 완료", target.name)
