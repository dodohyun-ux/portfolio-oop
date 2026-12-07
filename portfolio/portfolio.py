"""Portfolio: 여러 Project를 보관하고 목록 규칙을 책임지는 객체."""
from .project import Project


class Portfolio:
    def __init__(self, projects=()):
        self._projects: list[Project] = []   # 밖에서 직접 고치지 않는다 (add만 사용)
        for project in projects:
            self.add(project)

    def add(self, project: Project) -> None:
        """규칙: 같은 제목은 두 번 등록할 수 없다. 거부되면 목록은 그대로다."""
        if not isinstance(project, Project):
            raise TypeError("Project만 추가할 수 있습니다")
        if self.find(project.title) is not None:
            raise ValueError(f"이미 등록된 제목입니다: {project.title}")
        self._projects.append(project)   # 모든 검사를 통과한 뒤에만 바꾼다

    def find(self, title: str) -> Project | None:
        key = title.strip().lower()
        for project in self._projects:
            if project.title.strip().lower() == key:
                return project
        return None

    def __len__(self) -> int:
        return len(self._projects)

    def latest_first(self) -> tuple[Project, ...]:
        """종료월이 최근인 순서의 스냅샷(tuple). 원본 목록의 순서는 바뀌지 않는다."""
        return tuple(sorted(self._projects, key=lambda p: (p.end, p.start), reverse=True))
