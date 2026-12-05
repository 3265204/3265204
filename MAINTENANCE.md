# Profile 维护

个人主页由本仓库的 README 和 SVG 图片组成。

1. 编辑 `projects.json`，更新项目名称、分类、说明、链接或归档状态。
2. 在仓库根目录运行 `python render_profile.py`，生成 README 和 `assets/` 中的 SVG。
3. 提交并推送到 `main` 分支。

首屏动画和卡片样式定义在 `render_profile.py`。生成器仅依赖 Python 标准库，所有图片均存储在当前仓库。
