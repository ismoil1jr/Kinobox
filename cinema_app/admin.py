from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from .models import (
    User, Genre, Movie, Watchlist, WatchHistory, 
    ContactMessage, SubscriptionPlan, SubscriptionHistory
)

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Enhanced User admin with subscription management"""
    
    list_display = [
        'username', 'email', 'full_name', 'subscription_status', 
        'subscription_expires', 'date_joined', 'is_active'
    ]
    list_filter = [
        'subscription_type', 'is_active', 'is_staff', 'date_joined'
    ]
    search_fields = ['username', 'email', 'full_name', 'phone']
    ordering = ['-date_joined']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Profile Information', {
            'fields': ('full_name', 'phone', 'avatar')
        }),
        ('Subscription', {
            'fields': ('subscription_type', 'subscription_expires'),
            'classes': ('wide',)
        }),
    )
    
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Profile Information', {
            'fields': ('full_name', 'phone', 'email')
        }),
    )
    
    actions = ['assign_lite_subscription', 'assign_pro_subscription', 'assign_premium_subscription', 'remove_subscription']
    
    def subscription_status(self, obj):
        """Display subscription status with color coding"""
        if obj.subscription_type == 'none':
            return format_html('<span style="color: red;">No Subscription</span>')
        elif obj.has_active_subscription():
            return format_html('<span style="color: green;">{}</span>', obj.get_subscription_display_name())
        else:
            return format_html('<span style="color: orange;">Expired</span>')
    subscription_status.short_description = 'Subscription Status'
    
    def assign_lite_subscription(self, request, queryset):
        """Assign Lite subscription to selected users"""
        count = 0
        for user in queryset:
            user.subscription_type = 'lite'
            user.subscription_expires = timezone.now() + timedelta(days=30)
            user.save()
            
            # Create subscription history
            try:
                plan = SubscriptionPlan.objects.get(name='lite')
                SubscriptionHistory.objects.create(
                    user=user,
                    plan=plan,
                    start_date=timezone.now(),
                    end_date=user.subscription_expires,
                    assigned_by=request.user
                )
            except SubscriptionPlan.DoesNotExist:
                pass
            count += 1
        
        self.message_user(request, f'Lite subscription assigned to {count} users.')
    assign_lite_subscription.short_description = 'Assign Lite subscription (1 month)'
    
    def assign_pro_subscription(self, request, queryset):
        """Assign Pro subscription to selected users"""
        count = 0
        for user in queryset:
            user.subscription_type = 'pro'
            user.subscription_expires = timezone.now() + timedelta(days=30)
            user.save()
            
            # Create subscription history
            try:
                plan = SubscriptionPlan.objects.get(name='pro')
                SubscriptionHistory.objects.create(
                    user=user,
                    plan=plan,
                    start_date=timezone.now(),
                    end_date=user.subscription_expires,
                    assigned_by=request.user
                )
            except SubscriptionPlan.DoesNotExist:
                pass
            count += 1
        
        self.message_user(request, f'Pro subscription assigned to {count} users.')
    assign_pro_subscription.short_description = 'Assign Pro subscription (1 month)'
    
    def assign_premium_subscription(self, request, queryset):
        """Assign Premium subscription to selected users"""
        count = 0
        for user in queryset:
            user.subscription_type = 'premium'
            user.subscription_expires = timezone.now() + timedelta(days=30)
            user.save()
            
            # Create subscription history
            try:
                plan = SubscriptionPlan.objects.get(name='premium')
                SubscriptionHistory.objects.create(
                    user=user,
                    plan=plan,
                    start_date=timezone.now(),
                    end_date=user.subscription_expires,
                    assigned_by=request.user
                )
            except SubscriptionPlan.DoesNotExist:
                pass
            count += 1
        
        self.message_user(request, f'Premium subscription assigned to {count} users.')
    assign_premium_subscription.short_description = 'Assign Premium subscription (1 month)'
    
    def remove_subscription(self, request, queryset):
        """Remove subscription from selected users"""
        count = queryset.update(subscription_type='none', subscription_expires=None)
        self.message_user(request, f'Subscription removed from {count} users.')
    remove_subscription.short_description = 'Remove subscription'

@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'movie_count']
    search_fields = ['name']
    
    def movie_count(self, obj):
        return obj.movies.count()
    movie_count.short_description = 'Movies Count'

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'content_type', 'video_source', 'year', 'rating', 
        'duration', 'featured', 'has_video', 'created_at'
    ]
    list_filter = ['content_type', 'video_source', 'featured', 'year', 'genres']
    search_fields = ['title', 'description']
    filter_horizontal = ['genres']
    list_editable = ['featured', 'rating']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'content_type', 'year')
        }),
        ('Media', {
            'fields': ('poster', 'trailer_url')
        }),
        ('Video Source', {
            'fields': ('video_source', 'movie_file', 'video_url'),
            'description': 'Choose video source type and provide either a file or URL'
        }),
        ('Details', {
            'fields': ('genres', 'rating', 'duration', 'featured')
        }),
    )
    
    actions = ['mark_as_featured', 'unmark_as_featured']
    
    def has_video(self, obj):
        """Show if movie has a valid video source"""
        if obj.has_video_source():
            return format_html('<span style="color: green;">✓ Yes</span>')
        else:
            return format_html('<span style="color: red;">✗ No</span>')
    has_video.short_description = 'Has Video'
    
    def mark_as_featured(self, request, queryset):
        count = queryset.update(featured=True)
        self.message_user(request, f'{count} movies marked as featured.')
    mark_as_featured.short_description = 'Mark as featured'
    
    def unmark_as_featured(self, request, queryset):
        count = queryset.update(featured=False)
        self.message_user(request, f'{count} movies unmarked as featured.')
    unmark_as_featured.short_description = 'Unmark as featured'

@admin.register(Watchlist)
class WatchlistAdmin(admin.ModelAdmin):
    list_display = ['user', 'movie', 'added_at']
    list_filter = ['added_at', 'movie__content_type']
    search_fields = ['user__username', 'movie__title']
    ordering = ['-added_at']

@admin.register(WatchHistory)
class WatchHistoryAdmin(admin.ModelAdmin):
    list_display = ['user', 'movie', 'watched_at', 'watch_duration', 'completed']
    list_filter = ['completed', 'watched_at', 'movie__content_type']
    search_fields = ['user__username', 'movie__title']
    ordering = ['-watched_at']

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['user', 'subject', 'status', 'created_at']
    list_filter = ['status', 'subject', 'created_at']
    search_fields = ['user__username', 'message']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Message Details', {
            'fields': ('user', 'subject', 'message', 'status')
        }),
        ('Admin Response', {
            'fields': ('admin_response',),
            'classes': ('wide',)
        }),
    )
    
    actions = ['mark_as_resolved', 'mark_as_in_progress']
    
    def mark_as_resolved(self, request, queryset):
        count = queryset.update(status='resolved')
        self.message_user(request, f'{count} messages marked as resolved.')
    mark_as_resolved.short_description = 'Mark as resolved'
    
    def mark_as_in_progress(self, request, queryset):
        count = queryset.update(status='in_progress')
        self.message_user(request, f'{count} messages marked as in progress.')
    mark_as_in_progress.short_description = 'Mark as in progress'

@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ['display_name', 'name', 'price', 'currency', 'max_devices', 'video_quality', 'is_active']
    list_filter = ['is_active', 'video_quality']
    list_editable = ['price', 'is_active']
    ordering = ['price']

@admin.register(SubscriptionHistory)
class SubscriptionHistoryAdmin(admin.ModelAdmin):
    list_display = ['user', 'plan', 'start_date', 'end_date', 'assigned_by', 'created_at']
    list_filter = ['plan', 'start_date', 'end_date']
    search_fields = ['user__username', 'plan__display_name']
    ordering = ['-created_at']
    readonly_fields = ['created_at']

# Customize admin site
admin.site.site_header = "Cinema World Administration"
admin.site.site_title = "Cinema World Admin"
admin.site.index_title = "Welcome to Cinema World Administration Panel"
