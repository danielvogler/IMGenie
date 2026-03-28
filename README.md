# IMGenie

[![CI](https://github.com/danielvogler/IMGenie/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/danielvogler/IMGenie/actions/workflows/ci.yml)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit)](https://github.com/pre-commit/pre-commit)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)
[![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://github.com/astral-sh/uv)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Checked with mypy](https://www.mypy-lang.org/static/mypy_badge.svg)](https://mypy-lang.org/)

Image upscaling and enhancement using modern machine learning techniques, optimized for execution on Google Cloud Compute Engine.

<p align="center">
  <img src="assets/images/old.jpeg" alt="Original Image" width="45%" />
  <img src="assets/images/new.jpeg" alt="Upscaled Image" width="45%" />
</p>
<p align="center">
  <em>Left: Original Image. Right: Enhanced Image.</em>
</p>

## Features
- Fast, automated image processing and upscaling pipeline
- Seamless Google Cloud Platform (GCP) integration
- Managed python environments using `uv`
- Automated setup and teardown of cloud resources

## Prerequisites
- [Google Cloud SDK](https://cloud.google.com/sdk/docs/install) (`gcloud`) installed and authenticated
- [uv](https://github.com/astral-sh/uv) installed locally
- Make
- Python 3.12+

## Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/IMGenie.git
   cd IMGenie
   ```

2. **Configure Environment Variables & Settings:**
   Copy the example environment file and update it with your specific details (GCP project, zone, usernames, paths, etc.):
   ```bash
   cp .env.example .env
   # Edit .env with your favorite editor
   ```

   If you need to override default application settings, create a local settings file (which is ignored by git):
   ```bash
   touch config/settings.local.toml
   # Add your custom settings overrides here
   ```

3. **Install Pre-commit Hooks (Optional but Recommended):**
   ```bash
   make setup
   ```

## Managing the GCP VM

You can manage your GCP Compute Instance directly using `make` commands:

- **Create and Setup VM**:
  Creates the VM, copies project files, installs `uv`, and syncs dependencies on the remote machine.
  ```bash
  make create-vm
  ```

- **Start VM**:
  Starts an existing, terminated VM.
  ```bash
  make start-vm
  ```

- **Connect to VM**:
  Opens an interactive SSH session into the VM.
  ```bash
  make ssh-vm
  ```

- **Stop VM**:
  Gracefully stops the running VM to save costs.
  ```bash
  make stop-vm
  ```

## Local Development

Run the local project setup with `uv`:
```bash
uv sync
```

Run the main script:
```bash
make run
```

## Code Quality

Run linting and formatting across the project:
```bash
make check
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
