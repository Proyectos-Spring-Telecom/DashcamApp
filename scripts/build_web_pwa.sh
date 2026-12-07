#!/usr/bin/env bash
# Build PWA web por ambiente + post-patch de manifest (start_url/scope/nombre).
#
# Uso:
#   ./scripts/build_web_pwa.sh dev
#   ./scripts/build_web_pwa.sh prod
#   ./scripts/build_web_pwa.sh all
#
# Salidas:
#   Dev  → build/web-dev/   (base-href /dashcampaydev/)
#   Prod → build/web-prod/  (base-href /dashcampay/)
#   build/web/ queda con el último ambiente generado.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

ENV_ARG="${1:-}"
if [[ -z "$ENV_ARG" ]]; then
  echo "Uso: $0 dev|prod|all" >&2
  exit 1
fi

build_one() {
  local env="$1"
  local base_href env_file out_dir
  case "$env" in
    dev)
      base_href="/dashcampaydev/"
      env_file=".env"
      out_dir="build/web-dev"
      ;;
    prod)
      base_href="/dashcampay/"
      env_file=".env.production"
      out_dir="build/web-prod"
      ;;
    *)
      echo "Ambiente inválido: $env (usa dev|prod)" >&2
      exit 1
      ;;
  esac

  if [[ ! -f "$env_file" ]]; then
    echo "Falta $env_file. Cópialo desde la plantilla .example correspondiente." >&2
    exit 1
  fi

  echo "===== BUILD $env ($base_href, $env_file) ====="
  flutter build web \
    --release \
    --base-href "$base_href" \
    --dart-define-from-file="$env_file" \
    --no-wasm-dry-run

  python3 scripts/patch_web_pwa_manifest.py --web-dir build/web --env "$env"

  rm -rf "$out_dir"
  cp -R build/web "$out_dir"
  echo "✓ Copiado a $out_dir"
  echo
}

case "$ENV_ARG" in
  dev|prod)
    build_one "$ENV_ARG"
    ;;
  all)
    build_one dev
    build_one prod
    ;;
  *)
    echo "Uso: $0 dev|prod|all" >&2
    exit 1
    ;;
esac

echo "Listo. Sube el contenido de build/web-dev → /dashcampaydev/ o build/web-prod → /dashcampay/"
echo "Tras desplegar Dev: desinstala la PWA anterior y limpia datos del sitio antes de reinstalar."
