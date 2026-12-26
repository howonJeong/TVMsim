# TVMsim
 
고속철도 신호 시스템(TVM430 · 연동장치 · CTC)을 단순화해 구현한 Python 시뮬레이터
 
*A simplified Python simulator of high-speed railway signalling: TVM430 cab signalling, interlocking, and CTC.*
 
---
 
## 동기 · Motivation
 
2026년 11월, 경부고속선 동대구–경주 구간에서 열차 한 대가 고장 나면서 12시간 가까이 지연 여파가 있었음. 이 일을 계기로 고속철도가 열차 간격을 어떻게 유지하는지, 분기에서 충돌을 어떻게 막는지, 이상 상황을 누가 어떻게 처리하는지 궁금해짐.
 
> In November 2026, a single train failure between Dongdaegu and Gyeongju on the Gyeongbu High-Speed Line caused knock-on delays lasting nearly 12 hours. It made me curious how high-speed lines keep trains apart, how junctions prevent collisions, and who handles abnormal situations and how.
>
> This project aims to understand that system by building it, and to get comfortable with Python and its ecosystem along the way.
 
---
 
## 목표 · Goals
 
예전에 비슷한 프로젝트를 AI에 전부 맡기는 바이브 코딩으로 시도한 적이 있음.
코드는 늘어났지만 내가 무엇을 만들고 있는지 설명할 수 없었고, 결국 좌절했다. 그래서 이번에는 다르게 하려고 이 프로젝트를 시작했다.
 
- **이해하며 만들기**: 모든 코드를 직접 작성하고, 왜 그렇게 짰는지 설명할 수 있을 것
- **Python 실력**: PS 위주의 C++ 경험에서 벗어나, Python과 그 생태계에 익숙해질 것
- **규모 있는 프로젝트 경험**: 모듈 분리, 클래스 설계, 버전 관리, 테스트 등
  한 파일짜리 풀이에서는 얻기 어려운 경험을 쌓을 것
 
> I once tried a similar project through pure "vibe coding", leaving everything to AI.
> The code grew, but I couldn't explain what I was building, and I ended up frustrated.
> This project started from the decision to do it differently.
>
> - **Build with understanding**: write every line myself and be able to explain why
> - **Python proficiency**: move beyond competitive-programming C++ and get fluent in Python and its ecosystem
> - **Real project experience**: module structure, class design, version control, and testing,
>   which single-file problem solving doesn't teach
 
---
 
## 설계 원칙 · Design Principles
 
- **실제 구조를 따른다**: 각 계층은 실제 시스템에서 그 장치가 아는 정보만 안다. 신호 계층(연동, TVM)은 열차의 진짜 위치가 아니라 검지 결과만 읽는다.
- **판단은 한 곳에서**: 진로와 분기기는 연동장치를 통해서만 바뀐다. 키보드, UI, CTC는 요청만 한다.
- **그리기는 읽기만**: 렌더러는 상태를 읽어서 그리기만 하고, 아무것도 바꾸지 않는다.
 
> - **Follow the real structure**: each layer knows only what its real-world counterpart knows. The signalling layer reads detection results, never the trains' true positions.
> - **One place decides**: routes and switches change only through the interlocking. Keyboard, UI and CTC only send requests.
> - **Rendering only reads**: the renderer draws state and never changes it.
 
---
 
## AI 활용 · Use of AI
 
이 프로젝트는 AI (Claude Opus 5.5)를 멘토처럼 활용하며 진행했다.
> 지침: PS 같은 코딩 문제나 스스로 사고가 필요한 문제를 풀다가 궁금증이 생겨 질문하면,
> 모든 정답을 알려줄 수 없다고 말하고 도와달라고 한 부분에 대해서만 도와줄 것.
 
- **도메인 학습**: TVM430, 연동장치, CTC, KTCS-2 등 철도 신호 개념 설명
- **설계 논의**: 자료구조, 클래스 구조, 모듈 분리 방향에 대한 피드백
- **코드 리뷰**: 작성한 코드의 버그와 개선점을 힌트 위주로 지적받음
- **문서·데이터 초안**: README 초안, 예시 배선 YAML, 개발·학습 노트 정리
 
