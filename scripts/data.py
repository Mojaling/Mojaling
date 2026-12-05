# -*- coding: utf-8 -*-
"""프로필 README의 내용. 글·숫자·링크는 여기서만 고치고 `python scripts/build.py`로 다시 만든다.
출처: 노션 포트폴리오 원고. 디자인은 design.py, 글꼴 처리는 textpath.py."""

NAME = '이원희'
HANDLE = 'Mojaling'
ROLE = 'Java 백엔드 · AI 서비스 개발'
COHORT = 'SSAFY 16기'
TAG1 = 'LLM에게 맡길 일과 서버 코드가 맡을 일을 나누고,'
TAG2 = '같은 조건에서 비교한 숫자로 정합니다.'
STACK_LINE = ['Java 17', 'Spring Boot', 'MyBatis', 'MySQL', 'Spring AI']

# 프로필에 걸 노션 포트폴리오. 'a': 결과 중심, 'b': 문제 정의 → 의사결정 → 해결
VERSION = 'a'
NOTION = {
    'a': dict(port='https://www.notion.so/42c149f9605d813d80e5ec9a5a9f11e8', main='https://www.notion.so/42b149f9605d81c097d4ddc0fce3b716'),
    'b': dict(port='https://www.notion.so/42c149f9605d8154af04e67ce3b95f12', main='https://www.notion.so/42c149f9605d81ec8143fb65940c1932'),
}

ABOUT = ('SSAFY 16기에서 Java 백엔드와 AI 서비스 개발을 배우고 있습니다. 관통 프로젝트에서는 팀장으로 '
         'Servlet·JDBC 백엔드를 Spring MVC·MyBatis로 전환하고 Spring AI 여행 도우미를 붙였고, '
         'AI 코어 프로젝트에서는 RAG 서비스와 LangGraph Agent를 기획부터 검증까지 혼자 만들었습니다.')

STRENGTHS = [
    ('데이터 적재와 정합성', 'upsert와 트랜잭션으로, 다시 실행하거나 중간에 실패해도 데이터가 어긋나지 않게 적재합니다.'),
    ('LLM과 서버 코드의 역할 분리', 'Spring AI·LangGraph로 Tool 호출을 구성하고, 날짜·조건 판단과 필수 조회는 서버 코드가 보정합니다.'),
    ('같은 질문 세트로 전후 비교', '모델은 그대로 두고 검색·계획 방식만 바꿔, 같은 질문으로 정확도와 토큰, 응답 시간을 비교합니다.'),
]

# (분류, [(이름, 주력 여부)])
STACK = [
    ('LANGUAGE', [('Java', 1), ('Python', 1), ('JavaScript', 0)]),
    ('BACKEND', [('Spring Boot', 1), ('Spring MVC', 1), ('MyBatis', 1), ('Servlet·JSP', 0), ('Tomcat', 0), ('FastAPI', 0)]),
    ('DATA', [('MySQL', 1), ('SQLite', 0), ('ChromaDB', 0), ('트랜잭션·upsert 적재', 0)]),
    ('AI · SEARCH', [('Spring AI', 1), ('LangGraph', 1), ('LangChain', 0), ('RAG', 0), ('Tool Calling', 0), ('BM25', 0), ('RapidFuzz', 0), ('MMR', 0)]),
    ('FRONTEND', [('Vue 3', 0), ('HTML', 0), ('CSS', 0), ('Java Swing', 0)]),
    ('TEST', [('JUnit 5', 0), ('unittest', 0)]),
    ('EXTERNAL API', [('TourAPI', 0), ('카카오 지도·길찾기', 0), ('DEX Screener', 0), ('GoPlus', 0), ('Etherscan', 0)]),
]


