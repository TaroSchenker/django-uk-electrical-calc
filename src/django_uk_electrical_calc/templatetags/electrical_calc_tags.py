"""Zero-credit-link Django template tags for SI/IEC electrical physics readouts."""

from django import template
from django_uk_electrical_calc.physics import (
    calculate_adiabatic,
    calculate_pfc,
    calculate_power_current,
    calculate_ring_final,
    calculate_voltage_drop,
)

register = template.Library()


@register.simple_tag
def electrical_current_a(phase: str, voltage_v, power_kw, power_factor=1) -> str:
    res = calculate_power_current(phase, voltage_v, power_kw, power_factor)
    return f"{res['current_a']} A"


@register.simple_tag
def electrical_voltage_drop_v(mv_per_a_m, current_a, length_m, supply_voltage_v=230) -> str:
    res = calculate_voltage_drop(mv_per_a_m, current_a, length_m, supply_voltage_v)
    return f"{res['drop_v']} V ({res['drop_pct']}%)"


@register.simple_tag
def electrical_adiabatic_mm2(fault_current_a, disconnection_time_s, k_factor) -> str:
    res = calculate_adiabatic(fault_current_a, disconnection_time_s, k_factor)
    return f"{res['min_csa_mm2_rounded_up']} mm²"


@register.simple_tag
def electrical_pfc_kvar(real_power_kw, initial_pf, target_pf) -> str:
    res = calculate_pfc(real_power_kw, initial_pf, target_pf)
    return f"{res['required_capacitor_kvar']} kVAr"


@register.simple_tag
def electrical_ring_midpoint(r1_ohm, rn_ohm, r2_ohm) -> str:
    res = calculate_ring_final(r1_ohm, rn_ohm, r2_ohm)
    return f"{res['r1_r2_midpoint_ohm']} Ω"


@register.inclusion_tag("django_uk_electrical_calc/summary_card.html")
def electrical_physics_card(
    phase: str = "three",
    voltage_v=400,
    power_kw=15,
    power_factor="0.85",
    mv_per_a_m=18,
    length_m=25,
):
    power = calculate_power_current(phase, voltage_v, power_kw, power_factor)
    vdrop = calculate_voltage_drop(mv_per_a_m, power["current_a"], length_m, voltage_v)
    return {"power": power, "vdrop": vdrop}
