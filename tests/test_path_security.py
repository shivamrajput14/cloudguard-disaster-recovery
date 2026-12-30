import pytest

from backend.app.core.path_security import (
    validate_source_path,
    validate_log_path,
    PathValidationError,
)


def test_valid_source_path():

    path = validate_source_path(
        "sample-apps/payment-service/data"
    )

    assert path.is_dir()


def test_valid_log_path():

    path = validate_log_path(
        "sample-apps/payment-service/logs/application.log"
    )

    assert path.is_file()


def test_block_outside_root():

    with pytest.raises(PathValidationError):
        validate_source_path("C:/Windows")


def test_block_directory_traversal():

    with pytest.raises(PathValidationError):
        validate_source_path("sample-apps/../../")


def test_block_missing_directory():

    with pytest.raises(PathValidationError):
        validate_source_path("sample-apps/missing-app")


def test_block_file_as_source():

    with pytest.raises(PathValidationError):
        validate_source_path(
            "sample-apps/payment-service/data/transactions.json"
        )


def test_block_directory_as_log():

    with pytest.raises(PathValidationError):
        validate_log_path(
            "sample-apps/payment-service/data"
        )


def test_block_empty_path():

    with pytest.raises(PathValidationError):
        validate_source_path("")


def test_block_environment_file():

    with pytest.raises(PathValidationError):
        validate_log_path(".env")
