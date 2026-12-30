import os
from pathlib import Path

from backend.app.core.config import PROJECT_ROOT, settings


class PathValidationError(ValueError):
    pass


def get_allowed_root() -> Path:

    root = settings.allowed_source_root

    if not root.is_absolute():
        root = PROJECT_ROOT / root

    return root.resolve()


def validate_path(
    raw_path: str,
    expected_type: str,
) -> Path:

    if not raw_path or not raw_path.strip():
        raise PathValidationError("Path cannot be empty")

    if expected_type not in {"file", "directory"}:
        raise PathValidationError("Invalid expected path type")

    try:
        candidate = Path(raw_path.strip())

        if not candidate.is_absolute():
            candidate = PROJECT_ROOT / candidate

        if ".." in candidate.parts:
            raise PathValidationError(
                "Directory traversal is not allowed"
            )

        allowed_root = get_allowed_root()

        resolved_path = candidate.resolve(strict=True)

        if not resolved_path.is_relative_to(allowed_root):
            raise PathValidationError(
                "Path is outside the allowed application root"
            )

        current = candidate

        while True:

            if current.is_symlink() or current.is_junction():
                raise PathValidationError(
                    "Symbolic links and junctions are not allowed"
                )

            if current == current.parent:
                break

            current = current.parent

        if expected_type == "directory":

            if not resolved_path.is_dir():
                raise PathValidationError(
                    "Source path must be a directory"
                )

            if not os.access(resolved_path, os.R_OK | os.X_OK):
                raise PathValidationError(
                    "Source directory is not accessible"
                )

        elif expected_type == "file":

            if not resolved_path.is_file():
                raise PathValidationError(
                    "Log path must be a file"
                )

            with resolved_path.open("rb") as file:
                file.read(1)

        return resolved_path

    except PathValidationError:
        raise

    except (OSError, RuntimeError, ValueError) as exc:
        raise PathValidationError(
            "Path does not exist or is not accessible"
        ) from exc


def validate_source_path(source_path: str) -> Path:

    return validate_path(
        source_path,
        expected_type="directory",
    )


def validate_log_path(log_path: str) -> Path:

    return validate_path(
        log_path,
        expected_type="file",
    )
