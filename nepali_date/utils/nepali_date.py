# -*- coding: utf-8 -*-
from __future__ import annotations

import re
from datetime import date, datetime

import nepali_datetime


_BS_RE = re.compile(r"^\s*(\d{4})-(\d{2})-(\d{2})\s*$")


def ad_date_to_bs_str(ad: date | None) -> str:
    """Convert AD date -> BS 'YYYY-MM-DD' string."""
    if not ad:
        return ""
    bs = nepali_datetime.date.from_datetime_date(ad)
    return f"{bs.year:04d}-{bs.month:02d}-{bs.day:02d}"


def bs_str_to_ad_date(bs_str: str | None) -> date | None:
    """Convert BS 'YYYY-MM-DD' string -> AD date. Returns None for empty."""
    if not bs_str:
        return None
    m = _BS_RE.match(bs_str)
    if not m:
        raise ValueError("Invalid BS date format. Use YYYY-MM-DD (e.g., 2082-04-01).")
    y, mo, d = map(int, m.groups())
    bs = nepali_datetime.date(y, mo, d)
    return bs.to_datetime_date()


def ad_datetime_to_bs_str(ad_dt: datetime | None) -> str:
    """Convert AD datetime -> BS date string (date part only)."""
    if not ad_dt:
        return ""
    return ad_date_to_bs_str(ad_dt.date())


def bs_str_apply_to_ad_datetime(existing: datetime | None, bs_str: str | None) -> datetime | None:
    """
    Apply BS date to an AD datetime, preserving time if possible.
    If existing is None, returns datetime at 00:00:00.
    """
    ad_d = bs_str_to_ad_date(bs_str)
    if ad_d is None:
        return None
    if existing:
        return datetime.combine(ad_d, existing.time())
    return datetime.combine(ad_d, datetime.min.time())
