#!/bin/bash

set -o errexit

export DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$(id -u)/bus"
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd)

cd "$SCRIPT_DIR"
if [ ! -d .venv ]; then
  uv sync
fi
source .venv/bin/activate
./main.py "$@" 2>&1 | tee run.log
