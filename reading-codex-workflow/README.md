# Reading Codex Workflow

这个项目把一篇英文文章链接处理成一套可发布的阅读材料，保留的核心流程包括：

- 文章抓取
- 长难句筛选
- 长难句分析
- 本地预览
- 微信草稿发布

## 项目结构

- `scripts/` 核心流程代码
- `.env.example` 环境变量模板
- `.env` 本地私有配置，不应提交
- `outputs/` 每次运行自动生成的结果目录
- `.agents/` 项目内协作说明与技能文档

## 运行要求

- Python 3.10+
- 可访问外网，用于抓取文章；如启用 OpenAI 或微信发布，也需要相应网络访问
- 如需更高质量的筛句和拆解，配置 `OPENAI_API_KEY`
- 如需发送到微信草稿箱，配置 `WECHAT_APP_ID` 和 `WECHAT_APP_SECRET`

## 快速开始

在项目根目录运行：

```bash
cp .env.example .env
python3 -m scripts.workflow "https://example.com/article"
```

如果文章没有可用主图，流程会直接失败，因为微信封面上传依赖真实图片。

## 常用命令

基础运行：

```bash
python3 -m scripts.workflow "https://example.com/article"
```

分析前 3 个候选句：

```bash
python3 -m scripts.workflow "https://example.com/article" --analyze-top 3
```

只分析指定排名：

```bash
python3 -m scripts.workflow "https://example.com/article" --select-ranks 1,3
```

生成后自动发布到微信草稿箱：

```bash
python3 -m scripts.workflow "https://example.com/article" --publish-wechat
```

## 本地预览

工作流运行后，会在对应输出目录生成 `sentence_review.html`。

如果需要手动编辑预览页里的内容并发送草稿箱，可以先启动本地服务：

```bash
python3 -m scripts.editor_server
```

默认地址：

```text
http://127.0.0.1:8765
```

## 输出内容

每次运行都会在 `outputs/` 下新建一个时间戳目录，常见文件包括：

- `article.json`
- `selected_sentences.json`
- `sentence_review.html`
- `breakdown.json`
- `breakdown.md`
- `wechat_article.html`
- `cover.jpg` / `cover.png`
- `wechat_publish.json` 或 `manual_publish_result.json`（仅在发布相关流程成功时出现）

## 环境变量

`.env.example` 中的变量：

- `OPENAI_API_KEY`
- `OPENAI_MODEL`
- `WECHAT_APP_ID`
- `WECHAT_APP_SECRET`

可选补充：

- `WECHAT_AUTHOR`，用于手动预览发布时覆盖默认作者名

## 说明

- 文章抓取使用轻量 HTML 解析，对标准新闻 / 评论类网页效果最好。
- 未配置 `OPENAI_API_KEY` 时，会回退到本地启发式规则，仍可运行，但筛句和分析质量会弱一些。
- `outputs/` 属于运行产物，迁移或提交代码时通常不需要保留历史内容。
