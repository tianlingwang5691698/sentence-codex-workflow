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
  background: #eef1f6;
  color: #1d2a44;
  font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Helvetica Neue", Arial, sans-serif;
}
.page {
  max-width: 390px;
  min-height: 100vh;
  margin: 0 auto;
  padding: 20px 16px 64px;
  background: #ffffff;
}
.eyebrow {
  color: #7587a5;
  font-size: 14px;
  letter-spacing: 0.04em;
}
h1 {
  margin: 0 0 10px;
  font-size: 24px;
  line-height: 1.32;
}
.meta {
  color: #8f97a6;
  font-size: 14px;
}
.section-title {
  margin-top: 34px;
  font-size: 17px;
  font-weight: 700;
}
.highlight {
  background: #fff200;
  box-decoration-break: clone;
  -webkit-box-decoration-break: clone;
  padding: 0;
  line-height: 1.68;
}
.main-structure {
  margin-top: 12px;
  padding: 14px 16px;
  border-left: 4px solid #c5daf7;
  background: #f6f8fc;
  font-size: 17px;
  font-weight: 700;
}
.item {
  margin-top: 18px;
}
.label {
  color: #204ecf;
  font-weight: 700;
}
.muted {
  color: #4f5d78;
}
ol, ul {
  padding-left: 24px;
}
li {
  margin: 10px 0;
}
p {
  line-height: 1.68;
  font-size: 15px;
  letter-spacing: 0;
  word-spacing: normal;
  text-align: left;
}
a {
  color: #2859c5;
  text-decoration: none;
}
.hero-image {
  width: 100%;
  border-radius: 18px;
  margin-top: 20px;
  display: block;
  box-shadow: 0 18px 40px rgba(29, 42, 68, 0.12);
}
.sentence-card {
  margin-top: 22px;
  padding: 20px 18px;
  border-radius: 16px;
  background: #ffffff;
  box-shadow: 0 6px 18px rgba(29, 42, 68, 0.06);
}
.rank-badge {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 999px;
  background: #edf3ff;
  color: #1f4fbe;
  font-weight: 700;
  font-size: 14px;
}
.score {
  margin-left: 10px;
  color: #587198;
  font-size: 14px;
}
.tag-list {
  margin-top: 12px;
}
.tag {
  display: inline-block;
  margin: 0 8px 8px 0;
  padding: 6px 10px;
  border-radius: 999px;
  background: #f2efe8;
  color: #43546f;
  font-size: 13px;
}
.sentence-text {
  font-size: 20px;
  line-height: 1.9;
}
.tip-box {
  margin-top: 28px;
  padding: 18px 20px;
  border-left: 4px solid #a7c1f7;
  background: #f5f8ff;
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
  background: #1f4fbe;
  color: #ffffff;
  padding: 10px 16px;
  font-size: 14px;
  font-weight: 700;
  cursor: pointer;
}
.button.secondary {
  background: #eef3ff;
  color: #204ecf;
}
.button.ghost {
  background: #f4f0e8;
  color: #4a5c79;
}
.button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
.editor-panel {
  display: none;
  margin-top: 36px;
  padding: 20px 18px;
  border-radius: 16px;
  background: #ffffff;
  box-shadow: 0 8px 22px rgba(29, 42, 68, 0.06);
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
  border-radius: 14px;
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
    display_date = _format_header_datetime(article.get("date", ""))
    payload_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    paragraph_html = _build_highlighted_html(paragraph, sentence, before='<span class="highlight">', after="</span>")
    modifier_html = "".join(
        f"""
        <div class="item" style="margin-top:24px; margin-bottom:30px;">
          <p style="margin:0 0 16px; font-size:17px; line-height:1.45; font-weight:700; color:#14284b;">{index}. {esc(item['title'])}</p>
          <p style="margin:0 0 16px; font-size:15px; line-height:1.9; color:#1d2a44;">{esc(item['phrase'])}</p>
          <p style="margin:0 0 14px; font-size:15px; line-height:1.78; color:#1d2a44;"><span class="label">修饰对象：</span> {esc(item['target'])}</p>
          <p style="margin:0 0 8px; font-size:15px; line-height:1.9; color:#5a6b86;"><strong>说明：</strong> {esc(item['note'])}</p>
        </div>
        """
        for index, item in enumerate(modifier_items, start=1)
    )
    phrase_html = "".join(
        f"""
        <div class="item">
          <p style="margin:0 0 8px; font-size:18px; line-height:1.9; font-weight:700;">{index}. {esc(item['term'])}</p>
          <p style="margin:0 0 8px; font-size:18px; line-height:1.9;"><strong>含义：</strong> {esc(item['meaning'])}</p>
          <p style="margin:0; font-size:18px; line-height:1.9;"><strong>说明：</strong> {esc(item['note'])}</p>
        </div>
        """
        for index, item in enumerate(phrase_items, start=1)
    )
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
    <h1 style="margin:0 0 10px; font-size:21px; line-height:1.28; font-weight:700; color:#14284b; letter-spacing:0; word-spacing:normal;">外刊每日一句 | 长难句拆解</h1>
    <p style="margin:0 0 26px; font-size:14px; line-height:1.6; color:#cad0db;">English Learning <span style="display:inline-block; min-width:10px;"></span><span style="color:#7a8fc4; font-weight:400;">CafeCentral</span></p>

    <div class="action-row" style="margin-top: 0;">
      <button id="previewPublishButton" class="button ghost" type="button" onclick="publishFromPreview()">发送草稿箱</button>
    </div>
    <div id="previewStatusText" class="status-text"></div>

    <div class="section-title" style="margin-top:18px; margin-bottom:6px; color:#b7becb; font-size:16px; line-height:1.3; font-weight:500;">文章来源</div>
    <p style="margin:0 0 6px; font-size:15px; line-height:1.58; color:#556a92; font-weight:400;">{esc(article.get("title", ""))}</p>
    <p style="margin:0 0 22px; font-size:13px; line-height:1.55; color:#c2c8d3; font-weight:400;">{esc(article.get("source", ""))}</p>

    <div class="section-title" style="margin-top:18px; margin-bottom:6px; font-size:18px; line-height:1.28; font-weight:700; color:#14284b;">【原段落】</div>
    <p style="margin:0 0 18px; font-size:15px; line-height:1.58; color:#44587b; letter-spacing:0; word-spacing:normal; text-align:left; word-break:normal; overflow-wrap:normal;">{paragraph_html}</p>

    <div class="section-title" style="margin-top:18px; margin-bottom:6px; font-size:18px; line-height:1.28; font-weight:700; color:#14284b;">【长难句】</div>
    <p style="margin:0 0 18px; font-size:15px; line-height:1.58; color:#1d2a44; letter-spacing:0; word-spacing:normal; text-align:left; word-break:normal; overflow-wrap:normal;">{esc(sentence)}</p>

    <div class="section-title" style="margin-top:18px; margin-bottom:6px; font-size:18px; line-height:1.28; font-weight:700; color:#14284b;">【分析】</div>
    <p style="margin:0 0 6px; font-size:15px; line-height:1.54; font-weight:700; color:#14284b;">主干结构</p>
    <div class="main-structure">{esc(main_structure)}</div>
    <p style="margin:0 0 14px; font-size:15px; line-height:1.62; color:#1d2a44;">{analysis_intro_html}</p>
    <p class="section-title" style="margin-top:18px; margin-bottom:6px; font-size:17px; line-height:1.28; font-weight:700; color:#14284b;">修饰成分</p>
    {modifier_html}

    <div class="section-title" style="margin-top:18px; margin-bottom:6px; font-size:18px; line-height:1.28; font-weight:700; color:#14284b;">理解顺序</div>
    {understanding_html}

    <div class="section-title" style="margin-top:18px; margin-bottom:6px; font-size:18px; line-height:1.28; font-weight:700; color:#14284b;">【自然翻译】</div>
    <p style="margin:0 0 16px; font-size:15px; line-height:1.62; color:#1d2a44;">{translation}</p>

    <div class="section-title" style="margin-top:18px; margin-bottom:6px; font-size:18px; line-height:1.28; font-weight:700; color:#14284b;">【词汇与表达】</div>
    {phrase_html}

    <div class="section-title" style="margin-top:18px; margin-bottom:6px; font-size:18px; line-height:1.28; font-weight:700; color:#14284b;">【写作参考】</div>
    {writing_html}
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
        before='<span style="background:#fff15a; padding:0; line-height:1.66; letter-spacing:0; word-spacing:normal; text-align:left; box-decoration-break:clone; -webkit-box-decoration-break:clone;">',
        after="</span>",
    )

    modifier_html = "".join(
        f"""
        <div style="margin-top:24px; margin-bottom:32px;">
          <p style="margin:0 0 16px; font-size:17px; line-height:1.45; font-weight:700; color:#14284b;">{index}. {esc(item['title'])}</p>
          <p style="margin:0 0 16px; font-size:15px; line-height:1.9; color:#1d2a44;">{esc(item['phrase'])}</p>
          <p style="margin:0 0 14px; font-size:15px; line-height:1.78; color:#1d2a44;"><span style="color:#2d63d5; font-weight:700;">修饰对象：</span> {esc(item['target'])}</p>
          <p style="margin:0 0 8px; font-size:15px; line-height:1.9; color:#5a6b86;"><strong>说明：</strong> {esc(item['note'])}</p>
        </div>
        """
        for index, item in enumerate(modifier_items, start=1)
    )

    understanding_html = "".join(
        f'<p style="margin:0 0 10px; font-size:15px; line-height:1.62;"><strong>{index}.</strong> {esc(item)}</p>'
        for index, item in enumerate(understanding_items, start=1)
    )

    phrase_html = "".join(
        f"""
        <div style="margin-top:16px;">
          <p style="margin:0 0 6px; font-size:16px; line-height:1.6; font-weight:700;">{index}. {esc(item['term'])}</p>
          <p style="margin:0 0 6px; font-size:15px; line-height:1.58;"><strong>含义：</strong> {esc(item['meaning'])}</p>
          <p style="margin:0; font-size:15px; line-height:1.62;"><strong>说明：</strong> {esc(item['note'])}</p>
        </div>
        """
        for index, item in enumerate(phrase_items, start=1)
    )

    writing_html = "".join(
        f'<p style="margin:0 0 10px; font-size:15px; line-height:1.62;"><strong>{index}.</strong> {esc(item)}</p>'
        for index, item in enumerate(writing_lines, start=1)
    )

    del inline_image_url

    return f"""
<section style="margin:0; padding:0 20px; color:#1d2a44; font-family:-apple-system,BlinkMacSystemFont,'PingFang SC','Helvetica Neue',Arial,sans-serif; word-break:normal; overflow-wrap:normal; letter-spacing:0; word-spacing:normal; text-align:left;">
  <h2 style="margin:0 0 6px; font-size:16px; line-height:1.3; font-weight:500; color:#b7becb;">文章来源</h2>
  <p style="margin:0 0 8px; font-size:17px; line-height:1.74; color:#556a92; letter-spacing:0; word-break:normal; overflow-wrap:normal; font-weight:400;">{esc(article.get("title", ""))}</p>
  <p style="margin:0 0 18px; font-size:13px; line-height:1.55; color:#c2c8d3; font-weight:400;">{esc(article.get("source", ""))}</p>

  <h2 style="margin:0 0 6px; font-size:18px; line-height:1.28; font-weight:700; color:#14284b;">【原段落】</h2>
  <p style="margin:0 0 18px; font-size:15px; line-height:1.58; color:#44587b; letter-spacing:0; word-spacing:normal; text-align:left; word-break:normal; overflow-wrap:normal;">{paragraph_html}</p>

  <h2 style="margin:0 0 6px; font-size:18px; line-height:1.28; font-weight:700; color:#14284b;">【长难句】</h2>
  <p style="margin:0 0 18px; font-size:15px; line-height:1.58; color:#1d2a44; letter-spacing:0; word-spacing:normal; text-align:left; word-break:normal; overflow-wrap:normal;">{esc(sentence)}</p>

  <h2 style="margin:0 0 6px; font-size:18px; line-height:1.28; font-weight:700; color:#14284b;">【分析】</h2>
  <p style="margin:0 0 8px; font-size:17px; line-height:1.75; font-weight:700; color:#14284b;">主干结构</p>
  <div style="margin-top:8px; margin-bottom:16px; padding:12px 14px; border-left:4px solid #c5daf7; background:#f6f8fc; font-size:16px; line-height:1.8; font-weight:700; color:#1d2a44;">{esc(main_structure)}</div>
  <p style="margin:0 0 14px; font-size:15px; line-height:1.62; color:#1d2a44;">{analysis_intro_html}</p>
  <p style="margin:0 0 6px; font-size:17px; line-height:1.28; font-weight:700; color:#14284b;">修饰成分</p>
  {modifier_html}

  <h2 style="margin:18px 0 6px; font-size:18px; line-height:1.28; font-weight:700; color:#14284b;">理解顺序</h2>
  {understanding_html}

  <h2 style="margin:18px 0 6px; font-size:18px; line-height:1.28; font-weight:700; color:#14284b;">【自然翻译】</h2>
  <p style="margin:0 0 18px; font-size:15px; line-height:1.62; color:#1d2a44;">{translation}</p>

  <h2 style="margin:18px 0 6px; font-size:18px; line-height:1.28; font-weight:700; color:#14284b;">【词汇与表达】</h2>
  {phrase_html}

  <h2 style="margin:18px 0 6px; font-size:18px; line-height:1.28; font-weight:700; color:#14284b;">【写作参考】</h2>
  {writing_html}
</section>
""".strip()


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
        if stripped[0].isdigit() and any(marker in stripped for marker in (".", "、")):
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
            current = {"term": term.strip(), "meaning": "", "note": ""}
        elif current is not None and (stripped.startswith("含义:") or stripped.startswith("含义：")):
            current["meaning"] = stripped.split(":", 1)[-1].split("：", 1)[-1].strip()
        elif current is not None and (stripped.startswith("说明:") or stripped.startswith("说明：")):
            current["note"] = stripped.split(":", 1)[-1].split("：", 1)[-1].strip()
        elif current is not None:
            current["note"] = (current["note"] + " " + stripped).strip()
    if current:
        items.append(current)
    return items


