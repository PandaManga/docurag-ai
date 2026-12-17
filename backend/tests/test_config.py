import pytest

from pydantic import ValidationError

from app.core.config import Settings


def test_environment_settings(monkeypatch):

    # Override environment variables without modifying the .env file.
    monkeypatch.setenv("APP_NAME", "DocuRAG Test")
    monkeypatch.setenv("APP_ENV", "testing")
    monkeypatch.setenv("APP_DEBUG", "false")
    monkeypatch.setenv("API_PORT", "9000")

    # Disable dotenv loading to test environment variables in isolation.
    settings = Settings(_env_file=None)

    assert settings.app_name == "DocuRAG Test"
    assert settings.app_env == "testing"
    assert settings.app_debug is False
    assert settings.api_port == 9000


def test_invalid_api_port():

    # Ports outside the valid range must be rejected.
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            api_port=70000
        )
