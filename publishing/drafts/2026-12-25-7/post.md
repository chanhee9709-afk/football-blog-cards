---
style: classic
title: EPL 감독 대이동, 새 감독 11명 전반기 승자는?
category: 데이터로 보는 축구
post_type: data
summary: 2026-27 프리미어리그는 여름에만 감독 9명이 바뀌었고, 11월엔 맨유 포체티노와 팰리스 토마스 프랑크가 더 왔어요. 새 감독 11명의 부임 후 경기당 승점을 직접 계산해 보니 맨시티 마레스카 1.94점, 리버풀 이라올라 1.81점이 위였고 맨유 포체티노 0.50점이 맨 아래였어요. 누가 왜 성공하고 실패했는지 전술 변화로 따져 보고, 후반기 경질 위험까지 정리했어요.
keywords: [EPL 감독, EPL 감독 교체, 포체티노 맨유, 이라올라 리버풀, 마레스카 맨시티, 프리미어리그 감독]
tags: [EPL감독, EPL감독교체, 프리미어리그, 프리미어리그감독, 감독경질, 포체티노, 맨유, 마레스카, 맨시티, 이라올라, 리버풀, 사비알론소, 첼시, 야이슬레, 뉴캐슬, 글라스너, 노팅엄포레스트, 마르코로제, 본머스, 토마스프랑크, 해외축구, 해축]
sources: ["https://www.espn.com/soccer/story/_/id/50740239/ranked-new-premier-league-managers-arsenal-liverpool-man-city", "https://www.espn.com/soccer/story/_/id/49573637/premier-league-manager-changes-xabi-alonso-andoni-iraola-enzo-maresca", "https://www.espn.com/soccer/story/_/id/50469660/man-united-mauricio-pochettino-manager-michael-carrick", "https://www.skysports.com/football/news/13610882/mauricio-pochettino-appointed-as-manchester-united-head-coach-after-michael-carricks-sacking-at-old-trafford", "https://www.espn.com/soccer/story/_/id/50462553/thomas-frank-appointed-new-crystal-palace-manager", "https://www.skysports.com/football/news/13610988/thomas-frank-crystal-palace-appoint-former-spurs-and-brentford-boss-as-pierre-sages-successor-at-selhurst-park", "https://www.espn.com/soccer/story/_/id/50816620/ipswich-sack-gary-oneil-premier-league", "https://www.skysports.com/football/news/13623119/ipswich-sack-manager-gary-oneil-after-heavy-defeat-at-brighton-with-club-in-premier-league-relegation-zone", "https://www.skysports.com/football/news/13550174/andoni-iraola-liverpool-appoint-former-bournemouth-boss-as-arne-slots-successor-on-two-year-deal", "https://www.skysports.com/football/news/11661/13548773/enzo-maresca-man-city-appoint-former-chelsea-head-coach-as-pep-guardiolas-successor-at-etihad-stadium", "https://www.skysports.com/football/news/11678/13568428/newcastle-united-appoint-matthias-jaissle-as-head-coach-following-eddie-howes-departure-from-st-james-park", "https://www.api-football.com/"]
source_note: "API-Football(순위, 경기 결과, 선발 명단 감독·포메이션, 2025-26 최종 순위, 감독 경력, 12월 25일 06:30 KST), ESPN(새 감독 순위·지표 12월 11일, 여름 감독 교체 정리 8월 23일, 선임·경질 기사), 스카이스포츠(선임·경질 기사, 입스위치 후임 협상 12월 24일)"
data_as_of: "2026-12-25 06:30 KST"
images:
  - file: 2026-12-25-EPL감독대이동-fig-1.png
    caption: 새 감독 11명 발표일과 지휘 기간
  - file: 2026-12-25-EPL감독대이동-fig-3.png
    caption: 프리미어리그 20개 구단 감독 현황
  - file: 2026-12-25-EPL감독대이동-fig-2.png
    caption: 새 감독 부임 후 경기당 승점
  - file: 2026-12-25-EPL감독대이동-fig-4.png
    caption: 여름 새 감독 8명의 전술 변화
  - file: 2026-12-25-EPL감독대이동-tab-1.png
    caption: 제임스의 생각, 생각을 바꿀 조건
thumbnail_prompt: "none"
thumbnail_text: ["맨시티 1.94 vs 맨유 0.50", "EPL 감독 대이동 승자는?"]
thumbnail_file: "2026-12-25-EPL감독대이동-썸네일.png"
threads_text: ""
publish_at: "2026-12-25 07:30"
---

