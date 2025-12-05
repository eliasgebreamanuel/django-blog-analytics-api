"""
Management command to create sample data for testing
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import random
from core.models import Country, User, Blog, BlogView


class Command(BaseCommand):
    help = 'Creates sample data for testing analytics endpoints'

    def add_arguments(self, parser):
        parser.add_argument(
            '--countries',
            type=int,
            default=5,
            help='Number of countries to create',
        )
        parser.add_argument(
            '--users',
            type=int,
            default=20,
            help='Number of users to create',
        )
        parser.add_argument(
            '--blogs',
            type=int,
            default=50,
            help='Number of blogs to create',
        )
        parser.add_argument(
            '--views',
            type=int,
            default=500,
            help='Number of blog views to create',
        )

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')
        
        # Get or create countries
        countries = list(Country.objects.all())
        country_data = [
            ('United States', 'US'),
            ('Canada', 'CA'),
            ('United Kingdom', 'UK'),
            ('Germany', 'DE'),
            ('France', 'FR'),
            ('Japan', 'JP'),
            ('Australia', 'AU'),
            ('Brazil', 'BR'),
            ('India', 'IN'),
            ('China', 'CN'),
            ('Ethiopia', 'ET'),
            ('Morocco', 'MA')
        ]
        
        # Create countries if they don't exist
        for i in range(min(options['countries'], len(country_data))):
            name, code = country_data[i]
            try:
                # Try to get by code first
                country = Country.objects.get(code=code)
            except Country.DoesNotExist:
                try:
                    # Try to get by name
                    country = Country.objects.get(name=name)
                except Country.DoesNotExist:
                    # Create new country
                    country = Country.objects.create(name=name, code=code)
                    self.stdout.write(f'Created country: {country.name}')
            
            if country not in countries:
                countries.append(country)
        
        # Ensure we have at least one country
        if not countries:
            try:
                country = Country.objects.get(code='US')
            except Country.DoesNotExist:
                country = Country.objects.create(name='United States', code='US')
                self.stdout.write(f'Created default country: {country.name}')
            countries.append(country)
        
        # Create users
        users = []
        for i in range(options['users']):
            user = User.objects.create_user(
                username=f'user_{i+1}',
                email=f'user_{i+1}@example.com',
                password='testpass123',
                country=random.choice(countries)
            )
            users.append(user)
        
        self.stdout.write(f'Created {len(users)} users')
        
        # Create blogs
        blogs = []
        blog_titles = [
            'Introduction to Python', 'Django Best Practices', 'REST API Design',
            'Database Optimization', 'Frontend Development', 'DevOps Guide',
            'Machine Learning Basics', 'Cloud Computing', 'Security Best Practices',
            'Testing Strategies'
        ]
        
        for i in range(options['blogs']):
            # Create blogs across different time periods
            days_ago = random.randint(0, 365)
            created_at = timezone.now() - timedelta(days=days_ago)
            
            blog = Blog.objects.create(
                title=f"{random.choice(blog_titles)} - Part {i+1}",
                content=f"This is the content for blog {i+1}. " * 10,
                author=random.choice(users),
                created_at=created_at
            )
            blogs.append(blog)
        
        self.stdout.write(f'Created {len(blogs)} blogs')
        
        # Create blog views
        for i in range(options['views']):
            # Create views across different time periods
            days_ago = random.randint(0, 90)
            viewed_at = timezone.now() - timedelta(days=days_ago, hours=random.randint(0, 23))
            
            BlogView.objects.create(
                blog=random.choice(blogs),
                user=random.choice(users) if random.random() > 0.1 else None,  # 10% anonymous
                viewed_at=viewed_at
            )
        
        self.stdout.write(f'Created {options["views"]} blog views')
        self.stdout.write(self.style.SUCCESS('Sample data created successfully!'))

