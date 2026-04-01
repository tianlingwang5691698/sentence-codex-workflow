# 输出目录说明

## 输出位置

每次运行都会生成一个新的时间戳目录：

```text
outputs/YYYYMMDD-HHMMSS-article-slug/
```

## 常见文件

### `article.json`

抓取后的文章结构化结果，包含：

- 标题
- 来源
- 日期
- 正文段落
- 主图路径
- 输出目录
- 主题推荐信息

### `selected_sentences.json`

候选长难句列表，包含：

- 句子文本
- 排名
- 分数
- 标签
- 选句原因

### `sentence_review.html`

手动选句和编辑入口页。这个页面里可以：

- 看候选句
- 点选某一句进入 5-9
- 粘贴人工拆解
- 生成预览
- 发送草稿箱

### `breakdown.json`

结构化拆解结果。适合程序继续处理。

### `breakdown.md`

Markdown 版拆解结果。适合人工读和复制。

### `wechat_article.html`

自动产出的 HTML 成稿，偏旧渲染路径。

### `manual_publish_wechat.html`

从本地编辑页发草稿箱时生成的真实微信草稿 HTML。

### `manual_publish_result.json`

手动发布后的结果信息，通常包含：

- `media_id`
- `title`
- `inline_image_url`
- `cover_path`

### `wechat_publish.json`

走自动发布流程时保存的微信草稿结果。

## 输出文件之间的关系

- `article.json` 是基础输入
- `selected_sentences.json` 基于文章正文生成
- `sentence_review.html` 基于文章和候选句生成
- `breakdown.json` / `breakdown.md` 基于选中的句子生成
- `manual_publish_wechat.html` 基于编辑页里提交的人工内容生成

## 当前约束

- 项目默认只保留最新一轮输出
- 不适合把 `outputs/` 当历史数据库长期保存