안녕하세요! 제임스입니다~

이번 시즌 EPL 감독 자리는 그야말로 대이동이었어요.

ESPN은 여름에만 감독 9명이 바뀌어 역대 최다라고 전했어요(8월 23일).

11월엔 맨유 포체티노, 팰리스 토마스 프랑크 감독이 더 왔고, 12월 20일엔 입스위치가 게리 오닐 감독을 경질했어요.

새 감독 11명의 부임 후 성적을 경기당 승점으로 줄 세우고, 누가 왜 웃고 울었는지 전술로 따져 봤어요.

[IMAGE]

## EPL 감독 현황: 20팀 중 10팀이 새 벤치

EPL 20팀 가운데 10팀이 지난 시즌 마지막 경기와 다른 감독으로 박싱데이를 맞아요(API-Football 선발 명단 감독 기준).

여름에 바뀐 팀은 맨시티·리버풀·첼시·뉴캐슬·본머스·노팅엄·풀럼·팰리스·입스위치예요.

맨시티는 과르디올라 후임으로 마레스카, 리버풀은 경질된 슬롯 대신 본머스의 이라올라를 데려왔어요(ESPN·스카이).

본머스는 그 자리에 마르코 로제를, 노팅엄은 팰리스를 떠난 글라스너를 앉혔어요.

팰리스는 글라스너 후임 피에르 사주를 11월 12일 경질하고 토마스 프랑크를 선임했어요.

맨유도 같은 날 캐릭 감독을 경질했고, 다음 날 포체티노 선임을 발표했어요(ESPN, 2년 반 계약).

[IMAGE]

## 부임 후 성적: EPL 새 감독 경기당 승점 순위

새 감독 11명 중 경기당 승점 1위는 맨시티 마레스카 감독(16경기 1.94점)이에요.

리버풀 이라올라 1.81점, 뉴캐슬 야이슬레 1.56점이 뒤를 이었어요.

근데 이거 처음 보면 헷갈리죠. 높은 점수가 꼭 '성공'은 아니에요.

같은 팀의 지난 시즌 경기당 승점과 비교하면 오른 팀은 리버풀(+0.23), 뉴캐슬(+0.27), 첼시(+0.07) 셋뿐이에요.

맨시티는 1~7라운드 7연승 뒤 9경기 2승 4무 3패로 꺾였어요.

맨 아래는 맨유 포체티노 감독이에요. 6경기 1승 5패, 7득점 16실점, 경기당 0.50점이에요.

[IMAGE]

## 원인 분석: 성공한 EPL 감독은 무엇을 바꿨나

ESPN은 12월 11일 여름에 온 새 감독 8명을 경기력 지표로 줄 세웠고, 1위는 본머스 로제였어요.

① 로제는 압박 높이를 낮추고 더 직선적으로 공을 보냈어요. ESPN의 조정 골득실이 경기당 0.49 올라 리그 7위에서 2위가 됐어요.

② 글라스너는 노팅엄을 16경기 전부 3-4-2-1로 바꿨어요. 지난 시즌 마지막 경기 4-4-2와 전혀 다른 팀이에요.

노팅엄은 첫 8경기 승점 6, 다음 8경기 승점 12로 결과도 따라오고 있어요(API, 직접 계산).

③ 이라올라는 리버풀의 빌드업 대신 압박을 택했어요. 압박 지표가 7위에서 3위로 올랐고, 비르츠를 공격형 미드필더로 고정했어요(ESPN).

살라와 로버트슨이 떠나고 에키티케가 뛰지 못했는데도 4위(승점 29)를 지킨 이유예요.

[IMAGE]

## 실패한 쪽: 맨유·팰리스·풀럼은 왜 막혔나

실패한 팀의 공통점은 감독이 바뀌어도 수비가 버티지 못했다는 거예요.

맨유는 지난 시즌 캐릭 감독 아래 3위(승점 71)였지만, 이번 시즌 캐릭 10경기 1승에 그쳤어요.

맨유는 두 감독 아래 16경기 모두 4-2-3-1이었어요. 포체티노 감독은 첫 두 경기 리버풀·브렌트퍼드전에서 연달아 0-4로 졌어요.

팰리스 사주 감독은 10경기 2승 1무 7패였어요. 프랑크 감독 부임 뒤엔 6경기 12골로 공격은 살아났지만 14골을 내줬어요.

