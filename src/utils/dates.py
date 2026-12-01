from datetime import datetime, timezone


def asUtc(value: datetime):
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


def localTime(value: datetime):
    return asUtc(value).astimezone()
