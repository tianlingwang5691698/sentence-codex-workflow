from __future__ import annotations

import json
import os
import re
from textwrap import shorten
from urllib.request import Request, urlopen

from .models import ModifierItem, PhraseItem, SelectedSentence, SentenceBreakdown


OPENAI_ENDPOINT = "https://api.openai.com/v1/responses"


WECHAT_FINAL_STYLE_PROMPT = """
You are generating content for a real WeChat Official Account mobile article draft.

This is not a generic webpage and not a design mockup. Write content for the final reading experience inside the WeChat mobile app.

Core goals:
- mobile-first
- calm, rational, teaching-oriented
- clean, light, stable
- easy to read for a long time on a phone
- prioritize WeChat compatibility and real reading feel over fancy presentation

Content constraints:
- the Chinese publish title is filled manually by the editor, so do not generate or repeat a Chinese article title inside the body
- keep the original English article title only once where needed
- do not repeat WeChat system metadata such as account name or publish time
- do not output any original-link block, external-link prompt, ad-like language, or unrelated note
- keep explanations concise, practical, and suitable for a public WeChat post

English typography constraints:
- preserve the original English sentence exactly
- keep English concise and natural for left-aligned mobile reading
- do not rewrite the English into stretched, slogan-like, or decorative wording

Vocabulary card constraints:
- each phrase item should be useful for study, not random fragments
- prioritize stable collocations, high-frequency news expressions, and teachable chunks
- for each phrase item, provide separate fields for meaning, note, common collocation if available, and whether it is worth memorizing if you can judge that reliably
- if a field is not needed, return an empty string rather than inventing content
""".strip()


def split_sentences(text: str) -> list[str]:
    paragraphs = [re.sub(r"\s+", " ", chunk).strip() for chunk in text.split("\n\n")]
    paragraphs = [chunk for chunk in paragraphs if chunk]
    if not paragraphs:
        return []

    sentences: list[str] = []
    for paragraph in paragraphs:
        sentences.extend(_split_paragraph_into_sentences(paragraph))
    return [item for item in sentences if len(item) > 30 and _looks_like_single_sentence(item)]


def _split_paragraph_into_sentences(paragraph: str) -> list[str]:
    normalized = re.sub(r'([.!?]["”’\')\]]*)\s+(?=[A-Z0-9"“(])', r"\1\n", paragraph)
    parts = normalized.splitlines()
    merged: list[str] = []
    for part in parts:
        candidate = part.strip()
        if not candidate:
            continue
        if merged and _should_attach_to_previous(merged[-1], candidate):
            merged[-1] = f"{merged[-1]} {candidate}".strip()
        else:
            merged.append(candidate)
    return merged


def _should_attach_to_previous(previous: str, current: str) -> bool:
    del previous
    del current
    return False


def _looks_like_single_sentence(text: str) -> bool:
    masked = re.sub(r"\([^)]*[.!?][^)]*\)", "", text)
    boundary_hits = re.findall(r'[.!?]["”’\')\]]+\s+[A-Z0-9"“(]|[.!?]\s+[A-Z0-9"“(]', masked)
    if len(boundary_hits) > 1:
        return False
    if re.search(r'[.!?]["”’\')\]]+\s+[A-Z0-9"“(].+[.!?]["”’\')\]]+\s+[A-Z0-9"“(]', masked):
        return False
    return True


def select_sentences(body: str, max_count: int = 3) -> list[SelectedSentence]:
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        try:
            return _select_sentences_with_openai(api_key, body, max_count=max_count)
        except Exception:
            pass
    return _select_sentences_heuristic(body, max_count=max_count)


def create_breakdown(title: str, source: str, paragraph: str, sentence: str) -> SentenceBreakdown:
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        try:
            return _breakdown_with_openai(api_key, title, source, paragraph, sentence)
        except Exception:
            pass
    return _heuristic_breakdown(title, source, paragraph, sentence)


def _select_sentences_heuristic(body: str, max_count: int) -> list[SelectedSentence]:
    candidates = split_sentences(body)
    scored: list[tuple[float, str, list[str]]] = []
    for sentence in candidates:
        score, tags = _score_sentence(sentence)
        if len(sentence.split()) < 12:
            score -= 3
        scored.append((score, sentence, tags))
    scored.sort(reverse=True, key=lambda item: item[0])
    selections: list[SelectedSentence] = []
    seen: set[str] = set()
    for rank, (score, sentence, tags) in enumerate(scored, start=1):
        if sentence in seen:
            continue
        seen.add(sentence)
        reason = _heuristic_reason(sentence, tags)
        selections.append(
            SelectedSentence(
                sentence=sentence,
                reason=reason,
                score=round(score, 2),
                rank=rank,
                tags=tags,
            )
        )
        if len(selections) >= max_count:
            break
    return selections


