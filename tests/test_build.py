import json
import re
import tempfile
import unittest
from pathlib import Path

from build import ROOT, build_all
from portfolio.builder import PageBuilder, PortfolioDataError, load_portfolio
from portfolio.portfolio import Portfolio
from portfolio.project import Project
from portfolio.renderers import HtmlCardRenderer, MarkdownTableRenderer

REAL_DATA = ROOT / "data" / "projects.json"


def cards(html):
    """페이지에서 (제목, 태그들) 목록을 뽑는다."""
    found = re.findall(r"<h3>(.*?)</h3>.*?<ul class=\"stack\">(.*?)</ul>", html, re.S)
    return {(title, tuple(re.findall(r"<li>(.*?)</li>", tags))) for title, tags in found}


class RendererTest(unittest.TestCase):
    def setUp(self):
        self.projects = (Project("<script>", "2026-11", "2026-11", ("a|b",), "`code` 와 **굵게**"),)

    def test_html_escapes_and_formats(self):
        html = HtmlCardRenderer().render(self.projects)
        self.assertIn("&lt;script&gt;", html)                  # 제목의 태그가 실행되지 않는다
        self.assertIn("<code>code</code> 와 <strong>굵게</strong>", html)
        self.assertIn('<span class="tag">01</span>', html)     # 번호는 renderer가 붙인다

    def test_markdown_escapes_table_pipe(self):
        md = MarkdownTableRenderer().render(self.projects)
        self.assertIn("| 2026.11 | <script> | `code` 와 **굵게** |", md)

    def test_both_renderers_show_the_same_projects(self):
        portfolio = load_portfolio(REAL_DATA)
        html = HtmlCardRenderer().render(portfolio.latest_first())
        md = MarkdownTableRenderer().render(portfolio.latest_first())
        for p in portfolio.latest_first():
            self.assertIn(p.title, html)
            self.assertIn(p.title, md)

    def test_empty_list_message(self):
        self.assertIn("아직 등록된 프로젝트가 없습니다", HtmlCardRenderer().render(()))
        self.assertIn("아직 등록된 프로젝트가 없습니다", MarkdownTableRenderer().render(()))


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def write_data(self, entries):
        path = self.tmp / "projects.json"
        path.write_text(json.dumps(entries, ensure_ascii=False), encoding="utf-8")
        return path

    def test_refactor_keeps_the_same_cards_as_before(self):
        # 개선 전 손으로 쓴 페이지(before/index.html)와 생성된 페이지의 카드 제목·태그가 같다
        build_all(REAL_DATA, self.tmp)
        before = (ROOT / "before" / "index.html").read_text(encoding="utf-8")
        after = (self.tmp / "index.html").read_text(encoding="utf-8")
        self.assertEqual(cards(after), cards(before))
        self.assertEqual(len(cards(after)), 3)

    def test_new_project_appears_in_both_outputs_newest_first(self):
        entries = json.loads(REAL_DATA.read_text(encoding="utf-8"))
        entries.append({"title": "RL Challenge", "start": "2026-11", "end": "2026-12",
                        "tags": ["RL"], "summary": "새로 추가한 프로젝트"})
        build_all(self.write_data(entries), self.tmp)
        html = (self.tmp / "index.html").read_text(encoding="utf-8")
        md = (self.tmp / "profile-README.md").read_text(encoding="utf-8")
        self.assertEqual(html.count('<article class="card">'), 4)
        self.assertIn('<span class="tag">01</span><h3>RL Challenge</h3>', html)  # 가장 최근이라 맨 앞
        self.assertIn("| 2026.11 – 2026.12 | RL Challenge |", md)

    def test_invalid_data_stops_build_and_keeps_old_files(self):
        (self.tmp / "index.html").write_text("기존 페이지", encoding="utf-8")
        bad = ROOT / "examples" / "invalid-projects.json"
        with self.assertRaises(PortfolioDataError) as caught:
            build_all(bad, self.tmp)
        problems = caught.exception.problems
        self.assertEqual(len(problems), 4)                     # 문제 4개를 한 번에 모두 알려 준다
        self.assertTrue(problems[0].startswith("2번째 항목: 제목"))
        self.assertIn("이미 등록된 제목", problems[2])
        self.assertIn("필수 항목 누락: tags", problems[3])
        self.assertEqual((self.tmp / "index.html").read_text(encoding="utf-8"), "기존 페이지")
        self.assertFalse((self.tmp / "profile-README.md").exists())

    def test_empty_data_builds_page_with_message(self):
        build_all(self.write_data([]), self.tmp)
        self.assertIn("아직 등록된 프로젝트가 없습니다", (self.tmp / "index.html").read_text(encoding="utf-8"))

    def test_template_without_marker_is_refused(self):
        with self.assertRaisesRegex(ValueError, "PROJECTS"):
            PageBuilder(HtmlCardRenderer()).build(Portfolio(), "<html>자리표시자 없음</html>")


if __name__ == "__main__":
    unittest.main()
