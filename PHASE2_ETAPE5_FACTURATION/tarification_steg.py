"""Published STEG MT tariff scenarios; these are not a contract-specific invoice."""
from datetime import date, datetime, time
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "tarifs_steg_publies.json"
CONFIG = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
MONEY = Decimal("0.001")
TIME_FORMAT = "%H:%M"


def _clock(value):
    return time.fromisoformat(value)


def time_period(timestamp):
    """Return the standard three-period STEG band for a local, timezone-naive reading."""
    if isinstance(timestamp, str):
        timestamp = datetime.fromisoformat(timestamp)
    if not isinstance(timestamp, datetime):
        raise TypeError("timestamp must be a datetime or ISO datetime string")

    schedule = CONFIG["three_period_schedule"]
    season = "winter" if timestamp.month in schedule["winter_months"] else "summer"
    times = schedule[season]
    current = timestamp.time()
    night_start = _clock(times["night_start"])
    day_start = _clock(times["day_start"])
    peak_start = _clock(times["evening_peak_start"])

    if current >= night_start or current < day_start:
        return "nuit"
    if current >= peak_start:
        return "pointe_soir"
    return "jour"


def expected_period_counts(year, month):
    """Count expected 15-minute intervals in each band for a complete local month."""
    first = date(year, month, 1)
    days = (date(year + (month == 12), month % 12 + 1, 1) - first).days
    counts = {"jour": 0, "pointe_soir": 0, "nuit": 0}
    for day in range(1, days + 1):
        for quarter in range(96):
            timestamp = datetime(year, month, day, quarter // 4, (quarter % 4) * 15)
            counts[time_period(timestamp)] += 1
    return counts


def money(value):
    return Decimal(str(value)).quantize(MONEY, rounding=ROUND_HALF_UP)


def calculate_published_bill(energy_by_period, tariff, subscribed_power=None):
    """Estimate energy, capacity fee, municipal surtax and VAT from the published table."""
    tariffs = CONFIG["tariffs"]
    taxes = CONFIG["taxes"]
    power = Decimal(str(
        CONFIG["contract_assumptions"]["subscribed_power"]
        if subscribed_power is None else subscribed_power
    ))
    if power < 0:
        raise ValueError("Subscribed power cannot be negative")

    energy = {name: Decimal(str(value)) for name, value in energy_by_period.items()}
    if any(value < 0 for value in energy.values()):
        raise ValueError("Energy by tariff period cannot be negative")

    if tariff == "uniforme":
        total_kwh = sum(energy.values(), Decimal("0"))
        rates = tariffs["uniforme"]
        energy_charge = money(total_kwh * Decimal(str(rates["energy_mill_per_kwh"])) / 1000)
        power_charge = money(power * Decimal(str(rates["power_mill_per_kva_month"])) / 1000)
        period_charges = {"uniforme": energy_charge}
    elif tariff == "postes_horaires":
        rates = tariffs["postes_horaires"]["energy_mill_per_kwh"]
        period_charges = {
            period: money(kwh * Decimal(str(rates[period])) / 1000)
            for period, kwh in energy.items()
        }
        energy_charge = money(sum(period_charges.values(), Decimal("0")))
        power_charge = money(power * Decimal(str(
            tariffs["postes_horaires"]["power_mill_per_kw_month"]
        )) / 1000)
        total_kwh = sum(energy.values(), Decimal("0"))
    else:
        raise ValueError("Tariff must be 'uniforme' or 'postes_horaires'")

    municipal = money(
        total_kwh * Decimal(str(taxes["municipal_surtax_mill_per_kwh"])) / 1000
    )
    vat = money(
        (energy_charge + power_charge)
        * Decimal(str(taxes["vat_rate_non_irrigation"]))
    )
    total = money(energy_charge + power_charge + municipal + vat)
    return {
        "energy_kwh": money(total_kwh),
        "energy_charge_tnd": energy_charge,
        "period_charges_tnd": period_charges,
        "power_charge_tnd": power_charge,
        "municipal_surtax_tnd": municipal,
        "vat_tnd": vat,
        "total_tnd": total,
    }
