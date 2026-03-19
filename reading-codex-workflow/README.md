# Reading Codex Workflow

This project turns an article link into:

- cleaned article metadata and body text
- 1 to 3 selected long sentences
- a mobile-friendly long-sentence breakdown
- a WeChat-ready HTML article
- a generated cover image
- an optional WeChat draft-box publish action

## What It Does

1. `article-fetch`
   - fetches the page
   - extracts title, source, date, image, and body paragraphs
2. `sentence-select`
   - scores and ranks high-value long sentence candidates
   - defaults to analyzing rank 1
   - can analyze the ranks you specify, such as 1 and 3
   - uses OpenAI if `OPENAI_API_KEY` is available
   - falls back to heuristics if no API key is configured
3. `sentence-breakdown`
   - generates the layered Chinese teaching note
   - includes required writing tips
4. WeChat rendering
   - creates a cover SVG
   - renders a styled HTML article for WeChat
5. WeChat draft publishing
   - uploads the cover
   - submits the article into the WeChat draft box

## Quick Start

```bash
cd /Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow
cp .env.example .env
python3 -m scripts.workflow "https://example.com/article"
```

If you want better sentence selection and breakdown quality, set `OPENAI_API_KEY` first.
The workflow now requires a real article main image; if the page has no usable lead image, the run will fail instead of generating a fake fallback cover.

## Sentence Ranking

By default, the workflow:

- creates a ranked candidate list
- saves it into `selected_sentences.json`
- analyzes rank 1 only

To analyze multiple top-ranked sentences:

```bash
python3 -m scripts.workflow "https://example.com/article" --analyze-top 3
```

To manually choose specific ranked sentences:

```bash
python3 -m scripts.workflow "https://example.com/article" --select-ranks 1,3
```

## Publish To WeChat Draft Box

Set:

- `WECHAT_APP_ID`
- `WECHAT_APP_SECRET`

Then run:

```bash
cd /Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow
set -a && source .env && set +a
python3 -m scripts.workflow "https://example.com/article" --publish-wechat
```

## Outputs

Each run creates a folder under `outputs/` with:

- `article.json`
- `selected_sentences.json`
- `breakdown.json`
- `breakdown.md`
- `wechat_article.html`
- `cover.png`
- `wechat_publish.json` when draft publishing succeeds

## Notes

- The fetcher uses lightweight HTML parsing and works best on standard news/commentary pages.
- The run requires a real lead image from the source page because the WeChat draft flow depends on an uploadable cover.
- WeChat API publishing requires valid official account credentials.
- The OpenAI path gives much better breakdown quality than the heuristic fallback.
