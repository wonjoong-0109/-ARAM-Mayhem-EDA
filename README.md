# 증강 칼바람의 팀 조합과 승률

리그 오브 레전드 856경기 전적 분석 · 탐색적 데이터 분석 기말 프로젝트  
**턱시민박회장** ｜ 김원중 · 김주한 · 박시민 · 최병현

## 어떤 조합의 승률이 가장 높았을까?

우리 조가 모은 856경기에서 양 팀 1,712팀을 7가지 역할의 인원수로 분류했다. 30회 이상 등장한 17가지 조합 중 **AP 딜러 2명, AD 딜러 2명, 서포터 1명**인 팀이 21승 10패로 가장 높은 승률(67.7%)을 기록했다. 2위와의 승률 차이는 통계적으로 뚜렷하지 않았다.

![승률 1위와 등장 횟수 1위 조합의 역할 구성 및 승패](results/lineups.png)

[보고서 그림 5 · 17가지 조합 순위](results/ranking.png)　·　[전체 194가지 조합](results/compositions.csv)　·　[검정 결과](results/tests.csv)

전체 조합표에는 3번 나와 3번 이긴 조합도 있다. 보고서 순위를 확인할 때는 `30회 이상` 열이 `True`인 행만 보면 된다. [최소 등장 횟수별 비교](results/limits.csv)에서는 기준을 20회와 40회로 바꾼 결과도 볼 수 있다.

## 경기 수가 파일마다 다른 이유

| 단계 | 규모 | 확인할 파일 |
|---|---:|---|
| 11개 계정의 기록을 경기 번호로 묶음 | 계정별 1,077건 → 913경기 | [games.csv](games.csv)의 `accounts` 합계와 행 수 |
| 다시하기 26경기와 그 외 9분 미만 29경기 제외 | 858경기, 참가 기록 8,580건 | [players.csv](players.csv)의 `game`, `side`, `champion` |
| 활동 기록이 없는 참가자가 포함된 2경기 제외 | 856경기, 참가 기록 8,560건 | [선별 내역](results/audit.csv)과 [팀별 기록](results/teams.csv) 1,712행 |

참가 기록은 한 사람이 한 경기에 참여할 때마다 한 건씩 집계했다. 수동 검토 대상 158건은 `players.csv`에서 `review`가 ‘수동 분류’인 157건과 ‘보류’ 1건이다. 아이템별 판정 기준은 [item_groups.csv](item_groups.csv)에서 확인할 수 있다.

## 실행 방법

저장소를 내려받은 뒤 [analysis.py](analysis.py)가 있는 폴더에서 Python 3.10 이상으로 실행한다. 첫 명령은 표준 라이브러리만 사용한다. 그림을 다시 만들려면 다음 두 명령도 실행한다.

```sh
python analysis.py
python -m pip install -r requirements.txt
python charts.py
```

한글 글꼴은 맑은 고딕, AppleGothic, 나눔고딕, Noto Sans CJK KR 등을 자동으로 찾는다. 글꼴이 감지되지 않으면 KOREAN_FONT 환경변수에 한글 글꼴 파일의 경로를 지정한다. 글꼴과 matplotlib 버전에 따라 그림의 모양은 조금 달라질 수 있다. 실행하면 results 폴더 안의 같은 이름 결과를 덮어쓴다.

## 전적 수집과 역할 분류

