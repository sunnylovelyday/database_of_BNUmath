# BNU_math 网站

首次发布：在 Settings → Pages → Build and deployment 中将 Source 设为 GitHub Actions，合并网站 PR 到 main 后等待工作流完成。也可手动运行 workflow_dispatch。

网址：https://sunnylovelyday.github.io/database_of_BNUmath/

网站按当前文件夹层级浏览，支持关键词搜索、分类和课程筛选，搜索时自动展开匹配目录。考试题目按“学期／课程／年级”等新版层级展示，课程筛选使用课程名，也兼容旧的“课程／文件”层级。

PDF 会随页面一起部署到 GitHub Pages，链接使用站点相对路径，例如 `./考试题目/[1]大一上/[1-1]数学分析1/文件.pdf`。文件由 github.io 提供，使用 PDF 内容类型，让支持 PDF 的浏览器直接阅读。线上其他格式使用 GitHub raw 地址下载，不复制到 Pages；本机通过 `localhost` 或 `127.0.0.1` 预览时，这些文件使用本地相对路径。

目录通过 `python scripts/build_catalog.py` 扫描工作区中的 `考试题目`、`教材答案` 和 `其他资料` 生成，跳过隐藏文件及符号链接。其他文件夹（包括旧目录和 LaTeX 源码）不会被收录。本机生成时会包含这些目录中尚未加入 Git 的文件；上线时需要将资料文件一并提交，因为部署工作流会从检出的仓库内容重新生成目录。

工作流获取 LFS 原文件，校验 PDF 文件头，并保留嵌套路径复制 PDF；不发布 Git 元数据。构建超过 950 MB 会报错，预留 GitHub Pages 1 GB 大小限制的余量。增加大量资料时需关注构建包大小。

站点无需登录或个人访问令牌。main 更新后会重新生成目录并部署。部署前本地运行目录生成脚本，可用 `python -m http.server 8000` 预览。

可运行 `python -m unittest discover -s tests` 和 `node tests/test_frontend.cjs`，检查目录生成、课程筛选和链接编码。
