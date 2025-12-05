"""
URL configuration for analytics app
"""
from django.urls import path
from analytics import views

urlpatterns = [
    path('blog-views/', views.BlogViewsAnalyticsView.as_view(), name='blog-views-analytics'),
    path('top/', views.TopAnalyticsView.as_view(), name='top-analytics'),
    path('performance/', views.PerformanceAnalyticsView.as_view(), name='performance-analytics'),
]


