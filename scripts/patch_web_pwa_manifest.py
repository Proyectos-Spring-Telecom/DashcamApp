#!/usr/bin/env python3
"""Alinea manifest.json (y títulos PWA) al base-href del ambiente.

Flutter no reescribe start_url/scope con --base-href; este post-build lo corrige.
Uso:
  python3 scripts/patch_web_pwa_manifest.py --web-dir build/web --env dev
  python3 scripts/patch_web_pwa_manifest.py --web-dir build/web --env prod
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ENV_CONFIG = {
    "dev": {
        "base_href": "/dashcampaydev/",
        "name": "Monedero Digital DEV",
        "short_name": "Monedero DEV",
        "description": "Monedero Digital DashCamPay (desarrollo).",
        "theme_color": "#1B5E20",
    },
    "prod": {
        "base_href": "/dashcampay/",
        "name": "Monedero Digital",
        "short_name": "Monedero Digital",
        "description": "Monedero Digital de DashCamPay.",
        "theme_color": "#2C2C2C",
    },
}


def patch_manifest(web_dir: Path, env: str) -> None:
    cfg = ENV_CONFIG[env]
    manifest_path = web_dir / "manifest.json"
    if not manifest_path.is_file():
        raise SystemExit(f"No existe {manifest_path}")

    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    data["name"] = cfg["name"]
    data["short_name"] = cfg["short_name"]
    data["description"] = cfg["description"]
    data["start_url"] = cfg["base_href"]
    data["scope"] = cfg["base_href"]
    data["theme_color"] = cfg["theme_color"]
    data["background_color"] = cfg["theme_color"]

    manifest_path.write_text(
        json.dumps(data, indent=4, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"✓ manifest.json → {env} ({cfg['base_href']}, {cfg['short_name']})")


def patch_index_html(web_dir: Path, env: str) -> None:
    cfg = ENV_CONFIG[env]
    index_path = web_dir / "index.html"
    if not index_path.is_file():
        print(f"⚠ No existe {index_path}; se omite título HTML")
        return

    html = index_path.read_text(encoding="utf-8")
    html = re.sub(
        r"<title>.*?</title>",
        f"<title>{cfg['name']}</title>",
        html,
        count=1,
        flags=re.IGNORECASE | re.DOTALL,
    )
    html = re.sub(
        r'(<meta\s+name="apple-mobile-web-app-title"\s+content=")[^"]*(")',
        rf'\1{cfg["short_name"]}\2',
        html,
        count=1,
        flags=re.IGNORECASE,
    )
    # theme-color oscuro por defecto (primera ocurrencia dark o genérica)
    html = re.sub(
        r'(<meta\s+name="theme-color"\s+content=")#[0-9A-Fa-f]{3,8}(")',
        rf'\1{cfg["theme_color"]}\2',
        html,
        count=1,
        flags=re.IGNORECASE,
    )
    index_path.write_text(html, encoding="utf-8")
    print(f"✓ index.html títulos/theme → {cfg['name']}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--web-dir",
        type=Path,
        default=Path("build/web"),
        help="Carpeta del build web (default: build/web)",
    )
    parser.add_argument(
        "--env",
        choices=sorted(ENV_CONFIG.keys()),
        required=True,
        help="Ambiente: dev | prod",
    )
    args = parser.parse_args()
    web_dir = args.web_dir.resolve()
    if not web_dir.is_dir():
        raise SystemExit(f"No es un directorio: {web_dir}")

    patch_manifest(web_dir, args.env)
    patch_index_html(web_dir, args.env)


if __name__ == "__main__":
    main()
