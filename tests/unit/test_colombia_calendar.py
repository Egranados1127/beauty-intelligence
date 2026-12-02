"""Pruebas Unitarias para ColombiaCalendarService (Ley Emiliani y Ley 2300 de 2023).
"""
from datetime import date, datetime
from zoneinfo import ZoneInfo
import pytest

from src.shared_kernel.domain.calendar import COLOMBIA_TZ, ColombiaCalendarService


def test_fixed_holidays():
    # 2026 festivos fijos
    assert ColombiaCalendarService.is_holiday(date(2026, 1, 1))   # Año Nuevo
    assert ColombiaCalendarService.is_holiday(date(2026, 5, 1))   # Día del Trabajo
    assert ColombiaCalendarService.is_holiday(date(2026, 7, 20))  # Independencia
    assert ColombiaCalendarService.is_holiday(date(2026, 8, 7))   # Batalla Boyacá
    assert ColombiaCalendarService.is_holiday(date(2026, 12, 8))  # Inmaculada Concepción
    assert ColombiaCalendarService.is_holiday(date(2026, 12, 25)) # Navidad


def test_ley_emiliani_transfers():
    # 2026: 12 de Octubre (Día de la Raza) cae lunes -> es festivo
    # 2026: 6 de Enero cae martes -> se traslada al lunes 12 de Enero
    assert ColombiaCalendarService.is_holiday(date(2026, 1, 12))
    assert not ColombiaCalendarService.is_holiday(date(2026, 1, 6))


def test_easter_and_holy_week():
    # Pascua 2026: 5 de Abril de 2026
    easter_2026 = ColombiaCalendarService.get_easter_sunday(2026)
    assert easter_2026 == date(2026, 4, 5)
    # Jueves Santo: 2 de Abril de 2026
    assert ColombiaCalendarService.is_holiday(date(2026, 4, 2))
    # Viernes Santo: 3 de Abril de 2026
    assert ColombiaCalendarService.is_holiday(date(2026, 4, 3))


def test_business_days_addition():
    # 5 días hábiles a partir del viernes 10 de julio de 2026
    # Sábado 11 (no), Domingo 12 (no), Lunes 13 (h1), Martes 14 (h2), Miércoles 15 (h3), Jueves 16 (h4), Viernes 17 (h5)
    start = date(2026, 7, 10)
    end = ColombiaCalendarService.add_business_days(start, 5)
    assert end == date(2026, 7, 17)


def test_ley_2300_contact_windows():
    # Martes hábil 10:00 AM -> Permitido para marketing
    dt_ok = datetime(2026, 7, 14, 10, 0, tzinfo=COLOMBIA_TZ)
    assert ColombiaCalendarService.is_allowed_contact_time(dt_ok, intent="MARKETING")

    # Martes hábil 20:30 (8:30 PM) -> Fuera de horario (máximo 19:00)
    dt_late = datetime(2026, 7, 14, 20, 30, tzinfo=COLOMBIA_TZ)
    assert not ColombiaCalendarService.is_allowed_contact_time(dt_late, intent="MARKETING")

    # Sábado 14:00 (2:00 PM) -> Permitido (hasta las 15:00)
    dt_sat_ok = datetime(2026, 7, 18, 14, 0, tzinfo=COLOMBIA_TZ)
    assert ColombiaCalendarService.is_allowed_contact_time(dt_sat_ok, intent="MARKETING")

    # Sábado 16:00 (4:00 PM) -> Fuera de horario en sábado
    dt_sat_late = datetime(2026, 7, 18, 16, 0, tzinfo=COLOMBIA_TZ)
    assert not ColombiaCalendarService.is_allowed_contact_time(dt_sat_late, intent="MARKETING")

    # Domingo o Festivo (ej. 20 de julio) -> Prohibido para marketing
    dt_holiday = datetime(2026, 7, 20, 10, 0, tzinfo=COLOMBIA_TZ)
    assert not ColombiaCalendarService.is_allowed_contact_time(dt_holiday, intent="MARKETING")

    # UTILITY / Confirmación de cita -> Permitido incluso en festivo o noche (transaccional)
    assert ColombiaCalendarService.is_allowed_contact_time(dt_holiday, intent="UTILITY")
