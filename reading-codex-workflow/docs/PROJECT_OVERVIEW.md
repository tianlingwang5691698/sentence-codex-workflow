# 项目总览

## 项目目标

这个项目把一篇英文文章链接转成一套适合中文用户学习的长难句材料，并接到本地编辑和微信草稿箱发布流程里。

当前工作流是：

1. 抓文章
2. 提取正文和主图
3. 选候选长难句
4. 生成拆解稿
5. 生成选句页和预览页
6. 手动编辑后发送到微信草稿箱

## 当前目录结构

```text
reading-codex-workflow/
├── README.md
├── AGENTS.md
├── .env
├── .env.example
├── outputs/
├── scripts/
│   ├── workflow.py
│   ├── article_fetcher.py
│   ├── analysis_engine.py
│   ├── models.py
│   ├── render_wechat.py
│   ├── wechat_draft_layout.py
│   ├── editor_server.py
│   └── wechat_api.py
└── docs/
    ├── PROJECT_OVERVIEW.md
    ├── MODULE_INDEX.md
    ├── RUN_AND_CONFIG.md
    ├── OUTPUTS.md
    └── modules/
```

## 模块分层

### 第一层：流程编排

- `scripts/workflow.py`

负责把所有模块串起来，控制一次完整运行会生成哪些文件、自动打开什么页面、是否发布到微信。

### 第二层：数据来源和分析

- `scripts/article_fetcher.py`
- `scripts/analysis_engine.py`
- `scripts/models.py`

这层负责把“网页”变成“结构化文章”，再把“文章”变成“候选长难句”和“长难句拆解数据”。

### 第三层：页面和成稿渲染

- `scripts/render_wechat.py`
- `scripts/wechat_draft_layout.py`

这层负责把结构化数据变成：

- 选句页
- 本地预览 HTML
- 微信真实草稿 HTML

### 第四层：服务与发布

- `scripts/editor_server.py`
- `scripts/wechat_api.py`

这层负责提供本地接口，以及把真实草稿送到微信草稿箱。

## 当前几个重要约束

- 项目运行时会清空旧的 `outputs/` 目录，只保留最新一轮结果
- 微信发布依赖真实封面图，抓不到图会失败
- 未配置 `OPENAI_API_KEY` 时会回退到启发式规则，能跑通，但内容质量会弱
- 真实微信草稿排版和预览排版不是同一套渲染路径，要分开看

## 当前已知设计决策

- `VOA / Learning English` 来源默认走更稳妥的 `sage` 主题
- 科技 / AI / 政策 / 社媒监管类新闻默认更偏 `graphite`
- 真实微信草稿的最终样式以 `scripts/wechat_draft_layout.py` 为准
- 选句页里的“生成预览 / 发送草稿箱”依赖本地 `editor_server`

## 后续维护建议

- 改逻辑前先判断属于哪个模块，不要直接在总流程里硬改
- 涉及视觉样式时，优先改 `wechat_draft_layout.py`，不要把颜色散落回 `workflow.py`
- 涉及来源站点兼容时，优先改 `article_fetcher.py`
- 涉及教学质量时，优先改 `analysis_engine.py`