1. 팀원들이 직접 수집한 전적은 팀원 계정 4개와 지인 계정 7개에서 가져왔다. Claude의 도움으로 작성한 Python 프로그램으로 로그인한 리그 오브 레전드 클라이언트에서 증강 칼바람 경기와 양 팀 참가자 10명의 상세 전적을 가져왔다. 경기 일자는 2026년 10월 21일~12월 10일이다.
2. 총 11개 계정에서 수집한 1,077건은 같은 경기 번호를 한 번만 세면 913경기다. G0031의 블루 팀에는 수집 계정이 4개 있어 계정별 전적에 4번 나타났다. games.csv에서 accounts를, players.csv에서 source_account의 합을 비교하면 된다.
3. 다시하기 26경기와 그 외 9분 미만 종료 29경기를 제외한 858경기에 역할을 붙였다. [LoL.PS](https://lol.ps/aram-mayhem)의 챔피언별 역할 및 코어 조합을 참고하고 팀의 기준에 따라 종료 아이템과 피해 유형을 확인했다. 수동 검토 대상 158건은 승패를 가리고 검토했다. 157건의 역할을 정했고 활동 기록이 없는 볼리베어 1건은 보류했다. 칼리스타는 역할 후보가 AD 딜러 하나라 자동 분류에서 역할이 정해져 수동 검토 대상에 포함되지 않았다.
4. 킬, 데스, 어시스트, 챔피언 피해량, 받은 피해량, 미니언 수와 증강 수가 모두 0인 참가자가 있는 두 경기(G0163, G0511)를 양 팀 모두 제외했다. 실제 이탈 여부는 확인할 수 없다. 빈 아이템 칸만으로 판정하지 않았다.
5. 최종 8,560건은 참가 기록 수다. 한 명이 여러 경기에 참여할 수 있다. 한 경기는 양 팀으로 나눠 각 한 번씩 집계했다.

### 수집한 전적에서 역할 분류까지 직접 확인하려면

[수집 과정](collection/README.md) · [선별 전 엑셀 9,130건](collection/matches.xlsx) · [추가 추출 코드 공개판](collection/mayhem_to_excel.py) · [역할 판정 방법](classification/README.md) · [자동 분류 코드](classification/classify.py) · [수동 검토 158건](classification/manual.csv)

팀의 초기 43경기 참가 기록 430건은 모두 최종 정리본에서도 확인했다. 계정명과 실제 경기 번호, 개인 식별자, 경기 일시를 제거하고 분석에 필요한 전적을 공개한다. 클라이언트에 접속할 필요 없이 경기별 자료의 엑셀 변환부터 다시 실행할 수 있다.

다음 명령은 참가 기록을 엑셀로 변환하고 역할을 분류한 뒤, 재생성한 두 CSV가 제출한 분석 입력과 같은지 비교한다. 자동 분류 코드는 당시 엑셀에 남긴 규칙으로 다시 작성했다. 수동 판정 158건은 조원들의 검토 결과를 반영한다.

```sh
python -m pip install -r requirements.txt
python collection/mayhem_to_excel.py
python classification/rebuild.py collection/rebuilt.xlsx
python analysis.py
python charts.py
```

검증이 끝나면 `games.csv` 913행과 `players.csv` 8,580행의 일치 여부가 출력된다. `reproduced/steps.csv`에서 각 참가자의 판정 과정을 확인할 수 있다. 분석과 그림은 대조가 끝난 저장소 최상위의 두 CSV를 사용한다. 원본 JSON과 계정 정보가 담긴 엑셀은 팀에서 별도로 보관한다.

## 데이터 공개 및 개인정보 보호

분석 결과를 재현할 수 있도록 공개용 전적 데이터를 별도로 만들었다. 원본에서 제외한 정보와 분석을 위해 남긴 정보는 다음과 같다.

- 실제 소환사명, 계정 식별자, 경기 일시는 공개 자료에서 제외했다. 실제 경기 번호는 `G0001` 형식의 대체 번호로 바꿨다.
- `players.csv`의 `source_account`에는 참가자가 전적 수집 대상 계정인지 여부만 기록했다(`1`: 수집 대상, `0`: 그 외). 이 값은 경기별 수집 계정 수를 확인하는 데 사용한다.
- 챔피언, 아이템, 승패, 킬·데스·어시스트, 피해량 등 역할 분류와 분석에 필요한 기록은 유지했다.
- 원본 JSON과 계정 정보가 포함된 원본 엑셀은 공개 저장소에서 제외했다. [공개용 엑셀](collection/matches.xlsx)에는 선별 전 913경기의 참가 기록 9,130건이 들어 있다.

**재현 결과:** 공개용 자료로 엑셀 변환과 역할 분류를 다시 실행한 결과, [games.csv](games.csv) 913행과 [players.csv](players.csv) 8,580행이 기존 분석용 데이터와 각각 모두 일치했다.

## 입력 파일의 열 설명

| 파일 | 범위 | 주요 열 |
|---|---|---|
| games.csv | 중복을 제거한 913경기 | game은 대체 번호, patch는 패치, minutes는 분 단위 시간, accounts는 수집 계정 수, status는 포함 여부 및 제외 사유 |
| players.csv | 858경기, 8,580건 | game과 side로 팀을 구분하며 champion은 챔피언, result는 승패, source_account는 수집 계정 여부(1 또는 0) |
| item_groups.csv | 장비 194종 | item은 아이템 이름, original_group은 초기 분류, group은 검토 후 분류 |

players.csv의 role은 최종 역할, candidate는 후보, auto_role과 rule은 수동 검토 전 판정과 근거, review는 검토 상태다. kills, deaths, assists는 킬·데스·어시스트다. damage는 챔피언에게 가한 피해량, physical, magic, true_damage는 물리·마법·고정 피해량이다. 세 피해량의 합과 총피해량이 조금 다른 사례가 있어 팀 합산에는 damage를 사용했다. taken은 받은 피해량, minions는 미니언 수, augments는 증강 수, item1~item6은 종료 시점의 장비 칸이다. 장비 칸의 순서를 구매 시점으로 해석하지 않았다.

## 결과 파일 안내

| 보고서 내용 | results 파일 |
|---|---|
| 경기 선별, 수집 계정 수, 패치별 경기 수, 교차 확인 | [audit.csv](results/audit.csv) |
| 기초통계와 역할군 분포 | [basics.csv](results/basics.csv), [roles.csv](results/roles.csv) |
| 팀 단위 지표와 194가지 조합별 승패 | [teams.csv](results/teams.csv), [compositions.csv](results/compositions.csv) |
| 기준을 20·30·40회로 바꿨을 때의 순위와 상관계수 | [limits.csv](results/limits.csv) |
| 다섯 번째 역할 비교와 1위 조합의 승패별 지표 | [summary.csv](results/summary.csv) |
| 1위 조합 안에서 경기 시간, 상대 탱커, 서포터와 피해량·데스 비교 | [conditions.csv](results/conditions.csv) |
| 양측 검정 및 네 가지 비교에 대한 보정 | [tests.csv](results/tests.csv) |
| 표지 및 그림 1~2. 두 조합의 구성과 수집 단계 | [cover.png](results/cover.png), [lineups.png](results/lineups.png), [collection.png](results/collection.png) |
| 그림 3~4. 말파이트 아이템과 역할별 참가 비중 | [builds.png](results/builds.png), [distribution.png](results/distribution.png) |
| 그림 5~8. 승률 순위, 등장 빈도, 다섯 번째 역할, 승패별 지표 | [ranking.png](results/ranking.png), [frequency.png](results/frequency.png), [fifth.png](results/fifth.png), [outcomes.png](results/outcomes.png) |
| 그림 9~10. 서포터별 승패와 승리 팀 비교 | [supporters.png](results/supporters.png), [win_comparison.png](results/win_comparison.png) |

conditions.csv의 ‘분당 피해 및 데스’ 값에서 첫 번째 True는 상대보다 분당 피해가 높다는 뜻이고 두 번째 True는 상대보다 데스가 적다는 뜻이다. summary.csv에서 시간은 팀별 집계이고, basics.csv에서 시간은 경기마다 한 번씩 집계한다. 표준편차는 표본 표준편차를 사용한다.

## 그림과 표를 읽는 방법

표지에서 주황색 점은 102회로 가장 자주 등장한 조합이다. 다섯 번째 역할 그래프와 보고서 표는 관측 승률 내림차순으로 정렬했다. 분당 데스 차이는 반올림 전 평균으로 계산했다. 탱커 조합과 서포터 조합의 차이는 약 0.23160회로, 소수 둘째 자리까지 표시하면 0.23회다.

그림 2의 수집 계정은 팀원 4개와 지인 7개다. 이 숫자는 팀이 확인한 수집 정보다. 게임별 참여 계정 수와 제외 사유는 games.csv에서 집계했다. 그림 3은 players.csv의 아이템 슬롯에 item_groups.csv의 분류를 적용한다. 슬롯이 구매 순서를 나타내지는 않는다.

그림 9는 1위 조합 31팀을 서포터 챔피언별로 묶어 승리 팀과 패배 팀을 각각 표시한다. 그림 10은 1위 조합이 이긴 21팀과, 1위 조합이 양쪽 모두에 없던 826경기의 승리 팀을 비교한다. 두 비율은 별개다. 한 팀이 두 조건을 모두 만족할 수 있다. 나머지 9경기는 1위 조합이 한쪽에만 나오고 패한 경우라 두 비교 집단에 들어가지 않는다.

## 해석 범위

최소 30회는 소수 표본의 극단적인 승률을 줄이기 위해 정한 탐색 기준이다. 31팀이 등장한 경기는 30개다. 양 팀이 모두 1위 조합인 경기는 1승 1패가 고정되므로, 50%와 비교할 때는 나머지 29경기의 20승 9패에 정확 이항검정을 적용했다. 조합 간 비교는 한 경기 안에서 양 팀의 승패를 함께 바꾸는 순열검정으로 계산했다. 이 검정은 귀무가설 아래 경기별 양 팀의 승패가 교환 가능하다고 가정한다. 다섯 번째 역할 비교 네 건에는 본페로니 보정을 적용했다. 순위를 보고 검정 대상을 고른 점과 반복 참가, 증강, 패치 차이는 남아 있다. 경기 종료 아이템도 경기 상황의 영향을 받는다. 이 결과로 특정 조합이 승리를 보장하거나 특정 역할을 바꾸면 승률이 오른다고 결론 내릴 수 없다.
