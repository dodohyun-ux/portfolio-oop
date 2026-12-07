# portfolio-oop

1차 과제에서 만든 포트폴리오의 프로젝트 카드 부분을 Python 객체로 관리하고, 페이지를 자동으로 생성하도록 개선했다.

- 생성된 페이지: https://dodohyun-ux.github.io/portfolio-oop/
- 개선 전 코드: [`before-oop` 태그](https://github.com/dodohyun-ux/portfolio-oop/tree/before-oop) (같은 내용을 `before/` 폴더에도 넣어 두었다)
- 변경 내용 비교: [before-oop...main](https://github.com/dodohyun-ux/portfolio-oop/compare/before-oop...main)

## 실행 방법

Python 3.10 이상이면 되고, 따로 설치할 라이브러리는 없다.

```bash
python build.py                                        # 페이지 생성
python -m unittest -v                                  # 테스트 실행 (25개)
python build.py --data examples/invalid-projects.json  # 잘못된 데이터를 넣었을 때 확인
```

`python build.py`를 실행하면 `data/projects.json`을 읽어서 `docs/index.html`(포트폴리오 페이지)과 `docs/profile-README.md`(GitHub 프로필용 표)를 만든다.
GitHub Pages는 `main` 브랜치의 `docs/` 폴더로 설정했기 때문에, 빌드 결과를 커밋하고 푸시하면 사이트에 바로 반영된다.

새 프로젝트를 추가할 때는 `data/projects.json`에 `title`, `start`, `end`, `tags`, `summary`를 가진 항목을 하나 추가하고 다시 빌드하면 된다. 파이썬 코드는 수정하지 않아도 된다.

## 1. 개선한 기능과 이유

이전에는 같은 프로젝트 정보를 포트폴리오의 `index.html`과 프로필 `README.md` 두 곳에 직접 적었다. 그러다 보니 한쪽만 고치고 다른 쪽을 놓치는 일이 있었고, 카드 번호(01, 02, 03)도 순서를 바꾸면 하나씩 다시 고쳐야 했다. 제목을 비우거나 기간을 잘못 적어도 확인할 방법이 없었다.

| | 개선 전 | 개선 후 |
|---|---|---|
| 프로젝트 정보 | HTML과 README에 각각 직접 작성 | `data/projects.json` 한 곳에만 작성 |
| 카드 번호 | 직접 입력 | 순서에 맞게 자동으로 붙음 |
| 잘못된 값 | 그대로 게시됨 | 빌드할 때 검사해서 막음 |
| 정렬 | 작성한 순서 | 종료월 기준 최신순, 기간 표시 추가 |

## 2. 주요 객체와 협력

| 객체 | 가지고 있는 정보 | 담당하는 일 |
|---|---|---|
| `Project` | 제목, 시작월, 종료월, 태그, 설명 | 만들어질 때 자기 값이 규칙에 맞는지 검사한다 |
| `Portfolio` | Project 목록 | 같은 제목이 두 번 들어오지 않게 막고, 최신순 목록을 돌려준다 |
| `HtmlCardRenderer`, `MarkdownTableRenderer` | 없음 | 프로젝트 목록을 카드 HTML 또는 Markdown 표로 바꾼다 |
| `PageBuilder` | 사용할 renderer | 템플릿의 `{{PROJECTS}}` 자리에 renderer 결과를 넣는다 |

페이지를 만들 때의 순서는 다음과 같다.

```mermaid
sequenceDiagram
    participant B as build.py
    participant L as load_portfolio
    participant P as Project
    participant F as Portfolio
    participant G as PageBuilder
    participant R as Renderer
    B->>L: projects.json 읽기
    L->>P: from_dict(항목) - 값 검사
    L->>F: add(project) - 중복 검사
    B->>G: build(portfolio, 템플릿)
    G->>F: latest_first()
    F-->>G: 최신순 목록(tuple)
    G->>R: render(목록)
    R-->>G: 카드 HTML
    G-->>B: 완성된 페이지
```

1. `build.py`가 `load_portfolio`로 JSON 파일을 읽는다.
2. 항목마다 `Project`를 만들면서 값을 검사하고, `Portfolio.add`로 추가하면서 중복을 검사한다.
3. `PageBuilder`가 `Portfolio`에서 최신순 목록을 받아 renderer에게 넘긴다.
4. renderer가 만든 결과를 템플릿에 넣어 파일로 저장한다.

`PageBuilder`는 같은 클래스를 쓰고 renderer만 바꿔서 넣으면, HTML 페이지와 프로필 README 표를 각각 만들 수 있다.

## 3. 적용한 객체지향 개념

- **캡슐화와 불변식**: `Project`는 `@dataclass(frozen=True)`로 만들고 `__post_init__`에서 값을 검사한다. 수업 자료의 `PlanEntry`와 같은 방식이다. 검사를 통과해야만 객체가 만들어지고, 만들어진 뒤에는 값을 바꿀 수 없다.
- **복사해서 받기와 스냅샷 돌려주기**: 태그는 받은 list를 tuple로 복사해서 저장한다. `Portfolio.latest_first()`는 내부 list 대신 tuple을 돌려준다(수업의 `StudyPlan.snapshot()`). 그래서 밖에서 원본 목록을 바꿀 수 없다.
- **실패해도 상태 유지**: `Portfolio.add`는 검사를 모두 통과한 뒤에만 목록에 추가한다. 빌드도 결과물 두 개를 다 만든 뒤에 파일을 쓰기 때문에, 중간에 실패하면 기존 파일이 그대로 남는다.
- **인터페이스와 생성자 주입**: `ProjectRenderer`(Protocol)는 `render(projects) -> str` 메서드만 정해 둔다. `PageBuilder`는 만들 때 renderer를 받는다. 수업의 `PlainFormatter`/`LoudFormatter` 예제와 같은 구조다.
- **상속을 쓰지 않은 이유**: 두 renderer는 같이 쓸 코드가 없고 출력 형식만 다르다. 그래서 부모 클래스를 만들지 않고 Protocol과 주입(조합)을 사용했다. 다른 형식이 필요해지면 `render`가 있는 클래스를 하나 추가하면 된다.

## 4. 중요한 설계 결정

**규칙은 데이터를 가진 객체 안에 둔다.**
제목이나 기간 검사를 `build.py`나 renderer에서 하면, 다른 곳에서 `Project`를 만들 때 검사를 빠뜨릴 수 있다. 그래서 값에 대한 규칙은 `Project`에, 목록에 대한 규칙(중복 제목)은 `Portfolio`에만 두었다. 올바른 `Project`만 존재하니까 renderer는 검사 없이 출력만 하면 된다.

**잘못된 데이터는 한 번에 모두 알려 주고, 파일은 쓰지 않는다.**
첫 번째 오류에서 바로 멈추면 하나 고치고 다시 실행하는 과정을 반복해야 한다. 그래서 `load_portfolio`는 모든 항목을 검사한 뒤 문제를 번호와 함께 모아서 `PortfolioDataError`로 알려 준다. 이때는 파일을 쓰지 않으므로, 잘못된 페이지가 게시되지 않고 이전 페이지가 그대로 유지된다.

## 5. 확인한 동작

`python -m unittest -v`로 테스트 25개를 실행했고 모두 통과했다. 생성된 페이지는 브라우저에서도 직접 확인했다.

| 구분 | 입력 / 조건 | 예상 결과 | 실제 결과 |
|---|---|---|---|
| 정상 | 실제 데이터 3개로 빌드 | 카드 3개, 최신순, 기간 표시 | 예상대로 나옴 |
| 기존 동작 유지 | 개선 전 `before/index.html`과 생성된 페이지 비교 | 카드 제목, 태그, 설명이 같음 | 같음. `git diff`에서는 기간 줄 추가와 순서 변경만 보임 |
| 확장 | JSON에 `RL Challenge`(2026-11 ~ 2026-12) 추가 | 카드 4개, 새 항목이 01번, README 표에도 추가 | 예상대로 나옴 |
| 예외 | 빈 제목, 거꾸로 된 기간, 중복 제목, tags 누락 | 문제 4개를 한 번에 출력하고 빌드 중단 | 4개 출력, 종료 코드 1 |
| 상태 유지 | 위 예외 상황에서 기존 `index.html` | 내용이 바뀌지 않음 | 그대로 유지 |
| 상태 유지 | 중복 제목을 `add` | 거부되고 목록은 1개 그대로 | 예상대로 |
| 상태 유지 | `latest_first()` 결과에 `clear()` 호출 | 오류가 나고 원본 유지 | AttributeError, 원본 유지 |
| 상태 유지 | 만든 Project의 `end` 값 직접 변경 | 오류 | FrozenInstanceError |
| 경계 | 프로젝트 0개 | "아직 등록된 프로젝트가 없습니다" 표시 | 예상대로 |
| 경계 | 같은 달에 끝난 프로젝트 2개 | 입력한 순서 유지 | 예상대로 |
| 표현 | 제목에 `<script>` 입력 | HTML에서 문자로만 보임 | `&lt;script&gt;`로 변환됨 |

각 사례의 테스트 코드는 `tests/` 폴더에 있다. 예외 사례는 `examples/invalid-projects.json`으로 직접 실행해 볼 수 있다.

## 6. 다른 방법과 비교

- **좋아진 점**: 내용을 한 곳에서만 관리하면 된다. 잘못된 값은 게시하기 전에 걸러진다. 새 출력 형식은 클래스 하나로 추가할 수 있다.
- **비용**: 내용을 바꿀 때마다 `python build.py`를 실행해야 하고, 파일 수가 늘었다.
- **한계**: 미리 페이지를 만들어 두는 방식이라, 방문자가 페이지에서 검색하거나 필터링하는 기능은 없다. 설명의 서식도 `코드`와 **굵게** 두 가지만 지원한다.
- **JavaScript 방식과 비교**: JavaScript로 브라우저에서 처리하면 검색 같은 상호작용을 넣을 수 있다. 하지만 검사가 방문자 브라우저에서 이루어지기 때문에, 잘못된 데이터도 일단 게시된다. 이 방식은 게시하기 전에 막을 수 있어서 선택했다.

## 참고 자료

- 객체지향프로그래밍 강의자료 Chapter 01~04 (Task, PlanEntry, StudyPlan, Formatter, Protocol, 생성자 주입 예제)
- 페이지 디자인은 1차 과제에서 만든 내 포트폴리오를 그대로 사용했다 (`before/`). 외부 템플릿은 사용하지 않았다.
- 설계 아이디어 정리와 코드 초안 작성에 AI(Claude)를 활용했다. 구조와 규칙은 직접 검토했고, 테스트와 브라우저 확인은 직접 실행해서 결과를 확인했다.
