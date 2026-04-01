# 模块文档：文章抓取

对应文件：
[scripts/article_fetcher.py](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/scripts/article_fetcher.py)

## 负责什么

把网页 URL 变成结构化 `Article` 对象。

它负责：

- 下载网页 HTML
- 解析标题、来源、日期
- 抽正文段落
- 找主图
- 清洗噪音段落
- 对特定站点做兼容处理

## 关键函数

### `fetch_article(url, timeout=20)`

主入口。优先抓网页，失败时对 `The Guardian` 会走备用 API。

### `_fetch_guardian_article(url, timeout)`

Guardian 专用兜底抓取。

### `download_binary(url, timeout=30)`

下载图片等二进制文件。

### `_clean_paragraphs(...)`

正文清洗入口。

### `_trim_voa_learning_english_noise(...)`

清理 `VOA / Learning English` 页面底部词汇区、噪音内容。

## 当前重要站点逻辑

### VOA / Learning English

- 不把下方词汇表当正文
- 会尽量只保留真正文章段落

### The Guardian

- 网页抓取失败时会走 Guardian Content API
- 更稳定地拿标题、正文和缩略图

## 输入

- 文章 URL
- 可选超时参数

## 输出

返回 `Article` 对象，核心字段包括：

- `title`
- `source`
- `date`
- `body`
- `paragraphs`
- `image_url`

## 依赖模块

- `models.py`

## 当前解析来源优先级

### 标题

- `ld+json`
- `og:title`
- `twitter:title`
- `<title>`

### 来源

- `ld+json.publisher`
- `og:site_name`
- `application-name`

### 日期

- `ld+json.datePublished`
- `article:published_time`
- 其他 meta 字段

### 图片

- `ld+json.image`
- `og:image`
- `twitter:image`

## 典型清洗职责

- 去重段落
- 去掉太短段落
- 去掉订阅、广告、相关阅读、cookie 提示
- 对站点特定噪音做裁剪

## 常见改动场景

### 新网站能抓到标题，但正文混乱

优先改：

- `_is_good_paragraph(...)`
- `_clean_paragraphs(...)`

### 抓到正文但带了词汇区、FAQ、作者介绍

优先改：

- 来源站点专属清洗函数

### Guardian 网页偶发失败

优先检查：

- `_fetch_guardian_article(...)`

## 改完这里要联查

- [analysis_engine.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/analysis_engine.md)
- [workflow.md](/Users/wangtianlong/资料1/工作流/codex工作流-长难句/reading-codex-workflow/docs/modules/workflow.md)

## 你什么时候改这里

- 新来源网站抓不全
- 段落里混入了订阅、相关阅读、词汇区
- 主图没抓到
- 日期或来源解析错了

## 改这里时要注意

- 先改清洗，不要先改后面的分析逻辑
- 优先把输入文章变干净，后续筛句和排版都会更稳定

## 修改 checklist

- 抓出来的 `paragraphs` 是否干净
- `body` 是否仍然按段落双换行拼接
- `image_url` 是否可下载
- 是否影响 VOA / Guardian 已有兼容
