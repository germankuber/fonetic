"""Application settings using Pydantic Settings."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class AlgorithmSettings(BaseSettings):
    """Algorithm-specific settings."""

    model_config = SettingsConfigDict(env_prefix="FONETIC_ALGORITHM_")

    default_algorithm: str = Field(
        default="combined",
        description="Default algorithm to use",
    )
    available_algorithms: list[str] = Field(
        default=[
            "sequence_matcher",
            "levenshtein",
            "jaro_winkler",
            "damerau_levenshtein",
            "combined",
        ],
    )
    jaro_winkler_prefix_scale: float = Field(
        default=0.1,
        ge=0.0,
        le=0.25,
        description="Jaro-Winkler prefix weight",
    )


class ThresholdSettings(BaseSettings):
    """Threshold configuration."""

    model_config = SettingsConfigDict(env_prefix="FONETIC_THRESHOLD_")

    default_threshold: float = Field(
        default=0.5,
        ge=0.0,
        le=1.0,
        description="Default similarity threshold",
    )
    threshold_range: list[float] = Field(
        default=[0.3, 0.4, 0.5, 0.6, 0.7, 0.8],
        description="Thresholds to test in batch mode",
    )

    @field_validator("threshold_range")
    @classmethod
    def validate_thresholds(cls, v: list[float]) -> list[float]:
        """Validate that all thresholds are between 0 and 1."""
        for t in v:
            if not 0.0 <= t <= 1.0:
                raise ValueError(f"Threshold {t} must be between 0 and 1")
        return sorted(v)


class CacheSettings(BaseSettings):
    """Cache configuration."""

    model_config = SettingsConfigDict(env_prefix="FONETIC_CACHE_")

    enabled: bool = Field(default=True, description="Enable phonetic caching")
    path: Path = Field(
        default=Path("phonetic_cache.json"),
        description="Cache file path",
    )
    auto_save: bool = Field(
        default=True,
        description="Auto-save cache on exit",
    )


class OutputSettings(BaseSettings):
    """Output configuration."""

    model_config = SettingsConfigDict(env_prefix="FONETIC_OUTPUT_")

    format: Literal["table", "json", "csv"] = Field(
        default="table",
        description="Default output format",
    )
    export_path: Path = Field(
        default=Path("results"),
        description="Default export directory",
    )
    colorize: bool = Field(
        default=True,
        description="Enable colored output",
    )
    verbose: bool = Field(
        default=False,
        description="Verbose output",
    )


class PhoneticSettings(BaseSettings):
    """Phonetic conversion settings."""

    model_config = SettingsConfigDict(env_prefix="FONETIC_PHONETIC_")

    language: str = Field(
        default="es",
        description="Language for phonetic conversion",
    )
    syllable_language: str = Field(
        default="es_ES",
        description="Language for syllabification",
    )
    espeak_voice: str = Field(
        default="es",
        description="eSpeak voice to use",
    )


class Settings(BaseSettings):
    """Main application settings."""

    model_config = SettingsConfigDict(
        env_prefix="FONETIC_",
        env_nested_delimiter="__",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Nested settings
    algorithms: AlgorithmSettings = Field(default_factory=AlgorithmSettings)
    thresholds: ThresholdSettings = Field(default_factory=ThresholdSettings)
    cache: CacheSettings = Field(default_factory=CacheSettings)
    output: OutputSettings = Field(default_factory=OutputSettings)
    phonetic: PhoneticSettings = Field(default_factory=PhoneticSettings)

    # Debug mode
    debug: bool = Field(default=False, description="Enable debug mode")


@lru_cache
def get_settings() -> Settings:
    """Get application settings (singleton pattern)."""
    return Settings()
