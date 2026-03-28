#!/bin/bash

# --- Load Configuration ---
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [ -f "$PROJECT_ROOT/.env" ]; then
    set -a
    source "$PROJECT_ROOT/.env"
    set +a
else
    echo "Error: .env file not found at $PROJECT_ROOT/.env"
    exit 1
fi

VM_NAME="${VM_NAME}"
ZONE="${ZONE}"
TARGET_DIR=$(eval echo "${TARGET_DIR}")

echo "Connecting to '${VM_NAME}' and navigating to '${TARGET_DIR}'..."
gcloud compute ssh "${VM_NAME}" --zone="${ZONE}" -- -t "cd ${TARGET_DIR} && exec bash"
