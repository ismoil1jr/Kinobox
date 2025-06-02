from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, TemplateView, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.urls import reverse_lazy
from .models import Movie, Genre, Watchlist, WatchHistory, ContactMessage, User
from .forms import ContactMessageForm, ProfileUpdateForm

class HomeView(TemplateView):
    """Homepage with featured movies and series"""
    template_name = 'cinema_app/home.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['featured_movies'] = Movie.objects.filter(featured=True).order_by('-rating')[:6]
        context['latest_movies'] = Movie.objects.filter(content_type='movie').order_by('-created_at')[:8]
        context['latest_series'] = Movie.objects.filter(content_type='series').order_by('-created_at')[:8]
        context['genres'] = Genre.objects.all()[:10]
        return context

class MovieListView(ListView):
    """List all movies"""
    model = Movie
    template_name = 'cinema_app/movie_list.html'
    context_object_name = 'movies'
    paginate_by = 12
    
    def get_queryset(self):
        queryset = Movie.objects.filter(content_type='movie').order_by('-created_at')
        genre = self.request.GET.get('genre')
        if genre:
            queryset = queryset.filter(genres__name__icontains=genre)
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['genres'] = Genre.objects.all()
        context['selected_genre'] = self.request.GET.get('genre', '')
        return context

class SeriesListView(ListView):
    """List all TV series"""
    model = Movie
    template_name = 'cinema_app/series_list.html'
    context_object_name = 'series'
    paginate_by = 12
    
    def get_queryset(self):
        queryset = Movie.objects.filter(content_type='series').order_by('-created_at')
        genre = self.request.GET.get('genre')
        if genre:
            queryset = queryset.filter(genres__name__icontains=genre)
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['genres'] = Genre.objects.all()
        context['selected_genre'] = self.request.GET.get('genre', '')
        return context

class MovieDetailView(DetailView):
    """Movie/Series detail page"""
    model = Movie
    template_name = 'cinema_app/movie_detail.html'
    context_object_name = 'movie'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            context['in_watchlist'] = Watchlist.objects.filter(
                user=self.request.user, 
                movie=self.object
            ).exists()
        context['related_movies'] = Movie.objects.filter(
            genres__in=self.object.genres.all()
        ).exclude(id=self.object.id).distinct()[:6]
        return context

class WatchMovieView(LoginRequiredMixin, DetailView):
    """Watch movie/series page"""
    model = Movie
    template_name = 'cinema_app/watch_movie.html'
    context_object_name = 'movie'
    
    def dispatch(self, request, *args, **kwargs):
        # Check if user has active subscription
        if not request.user.has_active_subscription():
            messages.error(request, 'You need an active subscription to watch movies!')
            return redirect('cinema_app:subscription')
        return super().dispatch(request, *args, **kwargs)
    
    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        # Record watch history
        WatchHistory.objects.get_or_create(
            user=request.user,
            movie=self.object,
            defaults={'watch_duration': 0}
        )
        return response

class ProfileView(LoginRequiredMixin, TemplateView):
    """User profile page"""
    template_name = 'cinema_app/profile.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.request.user
        context['watchlist_count'] = Watchlist.objects.filter(user=self.request.user).count()
        context['watch_history'] = WatchHistory.objects.filter(user=self.request.user)[:5]
        return context

class EditProfileView(LoginRequiredMixin, UpdateView):
    """Edit user profile"""
    model = User
    form_class = ProfileUpdateForm
    template_name = 'cinema_app/edit_profile.html'
    success_url = reverse_lazy('cinema_app:profile')
    
    def get_object(self):
        return self.request.user
    
    def form_valid(self, form):
        messages.success(self.request, 'Profile updated successfully!')
        return super().form_valid(form)

class SubscriptionView(LoginRequiredMixin, TemplateView):
    """Subscription management page"""
    template_name = 'cinema_app/subscription.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.request.user
        # Add subscription plans for display
        from .models import SubscriptionPlan
        context['subscription_plans'] = SubscriptionPlan.objects.filter(is_active=True).order_by('price')
        return context

class WatchlistView(LoginRequiredMixin, ListView):
    """User's watchlist"""
    model = Watchlist
    template_name = 'cinema_app/watchlist.html'
    context_object_name = 'watchlist_items'
    paginate_by = 12
    
    def get_queryset(self):
        return Watchlist.objects.filter(user=self.request.user).order_by('-added_at')

class AddToWatchlistView(LoginRequiredMixin, TemplateView):
    """Add movie to watchlist"""
    
    def post(self, request, movie_id):
        movie = get_object_or_404(Movie, id=movie_id)
        watchlist_item, created = Watchlist.objects.get_or_create(
            user=request.user,
            movie=movie
        )
        
        if created:
            messages.success(request, f'{movie.title} added to your watchlist!')
        else:
            messages.info(request, f'{movie.title} is already in your watchlist!')
        
        return redirect('cinema_app:movie_detail', pk=movie_id)

class RemoveFromWatchlistView(LoginRequiredMixin, TemplateView):
    """Remove movie from watchlist"""
    
    def post(self, request, movie_id):
        movie = get_object_or_404(Movie, id=movie_id)
        try:
            watchlist_item = Watchlist.objects.get(user=request.user, movie=movie)
            watchlist_item.delete()
            messages.success(request, f'{movie.title} removed from your watchlist!')
        except Watchlist.DoesNotExist:
            messages.error(request, 'Movie not found in your watchlist!')
        
        return redirect('cinema_app:watchlist')

class ContactAdminView(LoginRequiredMixin, CreateView):
    """Contact admin form"""
    model = ContactMessage
    form_class = ContactMessageForm
    template_name = 'cinema_app/contact_admin.html'
    success_url = reverse_lazy('cinema_app:profile')
    
    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, 'Your message has been sent to the admin!')
        return super().form_valid(form)

class SearchView(ListView):
    """Search movies and series"""
    model = Movie
    template_name = 'cinema_app/search_results.html'
    context_object_name = 'movies'
    paginate_by = 12
    
    def get_queryset(self):
        query = self.request.GET.get('q', '')
        if query:
            return Movie.objects.filter(
                Q(title__icontains=query) | 
                Q(description__icontains=query) |
                Q(genres__name__icontains=query)
            ).distinct().order_by('-rating')
        return Movie.objects.none()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '')
        return context
