#!/bin/bash
set -e
repo_dir="$(cd "$(dirname "$0")" && pwd)"
cd "$repo_dir"
git init
git add .
git commit -m "Initial commit: enhanced protein analysis demo with Flask and OpenAI helper"
echo "Repository initialized and initial commit created in $repo_dir"
