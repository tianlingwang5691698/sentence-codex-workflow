from __future__ import annotations

import html
import json
import re
import struct
import zlib
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo

from .models import Article, SelectedSentence, SentenceBreakdown


LOCAL_TZ = ZoneInfo("Asia/Shanghai")


CSS = """
body {
  margin: 0;
  background: #f3f5f8;
  color: #22324d;
  font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Helvetica Neue", Arial, sans-serif;
}
.page {
  max-width: 420px;
  min-height: 100vh;
  margin: 0 auto;
  padding: 22px 16px 18px;
  background: #f8f5ef;
}
.wechat-card {
  padding: 18px 16px 20px;
  border-radius: 20px;
  border: 1px solid #f4eee4;
  background: #ffffff;
}
.meta {
  color: #9b907f;
  font-size: 14px;
  line-height: 1.7;
}
.section-title {
  margin-top: 28px;
  margin-bottom: 8px;
  font-size: 17px;
  font-weight: 700;
  line-height: 1.38;
  color: #17315a;
  letter-spacing: 0;
}
.subsection-title {
  margin: 0 0 10px;
  font-size: 15px;
  line-height: 1.45;
  font-weight: 700;
  color: #1d3c6a;
}
.highlight {
  background: #fff29c;
  box-decoration-break: clone;
  -webkit-box-decoration-break: clone;
  padding: 0 2px;
  line-height: 1.82;
}
.main-structure {
  margin-top: 10px;
  padding: 14px 15px;
  border-left: 3px solid #b7c9e6;
  background: #f7f9fc;
  font-size: 16px;
  line-height: 1.82;
  font-weight: 700;
  color: #1f2f4c;
}
.item {
  margin-top: 14px;
}
.label {
  color: #3c5d88;
  font-weight: 700;
}
.muted {
  color: #60718a;
}
ol, ul {
  margin: 0;
  padding-left: 22px;
}
li {
  margin: 8px 0;
}
p {
  margin: 0 0 18px;
  line-height: 1.9;
  font-size: 15px;
  letter-spacing: 0;
  word-spacing: 0;
  text-align: left;
  color: #22324d;
  word-break: normal;
  overflow-wrap: break-word;
}
a {
  color: #2859c5;
  text-decoration: none;
}
.article-meta {
  margin-top: 0;
  margin-bottom: 18px;
}
.section-box {
  margin-top: 14px;
  padding: 14px 15px;
  border: 1px solid #e7edf4;
  border-radius: 12px;
  background: #fbfcfe;
}
.section-box.emphasis {
  border-color: #d9e4f0;
  background: #f8fbff;
}
.analysis-shell {
  margin-top: 14px;
  padding-top: 2px;
  border-top: 1px solid #e8edf5;
}
.modifier-card {
  margin-top: 12px;
  padding: 12px 14px;
  border: 1px solid #e5ebf3;
  border-radius: 12px;
  background: #fcfdff;
}
.modifier-index {
  margin: 0 0 10px;
  font-size: 15px;
  line-height: 1.45;
  font-weight: 700;
  color: #17315a;
}
.english-block {
  text-align: left;
  letter-spacing: 0;
  word-spacing: 0 !important;
  word-break: normal;
  overflow-wrap: normal !important;
  white-space: normal;
}
.english-title {
  font-size: 19px;
  line-height: 1.48;
  font-weight: 700;
  color: #28364f;
}
.english-paragraph {
  font-size: 15px;
  line-height: 1.9;
  color: #253753;
}
.sentence-focus {
  font-size: 15px;
  line-height: 1.9;
  color: #1b2e4b;
}
.list-panel {
  margin-top: 10px;
  padding: 12px 14px 10px;
  border: 1px solid #e7edf4;
  border-radius: 12px;
  background: #fbfcfe;
}
.summary-box {
  margin-top: 10px;
  padding: 14px 15px;
  border: 1px solid #e4ebe4;
  border-radius: 12px;
  background: #fafcf8;
}
.vocab-title-bar {
  margin-top: 28px;
  margin-bottom: 16px;
  padding: 8px 14px;
  border-left: 3px solid #8fb49a;
  background: #f3f8f4;
  color: #274f35;
  font-size: 15px;
  line-height: 1.2;
  font-weight: 700;
  border-radius: 6px;
}
.phrase-card {
  margin: 0 0 24px;
  padding: 4px;
  border-radius: 22px;
  background: transparent;
}
.phrase-card-inner {
  padding: 22px 16px 14px;
  border: 1px solid #ece5da;
  border-radius: 18px;
  background: #ffffff;
}
.phrase-head {
  margin: 0 0 8px;
  font-size: 15px;
  line-height: 1.7;
  font-weight: 700;
  color: #23422d;
}
.field-row {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid #edf3ee;
}
.field-row:first-of-type {
  margin-top: 0;
  padding-top: 0;
  border-top: none;
}
.field-name {
  margin: 0 0 4px;
  font-size: 13px;
  line-height: 1.45;
  font-weight: 700;
  color: #61816b;
}
.field-value {
  margin: 0;
  font-size: 15px;
  line-height: 1.8;
  color: #24324b;
}
.hero-image {
  width: 100%;
  border-radius: 14px;
  margin: 4px 0 12px;
  display: block;
  border: 1px solid #e6ebf2;
}
.sentence-card {
  margin-top: 18px;
  padding: 18px 16px;
  border-radius: 14px;
  background: #ffffff;
  border: 1px solid #e7edf4;
}
.rank-badge {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 999px;
  background: #eef4fb;
  color: #345c93;
  font-weight: 700;
  font-size: 13px;
}
.score {
  margin-left: 10px;
  color: #7287a5;
  font-size: 13px;
}
.tag-list {
  margin-top: 12px;
}
.tag {
  display: inline-block;
  margin: 0 8px 8px 0;
  padding: 6px 10px;
  border-radius: 999px;
  background: #f4f6f8;
  color: #51657f;
  font-size: 13px;
}
.sentence-text {
  font-size: 19px;
  line-height: 1.86;
}
.tip-box {
  margin-top: 28px;
  padding: 16px 18px;
  border-left: 3px solid #bdd0ea;
  background: #f7f9fc;
  border-radius: 0 12px 12px 0;
}
.action-row {
  margin-top: 16px;
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}
.button {
  appearance: none;
  border: none;
  border-radius: 999px;
  background: #28518d;
  color: #ffffff;
  padding: 10px 16px;
  font-size: 14px;
  font-weight: 700;
  cursor: pointer;
}
.button.secondary {
  background: #eef4fb;
  color: #355b8f;
}
.button.ghost {
  background: #eef2ee;
  color: #44604d;
}
.button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
.editor-panel {
  display: none;
  margin-top: 36px;
  padding: 20px 18px;
  border-radius: 14px;
  background: #ffffff;
  border: 1px solid #e7edf4;
}
.editor-panel.visible {
  display: block;
}
.field-label {
  display: block;
  margin-top: 16px;
  margin-bottom: 8px;
  font-size: 15px;
  font-weight: 700;
  color: #2e4266;
}
textarea {
  width: 100%;
  min-height: 120px;
  border: 1px solid #d8e1f0;
  border-radius: 12px;
  padding: 14px;
  box-sizing: border-box;
  font: 15px/1.8 "SFMono-Regular", Menlo, Consolas, monospace;
  color: #1d2a44;
  background: #fcfdff;
}
#selectedSentence {
  min-height: 96px;
}
#selectedParagraph {
  min-height: 140px;
}
#manualInput {
  min-height: 520px;
}
.status-text {
  margin-top: 14px;
  color: #5d6c86;
  font-size: 14px;
  line-height: 1.6;
}
"""


