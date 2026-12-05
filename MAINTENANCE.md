# Profile 维护

个人主页由本仓库的 README 和 SVG 图片组成。

1. 编辑 `projects.json` 中的 `groups`，按功能添加、移动或更新项目。已归档的项目可以在原分类中保留，并设置 `status` 为“已归档”。仅归档项目的分类放在 `archived_groups`。
2. 在仓库根目录运行 `python render_profile.py`，生成 README 和 `assets/` 中的分类、树枝与项目卡片。
3. 提交并推送到 `main` 分支。

首屏动画、树状结构和卡片样式定义在 `render_profile.py`。生成器仅依赖 Python 标准库，所有图片均存储在当前仓库。
