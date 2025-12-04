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
        
        # Create countries
        countries = []
        country_names = ['United States', 'Canada', 'United Kingdom', 'Germany', 'France', 
                        'Japan', 'Australia', 'Brazil', 'India', 'China']
        
        for i in range(options['countries']):
            country, created = Country.objects.get_or_create(
                name=country_names[i % len(country_names)],
                defaults={'code': country_names[i % len(country_names)][:2].upper()}
            )
            countries.append(country)
            if created:
                self.stdout.write(f'Created country: {country.name}')
        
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

