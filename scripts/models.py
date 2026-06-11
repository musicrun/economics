from collections.abc import Sequence
from dataclasses import dataclass
from typing import TypedDict


class PracticeItemPayload(TypedDict):
    id: str
    paper: int
    level: str
    year: int
    session: str
    sourceId: str
    questionLabel: str
    marks: int | None
    topics: list[str]
    teacherFocus: list[str]
    questionImage: str
    contextImage: str | None
    searchText: str
    markscheme: str


@dataclass(frozen=True)
class PracticeItem:
    id: str
    paper: int
    source_level: str
    year: int
    session: str
    source_id: str
    question_label: str
    marks: int | None
    topics: Sequence[str]
    teacher_focus: Sequence[str]
    question_image: str
    context_image: str | None
    search_text: str
    markscheme: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "topics", tuple(self.topics))
        object.__setattr__(self, "teacher_focus", tuple(self.teacher_focus))

    def to_dict(self) -> PracticeItemPayload:
        return {
            "id": self.id,
            "paper": self.paper,
            "level": self.source_level,
            "year": self.year,
            "session": self.session,
            "sourceId": self.source_id,
            "questionLabel": self.question_label,
            "marks": self.marks,
            "topics": list(self.topics),
            "teacherFocus": list(self.teacher_focus),
            "questionImage": self.question_image,
            "contextImage": self.context_image,
            "searchText": self.search_text,
            "markscheme": self.markscheme,
        }
