# 模块文档：长难句分析

对应文件：
[scripts/analysis_engine.py](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/scripts/analysis_engine.py)

## 负责什么

这个模块负责两件核心事：

1. 从正文里挑出值得教的长难句
2. 把选中的句子拆成教学内容

## 核心入口

### `select_sentences(body, max_count=3)`

返回候选句列表。

- 有 `OPENAI_API_KEY` 时，优先调用 OpenAI
- 没有时，走启发式规则

### `create_breakdown(title, source, paragraph, sentence)`

返回单句拆解结果。

- 有 OpenAI 时，生成更完整的教学内容
- 没有时，走启发式拆解

## 当前拆句逻辑

### `split_sentences(text)`

按段落分句，只保留看起来像“真正单句”的句子。

### `_should_attach_to_previous(...)`

当前固定返回 `False`。

这意味着：

- 不再把 `... relax. But ...` 这种两句并成一句
- 候选句更严格地保持为单句

### `_looks_like_single_sentence(text)`

用标点边界判断这是不是一整句，而不是多句拼接。

## OpenAI 与回退

### OpenAI 模式

- 选句：`_select_sentences_with_openai`
- 拆解：`_breakdown_with_openai`

### 启发式模式

- 选句：`_select_sentences_heuristic`
- 拆解：`_heuristic_breakdown`

## 输入

### 选句阶段

- 文章正文 `body`

### 拆解阶段

- `title`
- `source`
- `paragraph`
- `sentence`

## 输出

### 选句输出

返回 `list[SelectedSentence]`

### 拆解输出

返回 `SentenceBreakdown`

字段包括：

- 主干结构
- 修饰成分
- 理解顺序
- 自然翻译
- 重点词组
- 写作参考

## 依赖模块

- `models.py`
- OpenAI Responses API

## 当前评分重点

启发式筛句偏向这些特征：

- 从句
- 非谓语
- 介词短语堆叠
- 信息密度高
- 写作可迁移

## 当前拆解质量边界

### 有 OpenAI

- 更适合正式产出
- 词组和修饰成分通常更靠谱

### 无 OpenAI

- 可以跑通
- 但更容易出现碎词组、泛化修饰成分、翻译偏模板化

## 常见改动场景

### 候选句把两句话拼成一句

先看：

- `split_sentences`
- `_looks_like_single_sentence`

### 候选句太短，教学价值低

先看：

- `_score_sentence`
- `_select_sentences_heuristic`

### 词组抽取太碎

先看：

- `_guess_phrases`
- OpenAI prompt 里的 phrase 约束

### 修饰成分全写成“补充背景”

先看：

- `_guess_modifiers`
- `_heuristic_breakdown`

## 改完这里要联查

- [render_wechat.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/render_wechat.md)
- [wechat_draft_layout.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/wechat_draft_layout.md)
- [models.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/models.md)

## 当前常见问题归属

下面这些都应该优先改这里：

- 候选句不是一句话
- 候选句太短或太碎
- 词组抽取成了垃圾碎片
- 修饰成分抓得不准
- 没有 OpenAI 时内容太弱

## 改这里时的原则

- 先保证句子选择正确
- 再提升拆解质量
- 不要把来源网站噪音处理硬塞到这里，那属于 `article_fetcher.py`

## 修改 checklist

- 结果是否仍然只选真正单句
- `SelectedSentence.rank` 是否稳定
- `SentenceBreakdown` 字段是否完整
- 无 OpenAI 时是否还能跑通
