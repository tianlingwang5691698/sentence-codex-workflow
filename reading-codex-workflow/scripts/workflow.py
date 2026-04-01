from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

from .analysis_engine import create_breakdown, select_sentences
from .article_fetcher import download_binary, fetch_article
from .models import WorkflowPaths
from .render_wechat import (
    render_breakdowns_html,
    render_breakdowns_markdown,
    render_sentence_review_html,
    write_json,
)
from .wechat_api import WeChatClient


THEME_PRESET_BY_ID = {
    "sage": "Sage Reading",
    "editorial": "Editorial Feature",
    "graphite": "Graphite Brief",
}


def slugify(text: str) -> str:
    value = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return value[:60] or datetime.now().strftime("%Y%m%d-%H%M%S")


def build_paths(root: Path, title: str, image_url: str) -> WorkflowPaths:
    outputs_root = root / "outputs"
    _clear_previous_outputs(outputs_root)
    run_dir = outputs_root / f"{datetime.now():%Y%m%d-%H%M%S}-{slugify(title)}"
    run_dir.mkdir(parents=True, exist_ok=True)
    return WorkflowPaths(
        root=root,
        run_dir=run_dir,
        article_json=run_dir / "article.json",
        selected_json=run_dir / "selected_sentences.json",
        review_html=run_dir / "sentence_review.html",
        breakdown_json=run_dir / "breakdown.json",
        breakdown_md=run_dir / "breakdown.md",
        wechat_html=run_dir / "wechat_article.html",
        cover_image=run_dir / f"cover{_guess_cover_extension(image_url)}",
    )


