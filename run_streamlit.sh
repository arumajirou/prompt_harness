#!/usr/bin/env bash

set -e

PROJECT_DIR="/mnt/e/env/tools/prompt_harness"
APP_PATH="/mnt/e/env/tools/prompt_harness/app/streamlit_app.py"

cd "$PROJECT_DIR"

streamlit run "$APP_PATH"