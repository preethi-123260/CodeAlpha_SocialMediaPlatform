from django.urls import path
from . import views

urlpatterns = [
    # ── Auth ──────────────────────────────────────────
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # ── Feed ──────────────────────────────────────────
    path('feed/', views.feed, name='feed'),

    # ── Profiles ──────────────────────────────────────
    path('profile/<str:username>/', views.profile, name='profile'),
    path('profile/edit/me/', views.edit_profile, name='edit_profile'),

    # ── Posts ─────────────────────────────────────────
    path('posts/create/', views.create_post, name='create_post'),
    path('posts/<int:pk>/', views.post_detail, name='post_detail'),
    path('posts/<int:pk>/edit/', views.edit_post, name='edit_post'),
    path('posts/<int:pk>/delete/', views.delete_post, name='delete_post'),

    # ── Comments ──────────────────────────────────────
    path('posts/<int:post_pk>/comment/', views.add_comment, name='add_comment'),
    path('comments/<int:pk>/delete/', views.delete_comment, name='delete_comment'),

    # ── Likes ─────────────────────────────────────────
    path('posts/<int:post_pk>/like/', views.toggle_like, name='toggle_like'),

    # ── Follows ───────────────────────────────────────
    path('users/<str:username>/follow/', views.toggle_follow, name='toggle_follow'),
    path('users/<str:username>/followers/', views.followers_list, name='followers'),
    path('users/<str:username>/following/', views.following_list, name='following'),

    # ── Search ────────────────────────────────────────
    path('search/', views.search, name='search'),
]
