.PHONY: setup gcloud_setup check clean run create-vm ssh-vm start-vm stop-vm

gcloud_setup:
	@echo "Setting up Google Cloud CLI..."
	@if [ -f .env ]; then \
		bash -c 'set -a; source .env; set +a; \
		gcloud auth application-default login && \
		gcloud auth login && \
		if [ -n "$$PROJECT_ID" ]; then gcloud config set project "$$PROJECT_ID"; else echo "Warning: PROJECT_ID not set in .env"; fi && \
		if [ -n "$$ZONE" ]; then gcloud config set compute/zone "$$ZONE"; else echo "Warning: ZONE not set in .env"; fi'; \
	else \
		echo "Error: .env file not found. Please create one from .env.example."; \
		exit 1; \
	fi

setup: gcloud_setup
	@echo "Installing uv..."
	curl -LsSf https://astral.sh/uv/install.sh | sh
	sudo ln -sf $$HOME/.local/bin/uv /usr/local/bin/uv
	sudo ln -sf $$HOME/.local/bin/uvx /usr/local/bin/uvx
	@echo "Installing pre-commit..."
	uv tool install pre-commit
	sudo ln -sf $$HOME/.local/bin/pre-commit /usr/local/bin/pre-commit
	pre-commit install
	@echo "Setup complete. Hooks are active."

check:
	@echo "Running project-wide health check..."
	pre-commit run --all-files

clean:
	@find . -type d -name "__pycache__" -exec rm -rf {} +
	@find . -type d -name ".mypy_cache" -exec rm -rf {} +
	@find . -type d -name ".ruff_cache" -exec rm -rf {} +
	@echo "Cache cleared."

run:
	uv run python src/main.py

create-vm:
	@echo "Creating and setting up VM..."
	@bash scripts/vm_setup.sh

start-vm:
	@echo "Starting VM..."
	@bash scripts/vm_start.sh

ssh-vm:
	@echo "Connecting to VM via SSH..."
	@bash scripts/vm_ssh_connection.sh

stop-vm:
	@echo "Stopping VM..."
	@bash scripts/vm_stop.sh