def render_sentence_review_html(
    article: Article,
    ranked_items: list[SelectedSentence],
    cover_path: Path,
    output_dir: Path,
) -> str:
    def esc(value: str) -> str:
        return html.escape(value)

    cover_ref = html.escape(cover_path.name)
    display_date = _format_display_date(article.date)
    cards = "".join(
        f"""
        <section class="sentence-card">
          <div>
            <span class="rank-badge">Rank {item.rank}</span>
            <span class="score">Score {item.score:.2f}</span>
          </div>
          <p class="sentence-text">{esc(item.sentence)}</p>
          <div class="tag-list">{''.join(f'<span class="tag">{esc(tag)}</span>' for tag in item.tags)}</div>
          <p><span class="label">选择原因：</span> {esc(item.reason)}</p>
          <p><span class="label">命令：</span> <code>--select-ranks {item.rank}</code></p>
          <div class="action-row">
            <button
              class="button"
              type="button"
              data-rank="{item.rank}"
              data-sentence="{html.escape(item.sentence, quote=True)}"
              data-paragraph="{html.escape(next((paragraph for paragraph in article.paragraphs if item.sentence in paragraph), article.paragraphs[0]), quote=True)}"
              onclick="openEditorFromButton(this)"
            >用这句进入 5-9</button>
          </div>
        </section>
        """
        for item in ranked_items
    )
    article_json = json.dumps(
        {
            "title": article.title,
            "source": article.source,
            "date": article.date,
            "url": article.url,
            "paragraphs": article.paragraphs,
            "cover_path": str(cover_path.resolve()),
            "cover_preview_url": f"file://{quote(str(cover_path.resolve()))}",
            "output_dir": str(output_dir.resolve()),
        },
        ensure_ascii=False,
    )
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(article.title)} | 句子候选</title>
  <style>{CSS}</style>
