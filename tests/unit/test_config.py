from dataclasses import FrozenInstanceError
from pathlib import Path
from unittest.mock import Mock

import pytest

from backend import config
from backend.config import Settings, get_settings


TEST_API_KEY = "test-api-key"
TEST_MODEL = "test-model"


@pytest.fixture
def configured_environment(monkeypatch):
    mocked_dotenv = Mock()

    monkeypatch.setattr(
        config,
        "load_dotenv",
        mocked_dotenv
    )

    monkeypatch.setenv(
        "OPENAI_API_KEY",
        TEST_API_KEY
    )

    monkeypatch.setenv(
        "OPENAI_MODEL",
        TEST_MODEL
    )

    monkeypatch.setenv(
        "OPENAI_TIMEOUT_SECONDS",
        "45"
    )

    monkeypatch.setenv(
        "OPENAI_MAX_OUTPUT_TOKENS",
        "3000"
    )

    return mocked_dotenv


def test_valid_configuration(configured_environment):
    settings = get_settings()

    assert isinstance(settings, Settings)

    assert settings.api_key == TEST_API_KEY
    assert settings.model == TEST_MODEL
    assert settings.timeout_seconds == 45
    assert settings.max_output_tokens == 3000

    expected_path = (
        Path(config.__file__).resolve().parents[1]
        / ".env"
    )

    configured_environment.assert_called_once_with(
        expected_path,
        override=False
    )


def test_default_values(monkeypatch, configured_environment):
    monkeypatch.delenv(
        "OPENAI_TIMEOUT_SECONDS",
        raising=False
    )

    monkeypatch.delenv(
        "OPENAI_MAX_OUTPUT_TOKENS",
        raising=False
    )

    settings = get_settings()

    assert settings.timeout_seconds == 25
    assert settings.max_output_tokens == 6000


def test_whitespace_is_removed(
    monkeypatch,
    configured_environment
):
    monkeypatch.setenv(
        "OPENAI_API_KEY",
        "  test-api-key  "
    )

    monkeypatch.setenv(
        "OPENAI_MODEL",
        "  test-model  "
    )

    settings = get_settings()

    assert settings.api_key == TEST_API_KEY
    assert settings.model == TEST_MODEL


@pytest.mark.parametrize(
    "value",
    [
        None,
        "",
        "   "
    ]
)
def test_missing_api_key(
    monkeypatch,
    configured_environment,
    value
):
    if value is None:
        monkeypatch.delenv(
            "OPENAI_API_KEY",
            raising=False
        )
    else:
        monkeypatch.setenv(
            "OPENAI_API_KEY",
            value
        )

    with pytest.raises(ValueError) as error:
        get_settings()

    assert str(error.value) == (
        "OPENAI_API_KEY is not configured."
    )


@pytest.mark.parametrize(
    "value",
    [
        None,
        "",
        "   "
    ]
)
def test_missing_model(
    monkeypatch,
    configured_environment,
    value
):
    if value is None:
        monkeypatch.delenv(
            "OPENAI_MODEL",
            raising=False
        )
    else:
        monkeypatch.setenv(
            "OPENAI_MODEL",
            value
        )

    with pytest.raises(ValueError) as error:
        get_settings()

    assert str(error.value) == (
        "OPENAI_MODEL is not configured."
    )


@pytest.mark.parametrize(
    "value",
    [
        "0",
        "-10"
    ]
)
def test_invalid_timeout(
    monkeypatch,
    configured_environment,
    value
):
    monkeypatch.setenv(
        "OPENAI_TIMEOUT_SECONDS",
        value
    )

    with pytest.raises(ValueError) as error:
        get_settings()

    assert str(error.value) == (
        "Timeout must be greater than zero."
    )


@pytest.mark.parametrize(
    "value",
    [
        "0",
        "-100"
    ]
)
def test_invalid_max_output_tokens(
    monkeypatch,
    configured_environment,
    value
):
    monkeypatch.setenv(
        "OPENAI_MAX_OUTPUT_TOKENS",
        value
    )

    with pytest.raises(ValueError) as error:
        get_settings()

    assert str(error.value) == (
        "Maximum output tokens must be greater than zero."
    )


@pytest.mark.parametrize(
    "variable, value",
    [
        ("OPENAI_TIMEOUT_SECONDS", "abc"),
        ("OPENAI_TIMEOUT_SECONDS", "2.5"),
        ("OPENAI_MAX_OUTPUT_TOKENS", "abc"),
        ("OPENAI_MAX_OUTPUT_TOKENS", "100.5")
    ]
)
def test_non_integer_configuration(
    monkeypatch,
    configured_environment,
    variable,
    value
):
    monkeypatch.setenv(variable, value)

    with pytest.raises(ValueError):
        get_settings()


def test_api_key_is_hidden_in_representation(
    configured_environment
):
    settings = get_settings()

    representation = repr(settings)

    assert TEST_API_KEY not in representation
    assert "api_key=" not in representation

    assert TEST_MODEL in representation


def test_settings_are_immutable(configured_environment):
    settings = get_settings()

    with pytest.raises(FrozenInstanceError):
        settings.timeout_seconds = 100