#!/usr/bin/env bash

set -euo pipefail

read -r DIR

fzf \
  --bind "start,change:reload-sync: rg --files '$DIR' | uv run python -m src {q}" \
  --style=full \
  --phony
