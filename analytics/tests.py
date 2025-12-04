"""
Tests for analytics endpoints
"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
from core.models import Country, User, Blog, BlogView


class AnalyticsAPITestCase(TestCase):
    """Base test case with sample data setup"""
    
    def setUp(self):
        self.client = APIClient()
        
        # Create countries
        self.country1 = Country.objects.create(name='United States', code='US')
        self.country2 = Country.objects.create(name='Canada', code='CA')
        
        # Create users
        self.user1 = User.objects.create_user(
            username='user1',
            email='user1@test.com',
            password='testpass',
            country=self.country1
        )
        self.user2 = User.objects.create_user(
            username='user2',
            email='user2@test.com',
            password='testpass',
            country=self.country2
        )
        
        # Create blogs
        self.blog1 = Blog.objects.create(
            title='Blog 1',
            content='Content 1',
            author=self.user1,
            created_at=timezone.now() - timedelta(days=10)
        )
        self.blog2 = Blog.objects.create(
            title='Blog 2',
            content='Content 2',
            author=self.user2,
            created_at=timezone.now() - timedelta(days=5)
        )
        
        # Create blog views
        BlogView.objects.create(
            blog=self.blog1,
            user=self.user1,
            viewed_at=timezone.now() - timedelta(days=2)
        )
        BlogView.objects.create(
            blog=self.blog1,
            user=self.user2,
            viewed_at=timezone.now() - timedelta(days=1)
        )
        BlogView.objects.create(
            blog=self.blog2,
            user=self.user1,
            viewed_at=timezone.now() - timedelta(days=1)
        )


class BlogViewsAnalyticsTest(AnalyticsAPITestCase):
    """Tests for /analytics/blog-views/ endpoint"""
    
    def test_blog_views_by_country(self):
        url = reverse('blog-views-analytics')
        response = self.client.get(url, {'object_type': 'country', 'range': 'month'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('data', response.data)
        self.assertIsInstance(response.data['data'], list)
        
        # Check structure
        if response.data['data']:
            item = response.data['data'][0]
            self.assertIn('x', item)
            self.assertIn('y', item)
            self.assertIn('z', item)
    
    def test_blog_views_by_user(self):
        url = reverse('blog-views-analytics')
        response = self.client.get(url, {'object_type': 'user', 'range': 'month'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('data', response.data)
    
    def test_invalid_object_type(self):
        url = reverse('blog-views-analytics')
        response = self.client.get(url, {'object_type': 'invalid', 'range': 'month'})
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_with_filters(self):
        url = reverse('blog-views-analytics')
        filters = '{"eq": {"user__country__name": "United States"}}'
        response = self.client.get(url, {
            'object_type': 'country',
            'range': 'month',
            'filters': filters
        })
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class TopAnalyticsTest(AnalyticsAPITestCase):
    """Tests for /analytics/top/ endpoint"""
    
    def test_top_users(self):
        url = reverse('top-analytics')
        response = self.client.get(url, {'top': 'user'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('data', response.data)
        self.assertLessEqual(len(response.data['data']), 10)
    
    def test_top_countries(self):
        url = reverse('top-analytics')
        response = self.client.get(url, {'top': 'country'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('data', response.data)
    
    def test_top_blogs(self):
        url = reverse('top-analytics')
        response = self.client.get(url, {'top': 'blog'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('data', response.data)
    
    def test_invalid_top_type(self):
        url = reverse('top-analytics')
        response = self.client.get(url, {'top': 'invalid'})
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class PerformanceAnalyticsTest(AnalyticsAPITestCase):
    """Tests for /analytics/performance/ endpoint"""
    
    def test_performance_all_users(self):
        url = reverse('performance-analytics')
        response = self.client.get(url, {'compare': 'month'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('data', response.data)
        self.assertIsInstance(response.data['data'], list)
        
        # Check structure
        if response.data['data']:
            item = response.data['data'][0]
            self.assertIn('x', item)
            self.assertIn('y', item)
            self.assertIn('z', item)
    
    def test_performance_single_user(self):
        url = reverse('performance-analytics')
        response = self.client.get(url, {
            'compare': 'month',
            'user_id': self.user1.id
        })
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('data', response.data)
    
    def test_invalid_compare(self):
        url = reverse('performance-analytics')
        response = self.client.get(url, {'compare': 'invalid'})
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
