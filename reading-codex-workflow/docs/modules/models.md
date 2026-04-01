# 模块文档：数据模型

对应文件：
[scripts/models.py](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/scripts/models.py)

## 负责什么

这个模块定义整个项目的核心数据结构。

## 当前主要数据类

### `Article`

表示抓取后的文章，字段包括：

- URL
- 标题
- 来源
- 日期
- 正文
- 段落数组
- 主图 URL
- 主题 ID
- section 可见性
- layout 内容
- 音频相关字段

### `SelectedSentence`

表示候选句，字段包括：

- 句子
- 原因
- 分数
- 排名
- 标签

### `ModifierItem`

表示修饰成分卡片。

### `PhraseItem`

表示重点词组卡片，当前除了基础字段，还支持：

- `collocation`
- `recommend_memorize`
- `asset_tags`

### `SentenceBreakdown`

表示一条长难句完整拆解结果。

### `WorkflowPaths`

表示当前这轮工作流的所有文件路径。

## 数据流位置

### `Article`

来源：

- `article_fetcher.py`

使用方：

- `workflow.py`
- `render_wechat.py`
- `wechat_draft_layout.py`
- `editor_server.py`

### `SelectedSentence`

来源：

- `analysis_engine.py`

使用方：

- `workflow.py`
- `render_wechat.py`

### `SentenceBreakdown`

来源：

- `analysis_engine.py`

使用方：

- `render_wechat.py`
- `workflow.py`

## 当前容易牵一发动全身的字段

- `Article.theme_id`
- `Article.layout_content`
- `Article.section_visibility`
- `PhraseItem.collocation`
- `PhraseItem.recommend_memorize`
- `PhraseItem.asset_tags`

## 常见改动场景

### 想给真实微信草稿增加新的内容区块

通常要一起改：

- `models.py`
- `analysis_engine.py`
- `wechat_draft_layout.py`

### 想给文章增加新的排版控制字段

通常要一起改：

- `models.py`
- `workflow.py`
- `wechat_draft_layout.py`

## 你什么时候改这里

- 需要给 `article.json` 加新字段
- 需要给拆解结果加新字段
- 渲染层和分析层之间的数据结构不够用了

## 改这里时要注意

- 一旦改字段，通常要同时检查：
  - `analysis_engine.py`
  - `render_wechat.py`
  - `wechat_draft_layout.py`
  - 已写入 JSON 的地方

## 修改 checklist

- `to_dict()` 是否同步更新
- JSON 输出是否还能被旧页面读取
- 默认值是否安全
- 是否需要补文档
