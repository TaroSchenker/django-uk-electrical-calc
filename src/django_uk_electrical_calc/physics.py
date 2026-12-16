"""Pure SI/IEC electrical physics helpers for Django views, models, and templates."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, ROUND_UP
from typing import Sequence, Tuple, Union

DISCLAIMER = (
    "Reference electrical physics calculator only — does not verify BS 7671 "
    "regulatory compliance or replace design/sign-off by a qualified electrician."
)

Number = Union[int, float, str, Decimal]
_PI = Decimal("3.14159265358979323846264338327950")
_SQRT3 = Decimal("3").sqrt()


def _dec(val: Number, name: str, *, allow_zero: bool = False, max_val: Decimal = Decimal("1000000000")) -> Decimal:
    if isinstance(val, bool):
        raise ValueError(f"{name} must be numeric.")
    try:
        d = val if isinstance(val, Decimal) else Decimal(str(val))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValueError(f"{name} must be a valid finite number.") from exc
    if not d.is_finite():
        raise ValueError(f"{name} must be finite.")
    if allow_zero:
        if d < 0:
            raise ValueError(f"{name} must be non-negative.")
    elif d <= 0:
        raise ValueError(f"{name} must be strictly positive.")
    if d > max_val:
        raise ValueError(f"{name} exceeds maximum allowed bound {max_val}.")
    return d


def _q(val: Decimal, places: int, mode: str = ROUND_HALF_UP) -> Decimal:
    return val.quantize(Decimal("1").scaleb(-places), rounding=mode)


def calculate_power_current(phase: str, voltage_v: Number, power_kw: Number, power_factor: Number = 1) -> dict:
    ph = phase.strip().lower()
    if ph not in ("dc", "single", "three"):
        raise ValueError("phase must be 'dc', 'single', or 'three'.")
    v = _dec(voltage_v, "voltage_v", max_val=Decimal("100000"))
    p_kw = _dec(power_kw, "power_kw", max_val=Decimal("1000000"))
    pf = _dec(power_factor, "power_factor", max_val=Decimal("1"))
    if ph == "dc" and pf != Decimal("1"):
        raise ValueError("DC circuits require power_factor == 1.")
    p_w = p_kw * Decimal("1000")
    k_u = _SQRT3 * v if ph == "three" else v
    amps = p_w / (k_u * pf)
    kva = p_kw / pf
    kvar = kva * ((Decimal("1") - pf) * (Decimal("1") + pf)).sqrt()
    return {
        "phase": ph,
        "voltage_v": _q(v, 2),
        "power_kw": _q(p_kw, 3),
        "power_factor": _q(pf, 3),
        "current_a": _q(amps, 3),
        "current_a_rounded_up": _q(amps, 2, ROUND_UP),
        "apparent_kva": _q(kva, 3),
        "reactive_kvar": _q(kvar, 3),
        "disclaimer": DISCLAIMER,
    }


def calculate_voltage_drop(mv_per_a_m: Number, current_a: Number, length_m: Number, supply_voltage_v: Number = 230) -> dict:
    coeff = _dec(mv_per_a_m, "mv_per_a_m", max_val=Decimal("1000"))
    amps = _dec(current_a, "current_a", max_val=Decimal("100000"))
    length = _dec(length_m, "length_m", max_val=Decimal("10000"))
    v_sup = _dec(supply_voltage_v, "supply_voltage_v", max_val=Decimal("100000"))
    drop_mv = coeff * amps * length
    drop_v = drop_mv / Decimal("1000")
    drop_pct = (drop_v / v_sup) * Decimal("100")
    return {
        "mv_per_a_m": _q(coeff, 3),
        "current_a": _q(amps, 2),
        "length_m": _q(length, 2),
        "supply_voltage_v": _q(v_sup, 2),
        "drop_mv": _q(drop_mv, 2),
        "drop_v": _q(drop_v, 3),
        "drop_pct": _q(drop_pct, 2),
        "load_voltage_v": _q(v_sup - drop_v, 3),
        "disclaimer": DISCLAIMER,
    }


def calculate_adiabatic(fault_current_a: Number, disconnection_time_s: Number, k_factor: Number) -> dict:
    fi = _dec(fault_current_a, "fault_current_a", max_val=Decimal("1000000"))
    t = _dec(disconnection_time_s, "disconnection_time_s", max_val=Decimal("100"))
    k = _dec(k_factor, "k_factor", max_val=Decimal("1000"))
    i2t = (fi * fi) * t
    csa = i2t.sqrt() / k
    return {
        "fault_current_a": _q(fi, 2),
        "disconnection_time_s": _q(t, 4),
        "k_factor": _q(k, 2),
        "let_through_i2t": _q(i2t, 2),
        "min_csa_mm2": _q(csa, 4),
        "min_csa_mm2_rounded_up": _q(csa, 3, ROUND_UP),
        "disclaimer": DISCLAIMER,
    }


def calculate_pfc(real_power_kw: Number, initial_pf: Number, target_pf: Number) -> dict:
    p = _dec(real_power_kw, "real_power_kw", max_val=Decimal("1000000"))
    pf1 = _dec(initial_pf, "initial_pf", max_val=Decimal("1"))
    pf2 = _dec(target_pf, "target_pf", max_val=Decimal("1"))
    if pf2 < pf1:
        raise ValueError("target_pf must be >= initial_pf.")
    tan1 = ((Decimal("1") - pf1) * (Decimal("1") + pf1)).sqrt() / pf1
    tan2 = ((Decimal("1") - pf2) * (Decimal("1") + pf2)).sqrt() / pf2
    return {
        "real_power_kw": _q(p, 3),
        "initial_pf": _q(pf1, 3),
        "target_pf": _q(pf2, 3),
        "required_capacitor_kvar": _q(p * (tan1 - tan2), 3),
        "disclaimer": DISCLAIMER,
    }


def calculate_ring_final(r1_ohm: Number, rn_ohm: Number, r2_ohm: Number) -> dict:
    r1 = _dec(r1_ohm, "r1_ohm", max_val=Decimal("10"))
    rn = _dec(rn_ohm, "rn_ohm", max_val=Decimal("10"))
    r2 = _dec(r2_ohm, "r2_ohm", max_val=Decimal("10"))
    return {
        "r1_rn_midpoint_ohm": _q((r1 + rn) / Decimal("4"), 4),
        "r1_r2_midpoint_ohm": _q((r1 + r2) / Decimal("4"), 4),
        "r1_r2_origin_ohm": _q((r1 * r2) / (r1 + r2), 4),
        "disclaimer": DISCLAIMER,
    }


def calculate_conduit_fill(conduit_id_mm: Number, cables: Sequence[Tuple[Number, int]]) -> dict:
    d_id = _dec(conduit_id_mm, "conduit_id_mm", max_val=Decimal("1000"))
    if not cables:
        raise ValueError("At least one cable group is required.")
    sum_nd2 = Decimal("0")
    total_count = 0
    for d_raw, cnt in cables:
        d = _dec(d_raw, "diameter_mm", max_val=Decimal("500"))
        if isinstance(cnt, bool) or not isinstance(cnt, int) or cnt <= 0:
            raise ValueError("Cable count must be a positive integer.")
        sum_nd2 += Decimal(cnt) * d * d
        total_count += cnt
    return {
        "conduit_id_mm": _q(d_id, 2),
        "cable_count": total_count,
        "conduit_area_mm2": _q((_PI * d_id * d_id) / Decimal("4"), 3),
        "total_cable_area_mm2": _q((_PI * sum_nd2) / Decimal("4"), 3),
        "fill_pct": _q((sum_nd2 / (d_id * d_id)) * Decimal("100"), 2),
        "disclaimer": DISCLAIMER,
    }
