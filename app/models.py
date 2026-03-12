from dataclasses import dataclass

TASK_CATEGORIES = ["英语", "开发", "健身", "生活"]


@dataclass(slots=True)
class CheckinCreate:
    category: str
    description: str
    points: int


@dataclass(slots=True)
class CheckinRecord:
    id: int
    category: str
    description: str
    points: int
    created_at: str
