#!/usr/bin/env bash
set -e
# run from scripts/ directory
cd "$(dirname "$0")"
# activate venv
if [ -f "../venv/bin/activate" ]; then
  # shellcheck source=/dev/null
  source ../venv/bin/activate
fi
streamlit run ../app.py --server.port 8501
