#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$PWD/exports"
PROJECT_DIR="$PWD" "$ROOT/bin/agent-run" "$PWD" "$ROOT/prompts/freecad-smoke-test.md"
