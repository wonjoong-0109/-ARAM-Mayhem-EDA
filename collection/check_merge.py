"""팀 보관용 두 엑셀에서 초기 참가 기록이 최종 정리본에도 있는지 확인한다.
공개용 CSV를 만드는 프로그램이 아니다. 결과에는 집계 숫자만 출력한다.
"""
import argparse
from collections import Counter
from openpyxl import load_workbook


def records(path, sheet, damage):
    wb = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = wb[sheet].values
        columns = list(next(rows))
        keys = ["경기 번호", "팀", "챔피언", "킬", "데스", "어시스트", "결과", damage]
        indices = [columns.index(k) for k in keys]
        matches = Counter()
        queues = Counter()
        q = columns.index("큐 번호") if "큐 번호" in columns else None
        for row in rows:
            if row[indices[0]] is None:
                continue
            matches[tuple(str(row[i]) for i in indices)] += 1
            if q is not None:
                queues[row[q]] += 1
        return matches, queues
    finally:
        wb.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", help="초기 43경기 엑셀")
    parser.add_argument("final", help="제외 전 913경기 엑셀")
    args = parser.parse_args()
    first, _ = records(args.first, "전체 10명", "챔피언 딜량")
    final, queues = records(args.final, "참가자 10명 전체", "챔피언 피해량")
    for label, group in [("초기", first), ("최종 정리본", final), ("공통", first & final)]:
        print(label, len({r[0] for r in group}), "경기", sum(group.values()), "건")
    print("최종 정리본 큐별 참가 기록", dict(queues))
    if not first or first - final:
        raise SystemExit("초기 자료가 비었거나 일치하지 않는 참가 기록이 있습니다.")


if __name__ == "__main__":
    main()
