#!/usr/bin/env bash
# Publish the per-app Terms of Use pages (terms/<app>/index.html) to the VPS
# behind appdevelopsk.com. Google Play's app-level trader status form links here.
#
# --dry-run (default): rsync preview, no remote changes.
# --apply: rsync to the VPS. Never deletes anything (no --delete).
# --check-live: read-only HTTPS check that every page returns 200 and its title.
set -euo pipefail
cd "$(dirname "$0")/.."
mode="${1:---dry-run}"
case "$mode" in --dry-run|--apply|--check-live) ;; *)
  echo 'Usage: scripts/publish_terms_pages.sh [--dry-run|--apply|--check-live]' >&2
  exit 2 ;;
esac
host="${APP_SITE_DEPLOY_HOST:-pickly-vps}"
root="${APP_SITE_DEPLOY_ROOT:-/var/www/html}"
if [[ ! "$host" =~ ^[a-zA-Z0-9_.@-]+$ || ! "$root" =~ ^/var/www/[a-zA-Z0-9_./-]+$ ]]; then
  echo 'Invalid APP_SITE_DEPLOY_HOST or APP_SITE_DEPLOY_ROOT' >&2; exit 2
fi
files=()
for path in terms/*/index.html; do
  [[ -s "$path" ]] || { echo "Missing source file: $path" >&2; exit 2; }
  files+=("$path")
done
echo "Pages: ${#files[@]}"
if [[ "$mode" == '--check-live' ]]; then
  ua='Mozilla/5.0 (compatible; SKAppsTermsCheck/1.0)'
  failed=0
  for file in "${files[@]}"; do
    url="https://appdevelopsk.com/${file%index.html}"
    body=$(curl -sSL --compressed -A "$ua" --max-time 20 --retry 2 --retry-delay 2 -w '\n%{http_code}' "$url") || body=$'\n000'
    code="${body##*$'\n'}"
    title=$(grep -o '<title>[^<]*</title>' "$file" | head -1)
    if [[ "$code" != 200 ]]; then echo "FAIL HTTP $code $url" >&2; failed=$((failed+1)); continue; fi
    if [[ "$body" != *"$title"* ]]; then echo "STALE $url" >&2; failed=$((failed+1)); continue; fi
  done
  echo "Live check: $(( ${#files[@]} - failed ))/${#files[@]} OK"
  [[ $failed -eq 0 ]]
  exit
fi
flags=(); [[ "$mode" == '--dry-run' ]] && flags=(--dry-run)
dest="$host:$root/"; [[ "$host" == local ]] && dest="$root/"
# --relative recreates only the listed nested file paths. No --delete.
rsync -avR --itemize-changes ${flags[@]+"${flags[@]}"} -- "${files[@]}" "$dest"
[[ "$mode" == '--apply' ]] && echo 'Transferred. Verify: bash scripts/publish_terms_pages.sh --check-live'
exit 0
