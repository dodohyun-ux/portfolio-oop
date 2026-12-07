"""PageBuilder와 데이터 읽기: 객체들을 이어 실제 페이지를 만든다."""
import json
from pathlib import Path

from .portfolio import Portfolio
from .project import Project
from .renderers import ProjectRenderer

MARKER = "{{PROJECTS}}"


class PortfolioDataError(Exception):
    """데이터 파일에 잘못된 항목이 있을 때. 모든 문제를 한 번에 알려 준다."""
    def __init__(self, problems: list[str]):
        super().__init__("\n".join(problems))
        self.problems = problems


def load_portfolio(path: Path) -> Portfolio:
    """JSON 파일을 읽어 Portfolio를 만든다. 문제가 하나라도 있으면 Portfolio를 돌려주지 않는다."""
    entries = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(entries, list):
        raise PortfolioDataError(["데이터 파일의 최상위는 목록([...])이어야 합니다"])
    portfolio, problems = Portfolio(), []
    for number, entry in enumerate(entries, 1):
        try:
            portfolio.add(Project.from_dict(entry))
        except (ValueError, TypeError) as error:
            problems.append(f"{number}번째 항목: {error}")
    if problems:
        raise PortfolioDataError(problems)
    return portfolio


class PageBuilder:
    """템플릿의 {{PROJECTS}} 자리를 renderer가 만든 내용으로 채운다."""

    def __init__(self, renderer: ProjectRenderer):
        self._renderer = renderer   # 어떤 형식으로 만들지는 생성할 때 주입받는다

    def build(self, portfolio: Portfolio, template: str) -> str:
        if template.count(MARKER) != 1:
            raise ValueError(f"템플릿에 {MARKER}가 정확히 한 번 있어야 합니다")
        return template.replace(MARKER, self._renderer.render(portfolio.latest_first()))
