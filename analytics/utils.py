"""
Utility functions for analytics endpoints
"""
from django.db.models import Q, Count, Sum, F, IntegerField
from django.db.models.functions import TruncMonth, TruncWeek, TruncYear, TruncDay
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from core.models import Blog, BlogView, User, Country


def get_time_trunc_func(range_type: str):
    """Get Django truncation function based on range type"""
    trunc_funcs = {
        'month': TruncMonth,
        'week': TruncWeek,
        'year': TruncYear,
        'day': TruncDay,
    }
    return trunc_funcs.get(range_type.lower(), TruncMonth)


def get_time_range_filter(range_type: str, start_date: Optional[str] = None, end_date: Optional[str] = None):
    """
    Get time range filter Q object
    If start_date/end_date provided, use them; otherwise use range_type relative to now
    """
    if start_date and end_date:
        try:
            start = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
            end = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
            return Q(viewed_at__gte=start, viewed_at__lte=end)
        except (ValueError, AttributeError):
            pass
    
    # Default to relative time ranges
    now = datetime.now()
    range_filters = {
        'month': Q(viewed_at__gte=now - timedelta(days=30)),
        'week': Q(viewed_at__gte=now - timedelta(days=7)),
        'year': Q(viewed_at__gte=now - timedelta(days=365)),
        'day': Q(viewed_at__gte=now - timedelta(days=1)),
    }
    return range_filters.get(range_type.lower(), Q())


def calculate_growth_percentage(current: float, previous: float) -> float:
    """Calculate growth/decline percentage"""
    if previous == 0:
        return 100.0 if current > 0 else 0.0
    return round(((current - previous) / previous) * 100, 2)


