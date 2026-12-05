"""Render the profile README and its images from projects.json.

Uses only the Python standard library. The resulting SVGs work as ordinary
GitHub README images; the banner uses declarative CSS animation without scripts.
"""
from html import escape
import json
import math
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
FONT = "-apple-system, BlinkMacSystemFont, Segoe UI, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif"


def particle_banner(animated=True):
    """Compose three gently breathing orbital bands in a self-contained SVG."""
    rng = random.Random(3265204)
    palettes = ["#9cc5ff", "#b0a1fa", "#e0edff", "#70c6ee"]
    layers = []
    for layer in range(3):
        dots = []
        for _ in range(160 if layer < 2 else 96):
            angle = rng.uniform(0, math.tau)
            radius = rng.uniform(0.63, 1.03) if layer < 2 else rng.uniform(0.2, 1.47)
            depth = rng.random()
            x = math.cos(angle) * radius
            y = math.sin(angle) * radius * (0.52 + 0.18 * depth)
            y += 0.095 * math.sin(angle * 2 + layer * 0.9)
            tilt = -0.26
            cx = 661 + 238 * (x * math.cos(tilt) - y * math.sin(tilt))
            cy = 139 + 151 * (x * math.sin(tilt) + y * math.cos(tilt))
            size = rng.uniform(0.6, 1.9) if layer < 2 else rng.uniform(0.35, 0.8)
            opacity = rng.uniform(0.35, 0.78) if layer < 2 else rng.uniform(0.06, 0.24)
            color = rng.choice(palettes)
            if layer < 2 and depth > 0.88:
                dots.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{size * 3:.1f}" fill="{color}" opacity=".09"/>')
            dots.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{size:.1f}" fill="{color}" opacity="{opacity:.2f}"/>')
        layers.append(f'<g class="orbit orbit-{layer}">' + "".join(dots) + "</g>")
    animation = """  <style>
    .orbit { transform-origin: 661px 139px; animation: breathe 8s ease-in-out infinite alternate; }
    .orbit-1 { animation-delay: -3s; animation-duration: 11s; }
    .orbit-2 { animation-delay: -5s; animation-duration: 14s; }
    @keyframes breathe {
      from { transform: scale(.965) rotate(-2deg); opacity: .78; }
      to { transform: scale(1.035) rotate(3deg); opacity: 1; }
    }
    @media (prefers-reduced-motion: reduce) { .orbit { animation: none; } }
  </style>""" if animated else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="258" viewBox="0 0 960 258" role="img" aria-label="项目">
  <defs>
    <linearGradient id="background" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="#070d1b"/><stop offset="1" stop-color="#17243d"/>
    </linearGradient>
    <radialGradient id="glow" cx=".69" cy=".54" r=".48">
      <stop stop-color="#2b4685" stop-opacity=".77"/><stop offset="1" stop-color="#121d36" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="clip"><rect width="960" height="258" rx="24"/></clipPath>
  </defs>
{animation}
  <g clip-path="url(#clip)">
    <rect width="960" height="258" fill="url(#background)"/>
    <rect width="960" height="258" fill="url(#glow)"/>
    {''.join(layers)}
    <text x="63" y="151" font-family="{FONT}" font-size="72" font-weight="650" fill="#f4f7ff">项目</text>
  </g>
</svg>
'''


TREE_STYLE = f"""
  <style>
    text {{ font-family: {FONT}; }}
    .background {{ fill: #101b2e; stroke: #2a3b56; }}
    .name {{ fill: #edf3ff; }}
    .branch {{ stroke: #496187; fill: none; stroke-width: 2; }}
    .node, .group-label {{ fill: #92b4ff; }}
    .arrow {{ stroke: #92b4ff; fill: none; }}
    .description, .status {{ fill: #a9b9d1; }}
    @media (prefers-color-scheme: light) {{
      .background {{ fill: #f7f9ff; stroke: #e0e7f1; }}
      .name {{ fill: #202b45; }}
      .branch {{ stroke: #a0b6d8; }}
      .node, .group-label {{ fill: #315fd5; }}
      .arrow {{ stroke: #315fd5; }}
      .description, .status {{ fill: #53637c; }}
    }}
  </style>
"""


def group_header(group, has_next_group):
    """Draw a branch from the main trunk to the functional category."""
    height = 57
    trunk_end = height if has_next_group else 28
    name = escape(group["name"])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{height}" viewBox="0 0 760 {height}" role="img" aria-label="{name}">
{TREE_STYLE}
  <path class="branch" d="M24 0V{trunk_end} M24 28H75V{height}"/>
  <circle class="node" cx="75" cy="28" r="5"/>
  <text class="group-label" x="96" y="38" font-size="28" font-weight="650">{name}</text>
</svg>
'''


