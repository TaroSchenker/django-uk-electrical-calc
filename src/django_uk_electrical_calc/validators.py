"""Django model and form validators for SI/IEC electrical physics inputs."""

from decimal import Decimal, InvalidOperation
from django.core.exceptions import ValidationError


def validate_power_factor(value) -> None:
    try:
        d = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValidationError("Enter a valid numeric power factor between 0.01 and 1.00.") from exc
    if not d.is_finite() or d <= 0 or d > 1:
        raise ValidationError("Power factor must be strictly greater than 0 and at most 1.00.")


def validate_supply_voltage(value) -> None:
    try:
        d = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValidationError("Enter a valid numeric voltage in volts.") from exc
    if not d.is_finite() or d < 1 or d > 100000:
        raise ValidationError("Supply voltage must be between 1 V and 100,000 V.")


def validate_mv_per_a_m(value) -> None:
    try:
        d = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValidationError("Enter a valid caller-supplied mV/A/m coefficient.") from exc
    if not d.is_finite() or d <= 0 or d > 1000:
        raise ValidationError("mV/A/m coefficient must be strictly positive and at most 1000.")


def validate_k_factor(value) -> None:
    try:
        d = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValidationError("Enter a valid caller-supplied thermal k constant.") from exc
    if not d.is_finite() or d <= 0 or d > 1000:
        raise ValidationError("Thermal k factor must be strictly positive and at most 1000.")


def validate_phase_choice(value: str) -> None:
    if str(value).strip().lower() not in ("dc", "single", "three"):
        raise ValidationError("Supply phase must be 'dc', 'single', or 'three'.")
