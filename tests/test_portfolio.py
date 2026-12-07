import unittest

from portfolio.portfolio import Portfolio
from portfolio.project import Project


def project(title, end, start=None):
    return Project(title, start or end, end, ("tag",), f"{title} 설명")


class PortfolioTest(unittest.TestCase):
    def test_add_and_find(self):
        portfolio = Portfolio()
        portfolio.add(project("CIFAR-10", "2026-10"))
        self.assertEqual(len(portfolio), 1)
        self.assertIsNotNone(portfolio.find("  cifar-10 "))   # 공백·대소문자 무시

    def test_duplicate_title_is_refused_and_state_is_kept(self):
        first = project("Dropout", "2026-11")
        portfolio = Portfolio([first])
        with self.assertRaisesRegex(ValueError, "이미 등록된"):
            portfolio.add(project("dropout", "2026-12"))
        self.assertEqual(len(portfolio), 1)                    # 거부 후에도 1개
        self.assertIs(portfolio.find("Dropout"), first)        # 원래 항목 그대로

    def test_latest_first_sorts_without_changing_original(self):
        portfolio = Portfolio([project("A", "2026-09"), project("B", "2026-11"), project("C", "2026-10")])
        self.assertEqual([p.title for p in portfolio.latest_first()], ["B", "C", "A"])
        self.assertEqual([p.title for p in portfolio._projects], ["A", "B", "C"])  # 원본 순서 유지

    def test_same_month_keeps_insertion_order(self):
        portfolio = Portfolio([project("먼저", "2026-11"), project("나중", "2026-11")])
        self.assertEqual([p.title for p in portfolio.latest_first()], ["먼저", "나중"])

    def test_snapshot_cannot_change_portfolio(self):
        portfolio = Portfolio([project("A", "2026-09")])
        snapshot = portfolio.latest_first()
        self.assertIsInstance(snapshot, tuple)                 # tuple이라 append/clear가 없다
        with self.assertRaises(AttributeError):
            snapshot.clear()
        self.assertEqual(len(portfolio), 1)

    def test_empty_portfolio(self):
        self.assertEqual(Portfolio().latest_first(), ())

    def test_only_project_can_be_added(self):
        with self.assertRaises(TypeError):
            Portfolio().add({"title": "dict는 안 됨"})


if __name__ == "__main__":
    unittest.main()
