"""Member 4 Module (Part 2): Serialized Text-File Persistence (JSON).

Implements User Stories US-37 and US-38.
"""

from __future__ import annotations

import json
import os
import shutil
from typing import Any, Dict

from investment_assistant.models import ApplicationState, StorageError, ValidationError


def load_application_state(file_path: str) -> ApplicationState:
    """US-38: Load and validate serialized ApplicationState from a JSON text file."""
    if not isinstance(file_path, str) or not file_path.strip():
        raise ValidationError("file_path must be a non-empty string.")

    target_path = os.path.abspath(file_path.strip())
    if not os.path.exists(target_path):
        raise StorageError(f"State file does not exist: {target_path}")

    try:
        with open(target_path, "r", encoding="utf-8") as handle:
            raw_data = json.load(handle)
    except (OSError, json.JSONDecodeError) as exc:
        raise StorageError(f"Failed to parse state file: {exc}") from exc

    if not isinstance(raw_data, dict):
        raise StorageError("Corrupted state file: top-level JSON value must be an object.")

    version = str(raw_data.get("schema_version", ""))
    if version not in ("1.0",):
        raise StorageError(f"Unsupported schema_version '{version}'. Expected '1.0'.")

    try:
        return ApplicationState.from_dict(raw_data)
    except (KeyError, TypeError, ValueError) as exc:
        raise StorageError(f"Invalid state structure in file: {exc}") from exc