def _heuristic_reason(sentence: str, tags: list[str]) -> str:
    reasons: list[str] = []
    if "," in sentence:
        reasons.append("包含多层修饰信息，适合训练先抓主干再补细节")
    if any(tag in tags for tag in ("从句", "定语从句", "名词性从句")):
        reasons.append("含有从句结构，教学价值高")
    if "介词短语堆叠" in tags:
        reasons.append("介词短语较丰富，适合练信息层级")
    if "写作可迁移" in tags:
        reasons.append("句式有明显写作迁移价值")
    if not reasons:
        reasons.append("信息密度高，适合做长难句拆解")
    return "；".join(reasons[:2])


def _select_sentences_with_openai(api_key: str, body: str, max_count: int) -> list[SelectedSentence]:
    prompt = f"""
Select {max_count} or fewer high-value long sentences from the article text below.

Selection priorities:
- subordinate clauses
- participial structures
- prepositional phrase stacking
- appositives
- inversion
- dense information with clear logic

    Return strict JSON:
{{
  "items": [
    {{"sentence": "...", "reason": "...", "score": 8.7, "tags": ["从句", "介词短语堆叠"]}}
  ]
}}

Keep reasons in Chinese, short and practical.
Keep sentences exactly as written.

Article:
{body[:12000]}
""".strip()
    payload = {
        "model": os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        "input": prompt,
    }
    response = _post_json(api_key, payload)
    text = _extract_output_text(response)
    data = json.loads(_extract_json_block(text))
    items = data.get("items", [])
    selections = []
    for rank, item in enumerate(items[:max_count], start=1):
        if not item.get("sentence"):
            continue
        selections.append(
            SelectedSentence(
                sentence=item["sentence"].strip(),
                reason=item["reason"].strip(),
                score=float(item.get("score", 0.0)),
                rank=rank,
                tags=[str(tag).strip() for tag in item.get("tags", []) if str(tag).strip()],
            )
        )
    return selections or _select_sentences_heuristic(body, max_count=max_count)


def _breakdown_with_openai(
    api_key: str,
    title: str,
    source: str,
    paragraph: str,
    sentence: str,
) -> SentenceBreakdown:
    prompt = f"""
{WECHAT_FINAL_STYLE_PROMPT}

You are generating a Chinese long-sentence teaching note for this project.
Follow the exact structure and keep the content ready for the final WeChat article body.

Return strict JSON:
{{
  "context": "...",
  "main_structure": "...",
  "modifiers": [
    {{"label": "...", "text": "...", "target": "...", "note": "..."}}
  ],
  "grammar_analysis": "...",
  "understanding_steps": ["...", "..."],
  "natural_translation": "...",
  "phrases": [
    {{
      "phrase": "...",
      "meaning": "...",
      "note": "...",
      "collocation": "...",
      "recommend_memorize": "..."
    }}
  ],
  "writing_tips": ["...", "..."]
}}

Requirements:
- Chinese explanation, concise but useful
- keep a clear teaching tone, not academic jargon and not marketing language
- explain only what helps a phone reader understand and absorb the sentence quickly
- context should explain why this sentence matters in the paragraph, in 1 to 2 Chinese sentences
- main_structure should be the stripped-down backbone of the sentence, readable on mobile
- modifiers should focus on the truly important layers; usually 2 to 4 items are enough
- understanding_steps should be clear, sequential, and practical for Chinese learners
- natural_translation should read like natural Chinese suitable for a WeChat article
- phrases should be 3 to 6 strong vocabulary items, not broken word scraps
- writing tips are required and should be concrete, transferable, and concise
- do not invent facts beyond the sentence and paragraph
- if the article paragraph itself contains extra noise, ignore the noise and keep only useful teaching content

Article title: {title}
Source: {source}
Paragraph: {paragraph}
Sentence: {sentence}
""".strip()
    payload = {
        "model": os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        "input": prompt,
    }
    response = _post_json(api_key, payload)
    text = _extract_output_text(response)
    data = json.loads(_extract_json_block(text))
    return SentenceBreakdown(
        title=title,
        source=source,
        paragraph=paragraph,
        context=data.get("context", ""),
        sentence=sentence,
        main_structure=data.get("main_structure", ""),
        modifiers=[
            ModifierItem(
                label=item.get("label", ""),
                text=item.get("text", ""),
                target=item.get("target", ""),
                note=item.get("note", ""),
            )
            for item in data.get("modifiers", [])
        ],
        grammar_analysis=data.get("grammar_analysis", ""),
        understanding_steps=[step.strip() for step in data.get("understanding_steps", []) if step.strip()],
        natural_translation=data.get("natural_translation", ""),
        phrases=[
            PhraseItem(
                phrase=item.get("phrase", ""),
                meaning=item.get("meaning", ""),
                note=item.get("note", ""),
                collocation=item.get("collocation", ""),
                recommend_memorize=item.get("recommend_memorize", ""),
            )
            for item in data.get("phrases", [])
        ],
        writing_tips=[tip.strip() for tip in data.get("writing_tips", []) if tip.strip()],
        generator=f"openai:{payload['model']}",
    )