풀럼 아르벨로아 감독은 ESPN 지표상 지난 시즌과 비슷한데, 결과는 16경기 2승이에요. 최근 6경기 3무 3패예요.

입스위치는 EPL 35경기 연속 실점이라는 역대 기록 속에 오닐 감독과 결별했어요(ESPN·스카이).

## 핵심 쟁점: 첼시 알론소와 뉴캐슬 야이슬레는 실패일까

첼시 사비 알론소 감독은 ESPN 순위에서 8명 중 꼴찌였어요.

압박 지표가 리그 4위에서 14위로 떨어졌고, ESPN은 첼시를 '리그에서 가장 평균적인 팀'이라고 평가했어요.

실제로 첼시는 16경기 30득점 29실점, 7승 2무 7패로 10위예요.

뉴캐슬 야이슬레 감독도 ESPN 순위 7위였어요. 기마랑이스·토날리·고든이 떠난 공격에 패턴이 없다는 지적이에요.

다만 뉴캐슬은 최근 6경기 4승 1무 1패, 승점 13으로 반등했어요(API, 직접 계산).

그래서 저는 뉴캐슬은 '실패'가 아니라 '늦게 출발한 팀'이라고 봐요.

## 제임스의 생각: 후반기 EPL 감독 경질 위험

**저는 후반기에 입스위치 말고도 EPL 감독이 최소 2명 더 바뀐다고 봐요.**

첫째, 강등권 경쟁이 빡빡해요. 15위 코번트리(16점)부터 20위 맨유(11점)까지 승점 5점 안에 6팀이 몰려 있어요.

둘째, 최근 흐름이 나쁜 감독이 많아요. 풀럼은 최근 6경기 승점 3, 에버턴은 승점 2예요.

다만 1월 이적시장 보강이 먼저라, 구단들이 2월까지는 기다릴 가능성도 있어요.

맨유는 지난 시즌 18위 웨스트햄이 39점, 17위 토트넘이 41점이었어요. 40점을 잔류선으로 보면 남은 22경기에서 경기당 1.32점이 필요해요(직접 계산).

제 예상은 맨유가 승점 40점 안팎으로 아슬아슬하게 남는 거예요. 포체티노 감독이 1월 수비 보강을 받는다는 전제예요.

[IMAGE]

여러분은 새 감독 11명 중 누가 진짜 승자라고 보시나요? 후반기 첫 경질은 누구일지 댓글로 남겨 주세요!

※ 순위, 경기 결과, 선발 명단 감독·포메이션, 2025-26 최종 순위는 API-Football(12월 25일 06:30 KST) 기준이에요. 경기당 승점, 전반·후반 8경기 승점, 최근 6경기 승점, 잔류선 계산은 직접 계산했어요.

※ 감독 선임·경질 날짜와 계약은 ESPN과 스카이스포츠 보도예요. 조정 골득실과 압박 지표, 감독 순위는 ESPN(12월 11일, 14라운드까지) 분석이에요. 에버턴은 API 선발 명단의 감독 표기가 시즌 중 바뀌지만, 스카이(10월) 보도로 모예스 체제가 이어진 걸 확인했어요.

※ 입스위치 후임은 스카이(12월 24일) 기준 미정이에요. 경질 위험 확률은 제 판단이에요.

※ 썸네일 사진: Jacek Stanislawek / Wikimedia Commons (CC BY-SA 4.0) (홀란, 맨시티 원정 경기 장면) · 맨체스터 유나이티드 인스타그램 (브루노 페르난데스, 맨유 경기 장면)

함께 보면 좋은 글

· [리버풀 이라올라, 전반기 4위…무엇이 막혔나?](https://blog.naver.com/chanheejk/224527406344)

· [맨유 강등 가나? 크리스마스 꼴찌 잔류는 단 4팀](https://blog.naver.com/chanheejk/224524560888)

· [EPL 박싱데이 일정, 맨유 강등권 탈출 분수령](https://blog.naver.com/chanheejk/224524559389)

#EPL감독 #EPL감독교체 #프리미어리그 #프리미어리그감독 #감독경질 #포체티노 #맨유 #마레스카 #맨시티 #이라올라 #리버풀 #사비알론소 #첼시 #야이슬레 #뉴캐슬 #글라스너 #노팅엄포레스트 #마르코로제 #본머스 #토마스프랑크 #해외축구 #해축
