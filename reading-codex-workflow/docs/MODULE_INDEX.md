# 模块索引

## 模块清单

| 模块 | 文件 | 作用 | 常见改动 |
| --- | --- | --- | --- |
| 工作流编排 | `scripts/workflow.py` | 串起整条流程，管理输出目录、选句、拆解、自动开页、自动选主题 | 改流程顺序、改默认行为、改 CLI 参数 |
| 文章抓取 | `scripts/article_fetcher.py` | 下载网页、解析标题/来源/日期/正文/主图 | 适配新网站、清洗噪音、修主图提取 |
| 长难句分析 | `scripts/analysis_engine.py` | 分句、筛句、拆解、OpenAI 调用、启发式回退 | 改候选句质量、改单句判断、改词组抽取 |
| 数据模型 | `scripts/models.py` | 定义文章、候选句、拆解结果、路径结构 | 增字段、改序列化结构 |
| 页面渲染 | `scripts/render_wechat.py` | 生成选句页、预览页、旧 HTML 成稿 | 改页面结构、接口地址、输出文件 |
| 微信真实草稿排版 | `scripts/wechat_draft_layout.py` | 真实微信草稿的主题、卡片、版式、手动稿解析 | 改真实草稿设计、改主题样式、改分析卡片布局 |
| 本地编辑服务 | `scripts/editor_server.py` | 提供本地 POST 接口，生成预览并发布草稿 | 改本地接口、端口、保存逻辑 |
| 微信接口封装 | `scripts/wechat_api.py` | 获取 token、上传图片、创建草稿 | 改微信 API 调用、调试发布问题 |

## 建议维护方式

### 你要改“功能流程”

先看：
[workflow.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/workflow.md)

### 你要改“抓文质量”

先看：
[article_fetcher.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/article_fetcher.md)

### 你要改“长难句质量”

先看：
[analysis_engine.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/analysis_engine.md)

### 你要改“预览页或选句页”

先看：
[render_wechat.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/render_wechat.md)

### 你要改“微信真实草稿的样式”

先看：
[wechat_draft_layout.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/wechat_draft_layout.md)

### 你要改“本地服务或发草稿箱”

先看：
[editor_server.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/editor_server.md)
[wechat_api.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/wechat_api.md)
