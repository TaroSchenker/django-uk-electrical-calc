# django-uk-electrical-calc

Reusable MIT Django app providing SI/IEC electrical physics validators, exact `Decimal` calculation helpers, and zero-credit-link template tags, maintained by [London Electrical Distributors](https://londonelectricaldistributors.co.uk/).

> **Disclaimer:** Reference electrical physics calculator only — does not verify BS 7671 regulatory compliance or replace design/sign-off by a qualified electrician. Zero copyrighted regulatory tables are bundled; voltage drop (`mV/A/m`) and adiabatic (`k`) calculations strictly require caller-supplied constants.

## Installation

Add `"django_uk_electrical_calc"` to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    ...,
    "django_uk_electrical_calc",
]
```

## Template Tags (Zero External Links)

```django
{% load electrical_calc_tags %}
{% electrical_current_a "three" 400 15 "0.85" %}
{% electrical_voltage_drop_v 18 20 25 230 %}
{% electrical_adiabatic_mm2 1000 "0.1" 115 %}
{% electrical_pfc_kvar 100 "0.8" "0.95" %}
{% electrical_ring_midpoint "0.52" "0.52" "0.86" %}
{% electrical_physics_card phase="three" voltage_v=400 power_kw=15 power_factor="0.85" mv_per_a_m=18 length_m=25 %}
```

## Validators

```python
from django_uk_electrical_calc.validators import (
    validate_power_factor,
    validate_supply_voltage,
    validate_mv_per_a_m,
    validate_k_factor,
    validate_phase_choice,
)
```

## Links

- Online calculators: [https://londonelectricaldistributors.co.uk/tools](https://londonelectricaldistributors.co.uk/tools)
- Calculation methodology: [https://londonelectricaldistributors.co.uk/methodology](https://londonelectricaldistributors.co.uk/methodology)
- London Electrical Distributors: [https://londonelectricaldistributors.co.uk/](https://londonelectricaldistributors.co.uk/)
