from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class Article:
    url: str
    title: str
    source: str
    date: str
    body: str
    paragraphs: list[str]
    publication_title: str = ""
    original_title: str = ""
    image_url: str = ""
    body_image_urls: list[str] = field(default_factory=list)
    body_image_insert_index: int = 0
    theme_id: str = "sage"
    section_visibility: dict[str, bool] = field(default_factory=dict)
    layout_content: dict[str, Any] = field(default_factory=dict)
    audio_enabled: bool = False
    audio_file_path: str = ""
    audio_title: str = ""
    audio_description: str = ""
    audio_public_url: str = ""
    audio_mode: str = "none"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class SelectedSentence:
    sentence: str
    reason: str
    score: float = 0.0
    rank: int = 0
    tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ModifierItem:
    label: str
    text: str
    target: str
    note: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class PhraseItem:
    phrase: str
    meaning: str
    note: str
    collocation: str = ""
    recommend_memorize: str = ""
    asset_tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class SentenceBreakdown:
    title: str
    source: str
    paragraph: str
    context: str
    sentence: str
    main_structure: str
    modifiers: list[ModifierItem] = field(default_factory=list)
    grammar_analysis: str = ""
    understanding_steps: list[str] = field(default_factory=list)
    natural_translation: str = ""
    phrases: list[PhraseItem] = field(default_factory=list)
    writing_tips: list[str] = field(default_factory=list)
    generator: str = "heuristic"

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "source": self.source,
            "paragraph": self.paragraph,
            "context": self.context,
            "sentence": self.sentence,
            "main_structure": self.main_structure,
            "modifiers": [item.to_dict() for item in self.modifiers],
            "grammar_analysis": self.grammar_analysis,
            "understanding_steps": self.understanding_steps,
            "natural_translation": self.natural_translation,
            "phrases": [item.to_dict() for item in self.phrases],
            "writing_tips": self.writing_tips,
            "generator": self.generator,
        }


@dataclass
class WorkflowPaths:
    root: Path
    run_dir: Path
    article_json: Path
    selected_json: Path
    review_html: Path
    breakdown_json: Path
    breakdown_md: Path
    wechat_html: Path
    cover_image: Path