</head>
<body>
  <main class="page">
    <div class="eyebrow">Sentence Review · {esc(article.source)}</div>
    <h1>长难句候选排名</h1>
    <div class="meta">{esc(display_date)}</div>

    <div class="section-title">文章信息</div>
    <p><strong>{esc(article.title)}</strong></p>
    <p><span class="label">来源：</span> {esc(article.source)}</p>
    <p><span class="label">链接：</span> <a href="{esc(article.url)}">{esc(article.url)}</a></p>

    <img class="hero-image" src="{cover_ref}" alt="article cover" />

    <div class="section-title">候选句子</div>
    {cards}

    <div class="tip-box">
      <p><strong>怎么继续：</strong></p>
      <p>如果你要分析第 1 句，就运行：<code>python3 -m scripts.workflow "链接" --select-ranks 1</code></p>
      <p>如果你要分析第 1 和第 3 句，就运行：<code>python3 -m scripts.workflow "链接" --select-ranks 1,3</code></p>
      <p>如果你要启用“生成预览 / 发送草稿箱”按钮，请先运行：<code>python3 -m scripts.editor_server</code></p>
    </div>

    <section id="editorPanel" class="editor-panel">
      <div class="section-title">5～9 输入窗口</div>
      <p>点击上面的按钮后，这里会自动带入你选中的长难句。你可以继续补充内容，然后把整段发给我。</p>

      <label class="field-label" for="selectedRank">选中的排名</label>
      <textarea id="selectedRank" readonly></textarea>

      <label class="field-label" for="selectedSentence">选中的长难句</label>
      <textarea id="selectedSentence"></textarea>

      <label class="field-label" for="selectedParagraph">原段落</label>
      <textarea id="selectedParagraph"></textarea>

      <label class="field-label" for="manualInput">直接粘贴 5～9 内容</label>
      <textarea id="manualInput" placeholder="把【分析】到【写作参考】整段粘贴在这里"></textarea>

      <div class="action-row">
        <button class="button" type="button" onclick="previewManual()">生成预览</button>
        <button id="publishButton" class="button ghost" type="button" onclick="publishDraft()" disabled>发送草稿箱</button>
      </div>
      <div id="statusText" class="status-text"></div>
    </section>
  </main>
  <script>
    const ARTICLE_META = {article_json};
    let lastPreviewPayload = null;

    function openEditor(rank, sentence) {{
      const panel = document.getElementById('editorPanel');
      const rankBox = document.getElementById('selectedRank');
      const sentenceBox = document.getElementById('selectedSentence');
      const paragraphBox = document.getElementById('selectedParagraph');
      const inputBox = document.getElementById('manualInput');
      rankBox.value = 'Rank ' + rank;
      sentenceBox.value = sentence;
      inputBox.value = '';
      document.getElementById('publishButton').disabled = true;
      lastPreviewPayload = null;
      panel.classList.add('visible');
      panel.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
      setStatus('已载入 Rank ' + rank + '，现在可以填写 5～9。');
    }}

    function openEditorFromButton(button) {{
      const rank = button.dataset.rank;
      const sentence = button.dataset.sentence || '';
      const paragraph = button.dataset.paragraph || '';
      openEditor(rank, sentence);
      document.getElementById('selectedParagraph').value = paragraph;
    }}

    function setStatus(text) {{
      document.getElementById('statusText').textContent = text;
    }}

    function extractSection(lines, heading) {{
      const start = lines.indexOf(heading);
      if (start === -1) return '';
      const nextIndex = lines.findIndex((line, idx) => idx > start && line.startsWith('【') && line.endsWith('】'));
      const slice = nextIndex === -1 ? lines.slice(start + 1) : lines.slice(start + 1, nextIndex);
      return slice.join('\\n').trim();
    }}

    function buildPayload() {{
      const sentence = document.getElementById('selectedSentence').value.trim();
      const paragraph = document.getElementById('selectedParagraph').value.trim();
      const raw = document.getElementById('manualInput').value.trim();
      return {{
        article: ARTICLE_META,
        sentence: sentence,
        paragraph: paragraph,
        raw_content: raw,
      }};
    }}

    async function previewManual() {{
      try {{
        const payload = buildPayload();
        if (!payload.raw_content.trim()) {{
          throw new Error('请先粘贴完整的 5～9 内容');
        }}
        const response = await fetch('http://127.0.0.1:8765/api/render-preview', {{
          method: 'POST',
          headers: {{ 'Content-Type': 'application/json' }},
          body: JSON.stringify(payload),
        }});
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || 'Preview failed');
        const win = window.open('', '_blank');
        win.document.open();
        win.document.write(data.html);
        win.document.close();
        lastPreviewPayload = payload;
        document.getElementById('publishButton').disabled = false;
        setStatus('预览已生成。');
      }} catch (error) {{
        document.getElementById('publishButton').disabled = true;
        setStatus('预览失败：' + error.message + '。请先运行本地预览服务。');
      }}
    }}

    async function publishDraft() {{
      try {{
        if (!lastPreviewPayload) {{
          throw new Error('请先点击“生成预览”，确认内容无误后再发送');
        }}
        const payload = lastPreviewPayload;
        const response = await fetch('http://127.0.0.1:8765/api/publish-draft', {{
          method: 'POST',
          headers: {{ 'Content-Type': 'application/json' }},
          body: JSON.stringify(payload),
        }});
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || 'Publish failed');
        setStatus('已发送到草稿箱，media_id: ' + data.media_id);
      }} catch (error) {{
        setStatus('发送失败：' + error.message + '。请确认本地服务已启动。');
      }}
    }}
  </script>