def render_breakdowns_html(breakdowns: list[SentenceBreakdown]) -> str:
    first = breakdowns[0]

    def esc(value: str) -> str:
        return html.escape(value)
    sections = "".join(_render_single_breakdown_html(item, index=index) for index, item in enumerate(breakdowns, start=1))
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(first.title)}</title>
  <style>{CSS}</style>
</head>
<body>
  <main class="page">
    <div class="eyebrow">English Learning · {esc(first.source)}</div>
    <h1>外刊每日一句 | 长难句拆解</h1>
    {sections}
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
        <div class="item">
          <p><strong>{sub_index}. {esc(item.label)}</strong></p>
          <p>{esc(item.text)}</p>
          <p><span class="label">修饰对象：</span> {esc(item.target)}</p>
          <p><span class="label">说明：</span> {esc(item.note)}</p>
        </div>
        """
        for sub_index, item in enumerate(breakdown.modifiers, start=1)
    )
    steps_html = "".join(f"<li>{esc(step)}</li>" for step in breakdown.understanding_steps)
    phrases_html = "".join(
        f"""
        <div class="item">
          <p><strong>{sub_index}. {esc(item.phrase)}</strong></p>
          <p><span class="label">含义：</span> {esc(item.meaning)}</p>
          <p><span class="label">说明：</span> {esc(item.note)}</p>
        </div>
        """
        for sub_index, item in enumerate(breakdown.phrases, start=1)
    )
    writing_html = "".join(f"<li>{esc(item)}</li>" for item in breakdown.writing_tips)
    return f"""
    <div class="section-title">文章来源</div>
    <p>{esc(breakdown.title)}<br><span class="muted">{esc(breakdown.source)}</span></p>

    <div class="section-title">【原段落】</div>
    <p><span class="highlight">{esc(breakdown.paragraph)}</span></p>

    <div class="section-title">【段落语境】</div>
    <p>{esc(breakdown.context)}</p>

    <div class="section-title">【长难句 {index}】</div>
    <p>{esc(breakdown.sentence)}</p>

    <div class="section-title">【分析】</div>
    <p><strong>主干结构</strong></p>
    <div class="main-structure">{esc(breakdown.main_structure)}</div>

    <p class="section-title">修饰成分</p>
    {modifiers_html}

    <p class="section-title">理解顺序</p>
    <ol>{steps_html}</ol>

    <div class="section-title">【自然翻译】</div>
    <p>{esc(breakdown.natural_translation)}</p>

    <div class="section-title">【词汇与表达】</div>
    {phrases_html}

    <div class="section-title">【写作参考】</div>
    <ol>{writing_html}</ol>
    """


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
