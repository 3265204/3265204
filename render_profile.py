"""Render the profile README and its images from projects.json.

Uses only the Python standard library. The resulting SVGs work as ordinary
GitHub README images; the banner uses declarative CSS animation without scripts.
"""
from hashlib import sha256
from html import escape
import json
import math
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets" / "generated"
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
            cy = 70 + 79 * (x * math.sin(tilt) + y * math.cos(tilt))
            size = rng.uniform(0.6, 1.9) if layer < 2 else rng.uniform(0.35, 0.8)
            opacity = rng.uniform(0.35, 0.78) if layer < 2 else rng.uniform(0.06, 0.24)
            color = rng.choice(palettes)
            if layer < 2 and depth > 0.88:
                dots.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{size * 3:.1f}" fill="{color}" opacity=".09"/>')
            dots.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{size:.1f}" fill="{color}" opacity="{opacity:.2f}"/>')
        layers.append(f'<g class="orbit orbit-{layer}">' + "".join(dots) + "</g>")
    animation = """  <style>
    .orbit { transform-origin: 661px 70px; animation: breathe 8s ease-in-out infinite alternate; }
    .orbit-1 { animation-delay: -3s; animation-duration: 11s; }
    .orbit-2 { animation-delay: -5s; animation-duration: 14s; }
    @keyframes breathe {
      from { transform: scale(.965) rotate(-2deg); opacity: .78; }
      to { transform: scale(1.035) rotate(3deg); opacity: 1; }
    }
    @media (prefers-reduced-motion: reduce) { .orbit { animation: none; } }
  </style>""" if animated else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="136" viewBox="0 0 960 136" role="img" aria-label="项目">
  <defs>
    <linearGradient id="background" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="#070d1b"/><stop offset="1" stop-color="#17243d"/>
    </linearGradient>
    <radialGradient id="glow" cx=".69" cy=".54" r=".48">
      <stop stop-color="#2b4685" stop-opacity=".77"/><stop offset="1" stop-color="#121d36" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="clip"><rect width="960" height="136" rx="16"/></clipPath>
  </defs>
{animation}
  <g clip-path="url(#clip)">
    <rect width="960" height="136" fill="url(#background)"/>
    <rect width="960" height="136" fill="url(#glow)"/>
    {''.join(layers)}
    <text x="49" y="88" font-family="{FONT}" font-size="46" font-weight="650" fill="#f4f7ff">项目</text>
  </g>
</svg>
'''


TREE_STYLE = f"""
  <style>
    text {{ font-family: {FONT}; }}
    .row {{ fill: #131b28; }}
    .name {{ fill: #e3eafb; }}
    .branch {{ stroke: #52647f; fill: none; stroke-width: 1.4; }}
    .node {{ fill: #8dace8; }}
    .group-label {{ fill: #9db7ec; }}
    .arrow {{ stroke: #8dace8; fill: none; }}
    .description, .status {{ fill: #a1adbf; }}
    @media (prefers-color-scheme: light) {{
      .row {{ fill: #f4f7fc; }}
      .name {{ fill: #27364d; }}
      .branch {{ stroke: #a6b7d0; }}
      .node, .group-label {{ fill: #3865b3; }}
      .arrow {{ stroke: #3865b3; }}
      .description, .status {{ fill: #607087; }}
    }}
  </style>
"""


def group_header(group, has_next_group, mobile=False):
    """Short category heading, connected to the shared tree trunk."""
    width = 380 if mobile else 760
    height = 29 if mobile else 30
    trunk_end = height if has_next_group else 15
    root_x, branch_x = (10, 28) if mobile else (14, 42)
    name = escape(group["name"])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{name}">
{TREE_STYLE}
  <path class="branch" d="M{root_x} 0V{trunk_end} M{root_x} 15H{branch_x}V{height}"/>
  <circle class="node" cx="{branch_x}" cy="15" r="3"/>
  <text class="group-label" x="{branch_x + 10}" y="21" font-size="{15 if mobile else 17}" font-weight="650">{name}</text>
</svg>
'''