</body>
</html>
"""


def render_manual_article_html(payload: dict) -> str:
    article = payload.get("article", {})

    def esc(value: str) -> str:
        return html.escape(value or "")

    sentence = payload.get("sentence", "")
    paragraph = _resolve_preview_paragraph(article, sentence, payload.get("paragraph", ""))
    cover_src = article.get("cover_preview_url") or article.get("cover_path", "")
    source_meta = _format_source_meta(article.get("source", ""), article.get("date", ""))
    sections = _parse_manual_sections(payload.get("raw_content", ""))
    main_structure, modifier_items, analysis_intro = _parse_analysis_block(sections.get("analysis", ""))
    understanding_items = _parse_numbered_lines(sections.get("understanding", ""))
    translation = esc(sections.get("translation", "")).replace("\n", "<br />")
    analysis_intro_html = esc(analysis_intro).replace("\n", "<br />")
    phrase_items = _parse_phrase_items(sections.get("phrases", ""))
    writing_lines = _parse_numbered_lines(sections.get("writing", ""))
    understanding_html = "".join(
        f'<p style="margin:0 0 12px; font-size:18px; line-height:1.95;"><strong>{index}.</strong> {esc(item)}</p>'
        for index, item in enumerate(understanding_items, start=1)
    )
    writing_html = "".join(
        f'<p style="margin:0 0 12px; font-size:18px; line-height:1.95;"><strong>{index}.</strong> {esc(item)}</p>'
        for index, item in enumerate(writing_lines, start=1)
    )
    payload_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    paragraph_html = _build_highlighted_html(paragraph, sentence, before='<span class="highlight">', after="</span>")
    modifier_html = "".join(
        f"""
        <div style="margin-top:12px; padding:12px 14px; border:1px solid #e5ebf3; border-radius:12px; background:#fcfdff;">
          <p style="margin:0 0 10px; font-size:15px; line-height:1.45; font-weight:700; color:#17315a;">{index}. {esc(item['title'])}</p>
          <p style="margin:0 0 12px; font-size:15px; line-height:1.82; color:#22324d; text-align:left; letter-spacing:0; word-spacing:normal;">{esc(item['phrase'])}</p>
          <p style="margin:0 0 10px; font-size:14px; line-height:1.72; color:#22324d;"><span style="color:#3c5d88; font-weight:700;">修饰对象</span></p>
          <p style="margin:0 0 10px; font-size:14px; line-height:1.72; color:#60718a;">{esc(item['target'])}</p>
          <p style="margin:0 0 8px; font-size:14px; line-height:1.72; color:#22324d;"><span style="color:#3c5d88; font-weight:700;">说明</span></p>
          <p style="margin:0; font-size:14px; line-height:1.72; color:#60718a;">{esc(item['note'])}</p>
        </div>
        """
        for index, item in enumerate(modifier_items, start=1)
    )
    phrase_html = _render_phrase_cards_html(phrase_items)
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(article.get("title", "外刊每日一句"))}</title>
  <style>{CSS}</style>
</head>
<body>
  <main class="page">
    <article class="wechat-card">
    <div class="action-row" style="margin-top: 0;">
      <button id="previewPublishButton" class="button ghost" type="button" onclick="publishFromPreview()">发送草稿箱</button>
    </div>
    <div id="previewStatusText" class="status-text"></div>

    {f'<img class="hero-image" src="{esc(cover_src)}" alt="article cover" />' if cover_src else ''}
    <div class="article-meta">
      <p class="english-block english-title" style="margin:0 0 14px;">{esc(article.get("title", ""))}</p>
      <p class="meta" style="margin:0 0 14px;">{esc(source_meta)}</p>
    </div>

    <div class="section-title" style="margin-top:28px;">【原段落】</div>
    <div style="padding:14px 15px; border:1px solid #e7edf4; border-radius:12px; background:#fbfcfe;">
      <p style="margin:0; font-size:15px; line-height:1.9; color:#314764; letter-spacing:0; word-spacing:0; text-align:left; word-break:normal; overflow-wrap:break-word;">{paragraph_html}</p>
    </div>

    <div class="section-title" style="margin-top:28px;">【长难句】</div>
    <div style="padding:14px 15px; border:1px solid #dbe5f0; border-radius:12px; background:#f8fbff;">
      <p style="margin:0; font-size:15px; line-height:1.9; color:#1b2e4b; letter-spacing:0; word-spacing:0; text-align:left; word-break:normal; overflow-wrap:break-word;">{esc(sentence)}</p>
    </div>

    <div class="section-title" style="margin-top:30px;">【分析】</div>
    <div style="padding-top:2px; border-top:1px solid #e8edf5;">
      <p style="margin:12px 0 8px; font-size:15px; line-height:1.45; font-weight:700; color:#1d3c6a;">主干结构</p>
      <div class="main-structure">{esc(main_structure)}</div>
      <div style="margin-top:10px; padding:12px 14px; border-left:3px solid #c8d6e8; border-radius:0 10px 10px 0; background:#f7f9fc;">
        <p style="margin:0; font-size:15px; line-height:1.8; color:#22324d;">{analysis_intro_html}</p>
      </div>
      <p style="margin:18px 0 10px; font-size:15px; line-height:1.45; font-weight:700; color:#1d3c6a;">修饰成分</p>
      {modifier_html}
    </div>

    <div class="section-title" style="margin-top:28px;">理解顺序</div>
    <div style="padding:12px 14px 10px; border:1px solid #e7edf4; border-radius:12px; background:#fbfcfe;">
      {understanding_html}
    </div>

    <div class="section-title" style="margin-top:28px;">【自然翻译】</div>
    <div style="padding:14px 15px; border:1px solid #e4ebe4; border-radius:12px; background:#fafcf8;">
      <p style="margin:0; font-size:15px; line-height:1.8; color:#22324d;">{translation}</p>
    </div>

    <div class="vocab-title-bar">【词汇与表达】</div>
    {phrase_html}

    <div class="section-title" style="margin-top:28px;">【写作参考】</div>
    <div style="padding:12px 14px 10px; border:1px solid #e7edf4; border-radius:12px; background:#fbfcfe;">
      {writing_html}
    </div>
    </article>
  </main>
  <script>
    const PREVIEW_PAYLOAD = {payload_json};

    function setPreviewStatus(text) {{
      document.getElementById('previewStatusText').textContent = text;
    }}

    async function publishFromPreview() {{
      const button = document.getElementById('previewPublishButton');
      button.disabled = true;
      setPreviewStatus('正在发送到草稿箱...');
      try {{
        const response = await fetch('http://127.0.0.1:8765/api/publish-draft', {{
          method: 'POST',
          headers: {{ 'Content-Type': 'application/json' }},
          body: JSON.stringify(PREVIEW_PAYLOAD),
        }});
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || 'Publish failed');
        setPreviewStatus('发送成功，media_id: ' + data.media_id);
      }} catch (error) {{
        setPreviewStatus('发送失败：' + error.message);
      }} finally {{
        button.disabled = false;
      }}
    }}
  </script>
</body>
</html>
"""


