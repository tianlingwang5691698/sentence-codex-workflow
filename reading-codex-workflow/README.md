# Reading Codex Workflow

这个项目用于把一篇英文文章链接处理成一套长难句教学工作流，当前功能状态包括：

- 抓取文章正文和主图
- 选出适合教学的长难句
- 生成长难句拆解内容
- 打开本地编辑页
- 生成预览页
- 发送到微信草稿箱

这次文档已经按模块拆开，不再把所有说明混在一个总文件里。

## 文档入口

- 项目总览：[docs/PROJECT_OVERVIEW.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/PROJECT_OVERVIEW.md)
- 模块索引：[docs/MODULE_INDEX.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/MODULE_INDEX.md)
- 运行与配置：[docs/RUN_AND_CONFIG.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/RUN_AND_CONFIG.md)
- 输出目录说明：[docs/OUTPUTS.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/OUTPUTS.md)
- 修改指南：[docs/CHANGE_GUIDE.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/CHANGE_GUIDE.md)

## 模块文档

- 工作流编排：[docs/modules/workflow.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/workflow.md)
- 文章抓取：[docs/modules/article_fetcher.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/article_fetcher.md)
- 长难句分析：[docs/modules/analysis_engine.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/analysis_engine.md)
- 数据模型：[docs/modules/models.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/models.md)
- 页面渲染：[docs/modules/render_wechat.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/render_wechat.md)
- 微信真实草稿排版：[docs/modules/wechat_draft_layout.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/wechat_draft_layout.md)
- 本地编辑服务：[docs/modules/editor_server.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/editor_server.md)
- 微信接口封装：[docs/modules/wechat_api.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/wechat_api.md)

## 你后面怎么改

- 如果要改流程顺序、输出步骤、自动开页、自动选主题：看 `workflow.md`
- 如果要改网页正文抓取、VOA 清洗、主图提取：看 `article_fetcher.md`
- 如果要改筛句逻辑、拆句逻辑、OpenAI 回退规则：看 `analysis_engine.md`
- 如果要改选句页、预览页、旧 HTML 输出：看 `render_wechat.md`
- 如果要改微信真实草稿的版式、主题、卡片、颜色：看 `wechat_draft_layout.md`
- 如果要改本地预览接口、发送草稿箱接口：看 `editor_server.md`
- 如果要改微信 token、素材上传、草稿发布：看 `wechat_api.md`

## 说明

- 这次只重整文档，不改变当前项目功能状态。
- 后续如果你要继续模块化代码，也可以直接按这些文档边界拆分。
