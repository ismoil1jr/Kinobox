from django.urls import path
from . import views

app_name = 'cinema_app'

urlpatterns = [
    # Home and main pages
    path('', views.HomeView.as_view(), name='home'),
    path('movies/', views.MovieListView.as_view(), name='movie_list'),
    path('series/', views.SeriesListView.as_view(), name='series_list'),
    path('movie/<int:pk>/', views.MovieDetailView.as_view(), name='movie_detail'),
    path('watch/<int:pk>/', views.WatchMovieView.as_view(), name='watch_movie'),
    
    # User profile and subscription
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('profile/edit/', views.EditProfileView.as_view(), name='edit_profile'),
    path('subscription/', views.SubscriptionView.as_view(), name='subscription'),
    path('watchlist/', views.WatchlistView.as_view(), name='watchlist'),
    path('watchlist/add/<int:movie_id>/', views.AddToWatchlistView.as_view(), name='add_to_watchlist'),
    path('watchlist/remove/<int:movie_id>/', views.RemoveFromWatchlistView.as_view(), name='remove_from_watchlist'),
    
    # Contact and messages
    path('contact/', views.ContactAdminView.as_view(), name='contact_admin'),
    
    # Search
    path('search/', views.SearchView.as_view(), name='search'),
]