def render_manual_wechat_html(payload: dict, *, inline_image_url: str = "") -> str:
    article = payload.get("article", {})

    def esc(value: str) -> str:
        return html.escape(value or "")

    sentence = payload.get("sentence", "")
    paragraph = _resolve_preview_paragraph(article, sentence, payload.get("paragraph", ""))
    cover_src = inline_image_url or article.get("cover_path", "")
    source_meta = _format_source_meta(article.get("source", ""), article.get("date", ""))
    page_bg = "#fcfbf8"
    card_bg = "#ffffff"
    panel_border = "#ece7df"
    soft_panel_bg = "#f9f7f3"
    accent_bg = "#f7f4ef"
    accent_border = "#d8cec0"
    accent_text = "#6a5847"
    heading_text = "#17315a"
    body_text = "#2a3445"
    muted_text = "#7b7267"
    soft_bar_bg = "#f7f4ef"
    soft_bar_text = "#5b4d42"
    sections = _parse_manual_sections(payload.get("raw_content", ""))
    main_structure, modifier_items, analysis_intro = _parse_analysis_block(sections.get("analysis", ""))
    understanding_items = _parse_numbered_lines(sections.get("understanding", ""))
    translation = esc(sections.get("translation", "")).replace("\n", "<br>")
    analysis_intro_html = esc(analysis_intro).replace("\n", "<br>")
    phrase_items = _parse_phrase_items(sections.get("phrases", ""))
    writing_lines = _parse_numbered_lines(sections.get("writing", ""))

    paragraph_html = _build_highlighted_html(
        paragraph,
        sentence,
        before='<span style="background:#fff29c; padding:0 2px; line-height:1.82; letter-spacing:0; word-spacing:normal; text-align:left; box-decoration-break:clone; -webkit-box-decoration-break:clone;">',
        after="</span>",
    )

    def card(
        content: str,
        *,
        background: str = card_bg,
        padding: str = "16px 16px",
        radius: str = "12px",
        margin: str = "0 0 18px",
    ) -> str:
        return (
            f'<table role="presentation" cellspacing="0" cellpadding="0" border="0" width="100%" '
            f'style="border-collapse:separate; border-spacing:0; margin:{margin};">'
            f'<tr><td style="padding:{padding}; background:{background}; border:1px solid {panel_border}; '
            f'border-radius:{radius};">{content}</td></tr></table>'
        )

    def card_with_header(title: str, content: str, *, margin: str = "0 0 18px") -> str:
        return (
            f'<table role="presentation" cellspacing="0" cellpadding="0" border="0" width="100%" '
            f'style="border-collapse:separate; border-spacing:0; margin:{margin};">'
            f'<tr><td style="padding:12px 15px; background:{soft_panel_bg}; border:1px solid {panel_border}; '
            f'border-bottom:none; border-radius:12px 12px 0 0; font-size:16px; line-height:1.6; font-weight:700; color:{heading_text};">{title}</td></tr>'
            f'<tr><td style="padding:16px 15px 14px; background:{card_bg}; border:1px solid {panel_border}; '
            f'border-radius:0 0 12px 12px;">{content}</td></tr></table>'
        )

    analysis_intro_card = card(
        analysis_intro_html,
        background=soft_panel_bg,
        padding="14px 16px",
        radius="16px",
    ) if analysis_intro_html else ""

    modifier_html = "".join(
        f"""
        {card_with_header(
            f"{index}. {esc(item['title'])}",
            (
                f'<p style="margin:0 0 12px; font-size:15px; line-height:1.88; color:{body_text}; text-align:left; letter-spacing:0; word-spacing:0; word-break:normal; overflow-wrap:break-word;">{esc(item["phrase"])}</p>'
                f'<p style="margin:0 0 4px; font-size:13px; line-height:1.5; font-weight:700; color:{accent_text};">修饰对象</p>'
                f'<p style="margin:0 0 10px; font-size:15px; line-height:1.82; color:{muted_text};">{esc(item["target"])}</p>'
                f'<p style="margin:0 0 4px; font-size:13px; line-height:1.5; font-weight:700; color:{accent_text};">说明</p>'
                f'<p style="margin:0; font-size:15px; line-height:1.82; color:{muted_text};">{esc(item["note"])}</p>'
            ),
            margin="0 0 16px",
        )}
        """
        for index, item in enumerate(modifier_items, start=1)
    )

    understanding_html = "".join(
        f'<p style="margin:0 0 10px; font-size:15px; line-height:1.78; color:{body_text};"><strong>{index}.</strong> {esc(item)}</p>'
        for index, item in enumerate(understanding_items, start=1)
    )

    phrase_html = _render_wechat_phrase_cards_html(
        phrase_items,
        panel_border=panel_border,
        heading_text=heading_text,
        body_text=body_text,
        accent_text=accent_text,
        soft_bar_bg=soft_bar_bg,
    )

    writing_html = "".join(
        f'<p style="margin:0 0 10px; font-size:15px; line-height:1.78; color:{body_text};"><strong>{index}.</strong> {esc(item)}</p>'
        for index, item in enumerate(writing_lines, start=1)
    )

    return f"""
<section style="margin:0; padding:0; color:#22324d; font-family:-apple-system,BlinkMacSystemFont,'PingFang SC','Helvetica Neue',Arial,sans-serif; text-align:left; background:{page_bg};">
  {f'<p style="margin:0 0 14px;"><img src="{esc(cover_src)}" alt="article cover" style="display:block; width:100%;" /></p>' if cover_src else ''}
  <p style="margin:0 0 14px; font-size:19px; line-height:1.48; font-weight:700; color:{body_text}; text-align:left; letter-spacing:0; word-spacing:0; word-break:normal; overflow-wrap:normal; white-space:normal;">{esc(article.get("title", ""))}</p>
  <p style="margin:0 0 22px; font-size:14px; line-height:1.7; color:{muted_text};">{esc(source_meta)}</p>

  <p style="margin:26px 0 10px; font-size:18px; line-height:1.45; font-weight:700; color:{heading_text};">【原段落】</p>
  {card(f'<p style="margin:0; font-size:15px; line-height:1.9; color:#314764; text-align:left; letter-spacing:0; word-spacing:0; word-break:normal; overflow-wrap:break-word;">{paragraph_html}</p>')}

  <p style="margin:26px 0 10px; font-size:18px; line-height:1.45; font-weight:700; color:{heading_text};">【长难句】</p>
  {card(f'<p style="margin:0; font-size:15px; line-height:1.9; color:{body_text}; text-align:left; letter-spacing:0; word-spacing:0; word-break:normal; overflow-wrap:break-word;">{esc(sentence)}</p>', background=accent_bg)}

  <p style="margin:28px 0 10px; font-size:18px; line-height:1.45; font-weight:700; color:{heading_text};">【分析】</p>
  <p style="margin:0 0 8px; font-size:15px; line-height:1.7; font-weight:700; color:{accent_text};">主干结构</p>
  {card(f'<p style="margin:0; font-size:16px; line-height:1.84; font-weight:700; color:{body_text};">{esc(main_structure)}</p>', background=accent_bg, padding="16px 15px")}
  {analysis_intro_card}
  <p style="margin:18px 0 10px; font-size:15px; line-height:1.7; font-weight:700; color:{accent_text};">修饰成分</p>
  {modifier_html}

  <p style="margin:26px 0 10px; font-size:18px; line-height:1.45; font-weight:700; color:{heading_text};">理解顺序</p>
  {card(
      understanding_html or f'<p style="margin:0; font-size:15px; line-height:1.84; color:{muted_text};">待补充理解顺序内容</p>',
      padding="16px 15px 6px",
      radius="12px",
  )}

  <p style="margin:26px 0 10px; font-size:18px; line-height:1.45; font-weight:700; color:{heading_text};">【自然翻译】</p>
  {card(f'<p style="margin:0; font-size:15px; line-height:1.9; color:{body_text};">{translation}</p>', padding="16px 15px", radius="12px")}

  <div style="margin:28px 0 16px; padding:11px 15px; background:{soft_bar_bg}; border:1px solid {panel_border}; border-radius:12px; font-size:15px; line-height:1.2; font-weight:700; color:{soft_bar_text};">【词汇与表达】</div>
  {phrase_html}

  <p style="margin:26px 0 10px; font-size:18px; line-height:1.45; font-weight:700; color:{heading_text};">【写作参考】</p>
  {card(
      writing_html or f'<p style="margin:0; font-size:15px; line-height:1.84; color:{muted_text};">待补充写作参考内容</p>',
      padding="16px 15px 6px",
      radius="12px",
  )}
</section>
""".strip()