def project_card(project, has_next_project, has_next_group, mobile=False):
    """Compact index row: one line on desktop, two lines on mobile."""
    width, height = (380, 48) if mobile else (760, 38)
    root_x, branch_x, row_x = (10, 28, 40) if mobile else (14, 42, 57)
    name_x = row_x + 10
    center_y = height / 2
    name = escape(project["name"])
    description = escape("".join(project["description"]))
    status = project.get("status")
    description_x = name_x if mobile else 315
    description_y = 34 if mobile else 24
    name_y = 17 if mobile else 24
    status_y = 15 if mobile else 24
    status_x = width - (34 if project.get("url") else 12)
    status_text = (
        f'<text class="status" x="{status_x}" y="{status_y}" text-anchor="end" font-size="{10 if mobile else 12}">{escape(status)}</text>'
        if status else ""
    )
    arrow = ""
    if project.get("url"):
        arrow_x = width - 20
        arrow_y = 13 if mobile else 12
        arrow = f'<path class="arrow" d="M{arrow_x} {arrow_y}h9v9 M{arrow_x + 9} {arrow_y}l-11 11" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"/>'
    main_trunk = f'M{root_x} 0V{height}' if has_next_group else ""
    child_trunk = f'M{branch_x} {center_y}V{height}' if has_next_project else ""
    aria = escape(f'{project["name"]}，{project["category"]}，{"".join(project["description"])}', quote=True)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{aria}">
{TREE_STYLE}
  <path class="branch" d="{main_trunk} M{branch_x} 0V{center_y}H{row_x} {child_trunk}"/>
  <rect class="row" x="{row_x}" y="1" width="{width - row_x - 1}" height="{height - 2}" rx="7"/>
  <text class="name" x="{name_x}" y="{name_y}" font-size="{14 if mobile else 16}" font-weight="600">{name}</text>
  <text class="description" x="{description_x}" y="{description_y}" font-size="{11.5 if mobile else 13}">{description}</text>
  {status_text}
  {arrow}
</svg>
'''


def write_svg(name, svg):
    """Content-addressed filenames prevent stale images in GitHub's CDN."""
    text = "\n".join(line.rstrip() for line in svg.splitlines()) + "\n"
    digest = sha256(text.encode("utf-8")).hexdigest()[:10]
    path = ASSETS / f"{name}-{digest}.svg"
    path.write_text(text, encoding="utf-8")
    return f"./assets/generated/{path.name}"


def responsive_image(alt, desktop, mobile):
    return (
        f'<picture><source media="(max-width: 620px)" srcset="{mobile}">'
        f'<img width="760" alt="{escape(alt, quote=True)}" src="{desktop}"></picture>'
    )


def render_tree(groups):
    """Each branch and leaf has a desktop and narrower mobile rendering."""
    rows = []
    for group_index, group in enumerate(groups):
        has_next_group = group_index < len(groups) - 1
        desktop = write_svg(f'group-{group["id"]}', group_header(group, has_next_group))
        mobile = write_svg(f'group-{group["id"]}-mobile', group_header(group, has_next_group, mobile=True))
        rows.append(responsive_image(group["name"], desktop, mobile))

        projects = group["projects"]
        for project_index, project in enumerate(projects):
            has_next_project = project_index < len(projects) - 1
            desktop = write_svg(f'node-{project["id"]}', project_card(project, has_next_project, has_next_group))
            mobile = write_svg(f'node-{project["id"]}-mobile', project_card(project, has_next_project, has_next_group, mobile=True))
            status = f'，{project["status"]}' if project.get("status") else ""
            alt = f'{project["name"]} · {project["category"]}{status} · {"".join(project["description"])}'
            image = responsive_image(alt, desktop, mobile)
            if project.get("url"):
                image = f'<a href="{escape(project["url"], quote=True)}">{image}</a>'
            rows.append(image)

    return ['<p align="center">', *("  " + row + ("<br>" if index < len(rows) - 1 else "") for index, row in enumerate(rows)), '</p>', ""]


def render_readme(data):
    banner = write_svg("banner", particle_banner())
    static = write_svg("banner-static", particle_banner(animated=False))
    lines = [
        '<p align="center"><picture>',
        f'  <source media="(prefers-reduced-motion: reduce)" srcset="{static}">',
        f'  <img width="960" alt="项目" src="{banner}">',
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


def main():
    data = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
    ASSETS.mkdir(parents=True, exist_ok=True)
    readme = render_readme(data)
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    # Only generated assets in this dedicated directory are eligible for cleanup.
    for path in ASSETS.glob("*.svg"):
        if f"./assets/generated/{path.name}" not in readme:
            path.unlink()


if __name__ == "__main__":
    main()
