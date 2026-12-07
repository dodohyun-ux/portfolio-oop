"""Renderer: 같은 Project 목록을 서로 다른 형식으로 표현하는 객체들."""
from html import escape
import re
from typing import Protocol

from .project import Project


class ProjectRenderer(Protocol):
    """PageBuilder가 필요로 하는 약속: 프로젝트 목록을 받아 문자열을 돌려준다."""
    def render(self, projects: tuple[Project, ...]) -> str: ...


def _inline_html(text: str) -> str:
    """먼저 HTML 특수문자를 escape한 뒤 `코드`와 **강조**만 태그로 바꾼다."""
    text = escape(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)


class HtmlCardRenderer:
    """포트폴리오 사이트의 프로젝트 카드(HTML)."""

    def render(self, projects: tuple[Project, ...]) -> str:
        if not projects:
            return '<p class="empty">아직 등록된 프로젝트가 없습니다.</p>'
        cards = [self._card(number, project) for number, project in enumerate(projects, 1)]
        return '<div class="grid">\n' + "\n".join(cards) + "\n      </div>"

    def _card(self, number: int, project: Project) -> str:
        tags = "".join(f"<li>{escape(tag)}</li>" for tag in project.tags)
        return (
            '        <article class="card">\n'
            f'          <header><span class="tag">{number:02d}</span><h3>{escape(project.title)}</h3></header>\n'
            f'          <p class="period">{project.period_label()}</p>\n'
            f"          <p>{_inline_html(project.summary)}</p>\n"
            f'          <ul class="stack">{tags}</ul>\n'
            "        </article>"
        )


class MarkdownTableRenderer:
    """GitHub 프로필 README에 넣을 표(Markdown)."""

    def render(self, projects: tuple[Project, ...]) -> str:
        if not projects:
            return "_아직 등록된 프로젝트가 없습니다._"
        rows = ["| 기간 | 주제 | 내용 |", "|---|---|---|"]
        for project in projects:
            cells = (project.period_label(), project.title, project.summary)
            rows.append("| " + " | ".join(cell.replace("|", "\\|") for cell in cells) + " |")
        return "\n".join(rows)