def _parse_manual_sections(raw: str) -> dict[str, str]:
    lines = [line.rstrip() for line in raw.splitlines()]
    sections = {"analysis": "", "understanding": "", "translation": "", "phrases": "", "writing": ""}
    current = None
    mapping = {
        "【分析】": "analysis",
        "理解顺序": "understanding",
        "【理解顺序】": "understanding",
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


def _format_display_date(raw: str) -> str:
    if not raw:
        return ""
    try:
        normalized = raw.replace("Z", "+00:00")
        dt = datetime.fromisoformat(normalized)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        local_dt = dt.astimezone(LOCAL_TZ)
        return f"{local_dt.year}年{local_dt.month}月{local_dt.day}日 · 上海"
    except Exception:
        return raw


def _format_header_datetime(raw: str) -> str:
    if not raw:
        return ""
    try:
        normalized = raw.replace("Z", "+00:00")
        dt = datetime.fromisoformat(normalized)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        local_dt = dt.astimezone(LOCAL_TZ)
        return f"{local_dt.year}年{local_dt.month}月{local_dt.day}日 {local_dt:%H:%M}"
    except Exception:
        return _format_display_date(raw)


def _parse_analysis_block(raw: str) -> tuple[str, list[dict[str, str]], str]:
    lines = [line.strip() for line in raw.splitlines()]
    main_structure = ""
    intro_lines: list[str] = []
    modifier_lines: list[str] = []
    mode = "intro"
    for line in lines:
        if not line:
            continue
        if line == "主干结构":
            mode = "main"
            continue
        if line == "修饰成分":
            mode = "modifiers"
            continue
        if mode == "main":
            if not main_structure:
                main_structure = line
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
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        normalized = stripped.replace("．", ".").replace("。", ".").replace("）", ")")
        if normalized[0].isdigit() and any(marker in normalized for marker in (".", "、", ")")):
            if buffer:
                items.append(buffer.strip())
            if ".\t" in normalized:
                _, content = normalized.split(".\t", 1)
            elif ". " in normalized:
                _, content = normalized.split(". ", 1)
            elif ")" in normalized:
                _, content = normalized.split(")", 1)
            elif "、" in normalized:
                _, content = normalized.split("、", 1)
            else:
                content = normalized[1:]
            buffer = content.strip()
        else:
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


def _render_phrase_cards_html(phrase_items: list[dict[str, str]]) -> str:
    def esc(value: str) -> str:
        return html.escape(value or "")

    cards: list[str] = []
    for index, item in enumerate(phrase_items, start=1):
        rows = [
            (
                "含义",
                item.get("meaning") or "待补充",
            ),
            (
                "说明",
                item.get("note") or "待补充",
            ),
        ]
        if item.get("collocation"):
            rows.append(("常见搭配", item["collocation"]))
        if item.get("recommend"):
            rows.append(("是否推荐重点背", item["recommend"]))
        fields_html = "".join(
            f"""
            <div class="field-row">
              <p class="field-name">{esc(label)}</p>
              <p class="field-value">{esc(value)}</p>
            </div>
            """
            for label, value in rows
        )
        cards.append(
            f"""
            <div class="phrase-card">
              <div class="phrase-card-inner">
                <p class="phrase-head">{index}. {esc(item.get("term", ""))}</p>
                {fields_html}
              </div>
            </div>
            """
        )
    return "".join(cards)


def _render_wechat_phrase_cards_html(
    phrase_items: list[dict[str, str]],
    *,
    panel_border: str = "#ece4d8",
    heading_text: str = "#24324b",
    body_text: str = "#24324b",
    accent_text: str = "#2f4f3b",
    soft_bar_bg: str = "#ffffff",
) -> str:
    def esc(value: str) -> str:
        return html.escape(value or "")

    cards: list[str] = []
    for index, item in enumerate(phrase_items, start=1):
        rows = [
            ("含义", item.get("meaning") or "待补充"),
            ("说明", item.get("note") or "待补充"),
        ]
        if item.get("collocation"):
            rows.append(("常见搭配", item["collocation"]))
        if item.get("recommend"):
            rows.append(("是否推荐重点背", item["recommend"]))
        body_html = "".join(
            f"""
            <p style="margin:0 0 12px; font-size:15px; line-height:1.86; color:{body_text};">
              <strong style="color:{accent_text};">{esc(label)}：</strong>{esc(value)}
            </p>
            """
            for label, value in rows
        )
        cards.append(
            f"""
            <table role="presentation" cellspacing="0" cellpadding="0" border="0" width="100%" style="border-collapse:separate; border-spacing:0; margin:0 0 22px;">
              <tr>
                <td style="padding:12px 16px; background:{soft_bar_bg}; border:1px solid {panel_border}; border-bottom:none; border-radius:12px 12px 0 0; font-size:16px; line-height:1.68; font-weight:700; color:{heading_text};">{index}. {esc(item.get("term", ""))}</td>
              </tr>
              <tr>
                <td style="padding:16px 16px 4px; background:#ffffff; border:1px solid {panel_border}; border-radius:0 0 12px 12px;">
                  {body_html}
                </td>
              </tr>
            </table>
            """
        )
    return "".join(cards)


def render_breakdowns_html(
    breakdowns: list[SentenceBreakdown],
    *,
    article_title: str = "",
    article_source: str = "",
    article_date: str = "",
    cover_src: str = "",
) -> str:
    first = breakdowns[0]

    def esc(value: str) -> str:
        return html.escape(value)
    title = article_title or first.title
    source = article_source or first.source
    source_meta = _format_source_meta(source, article_date)
    sections = "".join(_render_single_breakdown_html(item, index=index) for index, item in enumerate(breakdowns, start=1))
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(title)}</title>
  <style>{CSS}</style>
