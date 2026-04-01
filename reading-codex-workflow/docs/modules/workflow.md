# 模块文档：工作流编排

对应文件：
[scripts/workflow.py](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/scripts/workflow.py)

## 负责什么

这个模块是总调度器，负责串起完整流程：

1. 读取环境变量
2. 抓取文章
3. 自动推荐主题
4. 创建输出目录
5. 下载封面
6. 选候选句
7. 生成选句页
8. 选中句子并生成拆解
9. 生成 HTML / Markdown 输出
10. 可选发布微信草稿

## 关键函数

### `run(...)`

核心入口。大多数业务变化都从这里串起来。

### `build_paths(...)`

生成本轮运行的所有输出文件路径。

### `_recommend_layout_theme(article)`

根据文章来源和内容自动选主题，当前要和另一个 `Wechat-reading-project` 保持一致。

### `_choose_sentences(...)`

决定是按 `--analyze-top` 还是按 `--select-ranks` 来选句。

### `_clear_previous_outputs(...)`

清理旧输出目录。

## 当前重要行为

- 每次运行先清空旧 `outputs/`
- 默认自动打开 `sentence_review.html`
- 会把主题推荐信息写进 `article.json`
- 如果 `publish_wechat=True`，会直接调用微信发布

## 输入

- 文章链接 `url`
- 项目根目录 `root`
- 发布开关 `publish_wechat`
- 作者名 `author`
- 候选句数量 `candidate_count`
- 自动分析数量 `analyze_top`
- 指定排名 `select_ranks`

## 输出

- `article.json`
- `selected_sentences.json`
- `sentence_review.html`
- `breakdown.json`
- `breakdown.md`
- `wechat_article.html`
- 封面图片文件

发布成功时还会写：

- `wechat_publish.json`

## 依赖模块

- `article_fetcher.py`
- `analysis_engine.py`
- `render_wechat.py`
- `wechat_api.py`
- `models.py`

## 典型控制链路

```text
workflow.run
  -> fetch_article
  -> _recommend_layout_theme
  -> build_paths
  -> _write_cover_asset
  -> select_sentences
  -> render_sentence_review_html
  -> create_breakdown
  -> render_breakdowns_markdown
  -> render_breakdowns_html
  -> publish_to_wechat(可选)
```

## 当前 CLI 维护点

这里适合维护的主要是：

- 参数默认值
- 是否自动开页
- 输出目录策略
- 主题选择规则
- 自动发布时机

## 常见改动场景

### 想保留历史输出，不要每次删旧目录

改：

- `_clear_previous_outputs(...)`

### 想让不同来源走不同默认主题

改：

- `_recommend_layout_theme(article)`

### 想让流程结束后自动打开别的页面

改：

- `main()` 里对 `review_html` 的打开逻辑

## 改完这里要联查

- [article_fetcher.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/article_fetcher.md)
- [analysis_engine.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/analysis_engine.md)
- [render_wechat.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/render_wechat.md)

## 你什么时候改这里

- 想新增 CLI 参数
- 想改默认打开行为
- 想保留多个历史输出而不是清空
- 想调整自动选主题规则
- 想改默认的分析句数或选句策略

## 不建议在这里改的内容

- 不要在这里直接写抓文规则
- 不要在这里直接写分析细节
- 不要在这里直接写 HTML 版式

这些应该分别去：

- `article_fetcher.py`
- `analysis_engine.py`
- `render_wechat.py` / `wechat_draft_layout.py`

## 修改 checklist

- 是否影响输出文件命名
- 是否影响 `article.json` 字段
- 是否影响选句页自动打开
- 是否影响微信自动发布
- 是否需要同步另一项目的主题推荐规则
