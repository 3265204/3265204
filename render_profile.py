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


def project_card(project):
    """Create a theme-aware card with fixed, readable typography."""
    name = escape(project["name"])
    category = escape(project["category"])
    status = project.get("status")
    descriptions = project["description"]
    description_elements = "".join(
        f'<text class="description" x="35" y="{154 + index * 32}" font-size="26">{escape(line)}</text>'
        for index, line in enumerate(descriptions)
    )
    status_text = (
        f'<text class="status" x="720" y="52" text-anchor="end" font-size="22">{escape(status)}</text>'
        if status else ""
    )
    arrow = (
        '<path class="arrow" d="M695 92h21v21 M716 92l-23 23" fill="none" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
        if project.get("url") else ""
    )
    aria = escape(f'{project["name"]}，{project["category"]}，{"".join(descriptions)}', quote=True)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="760" height="232" viewBox="0 0 760 232" role="img" aria-label="{aria}">
  <style>
    text {{ font-family: {FONT}; }}
    .background {{ fill: #101b2e; stroke: #2a3b56; }}
    .name {{ fill: #edf3ff; }}
    .category, .arrow {{ fill: #92b4ff; stroke: #92b4ff; }}
    .category {{ stroke: none; }}
    .arrow {{ fill: none; }}
    .description, .status {{ fill: #a9b9d1; }}
    @media (prefers-color-scheme: light) {{
      .background {{ fill: #f7f9ff; stroke: #e1e8f5; }}
      .name {{ fill: #202b45; }}
      .category {{ fill: #315fd5; }}
      .arrow {{ stroke: #315fd5; }}
      .description, .status {{ fill: #596980; }}
    }}
  </style>
  <rect class="background" x="1" y="1" width="758" height="230" rx="25" stroke-width="2"/>
  <text class="category" x="35" y="52" font-size="23" font-weight="600">{category}</text>
  {status_text}
  <text class="name" x="35" y="108" font-size="37" font-weight="650" letter-spacing="-0.8">{name}</text>
  {arrow}
  {description_elements}
</svg>
'''


def card_markup(project):
    card_path = f'./assets/{project["id"]}.svg'
    detail = " ".join(project["description"])
    status = f'，{project["status"]}' if project.get("status") else ""
    alt = escape(f'{project["name"]} · {project["category"]}{status} · {detail}', quote=True)
    image = f'<img width="380" alt="{alt}" src="{card_path}">'
    if project.get("url"):
        url = escape(project["url"], quote=True)
        return f'<a href="{url}">{image}</a>'
    return image


def render_readme(data):
    # Fixed card width allows the browser to wrap automatically on narrow screens.
    lines = [
        '<p align="center"><picture>',
        '  <source media="(prefers-reduced-motion: reduce)" srcset="./assets/banner-static.svg">',
        '  <img width="960" alt="项目" src="./assets/banner.svg">',
        '</picture></p>',
        "",
    ]
    projects = data["projects"]
    for index in range(0, len(projects), 2):
        lines.append('<p align="center">')
        lines.extend("  " + card_markup(project) for project in projects[index:index + 2])
        lines.extend(["</p>", ""])

    lines.extend(["<details>", "<summary>归档仓库</summary>", ""])
    for project in data["archived"]:
        lines.append(f'- {project["category"]} — [{project["name"]}]({project["url"]})')
    lines.extend([
        "",
        "这些 fork 已归档。原项目的维护信息请参阅上游仓库。",
        "",
        "</details>",
        "",
    ])
    return "\n".join(lines)


def main():
    data = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "banner.svg").write_text(particle_banner(), encoding="utf-8")
    (ASSETS / "banner-static.svg").write_text(particle_banner(animated=False), encoding="utf-8")
    for project in data["projects"]:
        svg = "\n".join(line.rstrip() for line in project_card(project).splitlines()) + "\n"
        (ASSETS / f'{project["id"]}.svg').write_text(svg, encoding="utf-8")
    (ROOT / "README.md").write_text(render_readme(data), encoding="utf-8")


if __name__ == "__main__":
    main()
