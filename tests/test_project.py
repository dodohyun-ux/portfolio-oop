import dataclasses
import unittest

from portfolio.project import Project


def make(**changes):
    values = dict(title="Dropout", start="2026-11", end="2026-11",
                  tags=["Dropout", "d2l"], summary="dropout 실습")
    values.update(changes)
    return Project(**values)


class ProjectTest(unittest.TestCase):
    def test_valid_project_is_created(self):
        project = make()
        self.assertEqual(project.title, "Dropout")
        self.assertEqual(project.tags, ("Dropout", "d2l"))   # list가 tuple로 복사됨

    def test_tags_are_copied_in(self):
        tags = ["Dropout"]
        project = make(tags=tags)
        tags.append("바깥에서 추가")
        self.assertEqual(project.tags, ("Dropout",))          # 넘겨준 list를 고쳐도 영향 없음

    def test_blank_title_is_refused(self):
        with self.assertRaisesRegex(ValueError, "제목"):
            make(title="   ")

    def test_end_before_start_is_refused(self):
        with self.assertRaisesRegex(ValueError, "종료월"):
            make(start="2026-11", end="2026-09")

    def test_wrong_month_format_is_refused(self):
        with self.assertRaisesRegex(ValueError, "YYYY-MM"):
            make(start="2026-13")

    def test_empty_or_duplicate_tags_are_refused(self):
        with self.assertRaisesRegex(ValueError, "최소 1개"):
            make(tags=[])
        with self.assertRaisesRegex(ValueError, "중복"):
            make(tags=["PyTorch", "pytorch"])

    def test_project_cannot_be_changed_after_creation(self):
        project = make()
        with self.assertRaises(dataclasses.FrozenInstanceError):
            project.end = "2020-01"          # 규칙을 우회하는 직접 수정은 막힌다
        self.assertEqual(project.end, "2026-11")

    def test_period_label(self):
        self.assertEqual(make().period_label(), "2026.11")
        self.assertEqual(make(start="2026-09").period_label(), "2026.09 – 2026.11")

    def test_from_dict_reports_missing_field(self):
        with self.assertRaisesRegex(ValueError, "필수 항목 누락: tags"):
            Project.from_dict({"title": "A", "start": "2026-01", "end": "2026-01", "summary": "s"})


if __name__ == "__main__":
    unittest.main()
