#!/bin/sh
set -eu
cd "$(dirname "$0")"
exec uv run --script server.py "$@"
