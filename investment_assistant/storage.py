"""Member 4 Module (Part 2): Serialized Text-File Persistence (JSON).

Implements User Stories US-37 and US-38.
"""

from __future__ import annotations

import json
import os
import shutil
from typing import Any, Dict

from investment_assistant.models import ApplicationState, StorageError, ValidationError


def save_application_state(
    state: ApplicationState,
    file_path: str,
    create_backup: bool = True,
) -> Dict[str, Any]:
    """US-37: Serialize full ApplicationState to a JSON text file atomically."""
    if not isinstance(state, ApplicationState):
        raise ValidationError("state must be an ApplicationState instance.")
    if not isinstance(file_path, str) or not file_path.strip():
        raise ValidationError("file_path must be a non-empty string.")

    target_path = os.path.abspath(file_path.strip())
    parent_dir = os.path.dirname(target_path)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)

    backup_path = f"{target_path}.bak"
    if create_backup and os.path.exists(target_path):
        shutil.copy2(target_path, backup_path)

    payload = state.to_dict()
    tmp_path = f"{target_path}.tmp"
    try:
        with open(tmp_path, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, sort_keys=True)
        os.replace(tmp_path, target_path)
    except OSError as exc:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise StorageError(f"Failed to save application state: {exc}") from exc

    return {
        "file_path": target_path,
        "schema_version": state.schema_version,
        "investor_count": len(state.investors),
        "portfolio_count": len(state.portfolios),
        "bytes_written": os.path.getsize(target_path),
    }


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
