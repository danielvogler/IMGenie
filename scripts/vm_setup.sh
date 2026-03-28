#!/bin/bash

# --- Load Configuration ---
# Get absolute path of script directory and then go up one level to project root
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [ -f "$PROJECT_ROOT/.env" ]; then
    # Source .env but evaluate variables that might use other variables
    set -a
    source "$PROJECT_ROOT/.env"
    set +a
else
    echo "Error: .env file not found at $PROJECT_ROOT/.env"
    echo "Please copy .env.example to .env and configure it."
    exit 1
fi

# Fallback values if not defined in .env
VM_NAME="${VM_NAME}"
ZONE="${ZONE}"
MACHINE_TYPE="${MACHINE_TYPE:-e2-standard-2}"
LOCAL_FOLDER=$(eval echo "${LOCAL_FOLDER}")
VM_USER="${VM_USER}"
VM_FOLDER=$(eval echo "${VM_FOLDER}")

# --- Check and Create VM ---
echo "Checking if VM '${VM_NAME}' exists in zone '${ZONE}'..."
if gcloud compute instances describe "${VM_NAME}" --zone="${ZONE}" > /dev/null 2>&1; then
  echo "VM '${VM_NAME}' already exists."
else
  echo "VM '${VM_NAME}' does not exist. Creating it now with type '${MACHINE_TYPE}'..."
  gcloud compute instances create "${VM_NAME}" \
      --zone="${ZONE}" \
      --machine-type="${MACHINE_TYPE}" \
      --scopes="https://www.googleapis.com/auth/cloud-platform"
  echo "Waiting 60 seconds for SSH to become ready..."
  sleep 60
fi

# --- Copy the files to the VM ---
echo "Preparing target directory on VM..."
gcloud compute ssh "${VM_NAME}" --zone="${ZONE}" --command="mkdir -p ${VM_FOLDER}"

echo "Copying project files to VM..."
gcloud compute scp "${LOCAL_FOLDER}/"*.py "${LOCAL_FOLDER}/"*.sh "${LOCAL_FOLDER}/Makefile" "${LOCAL_FOLDER}/.env" "${LOCAL_FOLDER}/uv.lock" "${LOCAL_FOLDER}/pyproject.toml" "${VM_USER}@${VM_NAME}:${VM_FOLDER}/" --zone="${ZONE}"

# --- Install uv and sync environment on the VM ---
echo "Installing uv, make, and syncing dependencies on the VM..."
gcloud compute ssh "${VM_NAME}" --zone="${ZONE}" <<EOF
  # Install make and other essentials
  sudo apt-get update
  sudo apt-get install -y make build-essential

  # Install uv using the standalone installer
  curl -LsSf https://astral.sh/uv/install.sh | sh

  # Make uv globally available
  sudo ln -sf $$HOME/.local/bin/uv /usr/local/bin/uv
  sudo ln -sf $$HOME/.local/bin/uvx /usr/local/bin/uvx

  # Ensure uv is in the path for this SSH session
  source \$$HOME/.local/bin/env

  # Navigate to the folder and let uv handle Python and dependencies
  cd "${VM_FOLDER}"
  uv sync

  echo "VM setup, make, uv installation and environment sync complete."
EOF

echo "File copy and uv installation complete."
