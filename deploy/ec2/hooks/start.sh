#!/usr/bin/env bash
set -euo pipefail

revision_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
image="$(< "$revision_dir/image-uri.txt")"
env_file=/etc/spark-trip/api.env
container=spark-trip-api

if [[ ! "$image" =~ ^[0-9]{12}\.dkr\.ecr\.([a-z0-9-]+)\.amazonaws\.com/[a-z0-9][a-z0-9._/-]*@sha256:[0-9a-f]{64}$ ]]; then
    echo "Expected a private ECR image URI pinned to a SHA-256 digest." >&2
    exit 1
fi
region="${BASH_REMATCH[1]}"
registry="${image%%/*}"

test -r "$env_file"
aws ecr get-login-password --region "$region" |
    docker login --username AWS --password-stdin "$registry"
docker pull "$image"

if docker container inspect "$container" >/dev/null 2>&1; then
    docker rm --force "$container"
fi

docker run --detach --name "$container" --restart unless-stopped \
    --env-file "$env_file" --publish 127.0.0.1:8000:8000 "$image"
