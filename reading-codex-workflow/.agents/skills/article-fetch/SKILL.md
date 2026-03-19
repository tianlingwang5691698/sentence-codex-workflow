---
name: article-fetch
description: Fetch and clean article content from a provided web link, returning the title, source, date if visible, and main body text.
---

# Purpose
Extract usable article text from a webpage link for reading and sentence analysis.

# When to use
Use this skill when the user provides a webpage link and wants reading practice, article analysis, or sentence breakdown.

# Workflow
1. Open the provided link.
2. Identify the article title.
3. Extract the main article body.
4. Ignore navigation, ads, footers, and unrelated page text.
5. If visible, include source and date.
6. Return clean text suitable for downstream sentence selection.

# Rules
- Keep the original English wording.
- Preserve paragraph order.
- Remove obvious boilerplate such as subscribe prompts, share text, related links, and repeated blocks.
- Do not summarize or rewrite the article.
- If the article text is incomplete, say so clearly.
- If source or date is not visible, write `Unknown`.

# Output format
标题：
来源：
日期：
正文：