</head>
<body>
  <main class="page">
    <article class="wechat-card">
      {f'<img class="hero-image" src="{esc(cover_src)}" alt="article cover" />' if cover_src else ''}
      <div class="article-meta">
        <p class="english-block english-title" style="margin:0 0 14px;">{esc(title)}</p>
        <p class="meta" style="margin:0 0 14px;">{esc(source_meta)}</p>
      </div>
      {sections}
    </article>
  </main>
</body>
</html>
"""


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


def _render_single_breakdown_html(breakdown: SentenceBreakdown, *, index: int) -> str:
    def esc(value: str) -> str:
        return html.escape(value)

    modifiers_html = "".join(
        f"""
        <div class="modifier-card">
          <p class="modifier-index">{sub_index}. {esc(item.label)}</p>
          <p class="english-block">{esc(item.text)}</p>
          <p><span class="label">修饰对象：</span> {esc(item.target)}</p>
          <p class="muted"><span class="label">说明：</span> {esc(item.note)}</p>
        </div>
        """
        for sub_index, item in enumerate(breakdown.modifiers, start=1)
    )
    steps_html = "".join(f"<li>{esc(step)}</li>" for step in breakdown.understanding_steps)
    phrases_html = _render_phrase_cards_html(
        [
            {
                "term": item.phrase,
                "meaning": item.meaning,
                "note": item.note,
                "collocation": getattr(item, "collocation", ""),
                "recommend": getattr(item, "recommend_memorize", ""),
            }
            for item in breakdown.phrases
        ]
    )
    writing_html = "".join(f"<li>{esc(item)}</li>" for item in breakdown.writing_tips)
    return f"""
    <div class="section-title">【原段落】</div>
    <div class="section-box">
      <p class="english-block english-paragraph"><span class="highlight">{esc(breakdown.paragraph)}</span></p>
    </div>

    <div class="section-title">【段落语境】</div>
    <div class="section-box emphasis">
      <p>{esc(breakdown.context)}</p>
    </div>

    <div class="section-title">【长难句 {index}】</div>
    <div class="section-box emphasis">
      <p class="english-block sentence-focus">{esc(breakdown.sentence)}</p>
    </div>

    <div class="section-title">【分析】</div>
    <div class="analysis-shell">
      <p class="subsection-title" style="margin-top:12px;">主干结构</p>
      <div class="main-structure">{esc(breakdown.main_structure)}</div>
      <p class="subsection-title" style="margin-top:18px;">修饰成分</p>
      {modifiers_html}
    </div>

    <div class="section-title">理解顺序</div>
    <div class="list-panel">
      <ol>{steps_html}</ol>
    </div>

    <div class="section-title">【自然翻译】</div>
    <div class="summary-box">
      <p>{esc(breakdown.natural_translation)}</p>
    </div>

    <div class="vocab-title-bar">【词汇与表达】</div>
    {phrases_html}

    <div class="section-title">【写作参考】</div>
    <div class="list-panel">
      <ol>{writing_html}</ol>
    </div>
    """


def _format_source_meta(source: str, raw_date: str) -> str:
    source = (source or "").strip()
    publish_date = _format_source_publish_date(raw_date)
    if source and publish_date:
        return f"{source} · {publish_date}"
    return source or publish_date


def _format_source_publish_date(raw: str) -> str:
    if not raw:
        return ""
    try:
        normalized = raw.replace("Z", "+00:00")
        dt = datetime.fromisoformat(normalized)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return f"{dt.year}-{dt.month:02d}-{dt.day:02d}"
    except Exception:
        return raw


def render_breakdowns_markdown(breakdowns: list[SentenceBreakdown]) -> str:
    lines: list[str] = [
        f"# 外刊每日一句 | 长难句拆解",
        "",
    ]
    for breakdown_index, breakdown in enumerate(breakdowns, start=1):
        lines.extend(
            [
                "文章来源",
                "",
                f"标题：{breakdown.title}",
                f"来源：{breakdown.source}",
                "",
                "【原段落】",
                "",
                breakdown.paragraph,
                "",
                "【段落语境】",
                "",
                breakdown.context,
                "",
                f"【长难句 {breakdown_index}】",
                "",
                breakdown.sentence,
                "",
                "【分析】",
                "",
                "主干结构",
                "",
                breakdown.main_structure,
                "",
                "修饰成分",
                "",
            ]
        )
        for index, item in enumerate(breakdown.modifiers, start=1):
            lines.extend(
                [
                    f"{index}. {item.label}",
                    item.text,
                    f"修饰对象：{item.target}",
                    f"说明：{item.note}",
                    "",
                ]
            )
        lines.extend(["理解顺序", ""])
        for index, step in enumerate(breakdown.understanding_steps, start=1):
            lines.append(f"{index}. {step}")
        lines.extend(["", "【自然翻译】", "", breakdown.natural_translation, "", "【词汇与表达】", ""])
        for index, item in enumerate(breakdown.phrases, start=1):
            lines.extend(
                [
                    f"{index}. {item.phrase}",
                    f"含义：{item.meaning}",
                    f"说明：{item.note}",
                    *([f"常见搭配：{item.collocation}"] if getattr(item, "collocation", "") else []),
                    *([f"是否推荐重点背：{item.recommend_memorize}"] if getattr(item, "recommend_memorize", "") else []),
                    "",
                ]
            )
        lines.extend(["【写作参考】", ""])
        for index, item in enumerate(breakdown.writing_tips, start=1):
            lines.append(f"{index}. {item}")
        lines.extend(["", f"_generator: {breakdown.generator}_", ""])
    return "\n".join(lines).strip() + "\n"


def render_cover_svg(title: str, source: str) -> str:
    safe_title = html.escape(title)
    safe_source = html.escape(source)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="383" viewBox="0 0 900 383">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#f5efe3"/>
      <stop offset="100%" stop-color="#dce7f8"/>
    </linearGradient>
  </defs>
  <rect width="900" height="383" fill="url(#bg)"/>
  <circle cx="740" cy="70" r="110" fill="#ffffff" opacity="0.35"/>
  <circle cx="120" cy="320" r="90" fill="#ffffff" opacity="0.2"/>
  <text x="64" y="94" font-size="22" font-family="PingFang SC, Noto Serif SC, serif" fill="#6f7f99">English Reading Workflow</text>
  <text x="64" y="150" font-size="44" font-weight="700" font-family="PingFang SC, Noto Serif SC, serif" fill="#1d2a44">外刊每日一句</text>
  <text x="64" y="205" font-size="44" font-weight="700" font-family="PingFang SC, Noto Serif SC, serif" fill="#1d2a44">长难句拆解</text>
  <foreignObject x="64" y="238" width="760" height="96">
    <div xmlns="http://www.w3.org/1999/xhtml" style="font: 22px Georgia, serif; color: #24395f; line-height: 1.45;">{safe_title}</div>
  </foreignObject>
  <text x="64" y="348" font-size="20" font-family="PingFang SC, Noto Serif SC, serif" fill="#56709a">{safe_source}</text>
</svg>
"""


def render_cover_png(title: str, source: str, width: int = 900, height: int = 383) -> bytes:
    del title
    del source
    rows = bytearray()
    for y in range(height):
        rows.append(0)
        for x in range(width):
            mix = (x + y) / (width + height)
            r = int(245 + (220 - 245) * mix)
            g = int(239 + (231 - 239) * mix)
            b = int(227 + (248 - 227) * mix)
            rows.extend((r, g, b))
    compressor = zlib.compress(bytes(rows), level=9)
    return b"".join(
        [
            b"\x89PNG\r\n\x1a\n",
            _png_chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)),
            _png_chunk(b"IDAT", compressor),
            _png_chunk(b"IEND", b""),
        ]
    )


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    return (
        struct.pack(">I", len(data))
        + chunk_type
        + data
        + struct.pack(">I", zlib.crc32(chunk_type + data) & 0xFFFFFFFF)
    )


def write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
