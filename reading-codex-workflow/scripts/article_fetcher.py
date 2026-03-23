from __future__ import annotations

import json
import re
from html import unescape
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

from .models import Article


USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0 Safari/537.36"
)
GUARDIAN_API_TEMPLATE = (
    "https://content.guardianapis.com/{path}"
    "?api-key=test&show-fields=headline,body,thumbnail,publication,byline,main"
)


class _ArticleHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_title = False
        self.current_tag_stack: list[str] = []
        self.capture_paragraph = False
        self.current_paragraph: list[str] = []
        self.paragraphs: list[str] = []
        self.title = ""
        self.meta: dict[str, str] = {}
        self.scripts: list[str] = []
        self.capture_script = False
        self.current_script: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_dict = {key: value or "" for key, value in attrs}
        self.current_tag_stack.append(tag)
        if tag == "title":
            self.in_title = True
        if tag == "meta":
            key = attrs_dict.get("property") or attrs_dict.get("name")
            if key and attrs_dict.get("content"):
                self.meta[key.lower()] = attrs_dict["content"].strip()
        if tag == "p":
            self.capture_paragraph = True
            self.current_paragraph = []
        if tag == "script" and attrs_dict.get("type", "").lower() == "application/ld+json":
            self.capture_script = True
            self.current_script = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
        if tag == "p" and self.capture_paragraph:
            text = _normalize_whitespace("".join(self.current_paragraph))
            if _is_good_paragraph(text):
                self.paragraphs.append(text)
            self.capture_paragraph = False
            self.current_paragraph = []
        if tag == "script" and self.capture_script:
            content = "".join(self.current_script).strip()
            if content:
                self.scripts.append(content)
            self.capture_script = False
            self.current_script = []
        if self.current_tag_stack:
            self.current_tag_stack.pop()

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title += data
        if self.capture_paragraph:
            self.current_paragraph.append(data)
        if self.capture_script:
            self.current_script.append(data)


def _normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", unescape(text)).strip()


def _is_good_paragraph(text: str) -> bool:
    if len(text) < 40:
        return False
    lower = text.lower()
    bad_fragments = (
        "subscribe",
        "sign up",
        "read more",
        "all rights reserved",
        "advertisement",
        "cookie",
        "privacy policy",
        "live blog",
        "breaking news email",
        "daily news podcast",
    )
    return not any(fragment in lower for fragment in bad_fragments)


def _extract_ld_json_meta(scripts: list[str]) -> dict[str, str]:
    meta: dict[str, str] = {}
    for script in scripts:
        try:
            payload = json.loads(script)
        except json.JSONDecodeError:
            continue
        for node in _iter_json_nodes(payload):
            if not isinstance(node, dict):
                continue
            node_type = node.get("@type")
            if isinstance(node_type, list):
                node_type = ",".join(node_type)
            if node_type and any(key in str(node_type) for key in ("NewsArticle", "Article", "Report")):
                headline = node.get("headline") or node.get("name")
                date_published = node.get("datePublished") or node.get("dateCreated")
                publisher = ""
                if isinstance(node.get("publisher"), dict):
                    publisher = node["publisher"].get("name", "")
                image = ""
                raw_image = node.get("image")
                if isinstance(raw_image, str):
                    image = raw_image
                elif isinstance(raw_image, list) and raw_image:
                    image = raw_image[0]
                elif isinstance(raw_image, dict):
                    image = raw_image.get("url", "")
                if headline and not meta.get("headline"):
                    meta["headline"] = str(headline).strip()
                if date_published and not meta.get("datePublished"):
                    meta["datePublished"] = str(date_published).strip()
                if publisher and not meta.get("publisher"):
                    meta["publisher"] = publisher.strip()
                if image and not meta.get("image"):
                    meta["image"] = image.strip()
    return meta


def _iter_json_nodes(payload: object):
    if isinstance(payload, dict):
        yield payload
        for value in payload.values():
            yield from _iter_json_nodes(value)
    elif isinstance(payload, list):
        for item in payload:
            yield from _iter_json_nodes(item)


