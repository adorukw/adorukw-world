#!/usr/bin/env bash
# 发布已构建的静态资源。current 是原子切换的链接，保留旧版本用于回滚。
set -euo pipefail
root="${DEPLOY_ROOT:?请通过 DEPLOY_ROOT 指定发布目录}"
dist="$(cd "$(dirname "$0")/../client" && pwd)/dist"
[[ "$root" = /* && "$root" != / ]] || { echo "发布目录必须是绝对路径且不能为根目录" >&2; exit 1; }
[[ -s "$dist/index.html" && -d "$dist/assets" ]] || { echo "缺少前端构建产物" >&2; exit 1; }
mkdir -p "$root/releases"
release="$(mktemp -d "$root/releases/$(date -u +%Y%m%d-%H%M%S)-XXXXXX")"
chmod 755 "$release"
cp -R "$dist/." "$release/"
ln -s "$release" "$release.next"
mv -Tf "$release.next" "$root/current"
printf '已切换到 %s\n' "$release"
