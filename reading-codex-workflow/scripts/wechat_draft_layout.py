from __future__ import annotations

import html
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo

from .models import Article, PhraseItem


LOCAL_TZ = ZoneInfo("Asia/Shanghai")


@dataclass(frozen=True)
class LayoutBlock:
    kind: str
    label: str = ""
    text: str = ""
    variant: str = ""
    items: tuple[str, ...] = ()
    pairs: tuple[tuple[str, str], ...] = ()
    attribution: str = ""
    phrase_items: tuple[tuple[str, str, str, str, str], ...] = ()
    modifier_items: tuple[tuple[str, str, str, str], ...] = ()


@dataclass(frozen=True)
class WeChatLayoutDocument:
    title: str
    header_line: str
    source_line: str
    cover_src: str
    opening_body_image_src: str
    show_title: bool
    show_origin_link: bool
    show_audio_player: bool
    show_audio_publish_note: bool
    blocks: tuple["LayoutBlock", ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class WeChatLayoutOptions:
    title_for_display: str
    header_line: str
    source_line: str
    cover_src: str
    show_origin_link: bool
    opening_body_image_src: str = ""
    show_cover: bool = True
    show_opening_body_image: bool = True
    show_metadata: bool = False
    show_takeaway: bool = True
    show_vocab: bool = True
    show_title: bool = True
    show_audio_player: bool = True
    show_audio_publish_note: bool = False
    lead_callout: str = ""
    takeaway_items: tuple[str, ...] = ()
    metadata_items: tuple[tuple[str, str], ...] = ()
    quote_text: str = ""
    quote_attribution: str = ""
    transition_label: str = ""


@dataclass(frozen=True)
class ManualDraftDocument:
    paragraph: str
    sentence: str
    main_structure: str
    analysis_intro: str
    translation: str
    understanding_items: tuple[str, ...] = ()
    writing_items: tuple[str, ...] = ()
    modifier_items: tuple[tuple[str, str, str, str], ...] = ()
    phrase_items: tuple[tuple[str, str, str, str, str], ...] = ()
    blocks: tuple["LayoutBlock", ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class ManualDraftContent:
    paragraph: str
    sentence: str
    main_structure: str
    analysis_intro: str
    translation: str
    understanding_items: tuple[str, ...] = ()
    writing_items: tuple[str, ...] = ()
    modifier_items: tuple[tuple[str, str, str, str], ...] = ()
    phrase_items: tuple[tuple[str, str, str, str, str], ...] = ()


WeChatLayoutBlock = LayoutBlock
ManualDraftBlock = LayoutBlock


@dataclass(frozen=True)
class WeChatTheme:
    name: str
    brand: str
    accent: str
    accent_soft: str
    accent_text: str
    ink: str
    ink_soft: str
    muted: str
    border: str
    surface: str
    surface_soft: str
    highlight: str
    chip_bg: str
    chip_text: str
    card_shadow: str
    title_size: str
    title_weight: str
    title_spacing: str
    section_radius: str
    section_padding: str
    section_border_style: str
    section_surface: str
    source_style: str
    card_style: str


WECHAT_THEMES: dict[str, WeChatTheme] = {
    "sage": WeChatTheme(
        name="sage",
        brand="#355a9c",
        accent="#0f6a56",
        accent_soft="#f6f8fc",
        accent_text="#2d63d5",
        ink="#242b35",
        ink_soft="#1d2a44",
        muted="#8f816f",
        border="#e8d9c7",
        surface="#ffffff",
        surface_soft="#fffdf9",
        highlight="#fff15a",
        chip_bg="#f3eee4",
        chip_text="#6d5d4d",
        card_shadow="0 10px 24px rgba(77, 60, 34, 0.06)",
        title_size="19px",
        title_weight="700",
        title_spacing="0",
        section_radius="20px",
        section_padding="18px 16px 20px",
        section_border_style="1px solid #f4eee4",
        section_surface="#ffffff",
        source_style="margin:0 0 14px; font-size:14px; line-height:1.7;",
        card_style="soft",
    ),
    "editorial": WeChatTheme(
        name="editorial",
        brand="#7a1f1f",
        accent="#111827",
        accent_soft="#f8f3ee",
        accent_text="#8b2c2c",
        ink="#1b1b1b",
        ink_soft="#2d241f",
        muted="#7e6c5f",
        border="#e6d8cb",
        surface="#fffdf8",
        surface_soft="#f9f3ec",
        highlight="#ffe38a",
        chip_bg="#efe2d2",
        chip_text="#6b4d3a",
        card_shadow="0 10px 28px rgba(50, 28, 18, 0.08)",
        title_size="22px",
        title_weight="800",
        title_spacing="0.01em",
        section_radius="10px",
        section_padding="22px 18px 22px",
        section_border_style="1px solid #eadbcd",
        section_surface="#fffdf8",
        source_style="margin:0 0 16px; font-size:13px; line-height:1.8; letter-spacing:0.08em; text-transform:uppercase;",
        card_style="editorial",
    ),
    "graphite": WeChatTheme(
        name="graphite",
        brand="#46607a",
        accent="#243447",
        accent_soft="#f3f6f9",
        accent_text="#31506f",
        ink="#1f2937",
        ink_soft="#243447",
        muted="#7b8794",
        border="#dbe2ea",
        surface="#ffffff",
        surface_soft="#f8fbfd",
        highlight="#ffef8f",
        chip_bg="#edf2f7",
        chip_text="#425466",
        card_shadow="0 10px 26px rgba(36, 52, 71, 0.08)",
        title_size="20px",
        title_weight="750",
        title_spacing="0",
        section_radius="24px",
        section_padding="20px 18px 22px",
        section_border_style="1px solid #dbe2ea",
        section_surface="#fbfdff",
        source_style="margin:0 0 14px; font-size:14px; line-height:1.7;",
        card_style="graphite",
    ),
}


def get_wechat_theme(theme_name: str | None = None) -> WeChatTheme:
    key = (theme_name or "").strip().lower()
    return WECHAT_THEMES.get(key, WECHAT_THEMES["sage"])


def render_manual_wechat_html(payload: dict, *, inline_image_url: str = "", body_image_urls: list[str] | None = None) -> str:
    article = payload.get("article", {})
    del body_image_urls
    theme = get_wechat_theme(article.get("theme_id") or payload.get("theme_id"))

    def esc(value: str) -> str:
        return html.escape(value or "")

    document = build_manual_draft_document(payload)
    paragraph_html = _build_highlighted_html(
        document.paragraph,
        document.sentence,
        before=f'<span style="{_render_sentence_highlight_style(theme)}">',
        after="</span>",
    )

    image_html = ""
    if inline_image_url:
        image_html = f'<img src="{esc(inline_image_url)}" alt="cover" style="{_render_manual_cover_style(theme)}">'
    source_line = " · ".join(item for item in [article.get("source", ""), _format_display_date(article.get("date", ""))] if item)

    return f"""
<section style="{_render_manual_shell_style(theme)}">
  {image_html}
  <p style="{_render_manual_source_style(theme)}">{esc(source_line)}</p>

  {_render_section_label("原段落", theme=theme, margin_top="26px")}
  <p style="{_render_manual_paragraph_style(theme, color=theme.ink)}">{paragraph_html}</p>

  {_render_manual_document_blocks(document.blocks, theme=theme)}
</section>
""".strip()


def render_mobile_article_content(
    *,
    article: Article,
    key_phrases: list[PhraseItem],
    title_for_display: str,
    header_line: str,
    source_line: str,
    cover_src: str,
    show_origin_link: bool,
    lead_callout: str = "",
    takeaway_items: list[str] | None = None,
    metadata_items: list[tuple[str, str]] | None = None,
    quote_text: str = "",
    quote_attribution: str = "",
    transition_label: str = "",
    show_title: bool = True,
    show_audio_player: bool = True,
    show_audio_publish_note: bool = False,
) -> str:
    options = WeChatLayoutOptions(
        title_for_display=title_for_display,
        header_line=header_line,
        source_line=source_line,
        cover_src=cover_src,
        show_origin_link=show_origin_link,
        opening_body_image_src=(article.body_image_urls[0] if article.body_image_urls else ""),
        show_cover=_is_article_section_enabled(article, "cover"),
        show_opening_body_image=_is_article_section_enabled(article, "opening_body_image"),
        show_metadata=False,
        show_takeaway=_is_article_section_enabled(article, "takeaway"),
        show_vocab=_is_article_section_enabled(article, "vocab"),
        show_title=show_title,
        show_audio_player=show_audio_player,
        show_audio_publish_note=show_audio_publish_note,
        lead_callout=lead_callout,
        takeaway_items=tuple(takeaway_items or ()),
        metadata_items=tuple(metadata_items or ()),
        quote_text=quote_text,
        quote_attribution=quote_attribution,
        transition_label=transition_label,
    )
    document = build_wechat_layout_document(
        article=article,
        key_phrases=key_phrases,
        options=options,
    )
    return render_wechat_layout_document(
        document=document,
        article=article,
        key_phrases=key_phrases,
    )


def build_default_wechat_layout_options(
    *,
    article: Article,
    key_phrases: list[PhraseItem],
    title_for_display: str,
    header_line: str,
    source_line: str,
    cover_src: str,
    show_origin_link: bool,
    show_title: bool = True,
    show_audio_player: bool = True,
    show_audio_publish_note: bool = False,
    lead_callout: str = "",
    takeaway_items: list[str] | None = None,
    metadata_items: list[tuple[str, str]] | None = None,
    quote_text: str = "",
    quote_attribution: str = "",
    transition_label: str = "",
) -> WeChatLayoutOptions:
    del key_phrases
    layout_content = _resolve_article_layout_content(article)
    return WeChatLayoutOptions(
        title_for_display=title_for_display,
        header_line=header_line,
        source_line=source_line,
        cover_src=cover_src,
        show_origin_link=show_origin_link and _is_article_section_enabled(article, "origin_link"),
        opening_body_image_src=(article.body_image_urls[0] if article.body_image_urls else ""),
        show_cover=_is_article_section_enabled(article, "cover"),
        show_opening_body_image=_is_article_section_enabled(article, "opening_body_image"),
        show_metadata=False,
        show_takeaway=_is_article_section_enabled(article, "takeaway"),
        show_vocab=_is_article_section_enabled(article, "vocab"),
        show_title=show_title,
        show_audio_player=show_audio_player,
        show_audio_publish_note=show_audio_publish_note,
        lead_callout=lead_callout if lead_callout.strip() else str(layout_content.get("lead_callout", "")),
        takeaway_items=tuple(takeaway_items if takeaway_items is not None else layout_content.get("takeaway_items", ())),
        metadata_items=tuple(
            metadata_items
            if metadata_items is not None
            else layout_content.get("metadata_items", _derive_default_metadata_items(article))
        ),
        quote_text=quote_text if quote_text.strip() else str(layout_content.get("quote_text", "")),
        quote_attribution=quote_attribution if quote_attribution.strip() else str(layout_content.get("quote_attribution", "")),
        transition_label=transition_label if transition_label.strip() else str(layout_content.get("transition_label", "")),
    )


def build_default_wechat_layout_document(
    *,
    article: Article,
    key_phrases: list[PhraseItem],
    title_for_display: str,
    header_line: str,
    source_line: str,
    cover_src: str,
    show_origin_link: bool,
    show_title: bool = True,
    show_audio_player: bool = True,
    show_audio_publish_note: bool = False,
    lead_callout: str = "",
    takeaway_items: list[str] | None = None,
    metadata_items: list[tuple[str, str]] | None = None,
    quote_text: str = "",
    quote_attribution: str = "",
    transition_label: str = "",
) -> WeChatLayoutDocument:
    options = build_default_wechat_layout_options(
        article=article,
        key_phrases=key_phrases,
        title_for_display=title_for_display,
        header_line=header_line,
        source_line=source_line,
        cover_src=cover_src,
        show_origin_link=show_origin_link,
        show_title=show_title,
        show_audio_player=show_audio_player,
        show_audio_publish_note=show_audio_publish_note,
        lead_callout=lead_callout,
        takeaway_items=takeaway_items,
        metadata_items=metadata_items,
        quote_text=quote_text,
        quote_attribution=quote_attribution,
        transition_label=transition_label,
    )
    return build_wechat_layout_document(article=article, key_phrases=key_phrases, options=options)


def build_manual_draft_document(payload: dict) -> ManualDraftDocument:
    content = parse_manual_draft_content(payload)
    return build_manual_draft_document_from_content(content)


def parse_manual_draft_content(payload: dict) -> ManualDraftContent:
    article = payload.get("article", {})
    sentence = payload.get("sentence", "")
    paragraph = _resolve_preview_paragraph(article, sentence, payload.get("paragraph", ""))
    sections = _parse_manual_sections(payload.get("raw_content", ""))
    main_structure, modifier_items, analysis_intro = _parse_analysis_block(sections.get("analysis", ""))
    understanding_items = tuple(_parse_numbered_lines(sections.get("understanding", "")))
    writing_items = tuple(_parse_numbered_lines(sections.get("writing", "")))
    phrase_items = tuple(
        (
            item.get("term", ""),
            item.get("meaning", ""),
            item.get("note", ""),
            item.get("collocation", ""),
            item.get("recommend", ""),
        )
        for item in _parse_phrase_items(sections.get("phrases", ""))
    )
    normalized_modifiers = tuple(
        (
            item.get("title", ""),
            item.get("phrase", ""),
            item.get("target", ""),
            item.get("note", ""),
        )
        for item in modifier_items
    )
    return ManualDraftContent(
        paragraph=paragraph,
        sentence=sentence,
        main_structure=main_structure,
        analysis_intro=analysis_intro,
        translation=sections.get("translation", ""),
        understanding_items=understanding_items,
        writing_items=writing_items,
        modifier_items=normalized_modifiers,
        phrase_items=phrase_items,
    )


def build_manual_draft_document_from_content(content: ManualDraftContent) -> ManualDraftDocument:
    blocks = build_manual_draft_blocks(
        sentence=content.sentence,
        main_structure=content.main_structure,
        analysis_intro=content.analysis_intro,
        modifier_items=content.modifier_items,
        understanding_items=content.understanding_items,
        translation=content.translation,
        phrase_items=content.phrase_items,
        writing_items=content.writing_items,
    )
    return ManualDraftDocument(
        paragraph=content.paragraph,
        sentence=content.sentence,
        main_structure=content.main_structure,
        analysis_intro=content.analysis_intro,
        translation=content.translation,
        understanding_items=content.understanding_items,
        writing_items=content.writing_items,
        modifier_items=content.modifier_items,
        phrase_items=content.phrase_items,
        blocks=blocks,
    )


def build_manual_draft_blocks(
    *,
    sentence: str,
    main_structure: str,
    analysis_intro: str,
    modifier_items: tuple[tuple[str, str, str, str], ...],
    understanding_items: tuple[str, ...],
    translation: str,
    phrase_items: tuple[tuple[str, str, str, str, str], ...],
    writing_items: tuple[str, ...],
) -> tuple[ManualDraftBlock, ...]:
    blocks: list[ManualDraftBlock] = []
    analysis_started = False
    if (sentence or "").strip():
        blocks.append(_make_layout_block("prose_block", label="长难句", text=sentence.strip(), variant="sentence"))
    if (main_structure or "").strip():
        blocks.append(_make_layout_block("heading", label="分析", variant="section"))
        analysis_started = True
        blocks.append(_make_layout_block("heading", label="主干结构", variant="subheading"))
        blocks.append(_make_layout_block("accent_block", text=main_structure.strip(), variant="analysis"))
    if (analysis_intro or "").strip():
        if not analysis_started:
            blocks.append(_make_layout_block("heading", label="分析", variant="section"))
            analysis_started = True
        blocks.append(_make_layout_block("prose_block", text=analysis_intro.strip(), variant="analysis_intro"))
    if modifier_items:
        if not analysis_started:
            blocks.append(_make_layout_block("heading", label="分析", variant="section"))
            analysis_started = True
        blocks.append(_make_layout_block("heading", label="修饰成分", variant="subheading"))
        blocks.append(_make_layout_block("card_list", label="修饰成分", variant="modifier", modifier_items=modifier_items))
    if understanding_items:
        blocks.append(_make_layout_block("list_block", label="理解顺序", variant="numbered", items=understanding_items))
    if (translation or "").strip():
        blocks.append(_make_layout_block("prose_block", label="自然翻译", text=translation.strip(), variant="manual_copy"))
    if phrase_items:
        blocks.append(_make_layout_block("card_list", label="重点单词和词组", variant="phrase", phrase_items=phrase_items))
    if writing_items:
        blocks.append(_make_layout_block("list_block", label="写作参考", variant="numbered", items=writing_items))
    return tuple(blocks)


def render_wechat_layout_document(
    *,
    document: WeChatLayoutDocument,
    article: Article,
    key_phrases: list[PhraseItem],
    surface: str = "preview",
) -> str:
    theme = get_wechat_theme(getattr(article, "theme_id", ""))
    has_cover = bool(document.cover_src)
    cover_html = _render_cover_block(document.cover_src, theme=theme, surface=surface)
    audio_html = _render_audio_block(
        article,
        show_player=document.show_audio_player,
        show_publish_note=document.show_audio_publish_note,
    )
    title_html = _render_title_block(document.title, theme=theme) if document.show_title else ""
    body_blocks_html = _render_layout_blocks(
        document.blocks,
        article=article,
        key_phrases=key_phrases,
        theme=theme,
    )

    if surface == "wechat":
        return f"""
{cover_html}
{_render_source_block(document.source_line, theme=theme, has_cover=has_cover, surface=surface)}
{audio_html}
{body_blocks_html}
""".strip()

    return f"""
<section style="{_render_article_shell_style(theme, surface=surface)}">
  <div style="{_render_article_header_wrap_style(theme, has_cover=has_cover)}">
    {title_html}
    {cover_html}
    {_render_source_block(document.source_line, theme=theme, has_cover=has_cover, surface=surface)}
  </div>
  {audio_html}
  {body_blocks_html}
</section>
""".strip()


def _render_header_block(header_line: str, *, theme: WeChatTheme) -> str:
    safe = html.escape(header_line or "")
    if theme.card_style == "editorial":
        return f'<p style="{_render_header_style(theme)}"><span style="color:{theme.brand}; font-weight:700;">CafeCentral</span>  {safe}</p>'
    return f'<p style="{_render_header_style(theme)}"><span style="color:{theme.brand};">CafeCentral</span>  {safe}</p>'


def _render_title_block(title_for_display: str, *, theme: WeChatTheme) -> str:
    safe = html.escape(title_for_display or "")
    return f'<h1 style="{_render_title_style(theme)}">{safe}</h1>'


def _render_cover_block(cover_src: str, *, theme: WeChatTheme, surface: str = "preview") -> str:
    if not cover_src:
        return ""
    safe = html.escape(cover_src)
    return f'<img src="{safe}" alt="cover" style="{_render_cover_style(theme, surface=surface)}">'


def _render_opening_body_image_block(image_src: str, *, theme: WeChatTheme, variant: str = "opening_image") -> str:
    safe = html.escape((image_src or "").strip())
    if not safe:
        return ""
    margin = "8px 0 2px"
    if variant == "opening_image_repeat":
        margin = "2px 0 0"
    return (
        f'<section style="margin:{margin};">'
        f'<img src="{safe}" alt="opening body image" style="{_render_opening_body_image_style(theme, variant=variant)}">'
        "</section>"
    )


def _render_article_header_wrap_style(theme: WeChatTheme, *, has_cover: bool) -> str:
    margin = "0 0 8px"
    if theme.card_style == "editorial":
        margin = "0 0 8px" if has_cover else "0 0 14px"
    elif theme.card_style == "graphite":
        margin = "0" if has_cover else "0 0 10px"
    elif has_cover:
        margin = "0 0 8px"
    return f"margin:{margin};"


def _render_source_block(source_line: str, *, theme: WeChatTheme, has_cover: bool = False, surface: str = "preview") -> str:
    base = theme.source_style
    if has_cover:
        if theme.card_style == "editorial":
            base = "margin:0 0 2px; font-size:12px; line-height:1.6; letter-spacing:0.1em; text-transform:uppercase;"
        elif theme.card_style == "graphite":
            base = "margin:0 0 2px; font-size:12px; line-height:1.45;"
        else:
            base = "margin:0 0 2px; font-size:12px; line-height:1.45;"
    if surface == "wechat":
        if theme.card_style == "editorial":
            base = "margin:0 0 1px; font-size:12px; line-height:1.35; letter-spacing:0.08em; text-transform:uppercase;"
        elif theme.card_style == "graphite":
            base = "margin:0 0 1px; font-size:12px; line-height:1.25;"
        else:
            base = "margin:0 0 1px; font-size:12px; line-height:1.25;"
    return f'<p style="{base} color:{theme.muted};">{html.escape(source_line or "")}</p>'


def _resolve_opening_body_image_src(article: Article, options: WeChatLayoutOptions) -> str:
    if not options.show_opening_body_image:
        return ""
    explicit = (options.opening_body_image_src or "").strip()
    if explicit:
        return explicit
    body_images = [item.strip() for item in (article.body_image_urls or []) if str(item).strip()]
    if body_images:
        return body_images[0]
    return ""


def _resolve_body_image_insert_index(article: Article, paragraphs: tuple[str, ...]) -> int:
    if not paragraphs:
        return 0
    raw = getattr(article, "body_image_insert_index", 0) or 0
    try:
        index = int(raw)
    except Exception:
        index = 0
    if index <= 0:
        return min(2, len(paragraphs))
    return max(1, min(index, len(paragraphs)))


def _is_same_image_source(first: str, second: str) -> bool:
    return bool(first.strip() and second.strip() and first.strip() == second.strip())


def _is_article_section_enabled(article: Article, section_key: str, *, default: bool = True) -> bool:
    visibility = getattr(article, "section_visibility", {}) or {}
    raw = visibility.get(section_key, default)
    if isinstance(raw, bool):
        return raw
    if isinstance(raw, str):
        lowered = raw.strip().lower()
        if lowered in {"0", "false", "no", "off"}:
            return False
        if lowered in {"1", "true", "yes", "on"}:
            return True
    return bool(raw)


def _normalize_string_list(raw_items: object) -> tuple[str, ...]:
    if not isinstance(raw_items, (list, tuple)):
        return ()
    return tuple(str(item).strip() for item in raw_items if str(item).strip())


def _normalize_metadata_items(raw_items: object) -> tuple[tuple[str, str], ...]:
    if not isinstance(raw_items, (list, tuple)):
        return ()
    normalized: list[tuple[str, str]] = []
    for item in raw_items:
        if isinstance(item, dict):
            label = str(item.get("label", "")).strip()
            value = str(item.get("value", "")).strip()
        elif isinstance(item, (list, tuple)) and len(item) >= 2:
            label = str(item[0]).strip()
            value = str(item[1]).strip()
        else:
            continue
        if label == "排版主题":
            continue
        if label and value:
            normalized.append((label, value))
    return tuple(normalized)


def _resolve_article_layout_content(article: Article) -> dict[str, object]:
    raw = getattr(article, "layout_content", {}) or {}
    if not isinstance(raw, dict):
        return {}
    resolved: dict[str, object] = {}
    lead_callout = str(raw.get("lead_callout", "")).strip()
    if lead_callout:
        resolved["lead_callout"] = lead_callout
    takeaway_items = _normalize_string_list(raw.get("takeaway_items"))
    if takeaway_items:
        resolved["takeaway_items"] = takeaway_items
    metadata_items = _normalize_metadata_items(raw.get("metadata_items"))
    if metadata_items:
        resolved["metadata_items"] = metadata_items
    quote_text = str(raw.get("quote_text", "")).strip()
    if quote_text:
        resolved["quote_text"] = quote_text
    quote_attribution = str(raw.get("quote_attribution", "")).strip()
    if quote_attribution:
        resolved["quote_attribution"] = quote_attribution
    transition_label = str(raw.get("transition_label", "")).strip()
    if transition_label:
        resolved["transition_label"] = transition_label
    return resolved


def _has_dense_intro_stack(
    *,
    lead_callout: str,
    metadata_count: int,
    quote_text: str,
    transition_label: str,
    opening_body_image_src: str,
) -> bool:
    score = 0
    if lead_callout.strip():
        score += 1
    if metadata_count:
        score += 1
    if quote_text.strip():
        score += 1
    if transition_label.strip():
        score += 1
    if opening_body_image_src.strip():
        score += 1
    return score >= 4


def build_wechat_layout_document(
    *,
    article: Article,
    key_phrases: list[PhraseItem],
    options: WeChatLayoutOptions,
) -> WeChatLayoutDocument:
    blocks: list[WeChatLayoutBlock] = []
    opening_body_image_src = _resolve_opening_body_image_src(article, options)
    if options.lead_callout.strip():
        blocks.append(_make_layout_block("accent_block", text=options.lead_callout.strip(), variant="lead"))
    cleaned_metadata = tuple(
        (str(label).strip(), str(value).strip())
        for label, value in options.metadata_items
        if str(label).strip() and str(value).strip()
    )
    dense_intro_stack = _has_dense_intro_stack(
        lead_callout=options.lead_callout,
        metadata_count=len(cleaned_metadata),
        quote_text=options.quote_text,
        transition_label=options.transition_label,
        opening_body_image_src=opening_body_image_src,
    )
    if options.show_metadata and cleaned_metadata:
        blocks.append(_make_layout_block("card_list", label="文章信息", variant="metadata", pairs=cleaned_metadata))
    if options.quote_text.strip():
        blocks.append(
            _make_layout_block(
                "accent_block",
                text=options.quote_text.strip(),
                variant="quote",
                attribution=options.quote_attribution.strip(),
            )
        )
    if options.transition_label.strip():
        blocks.append(_make_layout_block("accent_block", text=options.transition_label.strip(), variant="transition"))
    body_paragraphs = tuple(paragraph for paragraph in article.paragraphs if (paragraph or "").strip())
    insert_index = _resolve_body_image_insert_index(article, body_paragraphs)
    if opening_body_image_src and body_paragraphs:
        leading = body_paragraphs[:insert_index]
        trailing = body_paragraphs[insert_index:]
        if leading:
            blocks.append(
                _make_layout_block(
                    "prose_block",
                    variant="article_body",
                    items=leading,
                )
            )
        blocks.append(
            _make_layout_block(
                "media_block",
                text=opening_body_image_src,
                variant="opening_image_repeat" if _is_same_image_source(options.cover_src, opening_body_image_src) else "opening_image",
            )
        )
        if trailing:
            blocks.append(
                _make_layout_block(
                    "prose_block",
                    variant="article_body",
                    items=trailing,
                )
            )
    else:
        blocks.append(
            _make_layout_block(
                "prose_block",
                variant="article_body",
                items=body_paragraphs,
            )
        )
    cleaned_takeaways = tuple(str(item).strip() for item in options.takeaway_items if str(item).strip())
    if options.show_takeaway and cleaned_takeaways:
        blocks.append(
            _make_layout_block(
                "list_block",
                label="核心提要",
                variant="takeaway_compact" if dense_intro_stack else "takeaway",
                items=cleaned_takeaways,
            )
        )
    if options.show_vocab and not _should_hide_vocab_section(article, key_phrases):
        blocks.append(
            _make_layout_block(
                "card_list",
                label="重点单词和词组",
                variant="vocab_compact" if dense_intro_stack else "vocab",
            )
        )
    if options.show_origin_link and article.url:
        blocks.append(_make_layout_block("origin_link", text=article.url))
    return WeChatLayoutDocument(
        title=options.title_for_display,
        header_line=options.header_line,
        source_line=options.source_line,
        cover_src=options.cover_src if options.show_cover else "",
        opening_body_image_src=opening_body_image_src,
        show_title=options.show_title,
        show_origin_link=options.show_origin_link,
        show_audio_player=options.show_audio_player,
        show_audio_publish_note=options.show_audio_publish_note,
        blocks=tuple(blocks),
    )


def _render_layout_blocks(
    blocks: tuple[WeChatLayoutBlock, ...],
    *,
    article: Article,
    key_phrases: list[PhraseItem],
    theme: WeChatTheme,
) -> str:
    return "".join(_render_layout_block(block, article=article, key_phrases=key_phrases, theme=theme) for block in blocks)


def _render_manual_document_blocks(
    blocks: tuple[ManualDraftBlock, ...],
    *,
    theme: WeChatTheme,
) -> str:
    return "".join(_render_layout_block(block, article=None, key_phrases=None, theme=theme) for block in blocks)


def _make_layout_block(
    kind: str,
    *,
    label: str = "",
    text: str = "",
    variant: str = "",
    items: tuple[str, ...] = (),
    pairs: tuple[tuple[str, str], ...] = (),
    attribution: str = "",
    phrase_items: tuple[tuple[str, str, str], ...] = (),
    modifier_items: tuple[tuple[str, str, str, str], ...] = (),
) -> LayoutBlock:
    return LayoutBlock(
        kind=kind,
        label=label,
        text=text,
        variant=variant,
        items=items,
        pairs=pairs,
        attribution=attribution,
        phrase_items=phrase_items,
        modifier_items=modifier_items,
    )


def _render_layout_block(
    block: LayoutBlock,
    *,
    article: Article | None,
    key_phrases: list[PhraseItem] | None,
    theme: WeChatTheme,
) -> str:
    return _render_block_html(
        kind=block.kind,
        label=block.label,
        text=block.text,
        variant=block.variant,
        items=block.items,
        pairs=block.pairs,
        attribution=block.attribution,
        phrase_items=block.phrase_items,
        modifier_items=block.modifier_items,
        article=article,
        key_phrases=key_phrases,
        theme=theme,
    )


def _render_block_html(
    *,
    kind: str,
    label: str,
    text: str,
    variant: str,
    items: tuple[str, ...],
    pairs: tuple[tuple[str, str], ...],
    attribution: str,
    phrase_items: tuple[tuple[str, str, str], ...],
    modifier_items: tuple[tuple[str, str, str, str], ...],
    article: Article | None,
    key_phrases: list[PhraseItem] | None,
    theme: WeChatTheme,
) -> str:
    section_margin_top = "22px"
    if theme.card_style == "graphite":
        section_margin_top = "24px"
    if kind == "accent_block":
        if variant == "quote":
            return _render_quote_block(text, attribution=attribution, theme=theme)
        if variant == "transition":
            return _render_transition_block(text, theme=theme)
        return _render_callout_block(text, theme=theme, variant=variant or "lead")
    if kind == "media_block":
        if variant in {"opening_image", "opening_image_repeat"}:
            return _render_opening_body_image_block(text, theme=theme, variant=variant)
        return ""
    if kind == "origin_link":
        resolved_url = text or getattr(article, "url", "")
        return _render_origin_link(resolved_url, theme=theme) if resolved_url else ""
    if kind == "heading":
        if variant == "section":
            return _render_section_label(label, theme=theme, margin_top=section_margin_top)
        margin = "2px 0 10px"
        if label == "修饰成分":
            margin = "4px 0 8px"
        return f'<p style="{_render_manual_subheading_style(theme, margin=margin)}">{html.escape(label)}</p>'
    if kind == "prose_block":
        if variant == "article_body":
            return _render_body_block(list(items), theme=theme)
        section_html = ""
        if variant == "sentence":
            section_html = _render_section_label(label or "长难句", theme=theme, margin_top=section_margin_top)
            return section_html + f'<p style="{_render_manual_paragraph_style(theme, color=theme.ink_soft)}">{html.escape(text)}</p>'
        if label:
            section_html = _render_section_label(label, theme=theme, margin_top=section_margin_top)
        margin = "0 0 18px"
        if variant == "analysis_intro":
            margin = "0 0 16px"
        return section_html + f'<p style="{_render_manual_body_copy_style(theme, margin=margin)}">{html.escape(text).replace(chr(10), "<br>")}</p>'
    if kind == "list_block":
        if variant in {"takeaway", "takeaway_compact"}:
            return _render_takeaway_block(list(items), theme=theme, compact=variant == "takeaway_compact")
        section_html = _render_section_label(label, theme=theme, margin_top=section_margin_top)
        list_html = "".join(
            f'<p style="{_render_manual_list_line_style(theme)}"><strong>{index}.</strong> {html.escape(item)}</p>'
            for index, item in enumerate(items, start=1)
        )
        return section_html + f'<div style="margin-top:2px;">{list_html}</div>'
    if kind == "card_list":
        if variant == "metadata":
            return _render_metadata_card_block(list(pairs), theme=theme)
        if variant in {"vocab", "vocab_compact"}:
            return _render_vocab_block(key_phrases or [], theme=theme, compact=variant == "vocab_compact")
        if variant == "modifier":
            cards_html = "".join(
                _render_manual_modifier_card(
                    index,
                    {"title": item[0], "phrase": item[1], "target": item[2], "note": item[3]},
                    theme=theme,
                )
                for index, item in enumerate(modifier_items, start=1)
            )
            return cards_html
        section_html = _render_section_label(label, theme=theme, margin_top=section_margin_top)
        cards_html = "".join(
            _render_manual_phrase_card(
                index,
                {
                    "term": item[0],
                    "meaning": item[1],
                    "note": item[2],
                    "collocation": item[3],
                    "recommend": item[4],
                },
                theme=theme,
            )
            for index, item in enumerate(phrase_items, start=1)
        )
        return section_html + cards_html
    return ""


def _derive_default_metadata_items(article: Article) -> list[tuple[str, str]]:
    items: list[tuple[str, str]] = []
    if article.source:
        items.append(("文章来源", article.source))
    if article.date:
        items.append(("发布时间", _format_display_date(article.date)))
    return items


def _render_body_block(paragraphs: list[str], *, theme: WeChatTheme) -> str:
    blocks = [
        f'<p style="{_render_body_paragraph_style(theme)}">{html.escape(paragraph)}</p>'
        for paragraph in paragraphs
    ]
    if not blocks:
        blocks.append(f'<p style="{_render_body_paragraph_style(theme)}"></p>')
    return "".join(blocks)


def _render_vocab_block(key_phrases: list[PhraseItem], *, theme: WeChatTheme, compact: bool = False) -> str:
    phrase_blocks = "".join(
        _render_phrase_card_table(
            index,
            item,
            theme=theme,
            compact=compact,
            bridge_from_intro=compact and index == 1,
        )
        for index, item in enumerate(key_phrases, start=1)
    )
    margin = "18px 0 0"
    label_margin_top = "0"
    if compact:
        margin = "14px 0 0"
        label_margin_top = "8px"
    return (
        f'<div style="margin:{margin}; word-break:normal; overflow-wrap:normal;">'
        f'{_render_section_label("重点单词和词组", theme=theme, margin_top=label_margin_top)}'
        f"{phrase_blocks}"
        "</div>"
    )


def _render_phrase_card_table(
    index: int,
    item: PhraseItem,
    *,
    theme: WeChatTheme,
    compact: bool = False,
    bridge_from_intro: bool = False,
) -> str:
    outer_radius, inner_radius, top_bar = _resolve_phrase_card_metrics(theme)
    margin = "0 0 14px"
    inner_padding = "12px 16px 14px"
    top_bar_margin = "10px 0 0"
    outer_padding = "2px"
    outer_background = theme.surface_soft
    outer_border = theme.border
    if compact:
        margin = "0 0 12px"
        inner_padding = "10px 16px 12px"
        top_bar_margin = "8px 0 0"
    if bridge_from_intro:
        margin = "0 0 12px"
        inner_padding = "12px 16px 13px"
        top_bar_margin = "6px 0 0"
        outer_padding = "2px"
        if theme.card_style == "editorial":
            outer_background = "#fbf3ea"
        elif theme.card_style == "graphite":
            outer_background = "#eef2ff"
        else:
            outer_background = "#f6f8fc"
    return (
        f'<div style="margin:{margin};">'
        f'<div style="padding:{outer_padding}; border-radius:{outer_radius}; background:{outer_background}; border:1px solid {outer_border};">'
        f'<div style="background:{theme.surface}; border:1px solid {theme.border}; border-radius:{inner_radius}; overflow:hidden;">'
        f'<div style="padding:0 16px;">'
        f'<div style="height:5px; width:68px; margin:{top_bar_margin}; border-radius:999px; background:{top_bar};"></div>'
        f'</div>'
        f'<div style="padding:{inner_padding};">'
        f'{_render_phrase_block_lines(index, item, theme=theme)}'
        f'</div>'
        f'</div>'
        f'</div>'
        f'</div>'
    )


def _render_origin_link(article_url: str, *, theme: WeChatTheme) -> str:
    safe = html.escape(article_url or "")
    return (
        f'<p style="margin:18px 0 0;"><a href="{safe}" '
        f'style="{_render_origin_link_style(theme)}">原文全文</a></p>'
    )


def _render_section_label(text: str, *, theme: WeChatTheme, margin_top: str = "0") -> str:
    safe = html.escape(text)
    return (
        f'<p style="display:inline-block; margin:{margin_top} 0 16px; padding:8px 14px; '
        f'border-radius:999px; background:{theme.surface_soft}; border:1px solid {theme.border}; '
        f'color:{theme.accent}; font-size:12px; line-height:1.2; font-weight:700; letter-spacing:0;">{safe}</p>'
    )


def _render_callout_block(text: str, *, theme: WeChatTheme, variant: str = "lead") -> str:
    safe = html.escape(text or "").replace("\n", "<br>")
    if not safe:
        return ""
    return f'<div style="{_render_callout_style(theme, variant=variant)}">{safe}</div>'


def _render_takeaway_block(items: list[str], *, theme: WeChatTheme, compact: bool = False) -> str:
    cleaned = [html.escape((item or "").strip()) for item in items if (item or "").strip()]
    if not cleaned:
        return ""
    rows = "".join(
        f'<li style="{_render_takeaway_item_style(theme, bridge_from_intro=compact and index == 0)}"><span style="{_render_takeaway_bullet_style(theme, bridge_from_intro=compact and index == 0)}"></span><span>{item}</span></li>'
        for index, item in enumerate(cleaned)
    )
    margin = "2px 0 0"
    label_margin_top = "20px"
    shell_style = _render_takeaway_shell_style(theme)
    if compact:
        margin = "0"
        label_margin_top = "14px"
        shell_style = _render_takeaway_shell_style(theme, compact=True)
    return (
        f'<section style="margin:{margin};">'
        f'{_render_section_label("核心提要", theme=theme, margin_top=label_margin_top)}'
        f'<div style="{shell_style}">'
        f'<ul style="{_render_takeaway_list_style()}">{rows}</ul>'
        "</div>"
        "</section>"
    )


def _render_metadata_card_block(items: list[tuple[str, str]], *, theme: WeChatTheme) -> str:
    cleaned = [(html.escape((label or "").strip()), html.escape((value or "").strip())) for label, value in items if (label or "").strip() and (value or "").strip()]
    if not cleaned:
        return ""
    rows = "".join(
        f'<div style="{_render_metadata_row_style(theme)}">'
        f'<p style="{_render_metadata_label_style(theme)}">{label}</p>'
        f'<p style="{_render_metadata_value_style(theme)}">{value}</p>'
        "</div>"
        for label, value in cleaned
    )
    return (
        '<section style="margin:2px 0 0;">'
        f'{_render_section_label("文章信息", theme=theme, margin_top="14px")}'
        f'<div style="{_render_metadata_shell_style(theme)}">{rows}</div>'
        "</section>"
    )


def _render_quote_block(text: str, *, attribution: str = "", theme: WeChatTheme) -> str:
    safe = html.escape((text or "").strip()).replace("\n", "<br>")
    if not safe:
        return ""
    attribution_html = ""
    if (attribution or "").strip():
        attribution_html = f'<p style="{_render_quote_attribution_style(theme)}">{html.escape(attribution.strip())}</p>'
    return (
        '<section style="margin:6px 0 0;">'
        f'<div style="{_render_quote_shell_style(theme)}">'
        f'<p style="{_render_quote_mark_style(theme)}">“</p>'
        f'<p style="{_render_quote_text_style(theme)}">{safe}</p>'
        f"{attribution_html}"
        "</div>"
        "</section>"
    )


def _render_transition_block(label: str, *, theme: WeChatTheme) -> str:
    safe = html.escape((label or "").strip())
    if not safe:
        return ""
    return (
        '<div style="margin:10px 0 12px;">'
        f'<div style="{_render_transition_line_style(theme)}">'
        f'<span style="{_render_transition_label_style(theme)}">{safe}</span>'
        "</div>"
        "</div>"
    )


def _render_audio_block(article: Article, *, show_player: bool, show_publish_note: bool) -> str:
    audio = _resolve_audio_payload(article)
    if show_player and (audio.get("enabled") or audio.get("preview_src")):
        file_label = html.escape(str(audio["file_path"] or "已选择本地音频"))
        preview_src = html.escape(str(audio["preview_src"] or ""))
        return (
            f'<div class="audio-slot" data-audio-slot="1" data-audio-src="{preview_src}" data-audio-name="{file_label}"></div>'
        )
    del audio
    del show_publish_note
    return ""


def _resolve_audio_payload(article: Article) -> dict[str, str | bool]:
    enabled = bool(getattr(article, "audio_enabled", False))
    file_path = (getattr(article, "audio_file_path", "") or "").strip()
    public_url = (getattr(article, "audio_public_url", "") or "").strip()
    preview_src = ""
    has_local_file = False
    if public_url.startswith("blob:"):
        preview_src = public_url
    elif file_path:
        try:
            path = Path(file_path).expanduser().resolve()
            if path.exists():
                preview_src = path.as_uri()
                has_local_file = True
                file_path = str(path)
        except Exception:
            pass
    return {
        "enabled": enabled,
        "file_path": file_path,
        "public_url": public_url,
        "preview_src": preview_src,
        "has_local_file": has_local_file,
    }


def _render_phrase_block_lines(index: int, item: PhraseItem, *, theme: WeChatTheme) -> str:
    def esc(value: str) -> str:
        return html.escape(value or "")

    phrase_line_style = _render_phrase_line_style(theme)
    detail_line_style = _render_detail_line_style(theme)
    meaning_line_style = _render_meaning_line_style(theme)

    if _is_voa_glossary_item(item):
        part_of_speech = _extract_phrase_part_of_speech(item.note or "")
        lines = [f'<p style="{phrase_line_style}">{index}. {esc(item.phrase)}</p>']
        if (item.meaning or "").strip():
            lines.append(f'<p style="{meaning_line_style}"><strong>Meaning:</strong> {esc(item.meaning)}</p>')
        if part_of_speech:
            lines.append(f'<p style="{detail_line_style}"><strong>Part of Speech:</strong> {esc(part_of_speech)}</p>')
        if lines:
            last = lines[-1].replace("margin:0 0 8px;", "margin:0;").replace("margin:0 0 8px; ", "margin:0; ")
            lines[-1] = last
        return "".join(lines)

    lines = [f'<p style="{phrase_line_style}">{index}. {esc(item.phrase)}</p>']
    if item.asset_tags:
        tag_html = "".join(
            f'<span style="display:inline-block; margin:0 6px 6px 0; padding:3px 8px; border-radius:999px; '
            f'background:{theme.chip_bg}; border:1px solid {theme.border}; color:{theme.chip_text}; font-size:12px; '
            f'line-height:1.2; font-weight:600;">{esc(tag)}</span>'
            for tag in item.asset_tags
        )
        lines.append(f'<div style="margin:0 0 8px;">{tag_html}</div>')
    if (item.meaning or "").strip():
        lines.append(f'<p style="{meaning_line_style}"><strong>含义：</strong>{esc(item.meaning)}</p>')
    note_lines = _split_phrase_note_lines(item.note or "")
    if not note_lines and (item.note or "").strip():
        note_lines = [(item.note or "").strip()]
    unlabeled_seen = False
    for raw_line in note_lines:
        stripped = (raw_line or "").strip()
        if not stripped:
            continue
        if _looks_like_bullet_line(stripped):
            bullet_content = stripped.lstrip("-*•· ").strip()
            lines.append(f'<p style="{detail_line_style} padding-left:1.2em; text-indent:-0.9em;">• {esc(bullet_content)}</p>')
            continue
        if "：" in stripped[:12] or ":" in stripped[:12]:
            if "：" in stripped[:12]:
                label, content = stripped.split("：", 1)
            else:
                label, content = stripped.split(":", 1)
            lines.append(f'<p style="{detail_line_style}"><strong>{esc(label)}：</strong>{esc(content.strip())}</p>')
        else:
            if not unlabeled_seen:
                lines.append(f'<p style="{detail_line_style}"><strong>说明：</strong>{esc(stripped)}</p>')
                unlabeled_seen = True
            else:
                lines.append(f'<p style="{detail_line_style}">{esc(stripped)}</p>')
    if lines:
        last = lines[-1].replace("margin:0 0 8px;", "margin:0;").replace("margin:0 0 8px; ", "margin:0; ")
        lines[-1] = last
    return "".join(lines)


def _render_manual_phrase_card(index: int, item: dict[str, str], *, theme: WeChatTheme) -> str:
    def esc(value: str) -> str:
        return html.escape(value or "")

    note = item.get("note", "") or ""
    if note.startswith("Part of Speech:") or note.startswith("词性："):
        part_of_speech = _extract_phrase_part_of_speech(note)
        pos_html = ""
        if part_of_speech:
            pos_html = (
                f'<p style="{_render_manual_note_style(theme, margin="0")}">'
                f'Part of Speech: {esc(part_of_speech)}</p>'
            )
        return f"""
        <div style="{_render_manual_phrase_card_style(theme)}">
          <p style="{_render_manual_phrase_title_style(theme)}">{index}. {esc(item.get('term', ''))}</p>
          <p style="{_render_manual_meaning_style(theme)}">Meaning: {esc(item.get('meaning', ''))}</p>
          {pos_html}
        </div>
        """

    extra_html = ""
    if item.get("collocation"):
        extra_html += (
            f'<p style="{_render_manual_note_style(theme)}"><strong>常见搭配：</strong> '
            f'{esc(item.get("collocation", ""))}</p>'
        )
    if item.get("recommend"):
        extra_html += (
            f'<p style="{_render_manual_note_style(theme)}"><strong>是否推荐重点背：</strong> '
            f'{esc(item.get("recommend", ""))}</p>'
        )

    return f"""
        <div style="{_render_manual_phrase_card_style(theme)}">
          <p style="{_render_manual_phrase_title_style(theme)}">{index}. {esc(item.get('term', ''))}</p>
          <p style="{_render_manual_meaning_style(theme, color=theme.ink_soft)}">{esc(item.get('meaning', ''))}</p>
          <p style="{_render_manual_note_style(theme)}">{esc(note)}</p>
          {extra_html}
        </div>
        """


def _render_manual_shell_style(theme: WeChatTheme) -> str:
    return (
        f"margin:0; padding:0 20px; color:{theme.ink}; "
        "font-family:-apple-system,BlinkMacSystemFont,'PingFang SC','Helvetica Neue',Arial,sans-serif; "
        "word-break:normal; overflow-wrap:normal; letter-spacing:0; word-spacing:normal; text-align:left;"
    )


def _render_manual_header_style(theme: WeChatTheme) -> str:
    return f"margin:0 0 10px; font-size:15px; line-height:1.6; color:{theme.muted};"


def _render_manual_source_style(theme: WeChatTheme) -> str:
    return f"margin:2px 0 18px; font-size:13px; line-height:1.55; color:{theme.muted}; letter-spacing:0.01em;"


def _render_manual_cover_style(theme: WeChatTheme) -> str:
    return f"display:block; width:100%; margin:18px 0 16px; border-radius:{_render_manual_cover_radius(theme)};"


def _render_manual_cover_radius(theme: WeChatTheme) -> str:
    if theme.card_style == "editorial":
        return "8px"
    if theme.card_style == "graphite":
        return "18px"
    return "14px"


def _render_manual_paragraph_style(theme: WeChatTheme, *, color: str) -> str:
    return (
        f"margin:0 0 20px; font-size:15px; line-height:1.78; color:{color}; "
        "letter-spacing:0; word-spacing:normal; text-align:left; word-break:normal; overflow-wrap:normal;"
    )


def _render_sentence_highlight_style(theme: WeChatTheme) -> str:
    return (
        f"background:{theme.highlight}; padding:0; line-height:1.66; letter-spacing:0; "
        "word-spacing:normal; text-align:left; box-decoration-break:clone; -webkit-box-decoration-break:clone;"
    )


def _render_manual_subheading_style(theme: WeChatTheme, *, margin: str) -> str:
    size = "17px"
    weight = "700"
    if theme.card_style == "editorial":
        size = "18px"
    elif theme.card_style == "graphite":
        weight = "750"
    return f"margin:{margin}; font-size:{size}; line-height:1.46; font-weight:{weight}; letter-spacing:0; color:{theme.ink_soft};"


def _render_manual_callout_style(theme: WeChatTheme) -> str:
    return _render_callout_style(theme, variant="analysis")


def _render_manual_body_copy_style(theme: WeChatTheme, *, margin: str) -> str:
    line_height = "1.78"
    if theme.card_style == "editorial":
        return f"margin:{margin}; font-size:16px; line-height:1.84; color:{theme.ink_soft}; font-family:Georgia,'Times New Roman','Songti SC',serif;"
    return f"margin:{margin}; font-size:15px; line-height:{line_height}; color:{theme.ink_soft};"


def _render_manual_list_line_style(theme: WeChatTheme) -> str:
    if theme.card_style == "editorial":
        return f"margin:0 0 12px; font-size:15px; line-height:1.8; color:{theme.ink_soft};"
    return f"margin:0 0 12px; font-size:15px; line-height:1.76; color:{theme.ink_soft};"


def _render_manual_modifier_card(index: int, item: dict[str, str], *, theme: WeChatTheme) -> str:
    raw_title = (item.get("title", "") or "").strip()
    title = ""
    if raw_title and raw_title not in {"修饰成分", "modifier", "Modifier"}:
        title = f'<p style="{_render_manual_subheading_style(theme, margin="0 0 12px")}">{index}. {html.escape(raw_title)}</p>'
    else:
        title = f'<p style="{_render_manual_modifier_index_style(theme)}">成分 {index}</p>'
    return f"""
        <div style="{_render_manual_modifier_card_style(theme)}">
          {title}
          <p style="{_render_manual_modifier_phrase_style(theme)}">{html.escape(item['phrase'])}</p>
          <p style="{_render_manual_modifier_target_style(theme)}"><span style="color:{theme.accent_text}; font-weight:700;">修饰对象：</span> {html.escape(item['target'])}</p>
          <p style="{_render_manual_modifier_note_style(theme)}"><strong>说明：</strong> {html.escape(item['note'])}</p>
        </div>
        """


def _render_manual_modifier_card_style(theme: WeChatTheme) -> str:
    radius = _resolve_manual_card_radius(theme)
    return (
        f"margin-top:12px; margin-bottom:14px; padding:16px 16px 14px; border-radius:{radius}; "
        f"background:{_resolve_manual_card_background(theme)}; border:1px solid {theme.border};"
    )


def _render_manual_modifier_phrase_style(theme: WeChatTheme) -> str:
    return f"margin:0 0 14px; font-size:15px; line-height:1.84; color:{theme.ink_soft};"


def _render_manual_modifier_index_style(theme: WeChatTheme) -> str:
    return (
        f"display:inline-block; margin:0 0 12px; padding:4px 10px; border-radius:999px; "
        f"background:{theme.surface}; border:1px solid {theme.border}; color:{theme.muted}; "
        "font-size:12px; line-height:1.2; font-weight:700;"
    )


def _render_manual_modifier_target_style(theme: WeChatTheme) -> str:
    return f"margin:0 0 10px; font-size:15px; line-height:1.76; color:{theme.ink_soft};"


def _render_manual_modifier_note_style(theme: WeChatTheme) -> str:
    return f"margin:0; font-size:14px; line-height:1.8; color:{theme.muted};"


def _render_article_shell_style(theme: WeChatTheme, *, surface: str = "preview") -> str:
    if surface == "wechat":
        return (
            f"margin:0; padding:0; border-radius:0; background:transparent; border:none; box-shadow:none; "
            f"color:{theme.ink}; font-family:-apple-system,BlinkMacSystemFont,'PingFang SC','Helvetica Neue',Arial,sans-serif; "
            "word-break:normal; overflow-wrap:break-word;"
        )
    shadow = "0 20px 48px rgba(93, 76, 49, 0.08)"
    background = theme.section_surface
    border = theme.section_border_style
    radius = theme.section_radius
    padding = theme.section_padding
    if theme.card_style == "editorial":
        shadow = "0 28px 60px rgba(36, 31, 24, 0.07)"
        background = "linear-gradient(180deg, #fffdfa 0%, #fffaf3 100%)"
        border = f"1px solid {theme.border}"
        radius = "14px"
        padding = "18px 18px 20px"
    elif theme.card_style == "graphite":
        shadow = "0 30px 70px rgba(15, 23, 42, 0.18)"
        background = "linear-gradient(180deg, #ffffff 0%, #f6f8fc 100%)"
        border = f"1px solid {theme.border}"
        radius = "28px"
        padding = "14px 14px 18px"
    return (
        f"margin:0; padding:{padding}; border-radius:{radius}; "
        f"background:{background}; border:{border}; "
        f"box-shadow:{shadow}; "
        f"color:{theme.ink}; font-family:-apple-system,BlinkMacSystemFont,'PingFang SC','Helvetica Neue',Arial,sans-serif; "
        "word-break:normal; overflow-wrap:break-word;"
    )


def _render_header_style(theme: WeChatTheme) -> str:
    if theme.card_style == "editorial":
        return f"margin:0 0 14px; font-size:12px; line-height:1.8; letter-spacing:0.16em; text-transform:uppercase; color:{theme.muted};"
    if theme.card_style == "graphite":
        return f"margin:0 0 12px; font-size:13px; line-height:1.7; letter-spacing:0.08em; text-transform:uppercase; color:{theme.muted};"
    return f"margin:0 0 12px; font-size:14px; line-height:1.7; letter-spacing:0.03em; color:{theme.muted};"


def _render_title_style(theme: WeChatTheme) -> str:
    margin = "0 0 16px"
    line_height = "1.44"
    extras = ""
    if theme.card_style == "editorial":
        margin = "0 0 20px"
        line_height = "1.28"
        extras = f" border-bottom:1px solid {theme.border}; padding-bottom:18px;"
    elif theme.card_style == "graphite":
        margin = "0 0 18px"
        line_height = "1.34"
        extras = " text-shadow:0 1px 0 rgba(255,255,255,0.45);"
    return (
        f"margin:{margin}; font-size:{theme.title_size}; line-height:{line_height}; font-weight:{theme.title_weight}; "
        f"letter-spacing:{theme.title_spacing} !important; word-spacing:0 !important; text-align:left !important; "
        f"white-space:normal; color:{theme.ink}; text-wrap:pretty; text-rendering:optimizeLegibility; font-kerning:normal;{extras}"
    )


def _render_cover_style(theme: WeChatTheme, *, surface: str = "preview") -> str:
    if surface == "wechat":
        radius = "18px"
        if theme.card_style == "editorial":
            radius = "8px"
        elif theme.card_style == "graphite":
            radius = "18px"
        return f"display:block; width:100%; margin:-8px 0 2px; border-radius:{radius}; box-shadow:none; border:none;"
    margin = "4px 0 12px"
    radius = "18px"
    border = ""
    shadow = theme.card_shadow
    if theme.card_style == "editorial":
        margin = "2px 0 8px"
        radius = "8px"
        shadow = "0 18px 38px rgba(66, 49, 31, 0.12)"
    elif theme.card_style == "graphite":
        margin = "0 0 6px"
        radius = "22px"
        border = f" border:1px solid {theme.border};"
        shadow = "0 22px 48px rgba(17, 24, 39, 0.18)"
    return f"display:block; width:100%; margin:{margin}; border-radius:{radius}; box-shadow:{shadow};{border}"


def _render_opening_body_image_style(theme: WeChatTheme, *, variant: str = "opening_image") -> str:
    radius = "16px"
    margin = "0 0 16px"
    shadow = "0 18px 34px rgba(15, 23, 42, 0.08)"
    border = f" border:1px solid {theme.border};"
    if theme.card_style == "editorial":
        radius = "8px"
        shadow = "0 16px 30px rgba(66, 49, 31, 0.1)"
    elif theme.card_style == "graphite":
        radius = "20px"
        shadow = "0 22px 44px rgba(15, 23, 42, 0.18)"
    if variant == "opening_image_repeat":
        margin = "0 0 12px"
        shadow = "0 10px 22px rgba(15, 23, 42, 0.05)"
        if theme.card_style == "editorial":
            margin = "0 0 12px"
            shadow = "0 10px 18px rgba(66, 49, 31, 0.07)"
        elif theme.card_style == "graphite":
            margin = "0 0 12px"
            shadow = "0 14px 24px rgba(15, 23, 42, 0.12)"
    return f"display:block; width:100%; margin:{margin}; border-radius:{radius}; object-fit:cover; box-shadow:{shadow};{border}"


def _render_body_paragraph_style(theme: WeChatTheme) -> str:
    font_size = "15px"
    line_height = "1.92"
    extras = ""
    if theme.card_style == "editorial":
        font_size = "16px"
        line_height = "1.98"
        extras = " font-family:Georgia,'Times New Roman','Songti SC',serif;"
    elif theme.card_style == "graphite":
        font_size = "15px"
        line_height = "1.88"
        extras = " color:#1f2937;"
    return (
        f"margin:0 0 18px; font-size:{font_size}; line-height:{line_height}; letter-spacing:0 !important; "
        "word-spacing:0 !important; text-align:left !important; word-break:normal; "
        f"overflow-wrap:break-word; white-space:normal; text-justify:none; color:{theme.ink}; "
        f"text-rendering:optimizeLegibility; font-kerning:normal;{extras}"
    )


def _resolve_phrase_card_metrics(theme: WeChatTheme) -> tuple[str, str, str]:
    outer_radius = "20px"
    inner_radius = "18px"
    top_bar = theme.chip_bg
    if theme.card_style == "editorial":
        outer_radius = "8px"
        inner_radius = "6px"
        top_bar = theme.accent_text
    elif theme.card_style == "graphite":
        outer_radius = "24px"
        inner_radius = "20px"
        top_bar = theme.brand
    return outer_radius, inner_radius, top_bar


def _render_origin_link_style(theme: WeChatTheme) -> str:
    radius = "999px"
    padding = "10px 16px"
    background = theme.accent
    border = "none"
    shadow = "none"
    if theme.card_style == "editorial":
        radius = "8px"
        padding = "10px 18px"
        background = "#1f1a17"
        shadow = " box-shadow:0 10px 24px rgba(31, 26, 23, 0.12);"
    elif theme.card_style == "graphite":
        padding = "10px 18px"
        background = "linear-gradient(135deg, #111827 0%, #334155 100%)"
        border = f"1px solid {theme.border}"
        shadow = " box-shadow:0 12px 28px rgba(15, 23, 42, 0.2);"
    return (
        f"display:inline-block; padding:{padding}; border-radius:{radius}; background:{background}; border:{border}; "
        f"color:#ffffff; font-size:13px; font-weight:800; letter-spacing:0.08em; text-transform:uppercase; text-decoration:none;{shadow}"
    )


def _render_callout_style(theme: WeChatTheme, *, variant: str = "lead") -> str:
    if variant == "analysis":
        return (
            f"margin-top:8px; margin-bottom:14px; padding:14px 16px; border-radius:{_resolve_manual_card_radius(theme)}; "
            f"border:1px solid {theme.border}; background:{_resolve_manual_card_background(theme)}; "
            f"font-size:16px; line-height:1.8; font-weight:700; color:{theme.ink_soft};"
        )
    return (
        f"margin:12px 0 4px; padding:16px 18px; border-radius:{_resolve_manual_card_radius(theme)}; "
        f"border:1px solid {theme.border}; background:{_resolve_manual_card_background(theme)}; "
        f"color:{theme.ink_soft}; font-size:15px; line-height:1.82;"
    )


def _render_takeaway_shell_style(theme: WeChatTheme, *, compact: bool = False) -> str:
    radius = "18px"
    background = theme.surface_soft
    extra = ""
    padding = "16px 18px 12px"
    if theme.card_style == "editorial":
        radius = "12px"
        background = "linear-gradient(180deg, #fffdfa 0%, #fff7ee 100%)"
        extra = f" border-top:4px solid {theme.accent}; box-shadow:0 18px 38px rgba(66, 49, 31, 0.07);"
    elif theme.card_style == "graphite":
        radius = "24px"
        background = "linear-gradient(180deg, #ffffff 0%, #f6f8fc 100%)"
        extra = f" box-shadow:{theme.card_shadow};"
    if compact:
        padding = "14px 18px 10px"
    return (
        f"padding:{padding}; border-radius:{radius}; border:1px solid {theme.border}; "
        f"background:{background};{extra}"
    )


def _render_takeaway_list_style() -> str:
    return "margin:0; padding:0; list-style:none;"


def _render_takeaway_item_style(theme: WeChatTheme, *, bridge_from_intro: bool = False) -> str:
    margin = "0 0 10px"
    weight = "400"
    if bridge_from_intro:
        margin = "0 0 12px"
        weight = "500"
    return (
        f"display:flex; gap:10px; align-items:flex-start; margin:{margin}; color:{theme.ink_soft}; "
        f"font-size:15px; line-height:1.82; font-weight:{weight};"
    )


def _render_takeaway_bullet_style(theme: WeChatTheme, *, bridge_from_intro: bool = False) -> str:
    shape = "999px"
    width = "8px"
    height = "8px"
    margin = "9px 0 0"
    if theme.card_style == "editorial":
        shape = "2px"
        width = "18px"
        height = "3px"
        margin = "11px 0 0"
    elif theme.card_style == "graphite":
        width = "10px"
        height = "10px"
    if bridge_from_intro:
        width = "24px" if theme.card_style == "editorial" else "18px"
        height = "3px" if theme.card_style == "editorial" else "4px"
        shape = "999px"
        margin = "11px 0 0"
    return (
        f"display:inline-block; flex:none; width:{width}; height:{height}; margin:{margin}; "
        f"border-radius:{shape}; background:{theme.accent};"
    )


def _render_metadata_shell_style(theme: WeChatTheme) -> str:
    radius = "18px"
    background = theme.surface
    extra = ""
    if theme.card_style == "editorial":
        radius = "12px"
        background = "linear-gradient(180deg, #fffdfa 0%, #fff8f0 100%)"
        extra = f" border-top:4px solid {theme.accent}; box-shadow:0 18px 38px rgba(66, 49, 31, 0.06);"
    elif theme.card_style == "graphite":
        radius = "24px"
        background = "linear-gradient(180deg, #f8fafc 0%, #eef2ff 100%)"
        extra = f" box-shadow:{theme.card_shadow};"
    return (
        f"padding:10px 18px 6px; border-radius:{radius}; border:1px solid {theme.border}; "
        f"background:{background};{extra}"
    )


def _render_metadata_row_style(theme: WeChatTheme) -> str:
    return f"padding:10px 0; border-bottom:1px solid {theme.border};"


def _render_metadata_label_style(theme: WeChatTheme) -> str:
    if theme.card_style == "editorial":
        return f"margin:0 0 4px; color:{theme.muted}; font-size:12px; line-height:1.5; letter-spacing:0.08em; text-transform:uppercase;"
    return f"margin:0 0 4px; color:{theme.muted}; font-size:12px; line-height:1.5;"


def _render_metadata_value_style(theme: WeChatTheme) -> str:
    return f"margin:0; color:{theme.ink_soft}; font-size:15px; line-height:1.65; font-weight:600;"


def _render_quote_shell_style(theme: WeChatTheme) -> str:
    radius = "20px"
    background = theme.surface_soft
    border = f"1px solid {theme.border}"
    extra = ""
    if theme.card_style == "editorial":
        radius = "12px"
        background = "linear-gradient(180deg, #fffdfa 0%, #fff8f0 100%)"
        border = "none"
        extra = f" border-left:4px solid {theme.accent}; padding-left:20px; box-shadow:0 18px 40px rgba(66, 49, 31, 0.06);"
    elif theme.card_style == "graphite":
        radius = "26px"
        background = "linear-gradient(180deg, #ffffff 0%, #f6f8fc 100%)"
        extra = f" box-shadow:{theme.card_shadow};"
    return (
        f"padding:18px 20px 16px; border-radius:{radius}; border:{border}; "
        f"background:{background}; position:relative;{extra}"
    )


def _render_quote_mark_style(theme: WeChatTheme) -> str:
    return (
        f"margin:0 0 6px; color:{theme.accent}; font-size:34px; line-height:1; "
        "font-weight:800; font-family:Georgia,'Times New Roman',serif;"
    )


def _render_quote_text_style(theme: WeChatTheme) -> str:
    if theme.card_style == "editorial":
        return (
            f"margin:0; color:{theme.ink}; font-size:19px; line-height:1.76; "
            "font-family:Georgia,'Times New Roman','Songti SC',serif;"
        )
    if theme.card_style == "graphite":
        return f"margin:0; color:{theme.ink}; font-size:17px; line-height:1.8; font-weight:700;"
    return f"margin:0; color:{theme.ink}; font-size:17px; line-height:1.8; font-weight:600;"


def _render_quote_attribution_style(theme: WeChatTheme) -> str:
    if theme.card_style == "editorial":
        return f"margin:12px 0 0; color:{theme.muted}; font-size:12px; line-height:1.6; letter-spacing:0.08em; text-transform:uppercase;"
    return f"margin:10px 0 0; color:{theme.muted}; font-size:13px; line-height:1.6;"


def _render_transition_label_style(theme: WeChatTheme) -> str:
    if theme.card_style == "editorial":
        return (
            f"display:inline-block; padding:0; color:{theme.accent}; font-size:11px; "
            "line-height:1.2; letter-spacing:0.2em; text-transform:uppercase; font-weight:800;"
        )
    if theme.card_style == "graphite":
        return (
            f"display:inline-block; padding:8px 14px; border-radius:999px; background:linear-gradient(135deg, #eef2ff 0%, #e2e8f0 100%); "
            f"border:1px solid {theme.border}; color:{theme.accent}; font-size:11px; line-height:1.2; font-weight:800; letter-spacing:0.14em; text-transform:uppercase;"
        )
    return (
        f"display:inline-block; padding:8px 14px; border-radius:999px; background:{theme.accent_soft}; "
        f"color:{theme.accent}; font-size:11px; line-height:1.2; font-weight:800; letter-spacing:0.12em; text-transform:uppercase;"
    )


def _render_transition_line_style(theme: WeChatTheme) -> str:
    line_color = theme.border
    return (
        f"display:flex; align-items:center; gap:14px; color:{theme.accent};"
        f" border-top:1px solid {line_color}; padding-top:12px;"
    )


def _render_phrase_line_style(theme: WeChatTheme) -> str:
    return (
        f"margin:0 0 8px; font-size:16px; line-height:1.7; font-weight:700; color:{theme.ink}; "
        "text-align:left !important; word-break:normal !important; overflow-wrap:normal !important; "
        "white-space:normal; word-spacing:0 !important; letter-spacing:0 !important;"
    )


def _render_detail_line_style(theme: WeChatTheme) -> str:
    return (
        f"margin:0 0 8px; font-size:15px; line-height:1.8; color:{theme.chip_text}; "
        "text-align:left !important; word-break:normal !important; overflow-wrap:normal !important; "
        "white-space:normal; word-spacing:0 !important; letter-spacing:0 !important;"
    )


def _render_meaning_line_style(theme: WeChatTheme) -> str:
    return (
        f"margin:0 0 8px; font-size:15px; line-height:1.8; color:{theme.ink_soft}; "
        "text-align:left !important; word-break:normal !important; overflow-wrap:normal !important; "
        "white-space:normal; word-spacing:0 !important; letter-spacing:0 !important;"
    )


def _render_manual_phrase_card_style(theme: WeChatTheme) -> str:
    radius = _resolve_manual_card_radius(theme)
    return (
        f"margin-top:12px; padding:16px 16px 14px; border:1px solid {theme.border}; "
        f"border-radius:{radius}; background:{_resolve_manual_card_background(theme)};"
    )


def _render_manual_phrase_title_style(theme: WeChatTheme) -> str:
    return f"margin:0 0 8px; font-size:16px; line-height:1.65; font-weight:700; color:{theme.ink};"


def _render_manual_meaning_style(theme: WeChatTheme, *, color: str | None = None) -> str:
    return f"margin:0 0 6px; font-size:15px; line-height:1.7; color:{color or theme.ink_soft};"


def _render_manual_note_style(theme: WeChatTheme, *, margin: str = "0") -> str:
    return f"margin:{margin}; font-size:14px; line-height:1.7; color:{theme.muted};"


def _resolve_manual_card_radius(theme: WeChatTheme) -> str:
    if theme.card_style == "editorial":
        return "12px"
    if theme.card_style == "graphite":
        return "20px"
    return "16px"


def _resolve_manual_card_background(theme: WeChatTheme) -> str:
    if theme.card_style == "editorial":
        return theme.surface
    if theme.card_style == "graphite":
        return theme.surface_soft
    return theme.surface_soft


def _parse_manual_sections(raw: str) -> dict[str, str]:
    lines = [line.rstrip() for line in raw.splitlines()]
    sections = {"analysis": "", "understanding": "", "translation": "", "phrases": "", "writing": ""}
    current = None
    mapping = {
        "【分析】": "analysis",
        "理解顺序": "understanding",
        "【自然翻译】": "translation",
        "【词汇与表达】": "phrases",
        "【写作参考】": "writing",
    }
    for line in lines:
        stripped = line.strip()
        if stripped in mapping:
            current = mapping[stripped]
            continue
        if current:
            sections[current] += line + "\n"
    return {key: value.strip() for key, value in sections.items()}


def _parse_analysis_block(raw: str) -> tuple[str, list[dict[str, str]], str]:
    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    if not lines:
        return "", [], ""

    main_structure = ""
    intro_lines: list[str] = []
    modifier_lines: list[str] = []
    mode = "intro"
    for line in lines:
        if line in {"主干结构", "主干结构："}:
            mode = "main"
            continue
        if not main_structure:
            main_structure = line
            continue
        if line in {"修饰成分", "修饰成分："}:
            mode = "modifiers"
            continue
        if mode == "main":
            if not main_structure:
                main_structure = line
            else:
                intro_lines.append(line)
            continue
        if mode == "intro":
            if line and line[0].isdigit() and ". " in line:
                mode = "modifiers"
                modifier_lines.append(line)
            else:
                intro_lines.append(line)
        elif mode == "modifiers":
            modifier_lines.append(line)
        else:
            intro_lines.append(line)

    items: list[dict[str, str]] = []
    current: dict[str, str] | None = None
    for line in modifier_lines:
        if line[0].isdigit() and ". " in line:
            if current:
                items.append(current)
            _, title = line.split(". ", 1)
            current = {"title": title.strip(), "phrase": "", "target": "", "note": ""}
        elif current is None and not line.startswith("修饰对象:") and not line.startswith("修饰对象：") and not line.startswith("说明:") and not line.startswith("说明："):
            current = {"title": line.strip(), "phrase": "", "target": "", "note": ""}
        elif current is not None and not current["phrase"] and not line.startswith("修饰对象:") and not line.startswith("修饰对象：") and not line.startswith("说明:") and not line.startswith("说明："):
            current["phrase"] = line
        elif current is not None and (line.startswith("修饰对象:") or line.startswith("修饰对象：")):
            current["target"] = line.split(":", 1)[-1].split("：", 1)[-1].strip()
        elif current is not None and (line.startswith("说明:") or line.startswith("说明：")):
            current["note"] = line.split(":", 1)[-1].split("：", 1)[-1].strip()
        elif current is not None:
            current["note"] = (current["note"] + " " + line).strip()
    if current:
        items.append(current)
    return main_structure, items, "\n".join(intro_lines).strip()


def _parse_numbered_lines(raw: str) -> list[str]:
    items: list[str] = []
    buffer = ""
    saw_explicit_marker = False
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped[0].isdigit() and any(marker in stripped for marker in (".", "、")):
            saw_explicit_marker = True
            if buffer:
                items.append(buffer.strip())
            if ".\t" in stripped:
                _, content = stripped.split(".\t", 1)
            elif ". " in stripped:
                _, content = stripped.split(". ", 1)
            elif "、" in stripped:
                _, content = stripped.split("、", 1)
            else:
                content = stripped[1:]
            buffer = content.strip()
        else:
            if not saw_explicit_marker:
                if buffer:
                    items.append(buffer.strip())
                buffer = stripped
                continue
            buffer = (buffer + " " + stripped).strip()
    if buffer:
        items.append(buffer.strip())
    return items


def _parse_phrase_items(raw: str) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    current: dict[str, str] | None = None
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped[0].isdigit() and ". " in stripped:
            if current:
                items.append(current)
            _, term = stripped.split(". ", 1)
            current = {"term": term.strip(), "meaning": "", "note": "", "collocation": "", "recommend": ""}
        elif current is not None and (stripped.startswith("含义:") or stripped.startswith("含义：")):
            current["meaning"] = stripped.split(":", 1)[-1].split("：", 1)[-1].strip()
        elif current is not None and (stripped.startswith("常见搭配:") or stripped.startswith("常见搭配：")):
            current["collocation"] = stripped.split(":", 1)[-1].split("：", 1)[-1].strip()
        elif current is not None and (
            stripped.startswith("是否推荐重点背:") or stripped.startswith("是否推荐重点背：") or stripped.startswith("推荐重点背:") or stripped.startswith("推荐重点背：")
        ):
            current["recommend"] = stripped.split(":", 1)[-1].split("：", 1)[-1].strip()
        elif current is not None and (stripped.startswith("说明:") or stripped.startswith("说明：")):
            current["note"] = stripped.split(":", 1)[-1].split("：", 1)[-1].strip()
        elif current is not None:
            current["note"] = (current["note"] + " " + stripped).strip()
    if current:
        items.append(current)
    return items


def _format_display_date(raw: str) -> str:
    if not raw:
        return ""
    try:
        value = raw.strip().replace("Z", "+00:00")
        dt = datetime.fromisoformat(value)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        dt = dt.astimezone(LOCAL_TZ)
        return dt.strftime("%Y.%m.%d")
    except Exception:
        return raw


def _format_header_datetime(raw: str) -> str:
    try:
        if raw:
            value = raw.strip().replace("Z", "+00:00")
            dt = datetime.fromisoformat(value)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            dt = dt.astimezone(LOCAL_TZ)
        else:
            dt = datetime.now(LOCAL_TZ)
        return dt.strftime("%Y.%m.%d %H:%M")
    except Exception:
        return raw or ""


def _is_voa_glossary_item(item: PhraseItem) -> bool:
    if "VOA_GLOSSARY" in (item.asset_tags or []):
        return True
    note = (item.note or "").strip()
    return note.startswith("Part of Speech:") or note.startswith("词性：")


def _extract_phrase_part_of_speech(note: str) -> str:
    text = note or ""
    match = re.search(r"Part of Speech:\s*([A-Za-z]+)", text)
    if match:
        return match.group(1)
    match = re.search(r"词性：([A-Za-z]+)", text)
    return match.group(1) if match else ""


def _should_hide_vocab_section(article: Article, key_phrases: list[PhraseItem]) -> bool:
    source = (getattr(article, "source", "") or "").lower()
    if "voice of america" not in source and not source.startswith("voa"):
        return False
    if not key_phrases:
        return False
    return all(_is_voa_glossary_item(item) for item in key_phrases)


def _split_phrase_note_lines(raw: str) -> list[str]:
    text = (raw or "").strip()
    if not text:
        return []
    explicit_lines = [line.strip() for line in text.splitlines() if line.strip()]
    if len(explicit_lines) > 1:
        return explicit_lines

    normalized = text.replace(":", "：")
    labels = ["词性：", "说明：", "常见搭配：", "是否推荐重点背："]
    if not any(label in normalized for label in labels):
        return [text]

    pattern = re.compile(r"(词性：|说明：|常见搭配：|是否推荐重点背：)")
    parts = pattern.split(normalized)
    merged: list[str] = []
    pending_label = ""
    for part in parts:
        chunk = part.strip()
        if not chunk:
            continue
        if pattern.fullmatch(chunk):
            pending_label = chunk
            continue
        if pending_label:
            merged.append(f"{pending_label}{chunk}")
            pending_label = ""
        else:
            merged.append(chunk)
    return merged or [text]


def _looks_like_bullet_line(text: str) -> bool:
    stripped = (text or "").strip()
    return stripped.startswith(("•", "·", "-", "*"))


def _resolve_preview_paragraph(article: dict, sentence: str, fallback_paragraph: str) -> str:
    sentence = (sentence or "").strip()
    fallback_paragraph = (fallback_paragraph or "").strip()
    paragraphs = article.get("paragraphs", []) or []
    if sentence:
        for paragraph in paragraphs:
            if sentence in paragraph:
                return paragraph
        normalized_sentence, _ = _normalize_for_matching(sentence)
        best_match = ""
        best_score = -1
        max_window = min(3, max(1, len(paragraphs)))
        for start in range(len(paragraphs)):
            for width in range(1, max_window + 1):
                chunk = paragraphs[start : start + width]
                if not chunk:
                    continue
                candidate = " ".join(piece.strip() for piece in chunk if piece.strip()).strip()
                if not candidate:
                    continue
                normalized_candidate, _ = _normalize_for_matching(candidate)
                if normalized_sentence and normalized_sentence in normalized_candidate:
                    return candidate
                score = _overlap_score(normalized_candidate, normalized_sentence)
                if score > best_score:
                    best_score = score
                    best_match = candidate
        if best_match:
            return best_match
    return fallback_paragraph or sentence


def _build_highlighted_html(paragraph: str, sentence: str, *, before: str, after: str) -> str:
    safe_paragraph = html.escape(paragraph or "")
    sentence = (sentence or "").strip()
    paragraph = paragraph or ""
    if not sentence or not paragraph:
        return safe_paragraph

    raw_start = paragraph.find(sentence)
    raw_end = raw_start + len(sentence) if raw_start != -1 else -1
    if raw_start == -1:
        normalized_paragraph, paragraph_map = _normalize_for_matching(paragraph)
        normalized_sentence, _ = _normalize_for_matching(sentence)
        normalized_start = normalized_paragraph.find(normalized_sentence) if normalized_sentence else -1
        if normalized_start != -1:
            normalized_end = normalized_start + len(normalized_sentence) - 1
            raw_start = paragraph_map[normalized_start]
            raw_end = paragraph_map[normalized_end] + 1

    if raw_start == -1 or raw_end <= raw_start:
        return safe_paragraph

    return (
        html.escape(paragraph[:raw_start])
        + before
        + html.escape(paragraph[raw_start:raw_end])
        + after
        + html.escape(paragraph[raw_end:])
    )


def _normalize_for_matching(text: str) -> tuple[str, list[int]]:
    normalized_chars: list[str] = []
    source_map: list[int] = []
    last_was_space = False
    replacements = {
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2026": "...",
        "\xa0": " ",
    }
    for index, char in enumerate(text or ""):
        replacement = replacements.get(char, char)
        replacement = replacement.lower()
        if char.isspace() or replacement.isspace():
            if not last_was_space and normalized_chars:
                normalized_chars.append(" ")
                source_map.append(index)
            last_was_space = True
            continue
        last_was_space = False
        for piece in replacement:
            normalized_chars.append(piece)
            source_map.append(index)
    normalized = "".join(normalized_chars).strip()
    if not normalized:
        return "", []
    start_offset = next((idx for idx, char in enumerate(normalized_chars) if char != " "), 0)
    end_offset = len(normalized_chars) - next((idx for idx, char in enumerate(reversed(normalized_chars)) if char != " "), 0)
    return normalized, source_map[start_offset:end_offset]


def _overlap_score(candidate: str, sentence: str) -> int:
    if not candidate or not sentence:
        return -1
    candidate_tokens = {token for token in re.split(r"[^a-z0-9']+", candidate) if len(token) >= 3}
    sentence_tokens = {token for token in re.split(r"[^a-z0-9']+", sentence) if len(token) >= 3}
    if not candidate_tokens or not sentence_tokens:
        return -1
    return len(candidate_tokens & sentence_tokens)
