# portfolio-oop: 객체지향으로 개선한 포트폴리오 생성기

손으로 쓰던 포트폴리오의 **프로젝트 카드**를, Python 객체가 데이터를 검증하고 HTML을 **생성**하도록 바꿨습니다.

- 생성된 페이지: https://dodohyun-ux.github.io/portfolio-oop/
- 개선 전 코드: 태그 [`before-oop`](https://github.com/dodohyun-ux/portfolio-oop/tree/before-oop) (`before/` 폴더에도 같은 사본을 두었습니다)
- 전후 비교: [`before-oop...main`](https://github.com/dodohyun-ux/portfolio-oop/compare/before-oop...main)

## 실행 방법 (Python 3.10 이상, 외부 라이브러리 없음)

```bash
python build.py                                        # data/projects.json -> docs/index.html, docs/profile-README.md
python -m unittest -v                                  # 테스트 25개
python build.py --data examples/invalid-projects.json  # 잘못된 데이터 확인 (빌드 중단, 기존 파일 유지)
```

**새 프로젝트 추가:** `data/projects.json`에 항목 하나(`title`, `start`, `end`, `tags`, `summary`)를 추가하고 `python build.py`를 실행합니다. 코드는 고치지 않습니다.
**사이트에 반영:** `docs/`가 GitHub Pages 경로입니다. 생성된 `docs/index.html`은 기존 포트폴리오 저장소에 그대로 복사해도 되고, `docs/profile-README.md`는 프로필 README로 씁니다.

## 1. 무엇을 왜 개선했나

| | 개선 전 | 개선 후 |
|---|---|---|
| 프로젝트 정보 | `index.html`과 프로필 `README.md`에 **각각 손으로** 작성 | `data/projects.json` **한 곳**에만 작성 |
| 카드 번호 01·02·03 | 직접 입력, 순서가 바뀌면 전부 수정 | 렌더러가 순서대로 자동 부여 |
| 규칙 검사 | 없음 (빈 제목, 잘못된 기간도 그대로 게시) | 객체가 생성될 때 검사하고 잘못되면 빌드 중단 |
| 정렬 | 쓴 순서 그대로 | 종료월 기준 최신순, 기간 표시 추가 |

같은 내용을 두 파일에 따로 적다 보니 한쪽만 고쳐 내용이 어긋나는 일이 생겼습니다. 그래서 **데이터는 한 곳, 규칙은 객체 안, 표현 방식은 교체 가능**하게 만들었습니다.

## 2. 주요 객체와 협력

| 객체 | 아는 것 (상태) | 하는 일 (책임) | 협력 대상 |
|---|---|---|---|
| `Project` | 제목, 기간, 태그, 설명 | 자기 값이 규칙에 맞는지 생성 시 검사, 기간 표기 | 없음 |
| `Portfolio` | Project 목록 (`_projects`) | 중복 제목 거부, 최신순 **스냅샷** 제공 | Project |
| `HtmlCardRenderer` / `MarkdownTableRenderer` | 없음 | 목록을 카드 HTML / 표 Markdown으로 표현 | Project |
| `PageBuilder` | 주입받은 renderer | 템플릿의 `{{PROJECTS}}` 자리를 채움 | Portfolio, renderer |

```mermaid
sequenceDiagram
    participant B as build.py
    participant L as load_portfolio
    participant P as Project
    participant F as Portfolio
    participant G as PageBuilder
    participant R as Renderer
    B->>L: data/projects.json 읽기
    L->>P: from_dict(항목) — 규칙 검사
    L->>F: add(project) — 중복 검사
    B->>G: PageBuilder(HtmlCardRenderer()).build(portfolio, 템플릿)
    G->>F: latest_first()
    F-->>G: 최신순 tuple
    G->>R: render(projects)
    R-->>G: 카드 HTML
    G-->>B: 완성된 페이지 → docs/index.html
```

**"페이지 만들기" 한 번의 흐름:** `build.py`가 요청을 받습니다. `load_portfolio`가 JSON 항목마다 `Project`를 만들고(값 검사), `Portfolio.add`로 넣습니다(중복 검사). `PageBuilder`는 `Portfolio`에 최신순 목록을 받아, 주입받은 renderer에게 표현을 맡기고, 결과를 템플릿에 끼웁니다. 같은 `PageBuilder`에 renderer만 바꿔 끼우면 프로필 README 표가 만들어집니다.

## 3. 적용한 객체지향 개념

- **캡슐화·불변식 (Ch02):** `Project`는 `@dataclass(frozen=True)`와 `__post_init__`으로 *생성이 성공하면 항상 유효*하고, 생성 후에는 값을 바꿀 수 없습니다. 태그는 받은 list를 tuple로 **복사해 보관(copy in)**합니다.
- **실패 원자성 (Ch02):** `Portfolio.add`는 모든 검사를 통과한 뒤에만 `append`하므로, 거부되면 목록이 그대로입니다. 빌드도 두 결과를 모두 만든 뒤에만 파일을 씁니다.
- **스냅샷 반환 (Ch02):** `latest_first()`는 내부 list가 아니라 정렬된 **tuple**을 돌려주므로, 밖에서 `clear()`로 목록을 망가뜨릴 수 없습니다.
- **책임 분리와 협력 (Ch03):** 값 규칙(Project), 목록 규칙(Portfolio), 표현(Renderer), 조립(PageBuilder)을 나눴습니다.
- **인터페이스와 생성자 주입 (Ch03):** `ProjectRenderer`(Protocol)는 `render(projects) -> str`만 약속합니다. `PageBuilder`는 생성할 때 renderer를 받으므로, 같은 코드로 HTML과 Markdown을 만듭니다.
- **상속을 쓰지 않은 이유 (Ch04):** 두 renderer는 공유할 코드가 없고 "형식만 다른 같은 역할"입니다. 그래서 부모 클래스 대신 Protocol과 주입(**조합**)을 택했습니다. 새 형식이 필요하면 `render`만 가진 클래스를 하나 추가하면 됩니다.

## 4. 중요한 설계 결정

**결정 1. 규칙은 데이터를 가진 객체가 지킨다.**
기간·제목 검사를 `build.py`나 렌더러에 두면, 다른 곳에서 Project를 만들 때 검사를 빼먹을 수 있습니다. 그래서 규칙을 `Project.__post_init__`(값)과 `Portfolio.add`(목록)에만 두었습니다. 유효한 Project만 존재하므로 렌더러는 검사 없이 표현만 합니다.

**결정 2. 잘못된 데이터는 문제를 모두 모아 알리고, 아무 파일도 쓰지 않는다.**
첫 오류에서 멈추면 하나 고치고 다시 실행하기를 반복해야 합니다. 그래서 `load_portfolio`는 모든 항목의 문제를 번호와 함께 모은 뒤 `PortfolioDataError`를 냅니다. 이 경우 `docs/`의 기존 페이지는 그대로 남아, 잘못된 페이지가 게시되지 않습니다.

## 5. 확인 사례 (`python -m unittest -v` 25개 통과)

| 구분 | 입력·조건 | 예상 결과 | 실제 결과 | 테스트 |
|---|---|---|---|---|
| 정상 | 실제 데이터 3개로 빌드 | 카드 3개, 최신순, 기간 표시 | 일치 (브라우저에서도 확인) | `test_refactor_keeps_the_same_cards_as_before` |
| 유지(리팩터링) | 개선 전 `before/index.html` vs 생성 페이지 | 카드 제목·태그·설명이 같음 | 같음 (`git diff`상 바뀐 것은 기간 줄과 순서뿐) | 위와 같음 |
| 확장 | JSON에 `RL Challenge`(2026-11~12) 추가 | HTML 카드 4개, 01번이 새 항목, README 표에도 추가 | 일치 | `test_new_project_appears_in_both_outputs_newest_first` |
| 예외 | 빈 제목 / 거꾸로 된 기간 / 중복 제목 / tags 누락 | 4개 문제를 한 번에 보고, 빌드 중단 | 4개 보고, exit 1 | `test_invalid_data_stops_build_and_keeps_old_files` |
| 상태 유지 | 위 실패 시 기존 `index.html` | 기존 내용 그대로, 새 파일 없음 | 그대로 | 위와 같음 |
| 상태 유지 | 중복 제목 `add` 거부 후 | 개수 1개, 기존 항목 그대로 | 일치 | `test_duplicate_title_is_refused_and_state_is_kept` |
| 상태 유지 | `latest_first()` 결과에 `clear()` | 거부(AttributeError), 원본 유지 | 일치 | `test_snapshot_cannot_change_portfolio` |
| 상태 유지 | 생성된 Project의 `end`를 직접 수정 | 거부(FrozenInstanceError) | 일치 | `test_project_cannot_be_changed_after_creation` |
| 경계 | 프로젝트 0개 | "아직 등록된 프로젝트가 없습니다" 표시 | 일치 | `test_empty_data_builds_page_with_message` |
| 경계 | 같은 달에 끝난 두 프로젝트 | 입력 순서 유지 | 일치 | `test_same_month_keeps_insertion_order` |
| 표현 | 제목 `<script>` | HTML에서 escape, 실행 안 됨 | `&lt;script&gt;` | `test_html_escapes_and_formats` |

## 6. 다른 방법과 비교

- **이점:** 콘텐츠를 한 곳에서 관리하고, 잘못된 값은 게시 전에 걸러지며, 새 출력 형식은 클래스 하나로 추가됩니다.
- **비용:** 내용을 바꿀 때마다 `python build.py`를 실행해야 합니다. 파일 수도 늘었습니다.
- **한계:** 정적 생성이라 방문자가 검색·필터를 할 수는 없습니다(JavaScript 방식이 필요). 설명의 꾸밈은 `코드`, **강조** 두 가지만 지원합니다.
- **JavaScript로 브라우저에서 만드는 방식과 비교:** 그 방식은 상호작용이 가능하지만, 검증이 방문자 브라우저에서 일어나 잘못된 데이터도 일단 게시됩니다. 이 방식은 게시 **전에** 막습니다.

## 참고
- 수업 자료: 객체지향프로그래밍 Chapter 01–04 (Task 예제, PlanEntry frozen dataclass, StudyPlan 스냅샷, Formatter와 Protocol, 생성자 주입)
- 페이지 디자인: 1차 과제에서 직접 만든 포트폴리오 (`before/`). 외부 템플릿은 사용하지 않았습니다.
