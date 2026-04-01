# 修改指南

这份文档是给后续维护时快速定位用的。

## 按需求找模块

### 我想改抓文

看：
[article_fetcher.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/article_fetcher.md)

### 我想改选句

看：
[analysis_engine.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/analysis_engine.md)

### 我想改工作流顺序

看：
[workflow.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/workflow.md)

### 我想改选句页或预览页

看：
[render_wechat.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/render_wechat.md)

### 我想改真实微信草稿样式

看：
[wechat_draft_layout.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/wechat_draft_layout.md)

### 我想改本地服务

看：
[editor_server.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/editor_server.md)

### 我想改微信发布

看：
[wechat_api.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/wechat_api.md)

## 常见错误定位

### 候选句不是一句话

先查：

- `analysis_engine.py`

### VOA 词汇区混进正文

先查：

- `article_fetcher.py`

### 页面点“生成预览”报错

先查：

- `editor_server.py`
- `render_wechat.py`

### 微信草稿排版乱

先查：

- `wechat_draft_layout.py`

### 主题自动选择和另一个项目不一致

先查：

- `workflow.py`

## 建议改动顺序

1. 先确认需求属于哪个模块
2. 只改该模块和它直接依赖的模块
3. 跑一遍对应功能验证
4. 再补文档
