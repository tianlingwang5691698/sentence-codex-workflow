# 模块文档：页面渲染

对应文件：
[scripts/render_wechat.py](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/scripts/render_wechat.py)

## 负责什么

这个模块负责项目里的 HTML 输出和页面渲染入口。

当前主要包括：

- 句子候选页 `sentence_review.html`
- 自动生成的预览页
- 自动生成的 HTML 成稿
- 调用真实微信草稿渲染入口

## 当前角色定位

它更像一个“页面入口层”：

- 页面数据从这里进
- 具体真实草稿主题渲染已经委托给 `wechat_draft_layout.py`

## 当前重要函数

### `get_editor_api_base()`

统一本地编辑服务接口地址，当前默认：

```text
http://127.0.0.1:8765/api
```

### `render_manual_wechat_html(...)`

当前已经直接转给：

`wechat_draft_layout.render_manual_wechat_html(...)`

### `render_sentence_review_html(...)`

生成选句页。

### `render_manual_article_html(...)`

生成点击“生成预览”后打开的预览页。

## 输入

这个模块接收的通常是：

- `Article`
- `SelectedSentence`
- `SentenceBreakdown`
- 编辑页回传的 `payload`

## 输出

- `sentence_review.html`
- 本地预览 HTML
- `wechat_article.html`
- 真实草稿 HTML 的上层入口

## 依赖模块

- `models.py`
- `wechat_draft_layout.py`

## 当前职责边界

### 这里负责

- 选句页结构和按钮
- 编辑页输入区
- 预览页与本地服务的联动
- 一部分旧 HTML 输出

### 这里不负责

- 真实微信草稿的最终视觉 token
- 真实草稿的 section 样式
- 真实草稿卡片细节

这些已经下沉到：

- `wechat_draft_layout.py`

## 常见改动场景

### 页面上“生成预览”或“发送草稿箱”按钮异常

先看：

- `get_editor_api_base()`
- `render_sentence_review_html(...)`

### 想改选句页文案或交互

先看：

- `render_sentence_review_html(...)`

### 想改旧预览页结构

先看：

- `render_manual_article_html(...)`

## 改完这里要联查

- [editor_server.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/editor_server.md)
- [wechat_draft_layout.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/wechat_draft_layout.md)

## 这里适合改什么

- 选句页结构
- 编辑页按钮和交互
- 预览页接口地址
- 旧渲染路径的 HTML 布局

## 这里不适合改什么

- 不要把微信真实草稿的视觉细节都塞回这里
- 真实草稿的颜色、卡片、段落、主题，应优先改：
[wechat_draft_layout.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/wechat_draft_layout.md)

## 修改 checklist

- 页面里的本地接口地址是否还对
- 输出 HTML 文件名是否受影响
- 是否误改了真实草稿路径
- 是否需要同步更新编辑页提示文案
