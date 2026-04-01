# 模块文档：本地编辑服务

对应文件：
[scripts/editor_server.py](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/scripts/editor_server.py)

## 负责什么

这个模块提供本地 HTTP 服务，供选句页调用。

当前主要接口：

- `/api/render-preview`
- `/api/publish-draft`

## 当前流程

### `/api/render-preview`

输入：

- `article`
- `sentence`
- `paragraph`
- `raw_content`

输出：

- 渲染后的预览 HTML

### `/api/publish-draft`

输入同上，但会进一步：

1. 读取封面图
2. 上传微信正文内图片
3. 生成真实微信草稿 HTML
4. 上传封面素材
5. 创建微信草稿
6. 把结果写回输出目录

## 当前重要函数

### `EditorHandler.do_POST`

路由分发入口。

### `_publish_draft(payload)`

手动发布真实草稿的主逻辑。

### `_build_digest(payload)`

生成草稿摘要。

## 输入

HTTP POST JSON，通常包含：

- `article`
- `sentence`
- `paragraph`
- `raw_content`

## 输出

### 预览接口

返回：

- `{"html": "..."}`

### 草稿发布接口

返回：

- `media_id`
- `title`

并落盘：

- `manual_publish_wechat.html`
- `manual_publish_result.json`

## 依赖模块

- `render_wechat.py`
- `wechat_api.py`

## 默认服务配置

- Host 默认 `127.0.0.1`
- Port 默认 `8765`

## 常见改动场景

### 页面显示 `Failed to fetch`

优先检查：

- 服务是否在 `8765` 监听
- 前端页面接口地址是否一致

### 发布成功，但输出目录没保存结果

优先检查：

- `_publish_draft(...)` 中 `output_dir` 写盘逻辑

### 想切换本机监听地址

改：

- `main()` 参数
- 启动命令

## 你什么时候改这里

- 页面点击“生成预览”报错
- 页面点击“发送草稿箱”报错
- 想改本地端口
- 想改接口协议
- 想改发布时保存哪些文件

## 修改 checklist

- `/api/render-preview` 是否仍可用
- `/api/publish-draft` 是否仍可用
- CORS 是否还正确
- 微信发布失败时异常是否能返回给页面