def _heuristic_breakdown(title: str, source: str, paragraph: str, sentence: str) -> SentenceBreakdown:
    main_structure = _rough_main_structure(sentence)
    modifiers = _guess_modifiers(sentence)
    phrases = _guess_phrases(sentence)
    understanding_steps = [
        f"先抓主干：{shorten(main_structure, width=90, placeholder='...')}",
        "再补句中介词短语或插入成分，确认背景、地点、对象等信息。",
        "最后处理从句或比较结构，把附加信息接回主干。",
    ]
    return SentenceBreakdown(
        title=title,
        source=source,
        paragraph=paragraph,
        context="这句话在段落中承担核心信息交代作用，适合先抓主线再补细节。",
        sentence=sentence,
        main_structure=main_structure,
        modifiers=modifiers,
        grammar_analysis="这句话信息密度较高，阅读时建议先定位主语和谓语，再逐层处理插入的介词短语、从句或比较信息。",
        understanding_steps=understanding_steps,
        natural_translation="请结合上下文补足自然翻译；当前为启发式模式，建议接入模型后生成更自然的中文译文。",
        phrases=phrases,
        writing_tips=[
            "可以先写主句，再补背景或地点信息，让句子层次更清楚。",
            "可以用介词短语压缩补充信息，增强新闻句的信息密度。",
        ],
        generator="heuristic",
    )


def _rough_main_structure(sentence: str) -> str:
    simplified = re.sub(r",[^,]+,", ", ... ,", sentence)
    head = simplified.split(" that ")[0]
    return head.strip()


def _guess_modifiers(sentence: str) -> list[ModifierItem]:
    items: list[ModifierItem] = []
    clauses = [part.strip() for part in sentence.split(",") if part.strip()]
    for index, chunk in enumerate(clauses[1:4], start=1):
        label = "修饰成分"
        lower = chunk.lower()
        if lower.startswith(("with ", "amid ", "in ", "at ", "on ", "by ")):
            label = "介词短语"
        elif lower.startswith(("which ", "that ", "who ", "where ", "when ")):
            label = "从句"
        elif lower.endswith("ed") or lower.endswith("ing"):
            label = "非谓语结构"
        items.append(
            ModifierItem(
                label=label,
                text=chunk,
                target="主干或前面名词",
                note="补充背景、限定范围或增加说明信息。",
            )
        )
    return items


def _guess_phrases(sentence: str) -> list[PhraseItem]:
    words = re.findall(r"[A-Za-z][A-Za-z'-]+", sentence)
    phrases: list[PhraseItem] = []
    for index in range(0, min(len(words), 8), 2):
        phrase = " ".join(words[index:index + 2]).strip()
        if len(phrase.split()) < 2:
            continue
        phrases.append(
            PhraseItem(
                phrase=phrase,
                meaning="待结合上下文补充",
                note="启发式模式下自动提取，建议后续用模型润色。",
                collocation="",
                recommend_memorize="",
            )
        )
    return phrases[:6]


def _score_sentence(sentence: str) -> tuple[float, list[str]]:
    lower = sentence.lower()
    tags: list[str] = []
    score = len(sentence.split()) / 4
    comma_count = sentence.count(",")
    if comma_count:
        score += comma_count * 1.2
        tags.append("信息密度高")
    clause_tokens = {
        " that ": "名词性从句",
        " which ": "定语从句",
        " who ": "定语从句",
        " while ": "从句",
        " although ": "从句",
        " because ": "从句",
        " when ": "从句",
        " if ": "从句",
    }
    for token, label in clause_tokens.items():
        if token in f" {lower} ":
            score += 1.8
            if label not in tags:
                tags.append(label)
    prep_hits = sum(lower.count(token) for token in (" with ", " amid ", " in ", " at ", " on ", " by ", " under "))
    if prep_hits >= 2:
        score += prep_hits * 0.8
        tags.append("介词短语堆叠")
    if any(token in f" {lower} " for token in (" more than ", " less than ", " rather than ", " than ")):
        score += 1.2
        tags.append("比较结构")
    if re.search(r"\b\w+ed\b", sentence) or re.search(r"\b\w+ing\b", sentence):
        score += 0.8
        tags.append("非谓语")
    if comma_count >= 2 or any(tag in tags for tag in ("定语从句", "名词性从句", "比较结构")):
        score += 1.2
        tags.append("写作可迁移")
    deduped_tags: list[str] = []
    for tag in tags:
        if tag not in deduped_tags:
            deduped_tags.append(tag)
    return score, deduped_tags


def _post_json(api_key: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    request = Request(
        OPENAI_ENDPOINT,
        data=data,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urlopen(request, timeout=60) as response:
        return json.loads(response.read().decode("utf-8"))


def _extract_output_text(response: dict) -> str:
    if isinstance(response.get("output_text"), str):
        return response["output_text"]
    output = response.get("output", [])
    texts: list[str] = []
    for item in output:
        for content in item.get("content", []):
            if content.get("type") in {"output_text", "text"} and content.get("text"):
                texts.append(content["text"])
    if not texts:
        raise ValueError("No output text found in response payload.")
    return "\n".join(texts)


def _extract_json_block(text: str) -> str:
    text = text.strip()
    if text.startswith("{"):
        return text
    match = re.search(r"\{.*\}", text, flags=re.S)
    if not match:
        raise ValueError("No JSON object found in model output.")
    return match.group(0)
