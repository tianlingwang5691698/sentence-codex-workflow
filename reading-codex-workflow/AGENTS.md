This project is used to turn article links into English reading materials.

Rules:
- Only design and edit the final WeChat draft output driven by `render_manual_wechat_html` and related WeChat-only helpers; if the work drifts into webpage HTML or browser-preview styling, stop immediately.
- When the user provides an article link, do not automatically open the source page; after a fresh run finishes, only open the latest sentence review input page.
- Keep the manual review step: the user selects the sentence and pastes the analysis content before final preview or publishing.
- Never skip the sentence-selection and pasted-analysis step unless the user explicitly asks to skip it.
- Before opening any newly generated page, clear old outputs, old preview files, and old preview cache from the project workflow.
- As soon as a fresh run finishes, immediately open the latest sentence review input page.
- Do not automatically open the final WeChat article page.
- The user chooses the sentence, pastes the analysis, and clicks preview manually.
- Only open the final WeChat article page when the user explicitly asks to inspect it.
- Prefer news or commentary articles with clear structure.
- Extract clean article text before analysis.
- Select 1 to 3 high-value long sentences for teaching.
- Prefer sentences with clauses, participles, prepositional phrase stacking, appositives, or inversion.
- Output should be concise and suitable for reading practice.
- Treat the final output as a real WeChat mobile article draft, not a generic webpage.
- Do not repeat the manually filled Chinese publish title inside the body.
- Keep the English original title only once when needed, and avoid repeating WeChat system metadata.
- Do not output original-link sections, ad-like copy, or unrelated boilerplate.
- Keep English left-aligned, natural, and readable on mobile.
- Vocabulary output should favor teachable collocations and support per-card fields such as meaning, note, common collocation, and whether it is worth memorizing.
- For sentence analysis, use this order:
  1. 原句
  2. 主干
  3. 修饰成分
  4. 语法分析
  5. 重点词组
  6. 翻译
- Keep the writing mobile-friendly.
