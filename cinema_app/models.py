from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from datetime import timedelta
import re
from parler.models import TranslatableModel,TranslatedFields


class User(AbstractUser):
    """Extended User model with additional fields for cinema platform"""
    
    SUBSCRIPTION_CHOICES = [
        ('none', 'No Subscription'),
        ('lite', 'Lite Plan'),
        ('pro', 'Pro Plan'),
        ('premium', 'Premium Plan'),
    ]
    
    full_name = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='avatars/', default='avatars/default.jpg', blank=True)
    subscription_type = models.CharField(max_length=20, choices=SUBSCRIPTION_CHOICES, default='none')
    subscription_expires = models.DateTimeField(null=True, blank=True)
    date_joined = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return self.username
    
    def has_active_subscription(self):
        """Check if user has an active subscription"""
        if self.subscription_type == 'none':
            return False
        if self.subscription_expires and self.subscription_expires < timezone.now():
            return False
        return True
    
    def get_subscription_display_name(self):
        """Get formatted subscription name"""
        return dict(self.SUBSCRIPTION_CHOICES).get(self.subscription_type, 'No Subscription')

class Genre(models.Model):
    """Movie/Series genres"""
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']

class Movie(TranslatableModel):
    """Movie and TV Series model"""
    translations = TranslatedFields(
        title = models.CharField(max_length=200),
        description = models.TextField(),
    )

    CONTENT_TYPE_CHOICES = [
            ('movie', 'Movie'),
            ('series', 'TV Series'),
        ]
    VIDEO_SOURCE_CHOICES = [
        ('file', 'Local File'),
        ('youtube', 'YouTube URL'),
        ('external', 'External URL'),
    ]

    genres = models.ManyToManyField(Genre, related_name='movies')
    year = models.IntegerField()
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=0.0)
    
    duration = models.IntegerField(help_text="Duration in minutes")
    poster = models.ImageField(upload_to='posters/', blank=True)
    
    # Video source options
    video_source = models.CharField(max_length=10, choices=VIDEO_SOURCE_CHOICES, default='file', help_text="Choose video source type")
    movie_file = models.FileField(upload_to='movies/', blank=True, help_text="Upload video file (for local files)")
    video_url = models.URLField(blank=True, help_text="YouTube or external video URL")
    trailer_url = models.FileField(blank=True, help_text="Trailer URL (separate from main video)")
    
    content_type = models.CharField(max_length=10, choices=CONTENT_TYPE_CHOICES, default='movie')
    featured = models.BooleanField(default=False, help_text="Show on homepage")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.safe_translation_getter('title', any_language=True)} ({self.year})"

    
    def get_genres_display(self):
        """Get comma-separated list of genres"""
        return ", ".join([genre.name for genre in self.genres.all()])
    
    def get_video_embed_url(self):
        """Convert YouTube URL to embeddable format"""
        if self.video_source == 'youtube' and self.video_url:
            return self.convert_youtube_url(self.video_url)
        return self.video_url

    def get_trailer_embed_url(self):
        """Convert trailer YouTube URL to embeddable format"""
        if self.trailer_url:
            return self.convert_youtube_url(self.trailer_url)
        return self.trailer_url

    def convert_youtube_url(self, url):
        """Convert various YouTube URL formats to embeddable format"""
        if not url:
            return url
        
        # Different YouTube URL patterns
        patterns = [
            r'(?:youtube\.com\/watch\?v=)([a-zA-Z0-9_-]{11})',  # youtube.com/watch?v=VIDEO_ID
            r'(?:youtube\.com\/embed\/)([a-zA-Z0-9_-]{11})',    # youtube.com/embed/VIDEO_ID
            r'(?:youtu\.be\/)([a-zA-Z0-9_-]{11})',              # youtu.be/VIDEO_ID
            r'(?:youtube\.com\/v\/)([a-zA-Z0-9_-]{11})',        # youtube.com/v/VIDEO_ID
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                video_id = match.group(1)
                return f"https://www.youtube.com/embed/{video_id}?rel=0&modestbranding=1"
        
        # If no pattern matches, return original URL
        return url
    
    def has_video_source(self):
        """Check if movie has a valid video source"""
        if self.video_source == 'file':
            return bool(self.movie_file)
        elif self.video_source in ['youtube', 'external']:
            return bool(self.video_url)
        return False
    
    class Meta:
        ordering = ['-created_at']

class Watchlist(models.Model):
    """User's watchlist"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='watchlist')
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='watchlisted_by')
    added_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'movie']
        ordering = ['-added_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.movie.translations.title}"

class WatchHistory(models.Model):
    """Track what users have watched"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='watch_history')
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='watched_by')
    watched_at = models.DateTimeField(auto_now_add=True)
    watch_duration = models.IntegerField(default=0, help_text="Duration watched in seconds")
    completed = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-watched_at']
    
    def __str__(self):
        return f"{self.user.username} watched {self.movie.title}"

class ContactMessage(models.Model):
    """Messages from users to admin"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]
    
    SUBJECT_CHOICES = [
        ('subscription_request', 'Subscription Request'),
        ('technical_support', 'Technical Support'),
        ('billing_inquiry', 'Billing Inquiry'),
        ('content_request', 'Content Request'),
        ('other', 'Other'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages')
    subject = models.CharField(max_length=50, choices=SUBJECT_CHOICES)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_response = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.get_subject_display()}"
    
    class Meta:
        ordering = ['-created_at']

class SubscriptionPlan(models.Model):
    """Subscription plans with pricing"""
    
    PLAN_CHOICES = [
        ('lite', 'Lite Plan'),
        ('pro', 'Pro Plan'),
        ('premium', 'Premium Plan'),
    ]
    
    name = models.CharField(max_length=20, choices=PLAN_CHOICES, unique=True)
    display_name = models.CharField(max_length=50)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default='uzs')
    features = models.JSONField(default=list, help_text="List of features")
    max_devices = models.IntegerField(default=1)
    video_quality = models.CharField(max_length=20, default='HD')
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.display_name} - {self.price} {self.currency}"
    
    class Meta:
        ordering = ['price']

class SubscriptionHistory(models.Model):
    """Track subscription changes"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subscription_history')
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.CASCADE)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    assigned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='assigned_subscriptions')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.plan.display_name}"
    
    class Meta:
        ordering = ['-created_at']
