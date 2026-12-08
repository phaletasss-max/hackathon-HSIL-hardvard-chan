"""Anaemia definition for children 6-59 months: WHO 2024 guideline as adopted by Peru.

RM 251-2024-MINSA / NTS 213-MINSA/DGIESP-2024: from 500 m upwards haemoglobin is adjusted for altitude,
    adjustment (g/L) = 0.0056384 * altitude_m + 0.0000003 * altitude_m**2,
and compared with 105 g/L (6-23 months) or 110 g/L (24-59 months).

ENDES stores haemoglobin in tenths of g/dL, which is g/L. INEI rounds the adjustment *up* to the next
unit (0.1 g/dL). With that rounding this module reproduces INEI's adjusted haemoglobin (HC56A) at every
altitude and its anaemia flag (HC57A) for every measured child in ENDES 2024 and 2025; see
pipeline/results/validation.json. Integers are used throughout to avoid float edge cases.
"""
import math

MIN_ALTITUDE_FOR_ADJUSTMENT = 500


def altitude_adjustment(altitude_m):
    """Adjustment in g/L (= tenths of g/dL), rounded up as in INEI's ENDES files."""
    if altitude_m is None or altitude_m < MIN_ALTITUDE_FOR_ADJUSTMENT:
        return 0
    return math.ceil(0.0056384 * altitude_m + 0.0000003 * altitude_m ** 2)


def threshold(age_months):
    """Cut-off in g/L for children 6-59 months."""
    return 105 if age_months < 24 else 110


def adjusted_haemoglobin(hb_g_l, altitude_m):
    return hb_g_l - altitude_adjustment(altitude_m)


def is_anaemic(hb_g_l, altitude_m, age_months):
    return adjusted_haemoglobin(hb_g_l, altitude_m) < threshold(age_months)
