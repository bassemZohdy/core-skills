#!/usr/bin/env bash
set -euo pipefail
dir="${1:?usage: bash scripts/fetch-laya-pilot.sh MODEL_DIR}"
revision="7622ba34f0f538fedec1e3be1378b7fb6a561e85"
base="https://huggingface.co/techtheist/laya-onnx/resolve/$revision/en"
mkdir -p "$dir"
start=$SECONDS
downloaded=0
while read -r digest file; do
    if [ -f "$dir/$file" ] && printf '%s  %s\n' "$digest" "$dir/$file" | sha256sum --check --status; then
        continue
    fi
    curl --fail --silent --show-error --location --retry 2 --max-time 150 "$base/$file" -o "$dir/$file.part"
    printf '%s  %s\n' "$digest" "$dir/$file.part" | sha256sum --check --status
    mv "$dir/$file.part" "$dir/$file"
    downloaded=$((downloaded + 1))
done <<'DIGESTS'
91df532b0bccf9fbd75a057e0f4f820ee1c426ea0e780657a7372e695b2e4503 model_int4.onnx
ae287b56bbcf5f8c4f4541ae9dfd00c914c4c48b940b8398c3058af37ba92bbd rl_agent_config.json
6c8aaa9a542084f2457eab775d4eeb51f92a70c0fd9de28d5edb0ddec3c08d30 tokenizer.json
DIGESTS
printf 'Laya model preparation: %s seconds, %s files downloaded\n' "$((SECONDS - start))" "$downloaded"
