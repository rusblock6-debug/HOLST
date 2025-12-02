import asyncio
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock

from dateutil.relativedelta import relativedelta


class InteractsWithDateTimeFormatsMixin:
    @classmethod
    def utc_datetime_iso_zulu(cls, hours: int = 0, years: int = 0) -> str:
        return cls.utc_datetime_iso(hours, years).replace('+00:00', 'Z')

    @staticmethod
    def utc_datetime_iso(hours: int = 0, years: int = 0) -> str:
        return (
                datetime.now(timezone.utc)
                + timedelta(hours=hours)
                + relativedelta(years=years)
        ).isoformat()
