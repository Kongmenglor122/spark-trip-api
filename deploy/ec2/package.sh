#!/usr/bin/env bash
set -euo pipefail

if [[ "$#" -ne 2 ]]; then
    echo "Usage: $0 ECR_IMAGE_URI_BY_DIGEST OUTPUT_ZIP" >&2
    exit 2
fi

image="$1"
if [[ ! "$image" =~ ^[0-9]{12}\.dkr\.ecr\.[a-z0-9-]+\.amazonaws\.com/[a-z0-9][a-z0-9._/-]*@sha256:[0-9a-f]{64}$ ]]; then
    echo "Expected a private ECR image URI pinned to a SHA-256 digest." >&2
    exit 2
fi

revision_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
output="$(cd -- "$(dirname -- "$2")" && pwd)/$(basename -- "$2")"
if [[ "$output" != *.zip || -e "$output" ]]; then
    echo "Choose a new output file ending in .zip." >&2
    exit 2
fi

staging="$(mktemp -d)"
trap 'rm -rf -- "$staging"' EXIT
cp "$revision_dir/appspec.yml" "$staging/"
cp -R "$revision_dir/hooks" "$staging/"
printf '%s\n' "$image" > "$staging/image-uri.txt"
(cd "$staging" && zip -q -r "$output" appspec.yml image-uri.txt hooks)
