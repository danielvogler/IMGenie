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

echo "Checking status of VM '${VM_NAME}' in zone '${ZONE}'..."
STATUS=$(gcloud compute instances describe "${VM_NAME}" --zone="${ZONE}" --format="value(status)" 2>/dev/null)

if [ "$STATUS" == "TERMINATED" ]; then
    echo "Starting VM '${VM_NAME}'..."
    gcloud compute instances start "${VM_NAME}" --zone="${ZONE}"
    echo "VM '${VM_NAME}' successfully started."
elif [ "$STATUS" == "RUNNING" ]; then
    echo "VM '${VM_NAME}' is already running."
elif [ -z "$STATUS" ]; then
    echo "Error: VM '${VM_NAME}' does not exist. Please run vm_setup.sh first."
else
    echo "VM '${VM_NAME}' is in state: ${STATUS}."
fi
