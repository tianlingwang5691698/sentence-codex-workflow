# 模块文档：微信真实草稿排版

对应文件：
[scripts/wechat_draft_layout.py](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/scripts/wechat_draft_layout.py)

## 负责什么

这个模块是“真实微信草稿排版引擎”。

它决定：

- 真实微信草稿长什么样
- 主题颜色怎么选
- section 标签怎么排
- 主干结构框、修饰卡片、词组卡片怎么排
- 手动输入的 Markdown 风格内容怎么解析成页面块

## 当前重要入口

### `get_wechat_theme(theme_name)`

根据 `theme_id` 取主题。

### `render_manual_wechat_html(payload, inline_image_url="", body_image_urls=None)`

生成真实微信草稿 HTML 的主入口。

### `parse_manual_draft_content(payload)`

把编辑页里粘贴的 5-9 内容解析成结构化内容。

### `build_manual_draft_blocks(...)`

把结构化内容组装成页面块。

### `render_wechat_layout_document(...)`

把通用布局文档渲染成最终 HTML。

## 当前主题系统

当前有 3 个主题：

- `sage`
- `editorial`
- `graphite`

主题推荐逻辑不在这里，在：
[workflow.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/workflow.md)

## 输入

主要输入是编辑页回传的 `payload`，里面包含：

- `article`
- `sentence`
- `paragraph`
- `raw_content`

以及发布时注入的：

- `inline_image_url`

## 输出

输出是真实可投到微信草稿箱的 HTML 字符串。

## 内部结构分层

### 第 1 层：主题

- `WeChatTheme`
- `WECHAT_THEMES`

### 第 2 层：文档结构

- `LayoutBlock`
- `WeChatLayoutDocument`
- `ManualDraftDocument`

### 第 3 层：解析

- `parse_manual_draft_content(...)`
- `_parse_manual_sections(...)`
- `_parse_analysis_block(...)`
- `_parse_phrase_items(...)`

### 第 4 层：渲染

- `render_manual_wechat_html(...)`
- `render_wechat_layout_document(...)`
- 大量 `_render_*` 样式函数

## 当前适合修改的内容

- 胶囊 section 标题
- 来源行字体
- 主干结构框
- 修饰成分卡片
- 词组卡片
- 主题颜色
- 不同主题下的圆角、边框、背景

## 当前不适合修改的内容

- 候选句选择逻辑
- 站点抓文逻辑
- 微信 API 调用

## 常见改动场景

### 微信草稿里颜色乱、不统一

优先改：

- 主题 token
- `_render_section_label`
- `_render_callout_style`
- `_render_manual_*card_style`

### 主干结构或修饰成分排错

优先改：

- `_parse_analysis_block`
- `build_manual_draft_blocks`
- `_render_block_html`

### 词组卡片要增加新字段

通常要一起改：

- `models.py`
- `_parse_phrase_items`
- `_render_manual_phrase_card`

## 改完这里要联查

- [render_wechat.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/render_wechat.md)
- [models.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/models.md)

## 当前这层已经负责的事情

- 图片下方来源行样式
- 原段落高亮
- 分析 section
- 主干结构框
- 修饰成分卡片
- 重点词组卡片
- 理解顺序 / 自然翻译 / 写作参考
- VOA 词汇类卡片特殊处理

## 你什么时候改这里

- 想改真实微信草稿的视觉风格
- 想统一颜色、圆角、卡片边框
- 想改修饰成分卡片样式
- 想改 section 标签
- 想改来源、日期、封面下方信息
- 想改手动稿解析格式

## 当前维护原则

- 真实草稿样式优先在这里统一
- 不要把颜色散落回 `render_wechat.py`
- 同一主题下尽量所有块都走同一套 token

## 修改 checklist

- `sage / editorial / graphite` 三个主题是否都还能工作
- 真实草稿是否仍能发微信
- 主干结构、修饰成分、词组卡片是否都还在
- 手动稿解析是否兼容旧格式
