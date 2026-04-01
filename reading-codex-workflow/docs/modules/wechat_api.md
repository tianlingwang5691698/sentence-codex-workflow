# 模块文档：微信接口封装

对应文件：
[scripts/wechat_api.py](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/scripts/wechat_api.py)

## 负责什么

把微信官方接口包装成项目可直接调用的方法。

## 当前封装内容

### `WeChatClient.from_env()`

从环境变量读取：

- `WECHAT_APP_ID`
- `WECHAT_APP_SECRET`

### `get_access_token()`

获取公众号接口 token。

### `upload_inline_image(token, image_path)`

上传正文中的图片，返回正文图片 URL。

### `upload_cover_material(token, image_path)`

上传封面素材，返回 `media_id`。

### `add_draft(...)`

创建微信草稿。

## 当前依赖的微信接口

- `cgi-bin/token`
- `cgi-bin/media/uploadimg`
- `cgi-bin/material/add_material`
- `cgi-bin/draft/add`

## 输入

来自上游的主要输入有：

- `token`
- 图片路径
- 标题
- 作者
- 摘要
- HTML 内容
- 封面 `thumb_media_id`

## 输出

- access token
- 正文图片 URL
- 封面 `media_id`
- 草稿 `media_id`

## 被谁调用

- `workflow.py`
- `editor_server.py`

## 常见改动场景

### token 拿不到

优先检查：

- `WECHAT_APP_ID`
- `WECHAT_APP_SECRET`

### 正文图片能上传，封面失败

优先检查：

- `upload_cover_material(...)`

### 草稿创建失败

优先检查：

- `add_draft(...)`
- HTML 内容是否被微信拒绝

## 你什么时候改这里

- 微信 token 获取失败
- 图片上传失败
- 草稿创建失败
- 微信接口字段有变

## 改这里时要注意

- 这是纯接口层，尽量不要塞页面逻辑
- 标题、摘要、HTML 内容怎么生成，优先在上游处理

## 修改 checklist

- 环境变量读取是否还兼容
- multipart 上传是否正常
- 微信返回错误时是否能保留原始报错
- 上游调用签名是否需要同步修改
