"""Resolve startup selections against the planning capability inventory."""

from pathlib import Path

from pydantic import BaseModel, ConfigDict, TypeAdapter, ValidationError

from app.core.settings import ConfigurationError

INVENTORY = Path(__file__).resolve().parents[2] / "capabilities.json"


class CapabilitySelectionError(ConfigurationError):
    """A requested capability cannot be enabled safely."""


class Capability(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True)

    id: str
    enabled: bool
    implementation: str
    verification: str
    deployment: str


def validate_provider_selection(selected: tuple[str, ...]) -> None:
    try:
        rows = TypeAdapter(list[Capability]).validate_json(INVENTORY.read_bytes())
    except (ValidationError, OSError):
        raise CapabilitySelectionError("Capability inventory is unavailable or invalid") from None

    registry = {row.id: row for row in rows}
    if not registry or len(registry) != len(rows):
        raise CapabilitySelectionError("Capability inventory is empty or has duplicate IDs")

    for identifier in selected:
        capability = registry.get(identifier)
        if capability is None:
            raise CapabilitySelectionError("Unknown capability selection")
        if (
            not capability.enabled
            or capability.implementation != "IMPLEMENTED"
            or capability.verification != "VERIFIED"
            or capability.deployment != "ELIGIBLE"
        ):
            raise CapabilitySelectionError("Selected capability unavailable in this profile")
    if selected:
        # A registry entry alone cannot supply a runtime provider binding.
        raise CapabilitySelectionError("Selected capability unavailable in this runtime")