def run(
    url: str,
    root: Path,
    publish_wechat: bool,
    author: str,
    *,
    candidate_count: int,
    analyze_top: int,
    select_ranks: str,
) -> WorkflowPaths:
    _load_env_file(root / ".env")
    article = fetch_article(url)
    recommendation = _recommend_layout_theme(article)
    article.theme_id = recommendation["theme_id"]
    paths = build_paths(root, article.title, article.image_url)
    _write_cover_asset(article.title, article.source, article.image_url, paths.cover_image)
    article_payload = article.to_dict()
    article_payload["theme_id"] = recommendation["theme_id"]
    article_payload["recommended_preset"] = recommendation["preset_name"]
    article_payload["theme_recommendation"] = {
        "theme_id": recommendation["theme_id"],
        "preset_name": recommendation["preset_name"],
        "reason": recommendation["reason"],
    }
    article_payload["saved_cover_path"] = str(paths.cover_image)
    article_payload["output_dir"] = str(paths.run_dir)
    write_json(paths.article_json, article_payload)

    selected = select_sentences(article.body, max_count=candidate_count)
    write_json(paths.selected_json, {"items": [item.to_dict() for item in selected]})
    paths.review_html.write_text(
        render_sentence_review_html(article, selected, paths.cover_image, paths.run_dir),
        encoding="utf-8",
    )
    if not selected:
        raise ValueError("No teaching-worthy sentences were selected.")

    chosen = _choose_sentences(selected, analyze_top=analyze_top, select_ranks=select_ranks)
    if not chosen:
        raise ValueError("No ranked sentences were chosen for breakdown.")

    breakdowns = []
    for item in chosen:
        paragraph = next((paragraph for paragraph in article.paragraphs if item.sentence in paragraph), article.paragraphs[0])
        breakdowns.append(create_breakdown(article.title, article.source, paragraph, item.sentence))
    write_json(
        paths.breakdown_json,
        {
            "selected_ranks": [item.rank for item in chosen],
            "items": [item.to_dict() for item in breakdowns],
        },
    )
    paths.breakdown_md.write_text(render_breakdowns_markdown(breakdowns), encoding="utf-8")
    paths.wechat_html.write_text(
        render_breakdowns_html(
            breakdowns,
            article_title=article.title,
            article_source=article.source,
            article_date=article.date,
            cover_src=paths.cover_image.name,
        ),
        encoding="utf-8",
    )

    if publish_wechat:
        draft_id = publish_to_wechat(
            article_title=article.title,
            article_url=article.url,
            cover_path=paths.cover_image,
            html_path=paths.wechat_html,
            markdown_path=paths.breakdown_md,
            author=author,
        )
        (paths.run_dir / "wechat_publish.json").write_text(
            json.dumps({"draft_media_id": draft_id}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    return paths


def publish_to_wechat(
    *,
    article_title: str,
    article_url: str,
    cover_path: Path,
    html_path: Path,
    markdown_path: Path,
    author: str,
) -> str:
    client = WeChatClient.from_env()
    token = client.get_access_token()
    thumb_media_id = client.upload_cover_material(token, cover_path)
    digest = markdown_path.read_text(encoding="utf-8").splitlines()[0][:120]
    content_html = html_path.read_text(encoding="utf-8")
    publish_title = _truncate_wechat_title(f"外刊每日一句 | {article_title}")
    return client.add_draft(
        token,
        title=publish_title,
        author=author,
        digest=digest,
        content_html=content_html,
        thumb_media_id=thumb_media_id,
        content_source_url="",
    )


def _load_env_file(path: Path) -> None:
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if key and key not in os.environ:
            os.environ[key] = value


def _write_cover_asset(title: str, source: str, image_url: str, output_path: Path) -> None:
    del title
    del source
    if not image_url:
        raise ValueError("Main article image is required, but no image URL was found on the page.")
    if image_url:
        try:
            binary = download_binary(image_url)
            if binary:
                output_path.write_bytes(binary)
                return
        except Exception as exc:
            raise ValueError(f"Failed to download main article image: {exc}") from exc
    raise ValueError("Main article image is required, but image download returned empty content.")


def _guess_cover_extension(image_url: str) -> str:
    path = urlparse(image_url).path.lower()
    for extension in (".jpg", ".jpeg", ".png", ".webp"):
        if path.endswith(extension):
            return extension
    return ".jpg"


def _truncate_wechat_title(title: str, max_bytes: int = 64) -> str:
    encoded = title.encode("utf-8")
    if len(encoded) <= max_bytes:
        return title
    suffix = "..."
    suffix_bytes = suffix.encode("utf-8")
    buffer = bytearray()
    for char in title:
        chunk = char.encode("utf-8")
        if len(buffer) + len(chunk) + len(suffix_bytes) > max_bytes:
            break
        buffer.extend(chunk)
    return buffer.decode("utf-8", errors="ignore") + suffix


def _clear_previous_outputs(outputs_root: Path) -> None:
    outputs_root.mkdir(parents=True, exist_ok=True)
    for child in outputs_root.iterdir():
        if child.name == ".gitkeep":
            continue
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()


def _choose_sentences(
    ranked_items: list,
    *,
    analyze_top: int,
    select_ranks: str,
) -> list:
    if select_ranks.strip():
        wanted = []
        for chunk in select_ranks.split(","):
            chunk = chunk.strip()
            if not chunk:
                continue
            wanted.append(int(chunk))
        return [item for item in ranked_items if item.rank in wanted]
    return ranked_items[: max(1, analyze_top)]


def _is_voa_source(source: str) -> bool:
    lowered = (source or "").lower()
    return "voice of america" in lowered or "voa" in lowered


def _recommend_layout_theme(article) -> dict[str, str]:
    source = (article.source or "").lower()
    title = (article.title or "").lower()
    body = (article.body or "").lower()
    text = "\n".join([title, body[:4000]])
    paragraph_count = len(getattr(article, "paragraphs", []) or [])

    if _is_voa_source(article.source) or "learning english" in source:
        theme_id = "sage"
        reason = "文章来源更偏英语阅读整理，默认用更稳妥、完整的阅读稿风格。"
    elif any(token in text for token in [
        "meta", "tiktok", "google", "ai", "openai", "technology", "tech", "investigation",
        "regulation", "ban", "policy", "compliance", "science", "social media",
    ]):
        theme_id = "graphite"
        reason = "文章偏科技 / 政策 / 信息密集型新闻，默认用更紧凑的简报风格。"
    elif any(token in text for token in [
        "feature", "interview", "profile", "magazine", "culture", "opinion", "essay", "weekend",
    ]) or paragraph_count >= 18:
        theme_id = "editorial"
        reason = "文章更像专题或长文特写，默认用层次更强的 editorial 风格。"
    else:
        theme_id = "sage"
        reason = "文章结构偏常规新闻稿，默认使用最稳妥的阅读版式。"

    return {
        "theme_id": theme_id,
        "preset_name": THEME_PRESET_BY_ID[theme_id],
        "reason": reason,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the reading Codex workflow.")
    parser.add_argument("url", help="Article URL")
    parser.add_argument(
        "--root",
        default=str(Path(__file__).resolve().parents[1]),
        help="Workflow root directory",
    )
    parser.add_argument(
        "--publish-wechat",
        action="store_true",
        help="Publish the generated article into WeChat draft box.",
    )
    parser.add_argument(
        "--candidate-count",
        type=int,
        default=8,
        help="How many ranked sentence candidates to generate before choosing.",
    )
    parser.add_argument(
        "--analyze-top",
        type=int,
        default=1,
        help="Automatically analyze the top N ranked sentences when no manual ranks are provided.",
    )
    parser.add_argument(
        "--select-ranks",
        default="",
        help="Comma-separated ranked sentence numbers to analyze, for example 1,3.",
    )
    parser.add_argument("--author", default="CafeCentral", help="WeChat article author")
    parser.add_argument(
        "--open-review",
        action="store_true",
        help="Open the generated sentence review HTML after the workflow finishes. This is enabled by default.",
    )
    parser.add_argument(
        "--no-open-review",
        action="store_true",
        help="Do not open the generated sentence review HTML after the workflow finishes.",
    )
    args = parser.parse_args()

    root = Path(args.root).resolve()
    paths = run(
        args.url,
        root,
        publish_wechat=args.publish_wechat,
        author=args.author,
        candidate_count=max(3, args.candidate_count),
        analyze_top=max(1, args.analyze_top),
        select_ranks=args.select_ranks,
    )
    print(f"Run directory: {paths.run_dir}")
    print(f"Article: {paths.article_json}")
    print(f"Selected sentences: {paths.selected_json}")
    print(f"Sentence review HTML: {paths.review_html}")
    print(f"Breakdown markdown: {paths.breakdown_md}")
    print(f"WeChat HTML: {paths.wechat_html}")
    print(f"Cover image: {paths.cover_image}")
    if args.open_review or not args.no_open_review:
        _open_file(paths.review_html)


def _open_file(path: Path) -> None:
    try:
        if os.name == "posix":
            subprocess.run(["open", str(path)], check=False)
    except Exception:
        pass


if __name__ == "__main__":
    main()
