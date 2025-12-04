"""
Analytics API endpoints
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q, Count, Sum, F
from django.db.models.functions import TruncMonth, TruncWeek, TruncYear
from django.utils import timezone
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

from core.models import Blog, BlogView, User, Country
from analytics.filter_parser import FilterParser
from analytics.utils import get_time_trunc_func, get_time_range_filter, calculate_growth_percentage


class BlogViewsAnalyticsView(APIView):
    """
    API #1: /analytics/blog-views/
    Groups blogs and views by country or user
    """
    
    def get(self, request):
        object_type = request.query_params.get('object_type', 'country')
        range_type = request.query_params.get('range', 'month')
        filters = request.query_params.get('filters', None)
        
        # Validate object_type
        if object_type not in ['country', 'user']:
            return Response(
                {'error': "object_type must be 'country' or 'user'"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate range
        if range_type not in ['month', 'week', 'year']:
            return Response(
                {'error': "range must be 'month', 'week', or 'year'"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Parse filters
        filter_q = Q()
        if filters:
            try:
                import json
                filter_dict = json.loads(filters) if isinstance(filters, str) else filters
                filter_q = FilterParser.parse(filter_dict)
            except (json.JSONDecodeError, Exception) as e:
                return Response(
                    {'error': f'Invalid filter format: {str(e)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Get time range filter
        time_filter = get_time_range_filter(range_type)
        
        # Base queryset with optimizations
        blog_views = BlogView.objects.select_related(
            'blog', 'blog__author', 'user', 'user__country'
        ).filter(time_filter & filter_q)
        
        # Group by object_type
        if object_type == 'country':
            # Group by country
            results = blog_views.values('user__country__name').annotate(
                number_of_blogs=Count('blog', distinct=True),
                total_views=Count('id')
            ).order_by('-total_views')
            
            data = [
                {
                    'x': item['user__country__name'] or 'Unknown',
                    'y': item['number_of_blogs'],
                    'z': item['total_views']
                }
                for item in results
            ]
        else:  # user
            # Group by user
            results = blog_views.values('user__username', 'user__id').annotate(
                number_of_blogs=Count('blog', distinct=True),
                total_views=Count('id')
            ).order_by('-total_views')
            
            data = [
                {
                    'x': item['user__username'] or f"User-{item['user__id']}",
                    'y': item['number_of_blogs'],
                    'z': item['total_views']
                }
                for item in results
            ]
        
        return Response({'data': data}, status=status.HTTP_200_OK)


class TopAnalyticsView(APIView):
    """
    API #2: /analytics/top/
    Returns Top 10 based on total views
    """
    
    def get(self, request):
        top_type = request.query_params.get('top', 'user')
        range_type = request.query_params.get('range', None)
        filters = request.query_params.get('filters', None)
        
        # Validate top_type
        if top_type not in ['user', 'country', 'blog']:
            return Response(
                {'error': "top must be 'user', 'country', or 'blog'"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Parse filters
        filter_q = Q()
        if filters:
            try:
                import json
                filter_dict = json.loads(filters) if isinstance(filters, str) else filters
                filter_q = FilterParser.parse(filter_dict)
            except (json.JSONDecodeError, Exception) as e:
                return Response(
                    {'error': f'Invalid filter format: {str(e)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Get time range filter if provided
        time_filter = Q()
        if range_type:
            time_filter = get_time_range_filter(range_type)
        
        # Base queryset with optimizations
        blog_views = BlogView.objects.select_related(
            'blog', 'blog__author', 'user', 'user__country'
        ).filter(time_filter & filter_q)
        
        if top_type == 'user':
            results = blog_views.values('user__username', 'user__id').annotate(
                total_views=Count('id')
            ).order_by('-total_views')[:10]
            
            data = [
                {
                    'x': item['user__username'] or f"User-{item['user__id']}",
                    'y': item['total_views'],
                    'z': item['user__id']
                }
                for item in results
            ]
        
        elif top_type == 'country':
            results = blog_views.values('user__country__name', 'user__country__id').annotate(
                total_views=Count('id')
            ).order_by('-total_views')[:10]
            
            data = [
                {
                    'x': item['user__country__name'] or 'Unknown',
                    'y': item['total_views'],
                    'z': item['user__country__id']
                }
                for item in results
            ]
        
        else:  # blog
            results = blog_views.values('blog__title', 'blog__id').annotate(
                total_views=Count('id')
            ).order_by('-total_views')[:10]
            
            data = [
                {
                    'x': item['blog__title'],
                    'y': item['total_views'],
                    'z': item['blog__id']
                }
                for item in results
            ]
        
        return Response({'data': data}, status=status.HTTP_200_OK)


class PerformanceAnalyticsView(APIView):
    """
    API #3: /analytics/performance/
    Shows time-series performance for single user or all users
    """
    
    def get(self, request):
        user_id = request.query_params.get('user_id', None)
        compare = request.query_params.get('compare', 'month')
        filters = request.query_params.get('filters', None)
        
        # Validate compare
        if compare not in ['month', 'week', 'day', 'year']:
            return Response(
                {'error': "compare must be 'month', 'week', 'day', or 'year'"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Parse filters
        filter_q = Q()
        if filters:
            try:
                import json
                filter_dict = json.loads(filters) if isinstance(filters, str) else filters
                filter_q = FilterParser.parse(filter_dict)
            except (json.JSONDecodeError, Exception) as e:
                return Response(
                    {'error': f'Invalid filter format: {str(e)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Add user filter if specified
        if user_id:
            filter_q &= Q(user_id=user_id)
        
        # Get truncation function
        trunc_func = get_time_trunc_func(compare)
        
        # Get blogs created per period
        blog_filter = Q()
        if user_id:
            blog_filter = Q(author_id=user_id)
        
        blogs_by_period = Blog.objects.filter(blog_filter).annotate(
            period=trunc_func('created_at')
        ).values('period').annotate(
            blogs_created=Count('id')
        ).order_by('period')
        
        # Get views per period
        views_by_period = BlogView.objects.select_related(
            'blog', 'user'
        ).filter(filter_q).annotate(
            period=trunc_func('viewed_at')
        ).values('period').annotate(
            views_count=Count('id')
        ).order_by('period')
        
        # Combine data
        blog_dict = {item['period']: item['blogs_created'] for item in blogs_by_period}
        view_dict = {item['period']: item['views_count'] for item in views_by_period}
        
        # Get all unique periods
        all_periods = sorted(set(list(blog_dict.keys()) + list(view_dict.keys())))
        
        data = []
        previous_views = None
        
        for period in all_periods:
            blogs_created = blog_dict.get(period, 0)
            views = view_dict.get(period, 0)
            
            # Format period label
            if period:
                if compare == 'month':
                    period_label = period.strftime('%Y-%m')
                elif compare == 'week':
                    period_label = period.strftime('%Y-W%W')
                elif compare == 'day':
                    period_label = period.strftime('%Y-%m-%d')
                else:  # year
                    period_label = period.strftime('%Y')
            else:
                period_label = 'Unknown'
            
            # Calculate growth percentage
            growth = None
            if previous_views is not None:
                growth = calculate_growth_percentage(views, previous_views)
            else:
                growth = 0.0
            
            data.append({
                'x': f"{period_label} ({blogs_created} blogs)",
                'y': views,
                'z': growth
            })
            
            previous_views = views
        
        return Response({'data': data}, status=status.HTTP_200_OK)
