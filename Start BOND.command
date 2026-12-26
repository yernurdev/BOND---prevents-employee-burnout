#!/bin/bash
# double click on macOS
cd "$(dirname "$0")/src/agent" || exit 1
if [ ! -x ../../.venv/bin/python ]; then
  echo "BOND is not installed yet. Run once in the project folder: make setup"
  exit 1
fi
exec ../../.venv/bin/python -m bond_agent
