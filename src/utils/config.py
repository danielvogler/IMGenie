"""Configuration utilities for the IMGenie application."""

import os
from dynaconf import Dynaconf


def get_cfg() -> Dynaconf:
    """Load and return the Dynaconf configuration object."""
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

    config = Dynaconf(
        settings_files=[
            os.path.join(base_dir, "config", "settings.toml"),
            os.path.join(base_dir, "config", "settings.local.toml"),
            os.path.join(base_dir, "config", ".secrets.toml"),
        ],
        environments=True,
    )
    return config