def fetch_article(url: str, timeout: int = 20) -> Article:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(request, timeout=timeout) as response:
            html = response.read().decode("utf-8", errors="ignore")
    except Exception:
        guardian_article = _fetch_guardian_article(url, timeout=timeout)
        if guardian_article is not None:
            return guardian_article
        raise

    parser = _ArticleHTMLParser()
    parser.feed(html)

    ld_meta = _extract_ld_json_meta(parser.scripts)
    title = (
        ld_meta.get("headline")
        or parser.meta.get("og:title")
        or parser.meta.get("twitter:title")
        or _normalize_whitespace(parser.title)
        or "Unknown"
    )
    source = (
        ld_meta.get("publisher")
        or parser.meta.get("og:site_name")
        or parser.meta.get("application-name")
        or "Unknown"
    )
    date = (
        ld_meta.get("datePublished")
        or parser.meta.get("article:published_time")
        or parser.meta.get("publish-date")
        or parser.meta.get("date")
        or "Unknown"
    )
    image_url = (
        ld_meta.get("image")
        or parser.meta.get("og:image")
        or parser.meta.get("twitter:image")
        or ""
    )
    if image_url:
        image_url = urljoin(url, image_url)

    paragraphs = _clean_paragraphs(url, source, parser.paragraphs)
    body = "\n\n".join(paragraphs).strip()
    if not body:
        raise ValueError("Could not extract article body paragraphs from the page.")

    return Article(
        url=url,
        title=title,
        source=source,
        date=date,
        body=body,
        paragraphs=paragraphs,
        image_url=image_url,
    )


def _fetch_guardian_article(url: str, timeout: int) -> Article | None:
    parsed = urlparse(url)
    if "theguardian.com" not in parsed.netloc:
        return None

    api_path = parsed.path.lstrip("/")
    if not api_path:
        return None

    request = Request(
        GUARDIAN_API_TEMPLATE.format(path=api_path),
        headers={"User-Agent": USER_AGENT},
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except Exception:
        return None

    content = payload.get("response", {}).get("content", {})
    fields = content.get("fields", {})
    body_html = fields.get("body", "")
    paragraphs = _extract_paragraphs_from_html(body_html)
    body = "\n\n".join(paragraphs).strip()
    if not body:
        return None

    image_url = fields.get("thumbnail", "").strip() or _extract_image_from_html(fields.get("main", ""))
    return Article(
        url=content.get("webUrl", url),
        title=(fields.get("headline") or content.get("webTitle") or "Unknown").strip(),
        source=(fields.get("publication") or "The Guardian").strip(),
        date=(content.get("webPublicationDate") or "Unknown").strip(),
        body=body,
        paragraphs=paragraphs,
        image_url=image_url,
    )


def download_binary(url: str, timeout: int = 30) -> bytes:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=timeout) as response:
        return response.read()


def _dedupe_paragraphs(paragraphs: list[str]) -> list[str]:
    seen: set[str] = set()
    cleaned: list[str] = []
    for paragraph in paragraphs:
        normalized = paragraph.strip()
        if not normalized:
            continue
        key = normalized.lower()
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(normalized)
    return cleaned


def _clean_paragraphs(url: str, source: str, paragraphs: list[str]) -> list[str]:
    cleaned = _dedupe_paragraphs(paragraphs)
    if _is_voa_learning_english(url, source):
        cleaned = _trim_voa_learning_english_noise(cleaned)
    return cleaned


def _is_voa_learning_english(url: str, source: str) -> bool:
    parsed = urlparse(url)
    host = parsed.netloc.lower()
    source_lower = source.lower()
    return "learningenglish.voanews.com" in host or "voice of america" in source_lower or "voa" in source_lower


def _trim_voa_learning_english_noise(paragraphs: list[str]) -> list[str]:
    trimmed: list[str] = []
    for paragraph in paragraphs:
        normalized = paragraph.strip()
        if not normalized:
            continue
        if re.fullmatch(r"_+", normalized):
            break
        if normalized.lower().startswith("we want to hear from you."):
            break
        if _looks_like_voa_glossary_entry(normalized):
            break
        trimmed.append(normalized)
    return trimmed


def _looks_like_voa_glossary_entry(text: str) -> bool:
    return bool(re.match(r"^[a-z][a-z\s'-]*\s+[–-][a-z.]+\s+", text))


def _extract_paragraphs_from_html(html: str) -> list[str]:
    if not html.strip():
        return []
    parser = _ArticleHTMLParser()
    parser.feed(f"<html><body>{html}</body></html>")
    return _dedupe_paragraphs(parser.paragraphs)


def _extract_image_from_html(html: str) -> str:
    match = re.search(r'<img[^>]+src="([^"]+)"', html)
    if not match:
        return ""
    return match.group(1).strip()