코드는 정답을 받지 않고 직접 작성하는 것을 원칙으로 했다.
 
> This project was built with AI (Claude Opus 5.5) used as a mentor.
>
> Rule: When I ask about a coding problem or anything that requires my own thinking,
> do not give the full answer; help only with the specific part I ask about.
>
> - **Domain learning**: explanations of railway signalling concepts (TVM430, interlocking, CTC, KTCS-2)
> - **Design discussion**: feedback on data structures, class design, and module layout
> - **Code review**: bugs and improvements pointed out mainly as hints
> - **Drafts**: README draft, example track layout YAML, and tidying of dev/learning notes
>
> As a rule, the code itself was written by me rather than copied from AI answers.
 
---
 
## 모델링 대상 · What It Models
 
| 계층 · Layer | 실제 시스템 · Real System | 이 프로젝트에서의 역할 · Role in This Project |
| --- | --- | --- |
| 선로 · Track | 폐색 구간, 분기기, 신호 · Block sections, switches, signals | 블록·분기기·신호를 노드로 하는 방향 그래프 · Directed graph of blocks, switches, and signals |
| 점유 검지 · Occupancy | 궤도회로 · Track circuits | 열차 위치로 블록 점유 상태 갱신 · Updates block occupancy from train positions |
| 연동장치 · Interlocking | 전자연동장치 · Electronic interlocking | 진로 설정 조건 검사, 쇄정·해정, 겹치는 진로 배제 · Route checks, locking/release, conflicting-route exclusion |
| 열차 방호 · Train Protection | TVM430 차내신호 · TVM430 cab signalling | 가장 가까운 정지점까지의 블록 수로 속도코드 계산 · Speed codes from block count to the nearest stop point |
| 열차 · Train | 차상 장치 + 기관사 · Onboard unit + driver | 가감속, 코드 추종, 과속 시 자동 제동 · Acceleration, code following, overspeed braking |
| 관제 · Control | CTC, 자동진로설정 · CTC, automatic route setting | 운행계획 기반 진로 요청, 수동 진로 변경 · Timetable-based route requests, manual overrides |
 

---
## 로드맵 · Roadmap
 
- [x] **1. 선로 모델 · Track Model** — YAML 배선 로딩, `Block` dataclass, 콘솔 출력
  <br>*Load layout from YAML, `Block` dataclass, console output* — 21Nov26 finished
- [x] **2. 점유 검지 · Occupancy Detection** — 열차 위치에 따른 점유 자동 갱신 (블록 두 개에 걸친 열차 포함)
  <br>*Automatic occupancy from train position, including trains spanning two blocks* — 22Nov26 finished
- [x] **3. 연동 로직 · Interlocking** — 진로 정의, 설정 조건, 쇄정·해정, 겹치는 진로 배제
  <br>*Route definitions, setting conditions, locking/release, conflict exclusion* — 26Dec26 finished
- [x] **3.5. 시각화 기초 · Visualization Basics** — pygame 렌더러, 배선도·진로·신호·쇄정 시각화, HUD
  <br>*pygame renderer, track layout, routes, signals, switch locks, HUD* — 26Dec26 finished
- [ ] **4. TVM 코드 계산 · TVM Speed Codes** — 정지점에서 거꾸로 따라가며 블록별 속도코드 부여
  <br>*Assign per-block speed codes by tracing back from stop points*
- [ ] **5. 열차 동역학 · Train Dynamics** — 가감속, 코드 추종, 과속 시 자동 제동
  <br>*Acceleration/braking, code following, automatic overspeed braking*
- [ ] **6. 시뮬레이션 루프 · Simulation Loop** — 위치 → 점유 → 코드 → 열차 제어 순서의 고정 틱 갱신
  <br>*Fixed-tick update: position → occupancy → codes → train control*
- [ ] **7. CTC 계층 · CTC Layer** — 운행계획 기반 자동진로설정, 수동 진로 요청
  <br>*Timetable-based automatic route setting, manual route requests*
- [ ] **8. 시각화 고급 · Visualization Advanced** — 열차 움직임 시각화, 최종 UI
  <br>*Train movement visualization, final UI*
