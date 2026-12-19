#!/usr/bin/env python3
"""Validate and stage a Firebase Android config without enabling networking."""

import argparse
import json
import os
import tempfile
from pathlib import Path

PACKAGE = "co.indigloo.mentor"


def install(source: Path, destination: Path, project_id: str, app_id: str) -> None:
    raw = source.read_bytes()
    config = json.loads(raw)
    if config.get("project_info", {}).get("project_id") != project_id:
        raise ValueError("Firebase project ID does not match; no file was written")
    matching = [
        client.get("client_info", {})
        for client in config.get("client", [])
        if client.get("client_info", {}).get("android_client_info", {}).get("package_name") == PACKAGE
    ]
    if len(matching) != 1 or matching[0].get("mobilesdk_app_id") != app_id:
        raise ValueError("Android package or Firebase App ID does not match; no file was written")
    if destination.exists():
        if destination.read_bytes() == raw:
            return
        raise ValueError("A different google-services.json exists; back it up before replacing it")
    if not destination.parent.is_dir():
        raise ValueError("Android app directory is missing; run the script from the canonical repository")
    # Publish only a completely written file, and never overwrite an existing configuration.
    with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as temporary:
        temp_path = Path(temporary.name)
        try:
            temporary.write(raw)
            temporary.flush()
            os.fsync(temporary.fileno())
            os.link(temp_path, destination)
        finally:
            temp_path.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True, help="Downloaded google-services.json")
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--app-id", required=True)
    args = parser.parse_args()
    destination = Path(__file__).resolve().parents[1] / "apps/android/app/google-services.json"
    try:
        install(args.config, destination, args.project_id, args.app_id)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        parser.exit(1, f"Firebase config not installed: {exc}\n")
    print(f"Validated and staged Android config at {destination} (gitignored)")


if __name__ == "__main__":
    main()
