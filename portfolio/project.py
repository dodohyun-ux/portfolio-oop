"""Project: 프로젝트 한 개의 정보와 규칙을 책임지는 객체."""
from dataclasses import dataclass
import re

_MONTH = re.compile(r"\d{4}-(0[1-9]|1[0-2])")  # "YYYY-MM"
REQUIRED_FIELDS = ("title", "start", "end", "tags", "summary")


@dataclass(frozen=True)
class Project:
    title: str
    start: str               # 시작월 "YYYY-MM"
    end: str                 # 종료월 "YYYY-MM"
    tags: tuple[str, ...]
    summary: str             # `코드`, **강조** 표기를 쓸 수 있다

    def __post_init__(self):
        # 생성이 성공했다면 아래 규칙(불변식)을 모두 만족한다.
        # frozen=True 이므로 생성 후에는 값을 바꿀 수 없어 규칙이 계속 유지된다.
        if not self.title.strip():
            raise ValueError("제목이 비어 있습니다")
        if not self.summary.strip():
            raise ValueError("설명이 비어 있습니다")
        for label, month in (("시작월", self.start), ("종료월", self.end)):
            if not _MONTH.fullmatch(month):
                raise ValueError(f"{label}은 YYYY-MM 형식이어야 합니다: {month!r}")
        if self.end < self.start:
            raise ValueError(f"종료월({self.end})이 시작월({self.start})보다 빠릅니다")

        tags = tuple(tag.strip() for tag in self.tags)
        if not tags:
            raise ValueError("태그가 최소 1개 필요합니다")
        if any(not tag for tag in tags):
            raise ValueError("빈 태그가 있습니다")
        if len({tag.lower() for tag in tags}) != len(tags):
            raise ValueError("중복된 태그가 있습니다")
        # copy in: 호출자가 넘긴 list와 연결을 끊고 정리된 tuple로 보관한다
        object.__setattr__(self, "tags", tags)

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        """JSON에서 읽은 dict 하나로 Project를 만든다. 형식이 틀리면 ValueError."""
        missing = [name for name in REQUIRED_FIELDS if name not in data]
        if missing:
            raise ValueError(f"필수 항목 누락: {', '.join(missing)}")
        if not isinstance(data["tags"], list):
            raise ValueError("tags는 목록이어야 합니다")
        for name in ("title", "start", "end", "summary"):
            if not isinstance(data[name], str):
                raise ValueError(f"{name}은 문자열이어야 합니다")
        return cls(data["title"], data["start"], data["end"],
                   tuple(str(tag) for tag in data["tags"]), data["summary"])

    def period_label(self) -> str:
        """화면에 보일 기간. 예) 2026.11 / 2026.09 – 2026.11"""
        start, end = self.start.replace("-", "."), self.end.replace("-", ".")
        return start if start == end else f"{start} – {end}"