def project_card(project, has_next_project, has_next_group):
    """Render one clickable leaf, continuing only the branches that follow it."""
    name = escape(project["name"])
    status = project.get("status")
    descriptions = project["description"]
    height = 123 + 30 * (len(descriptions) - 1)
    center_y = height / 2
    description_elements = "".join(
        f'<text class="description" x="129" y="{85 + index * 30}" font-size="24">{escape(line)}</text>'
        for index, line in enumerate(descriptions)
    )
    status_text = (
        f'<text class="status" x="730" y="28" text-anchor="end" font-size="20">{escape(status)}</text>'
        if status else ""
    )
    arrow = (
        '<path class="arrow" d="M711 45h19v19 M730 45l-21 21" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
        if project.get("url") else ""
    )
    main_trunk = f'M24 0V{height}' if has_next_group else ""
    child_trunk = f'M75 {center_y}V{height}' if has_next_project else ""
    aria = escape(f'{project["name"]}，{project["category"]}，{"".join(descriptions)}', quote=True)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{height}" viewBox="0 0 760 {height}" role="img" aria-label="{aria}">
{TREE_STYLE}
  <path class="branch" d="{main_trunk} M75 0V{center_y}H106 {child_trunk}"/>
  <circle class="node" cx="106" cy="{center_y}" r="3.5"/>
  <rect class="background" x="107" y="4" width="651" height="{height - 8}" rx="18" stroke-width="2"/>
  <text class="name" x="129" y="47" font-size="32" font-weight="650" letter-spacing="-0.5">{name}</text>
  {status_text}
  {arrow}
  {description_elements}
</svg>
'''


def card_markup(project):
    card_path = f'./assets/tree-{project["id"]}.svg'
    detail = " ".join(project["description"])
    status = f'，{project["status"]}' if project.get("status") else ""
    alt = escape(f'{project["name"]} · {project["category"]}{status} · {detail}', quote=True)
    image = f'<img width="760" alt="{alt}" src="{card_path}">'
    if project.get("url"):
        return f'<a href="{escape(project["url"], quote=True)}">{image}</a>'
    return image


def render_tree(groups):
    """Keep every leaf clickable, while stacking the SVG segments as a tree."""
    rows = []
    for group in groups:
        rows.append(f'<img width="760" alt="{escape(group["name"], quote=True)}" src="./assets/group-{group["id"]}.svg">')
        rows.extend(card_markup(project) for project in group["projects"])
    return ['<p align="center">', *("  " + row + ("<br>" if index < len(rows) - 1 else "") for index, row in enumerate(rows)), '</p>', ""]


def render_readme(data):
    lines = [
        '<p align="center"><picture>',
        '  <source media="(prefers-reduced-motion: reduce)" srcset="./assets/banner-static.svg">',
        '  <img width="960" alt="项目" src="./assets/banner.svg">',
        '</picture></p>',
        "",
        *render_tree(data["groups"]),
        "<details>",
        "<summary>其他已归档项目</summary>",
        "",
        *render_tree(data["archived_groups"]),
        "已归档的 fork 请参阅上游仓库的维护信息。",
        "",
        "</details>",
        "",
    ]
    return "\n".join(lines)


def write_svg(name, svg):
    text = "\n".join(line.rstrip() for line in svg.splitlines()) + "\n"
    (ASSETS / name).write_text(text, encoding="utf-8")


def render_group_assets(groups):
    for group_index, group in enumerate(groups):
        has_next_group = group_index < len(groups) - 1
        write_svg(f'group-{group["id"]}.svg', group_header(group, has_next_group))
        projects = group["projects"]
        for project_index, project in enumerate(projects):
            write_svg(f'tree-{project["id"]}.svg', project_card(project, project_index < len(projects) - 1, has_next_group))


def main():
    data = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
    ASSETS.mkdir(exist_ok=True)
    write_svg("banner.svg", particle_banner())
    write_svg("banner-static.svg", particle_banner(animated=False))
    render_group_assets(data["groups"])
    render_group_assets(data["archived_groups"])
    (ROOT / "README.md").write_text(render_readme(data), encoding="utf-8")


if __name__ == "__main__":
    main()
