"""Servicio de Calendario Oficial de Colombia y Cumplimiento Ley 2300 / Ley Emiliani.
Fuente Única de Verdad: SPEC.md (REQ-02, REQ-09, SEC-MVP-07, Ley 51 de 1983, Ley 2300 de 2023).
Zona horaria oficial: America/Bogota (UTC-5).
"""
from __future__ import annotations

from datetime import date, datetime, time, timedelta
from typing import Set, Dict
from zoneinfo import ZoneInfo

# Zona horaria oficial del ecosistema
COLOMBIA_TZ = ZoneInfo("America/Bogota")


class ColombiaCalendarService:
    """Calculador de festivos oficiales de Colombia y validador de ventanas legales de contacto.
    Implementa:
    1. Ley 51 de 1983 (Ley Emiliani) para traslado de festivos a lunes.
    2. Algoritmo Meeus/Jones/Butcher para cómputo determinístico de Pascua.
    3. Ley 2300 de 2023 (Horarios hábiles de contacto comercial y de cobranza).
    4. Ley 1480 de 2011 (Cómputo de 5 días hábiles para derecho de retracto).
    5. Ley 1581 de 2012 (SLA hábil de 10 y 15 días para trámites ARCO).
    """

    _holidays_cache: Dict[int, Set[date]] = {}

    @staticmethod
    def get_easter_sunday(year: int) -> date:
        """Cálculo determinístico del Domingo de Pascua (algoritmo anónimo de Butcher / Meeus)."""
        a = year % 19
        b = year // 100
        c = year % 100
        d = b // 4
        e = b % 4
        f = (b + 8) // 25
        g = (b - f + 1) // 3
        h = (19 * a + b - d - g + 15) % 30
        i = c // 4
        k = c % 4
        l = (32 + 2 * e + 2 * i - h - k) % 7
        m = (a + 11 * h + 22 * l) // 451
        month = (h + l - 7 * m + 114) // 31
        day = ((h + l - 7 * m + 114) % 31) + 1
        return date(year, month, day)

    @classmethod
    def _next_monday(cls, d: date) -> date:
        """Si la fecha no es lunes (weekday 0), se traslada al lunes inmediatamente posterior."""
        days_ahead = (0 - d.weekday()) % 7
        if days_ahead == 0:
            return d  # Ya es lunes
        return d + timedelta(days=days_ahead)

    @classmethod
    def get_holidays_for_year(cls, year: int) -> Set[date]:
        """Calcula el conjunto completo de días festivos oficiales en Colombia para el año indicado."""
        if year in cls._holidays_cache:
            return cls._holidays_cache[year]

        holidays: Set[date] = set()

        # 1. Festivos con fecha fija (no se trasladan)
        holidays.add(date(year, 1, 1))    # Año Nuevo
        holidays.add(date(year, 5, 1))    # Día del Trabajo
        holidays.add(date(year, 7, 20))   # Independencia de Colombia
        holidays.add(date(year, 8, 7))    # Batalla de Boyacá
        holidays.add(date(year, 12, 8))   # Inmaculada Concepción
        holidays.add(date(year, 12, 25))  # Navidad

        # 2. Festivos sujetos a Ley Emiliani (se trasladan al siguiente lunes)
        holidays.add(cls._next_monday(date(year, 1, 6)))    # Reyes Magos
        holidays.add(cls._next_monday(date(year, 3, 19)))   # San José
        holidays.add(cls._next_monday(date(year, 6, 29)))   # San Pedro y San Pablo
        holidays.add(cls._next_monday(date(year, 8, 15)))   # Asunción de la Virgen
        holidays.add(cls._next_monday(date(year, 10, 12)))  # Día de la Raza
        holidays.add(cls._next_monday(date(year, 11, 1)))   # Todos los Santos
        holidays.add(cls._next_monday(date(year, 11, 11)))  # Independencia de Cartagena

        # 3. Festivos dependientes de Pascua
        easter = cls.get_easter_sunday(year)
        holidays.add(easter - timedelta(days=3))  # Jueves Santo
        holidays.add(easter - timedelta(days=2))  # Viernes Santo

        # Móviles Emiliani basados en Pascua (se trasladan al lunes siguiente)
        ascension = easter + timedelta(days=40)     # Ascensión (40 días tras Pascua, cae jueves)
        holidays.add(cls._next_monday(ascension))

        corpus = easter + timedelta(days=61)        # Corpus Christi (60/61 días tras Pascua)
        holidays.add(cls._next_monday(corpus))

        corazon = easter + timedelta(days=68)       # Sagrado Corazón de Jesús (68 días tras Pascua)
        holidays.add(cls._next_monday(corazon))

        cls._holidays_cache[year] = holidays
        return holidays

    @classmethod
    def is_holiday(cls, d: date) -> bool:
        """Verifica si la fecha dada es festivo oficial en Colombia."""
        holidays = cls.get_holidays_for_year(d.year)
        return d in holidays

    @classmethod
    def is_business_day(cls, d: date, include_saturday: bool = False) -> bool:
        """Retorna True si es día hábil en Colombia.
        Por defecto, lunes a viernes no festivos.
        """
        if cls.is_holiday(d):
            return False
        weekday = d.weekday()  # 0=Lunes, 4=Viernes, 5=Sábado, 6=Domingo
        if include_saturday:
            return weekday in (0, 1, 2, 3, 4, 5)
        return weekday in (0, 1, 2, 3, 4)

    @classmethod
    def add_business_days(cls, start: date, n: int, include_saturday: bool = False) -> date:
        """Suma n días hábiles a una fecha dada, respetando festivos colombianos.
        Útil para cómputos de retracto (5 días hábiles Ley 1480) y SLAs ARCO (10/15 días hábiles Ley 1581).
        """
        current = start
        added = 0
        while added < n:
            current += timedelta(days=1)
            if cls.is_business_day(current, include_saturday=include_saturday):
                added += 1
        return current

    @classmethod
    def is_allowed_contact_time(cls, dt: datetime, intent: str = "MARKETING") -> bool:
        """Evalúa si una fecha/hora es válida para contacto según la Ley 2300 de 2023 ("Dejen de Fregar").
        
        Reglas Ley 2300:
        - Para MARKETING o COBRANZA:
          * Lunes a Viernes: 07:00:00 a 19:00:00.
          * Sábados: 08:00:00 a 15:00:00.
          * Domingos y Festivos: PROHIBIDO TOTALMENTE.
        - Para UTILITY (mensajes transaccionales estrictamente solicitados por el usuario como OTPs o
          confirmación inmediata de reserva en tiempo real): PERMITIDO siempre que no incluya publicidad.
        """
        # Normalizar a zona horaria colombiana
        if dt.tzinfo is None:
            col_dt = dt.replace(tzinfo=COLOMBIA_TZ)
        else:
            col_dt = dt.astimezone(COLOMBIA_TZ)

        intent_upper = intent.upper()
        if intent_upper in ("UTILITY", "AUTHENTICATION", "SERVICE_CONFIRMATION"):
            return True

        current_date = col_dt.date()
        current_time = col_dt.time()

        # Si es festivo o domingo -> PROHIBIDO para Marketing/Cobranza
        if cls.is_holiday(current_date) or current_date.weekday() == 6:
            return False

        weekday = current_date.weekday()

        # Lunes a Viernes: 07:00 a 19:00
        if 0 <= weekday <= 4:
            return time(7, 0, 0) <= current_time <= time(19, 0, 0)

        # Sábados: 08:00 a 15:00
        if weekday == 5:
            return time(8, 0, 0) <= current_time <= time(15, 0, 0)

        return False
