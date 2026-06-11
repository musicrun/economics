from dataclasses import asdict, dataclass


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
    topics: list[str]
    teacher_focus: list[str]
    question_image: str
    context_image: str | None
    search_text: str
    markscheme: str

    def to_dict(self) -> dict:
        raw = asdict(self)
        return {
            "id": raw["id"],
            "paper": raw["paper"],
            "level": raw["source_level"],
            "year": raw["year"],
            "session": raw["session"],
            "sourceId": raw["source_id"],
            "questionLabel": raw["question_label"],
            "marks": raw["marks"],
            "topics": raw["topics"],
            "teacherFocus": raw["teacher_focus"],
            "questionImage": raw["question_image"],
            "contextImage": raw["context_image"],
            "search_text": raw["search_text"],
            "markscheme": raw["markscheme"],
        }
