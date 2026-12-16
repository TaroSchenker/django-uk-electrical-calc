import os
import sys
import django
from django.conf import settings

if not settings.configured:
    settings.configure(
        DEBUG=True,
        SECRET_KEY="test-secret-key-not-for-prod",
        INSTALLED_APPS=["django_uk_electrical_calc"],
        TEMPLATES=[
            {
                "BACKEND": "django.template.backends.django.DjangoTemplates",
                "APP_DIRS": True,
            }
        ],
        DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
    )
    django.setup()

import unittest
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.template import Context, Template

from django_uk_electrical_calc.physics import (
    DISCLAIMER,
    calculate_adiabatic,
    calculate_conduit_fill,
    calculate_pfc,
    calculate_power_current,
    calculate_ring_final,
    calculate_voltage_drop,
)
from django_uk_electrical_calc.validators import (
    validate_k_factor,
    validate_mv_per_a_m,
    validate_phase_choice,
    validate_power_factor,
    validate_supply_voltage,
)


class TestDjangoUkElectricalCalc(unittest.TestCase):
    def test_validators(self):
        validate_power_factor("0.85")
        validate_supply_voltage(230)
        validate_mv_per_a_m(18)
        validate_k_factor(115)
        validate_phase_choice("three")
        with self.assertRaises(ValidationError):
            validate_power_factor("1.2")
        with self.assertRaises(ValidationError):
            validate_power_factor("0")
        with self.assertRaises(ValidationError):
            validate_supply_voltage(0)
        with self.assertRaises(ValidationError):
            validate_mv_per_a_m(-1)
        with self.assertRaises(ValidationError):
            validate_k_factor(0)
        with self.assertRaises(ValidationError):
            validate_phase_choice("six-phase")

    def test_physics_helpers(self):
        p = calculate_power_current("three", 400, 15, "0.85")
        self.assertEqual(p["current_a"], Decimal("25.471"))
        self.assertEqual(p["disclaimer"], DISCLAIMER)

        vd = calculate_voltage_drop(18, 20, 25, 230)
        self.assertEqual(vd["drop_v"], Decimal("9.000"))
        self.assertEqual(vd["drop_pct"], Decimal("3.91"))

        ad = calculate_adiabatic(1000, "0.1", 115)
        self.assertEqual(ad["min_csa_mm2_rounded_up"], Decimal("2.750"))

        pfc = calculate_pfc(100, "0.8", "0.95")
        self.assertEqual(pfc["required_capacitor_kvar"], Decimal("42.132"))

        rf = calculate_ring_final("0.52", "0.52", "0.86")
        self.assertEqual(rf["r1_r2_midpoint_ohm"], Decimal("0.3450"))

        cf = calculate_conduit_fill(20, [(5, 4)])
        self.assertEqual(cf["fill_pct"], Decimal("25.00"))

    def test_template_tags_zero_credit_links(self):
        tpl = Template(
            "{% load electrical_calc_tags %}"
            "{% electrical_current_a 'three' 400 15 '0.85' %}|"
            "{% electrical_voltage_drop_v 18 20 25 230 %}|"
            "{% electrical_adiabatic_mm2 1000 '0.1' 115 %}|"
            "{% electrical_pfc_kvar 100 '0.8' '0.95' %}|"
            "{% electrical_ring_midpoint '0.52' '0.52' '0.86' %}|"
            "{% electrical_physics_card phase='three' voltage_v=400 power_kw=15 power_factor='0.85' mv_per_a_m=18 length_m=25 %}"
        )
        rendered = tpl.render(Context({}))
        self.assertIn("25.471 A", rendered)
        self.assertIn("9.000 V (3.91%)", rendered)
        self.assertIn("2.750 mm²", rendered)
        self.assertIn("42.132 kVAr", rendered)
        self.assertIn("0.3450 Ω", rendered)
        self.assertIn("does not verify BS 7671", rendered)
        # Strict zero credit links check
        self.assertNotIn("<a ", rendered.lower())
        self.assertNotIn("http://", rendered.lower())
        self.assertNotIn("https://", rendered.lower())


if __name__ == "__main__":
    unittest.main()