PROJECTS = [
    dict(key='masil', name='마실', sub='전국 관광정보 기반 여행 일정 서비스와 AI 여행 도우미',
         meta='2026.10–11 · SSAFY 관통 프로젝트 · 2명 · 팀장',
         stack=['Java 17', 'Spring Boot 4.1', 'MyBatis', 'MySQL 8', 'Spring AI 2.1'],
         metrics=[('0건', '관광정보 49,793건 동기화 후 공식 목록과 대조한 불일치'),
                  ('41%↓', '다중 Tool 질문 토큰, auto 방식 대비 (응답 시간 62%↓)'),
                  ('168개', '전환 후 기존 테스트 통과 (Java 24개, JS 144개)')],
         note='대가 · Tool이 필요 없는 질문은 토큰 4.1배',
         img=None, link='https://www.notion.so/42b149f9605d811cabc2dd81f7ee950c', link_b='https://www.notion.so/42c149f9605d81b88fd7f8982a80bf2c', link_label='노션 상세'),
    dict(key='eip', name='EIP·ERC 표준 탐색기', sub='이더리움 표준 문서 356건에서 근거를 찾아 답하는 RAG 서비스',
         meta='2026.10 · SSAFY AI 코어 프로젝트 2 · 개인',
         stack=['Python', 'LangGraph', 'LangChain', 'ChromaDB', 'Streamlit'],
         metrics=[('2 → 6', '같은 질문 9개 중 사실이 맞는 답, RAG 미적용 대비'),
                  ('72 → 81', '근거에 담긴 서로 다른 문서 절, MMR 적용 전후'),
                  ('64개', '검증 항목 통과 (검증 스크립트 8개)')],
         note='해결 · Chroma 색인 손상 원인을 재현 실험으로 한글 경로로 확정',
         img='eip.jpg', link='https://github.com/Mojaling/aicorepjt02', link_label='GitHub'),
    dict(key='onchain', name='ONCHAIN ANALYST', sub='조건 기반 암호화폐 토큰 관찰 계획 Agent',
         meta='2026.11 · SSAFY AI 코어 프로젝트 3 · 개인',
         stack=['Python', 'FastAPI', 'LangGraph', 'SQLite'],
         metrics=[('3/5 → 8/8', '실제 모델 실행 완료 횟수, 필수 조회 보충 규칙 전후'),
                  ('167개', '자동 테스트 통과'),
                  ('31/32', '과정 공식 체크리스트 셀프 점검 통과')],
         note='Tool 7개 · 분석 → 계획 → 실행 → 검증 → 평가 → 재계획 → 응답 7단계 그래프',
         img='onchain.jpg', link='https://github.com/Mojaling/aicorepjt03', link_label='GitHub'),
]

SIDE = [
    dict(name='광주 한 끼 길잡이', sub='광주 음식점 공공데이터 RAG 챗봇', meta='2026.09 · 1일 · 2명',
         result='팀 평가 15문항 통과 11 → 15개 (검색 개선 1, 없는 정보 안내 규칙 3)',
         stack=['Python', 'FastAPI', 'LangGraph', 'ChromaDB'], link='https://www.notion.so/42b149f9605d8127b060fe326c827c7b',
         link_b='https://www.notion.so/42c149f9605d8186a08cd11d86f64e55'),
    dict(name='TravelLog', sub='광주·전라 관광 지도와 AI 여행 챗봇', meta='2026.07 · 3일 · 3명',
         result='팀 결과 · 관광 데이터 1,393건 적재, 외부 API 4종 연동, 화면 6개',
         stack=['Vue 3', 'FastAPI', 'SQLite', 'OpenAI API'], link='https://www.notion.so/42b149f9605d818da1b4e88a895d9188'),
    dict(name='EnjoyTrip', sub='Java Swing 관광지 검색·상세 조회', meta='2026.07 · 2일 · 2명',
         result='공공데이터 XML 735건 SAX 파싱, 상세 조회 Service·DAO 담당',
         stack=['Java', 'Swing', 'SAX Parser'], link='https://www.notion.so/42b149f9605d81a19cf0e3e967fa0855'),
]

EDU = dict(name='SSAFY 16기 · 광주 캠퍼스', full='삼성청년SW·AI아카데미(SSAFY) 16기 · 광주 캠퍼스',
           course='Java 백엔드 · AI 서비스 개발 과정', period='2026.07 – 현재', start='2026-07-01')

# (이름, 결과, 팀·역할, 시작, 끝)
CONTESTS = [
    ('우리WON뱅킹 아이디어 경진대회 · WON메이트', '예선 제안서 제출', '팀 3명 · 리서치·제안서 제작', '2026-10-17', '2026-10-23'),
    ('KIC AI 에이전트 공모전', '예선 기획서 제출', '팀 4명 · 위기·거시 데이터 분석', '2026-10-25', '2026-11-12'),
    ('현대차 차량용 앱 공모전 · 두루밋', '예선 기획서 제출', '팀 5명 · 기획·근거 검증', '2026-11-04', '2026-11-15'),
]

CERTS = ['SSAFY A형', 'AICE', 'OPIc IH']
