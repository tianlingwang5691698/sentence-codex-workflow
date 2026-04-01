# 运行与配置

## 环境要求

- Python 3.10+
- 能访问外网
- 如果要用 OpenAI，提高筛句和拆解质量，需要 `OPENAI_API_KEY`
- 如果要发微信草稿箱，需要 `WECHAT_APP_ID` 和 `WECHAT_APP_SECRET`

## 环境变量

来自 `.env.example`：

- `OPENAI_API_KEY`
- `OPENAI_MODEL`
- `WECHAT_APP_ID`
- `WECHAT_APP_SECRET`

常用补充：

- `WECHAT_AUTHOR`

## 基础运行

```bash
cd "/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow"
python3 -m scripts.workflow "https://example.com/article"
```

## 常用命令

分析前 3 句：

```bash
python3 -m scripts.workflow "https://example.com/article" --analyze-top 3
```

只分析指定 rank：

```bash
python3 -m scripts.workflow "https://example.com/article" --select-ranks 1,3
```

运行后不自动打开选句页：

```bash
python3 -m scripts.workflow "https://example.com/article" --no-open-review
```

运行后直接发布微信草稿：

```bash
python3 -m scripts.workflow "https://example.com/article" --publish-wechat
```

## 本地预览服务

启动：

```bash
python3 -m scripts.editor_server --host 0.0.0.0 --port 8765
```

默认接口：

```text
http://127.0.0.1:8765/api/render-preview
http://127.0.0.1:8765/api/publish-draft
```

说明：

- 页面上的“生成预览”调用 `/api/render-preview`
- 页面上的“发送草稿箱”调用 `/api/publish-draft`
- 这个服务不是首页网站，所以浏览器直接 GET 常见会返回 `501`

## 运行时注意点

- 工作流每次会清掉旧的 `outputs/` 内容
- 如果抓不到主图，流程会直接失败
- 如果没有 OpenAI Key，会自动回退到启发式模式