- [ ] **9. 이상 상황 · Abnormal Scenarios** — 고장 열차, 진로 취소와 접근쇄정, 반대 선로 운행
  <br>*Failed trains, route cancellation with approach locking, wrong-line running*


---

## 현재 상태 · Current Status

### 연동로직까지 완성된 상태

초록은 설정된 진로, 노란 사각형은 쇄정된 분기기, 빈 사각형은 풀린 분기기, 원은 신호(초록 진행·빨강 정지).

> Green: active route, yellow square: locked switch, hollow square: free switch, circle: signal (green = proceed, red = stop).

![진로 R2와 R5가 설정된 화면](docs/images/26dec2026_interlocking1.png)

진로 R2(2번선 진입)와 R5(유치선2 입환)가 설정된 상태.
> Routes R2 (into track 2) and R5 (shunting into siding 2) set.

![R5 취소 후 진로 R2와 R4가 설정된 화면](docs/images/26dec2026_interlocking2.png)

R5를 취소하고 R4(유치선1 입환)를 설정한 상태. W3가 정위로 돌아가 D1 쪽이 열렸다.
> R5 cancelled and R4 (shunting into siding 1) set. W3 moves back to normal, opening the way to D1.

![R2 취소 후 R5가 설정된 상태에서 R4 요청이 거부된 화면](docs/images/26dec2026_interlocking3.png)

R5가 설정된 상태에서 R4를 요청하면 거부된다. 두 진로는 분기기 구간 W3T를 함께 지나고, 분기기 W3를 서로 반대 방향으로 요구하기 때문이다.
> With R5 active, a request for R4 is rejected: both routes pass through switch block W3T and require switch W3 in opposite directions.

![연동 시연: 진로 설정, 충돌 거부, 취소](docs/images/interlocking.gif)

---
 
## 프로젝트 구조 · Project Structure
 
```
TVMsim/
├── main.py              # 실행 진입점 · Entry point
├── simcore/             # 시뮬레이션 패키지 · Simulation package
│   ├── track.py         #   선로, 분기기 · Track, switches
│   ├── train.py         #   열차 · Train
│   ├── interlock.py     #   신호, 진로, 연동 · Signals, routes, interlocking
│   └── render.py        #   pygame 렌더러 · Renderer
├── data/                # 배선 YAML · Track layout YAML
├── tests/               # pytest (예정 · planned)
├── docs/
│   ├── devlog/          # 개발 노트 (한 것, 다음 할 일) · Development log
│   └── tech/            # 학습 노트 (개념 정리) · Technical notes
└── requirements.txt
```
 
---
 
## 기술 스택 · Tech Stack
 
- **Python 3.10+**
- **PyYAML** — 배선 데이터 · Track layout data
- **pygame-ce** — 시각화 · Visualization
- **pytest** — 연동 규칙 테스트 (예정) · Interlocking rule tests (planned)
- **ruff** — 포맷팅, 린트 · Formatting and linting
 
---
 
## 참고 · Disclaimer
 
이 프로젝트는 학습용 시뮬레이터이다.
 
- 블록 길이는 실제 경부고속선 배치가 아니라 TVM430 일반값(평탄 구간 약 1500m)을 바탕으로 한 예시이고, 속도코드 단계는 단순화되었다.
- 실제 연동장치와 ATP는 SIL4 등급으로, 다중화 하드웨어와 형식 검증, 독립 안전 평가를 거친다. 이 프로젝트는 그런 안전 공학의 요구사항은 다루지 않는다 (못한다).
- 블록 단위 동작이 직관적인 TVM 방식을 먼저 구현하였다.
 
> This is a learning-oriented simulator.
>
> - Block lengths are illustrative values based on typical TVM430 layouts (about 1,500 m on level track), not the actual Gyeongbu line, and speed-code steps are simplified.
> - Real interlockings and ATP systems are SIL4-rated, built on redundant hardware, formal verification, and independent safety assessment. This project does not (and cannot) address those safety-engineering requirements.
> - TVM was implemented first because its block-based behaviour is intuitive.
 