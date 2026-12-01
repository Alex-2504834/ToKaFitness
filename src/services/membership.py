from datetime import datetime, timezone
from calendar import monthrange
from models.membership import Subscriptions
from utils.dates import asUtc


subscriptionPrice = 999


def nextBillingDate(value):
    month = value.month % 12 + 1
    year = value.year + (value.month == 12)
    return value.replace(year=year, month=month, day=min(value.day, monthrange(year, month)[1]))


def activeSubscription(session, userId):
    item = session.get(Subscriptions, userId)
    if item is None:
        return None
    expiry = asUtc(item.expires_at)
    now = datetime.now(timezone.utc)
    if item.auto_renew and expiry <= now:
        while expiry <= now:
            expiry = nextBillingDate(expiry)
        item.expires_at = expiry
        session.add(item)
        session.commit()
    return item if expiry > now else None
