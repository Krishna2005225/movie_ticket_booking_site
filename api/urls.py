from django.urls import path
from . import views

urlpatterns = [
    # Page routes
    path('', views.home_page, name='home'),
    path('login/', views.login_page, name='login'),
    path('register/', views.register_page, name='register'),
    path('movies/', views.movies_page, name='movies'),
    path('movie/<str:movie_id>/', views.movie_detail_page, name='movie_detail'),
    path('book/<str:show_id>/', views.booking_page, name='booking'),
    path('my-bookings/', views.bookings_page, name='bookings'),
    path('profile/', views.profile_page, name='profile'),
    path('admin/', views.admin_dashboard_page, name='admin_dashboard'),
    path('admin/movies/', views.admin_movies_page, name='admin_movies'),
    path('admin/theatres/', views.admin_theatres_page, name='admin_theatres'),
    path('admin/shows/', views.admin_shows_page, name='admin_shows'),
    path('admin/bookings/', views.admin_bookings_page, name='admin_bookings'),
    path('admin/users/', views.admin_users_page, name='admin_users'),

    # Auth APIs
    path('api/register', views.register),
    path('api/login', views.login),
    path('api/logout', views.logout),
    path('api/profile', views.get_profile),
    path('api/profile/update', views.update_profile),
    path('api/profile/change-password', views.change_password),

    # File Upload
    path('api/upload', views.upload_file),

    # Movie APIs
    path('api/movies', views.movies_list),
    path('api/movies/<str:movie_id>', views.movie_detail),

    # Theatre APIs
    path('api/theatres', views.theatres_list),
    path('api/theatres/<str:theatre_id>', views.theatre_detail),

    # Screen APIs
    path('api/screens', views.screens_list),
    path('api/screens/<str:screen_id>', views.screen_detail),

    # Show APIs
    path('api/shows', views.shows_list),
    path('api/shows/<str:show_id>', views.show_detail),
    path('api/shows/movie/<str:movie_id>', views.shows_by_movie),
    path('api/shows/theatre/<str:theatre_id>', views.shows_by_theatre),

    # Seat APIs
    path('api/seats/<str:show_id>', views.get_seats),
    path('api/seats/book', views.book_seats),

    # Booking APIs
    path('api/bookings', views.bookings_list),
    path('api/bookings/create', views.create_booking),
    path('api/bookings/<str:booking_id>', views.booking_detail),

    # Dashboard APIs
    path('api/dashboard', views.dashboard),
    path('api/dashboard/revenue', views.dashboard_revenue),
    path('api/dashboard/top-movies', views.dashboard_top_movies),

    # User Management APIs
    path('api/users', views.users_list),
    path('api/users/<str:user_id>/toggle-block', views.user_toggle_block),
    path('api/users/<str:user_id>/delete', views.user_delete),
]
