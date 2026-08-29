from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse, HttpResponseForbidden
from django.core.paginator import Paginator
from django.db.models import Q
from django.views.decorators.http import require_POST
from django.conf import settings

from .models import Profile, Post, Comment, Like, Follow
from .forms import RegistrationForm, ProfileEditForm, PostForm, CommentForm, SearchForm


# ─────────────────────────────────────────────
#  AUTH VIEWS
# ─────────────────────────────────────────────

def home(request):
    """Landing page — redirect to feed if authenticated."""
    if request.user.is_authenticated:
        return redirect('feed')
    return render(request, 'social/home.html')


def register_view(request):
    """User registration."""
    if request.user.is_authenticated:
        return redirect('feed')
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to SocialSphere, {user.username}! Your account has been created.')
            return redirect('feed')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = RegistrationForm()
    return render(request, 'social/register.html', {'form': form})


def login_view(request):
    """User login."""
    if request.user.is_authenticated:
        return redirect('feed')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            next_url = request.POST.get('next') or request.GET.get('next') or 'feed'
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password. Please try again.')
    return render(request, 'social/login.html', {'next': request.GET.get('next', '')})


@login_required
def logout_view(request):
    """User logout."""
    if request.method == 'POST':
        username = request.user.username
        logout(request)
        messages.success(request, f'You have been logged out, {username}. See you soon!')
        return redirect('home')
    return redirect('home')


# ─────────────────────────────────────────────
#  FEED
# ─────────────────────────────────────────────

@login_required
def feed(request):
    """Main social feed — shows all posts, newest first."""
    posts_qs = Post.objects.select_related('author', 'author__profile').prefetch_related(
        'likes', 'comments'
    ).order_by('-created_at')

    paginator = Paginator(posts_qs, getattr(settings, 'POSTS_PER_PAGE', 10))
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    # Annotate liked status for current user
    liked_post_ids = set(
        Like.objects.filter(user=request.user).values_list('post_id', flat=True)
    )

    comment_form = CommentForm()

    context = {
        'page_obj': page_obj,
        'liked_post_ids': liked_post_ids,
        'comment_form': comment_form,
    }
    return render(request, 'social/feed.html', context)


# ─────────────────────────────────────────────
#  PROFILE
# ─────────────────────────────────────────────

def profile(request, username):
    """View a user's profile."""
    profile_user = get_object_or_404(User, username=username)
    user_profile = get_object_or_404(Profile, user=profile_user)

    posts = Post.objects.filter(author=profile_user).select_related(
        'author', 'author__profile'
    ).prefetch_related('likes', 'comments').order_by('-created_at')

    paginator = Paginator(posts, getattr(settings, 'POSTS_PER_PAGE', 10))
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    is_following = False
    liked_post_ids = set()
    if request.user.is_authenticated:
        is_following = Follow.objects.filter(
            follower=request.user, following=profile_user
        ).exists()
        liked_post_ids = set(
            Like.objects.filter(user=request.user).values_list('post_id', flat=True)
        )

    follower_count = Follow.objects.filter(following=profile_user).count()
    following_count = Follow.objects.filter(follower=profile_user).count()
    post_count = posts.count()

    context = {
        'profile_user': profile_user,
        'user_profile': user_profile,
        'page_obj': page_obj,
        'is_following': is_following,
        'follower_count': follower_count,
        'following_count': following_count,
        'post_count': post_count,
        'liked_post_ids': liked_post_ids,
        'is_own_profile': request.user == profile_user,
    }
    return render(request, 'social/profile.html', context)


@login_required
def edit_profile(request):
    """Edit the current user's profile."""
    user_profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileEditForm(
            request.POST, request.FILES,
            instance=user_profile,
            user=request.user
        )
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated successfully.')
            return redirect('profile', username=request.user.username)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ProfileEditForm(instance=user_profile, user=request.user)
    return render(request, 'social/edit_profile.html', {'form': form})


# ─────────────────────────────────────────────
#  POSTS
# ─────────────────────────────────────────────

@login_required
def create_post(request):
    """Create a new post."""
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, 'Your post has been published!')
            return redirect('feed')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = PostForm()
    return render(request, 'social/create_post.html', {'form': form})


def post_detail(request, pk):
    """View a single post with all comments."""
    post = get_object_or_404(
        Post.objects.select_related('author', 'author__profile')
                    .prefetch_related('comments__author__profile', 'likes'),
        pk=pk
    )

    is_liked = False
    if request.user.is_authenticated:
        is_liked = Like.objects.filter(user=request.user, post=post).exists()

    comment_form = CommentForm()
    if request.method == 'POST' and request.user.is_authenticated:
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            messages.success(request, 'Comment added!')
            return redirect('post_detail', pk=pk)
        else:
            messages.error(request, 'Comment cannot be empty.')

    comments = post.comments.select_related('author', 'author__profile').order_by('created_at')

    context = {
        'post': post,
        'comments': comments,
        'comment_form': comment_form,
        'is_liked': is_liked,
        'like_count': post.like_count(),
        'comment_count': post.comment_count(),
    }
    return render(request, 'social/post_detail.html', context)


@login_required
def edit_post(request, pk):
    """Edit own post."""
    post = get_object_or_404(Post, pk=pk)
    if post.author != request.user:
        messages.error(request, 'You can only edit your own posts.')
        return redirect('post_detail', pk=pk)
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, 'Post updated successfully!')
            return redirect('post_detail', pk=pk)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = PostForm(instance=post)
    return render(request, 'social/edit_post.html', {'form': form, 'post': post})


@login_required
@require_POST
def delete_post(request, pk):
    """Delete own post."""
    post = get_object_or_404(Post, pk=pk)
    if post.author != request.user:
        messages.error(request, 'You can only delete your own posts.')
        return redirect('post_detail', pk=pk)
    post.delete()
    messages.success(request, 'Post deleted successfully.')
    return redirect('feed')


# ─────────────────────────────────────────────
#  COMMENTS
# ─────────────────────────────────────────────

@login_required
@require_POST
def add_comment(request, post_pk):
    """Add a comment to a post."""
    post = get_object_or_404(Post, pk=post_pk)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        messages.success(request, 'Comment added!')
    else:
        messages.error(request, 'Comment cannot be empty.')
    return redirect('post_detail', pk=post_pk)


@login_required
@require_POST
def delete_comment(request, pk):
    """Delete own comment."""
    comment = get_object_or_404(Comment, pk=pk)
    if comment.author != request.user:
        messages.error(request, 'You can only delete your own comments.')
        return redirect('post_detail', pk=comment.post.pk)
    post_pk = comment.post.pk
    comment.delete()
    messages.success(request, 'Comment deleted.')
    return redirect('post_detail', pk=post_pk)


# ─────────────────────────────────────────────
#  LIKES (AJAX-friendly)
# ─────────────────────────────────────────────

@login_required
@require_POST
def toggle_like(request, post_pk):
    """Toggle like/unlike on a post. Returns JSON for AJAX or redirects."""
    post = get_object_or_404(Post, pk=post_pk)
    like, created = Like.objects.get_or_create(user=request.user, post=post)

    if not created:
        like.delete()
        liked = False
        action = 'unliked'
    else:
        liked = True
        action = 'liked'

    like_count = post.likes.count()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'liked': liked,
            'like_count': like_count,
            'action': action,
        })

    # Fallback redirect for non-AJAX
    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER', 'feed')
    return redirect(next_url)


# ─────────────────────────────────────────────
#  FOLLOW SYSTEM
# ─────────────────────────────────────────────

@login_required
@require_POST
def toggle_follow(request, username):
    """Toggle follow/unfollow a user. Returns JSON for AJAX or redirects."""
    target_user = get_object_or_404(User, username=username)

    if target_user == request.user:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'error': 'You cannot follow yourself.'}, status=400)
        messages.error(request, 'You cannot follow yourself.')
        return redirect('profile', username=username)

    follow, created = Follow.objects.get_or_create(
        follower=request.user, following=target_user
    )

    if not created:
        follow.delete()
        is_following = False
        action = 'unfollowed'
    else:
        is_following = True
        action = 'followed'

    follower_count = Follow.objects.filter(following=target_user).count()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'is_following': is_following,
            'follower_count': follower_count,
            'action': action,
        })

    if action == 'followed':
        messages.success(request, f'You are now following {target_user.username}.')
    else:
        messages.success(request, f'You unfollowed {target_user.username}.')
    return redirect('profile', username=username)


@login_required
def followers_list(request, username):
    """View followers of a user."""
    profile_user = get_object_or_404(User, username=username)
    followers = Follow.objects.filter(following=profile_user).select_related(
        'follower', 'follower__profile'
    ).order_by('-created_at')

    # Who does the current user follow?
    current_user_following = set(
        Follow.objects.filter(follower=request.user).values_list('following_id', flat=True)
    )

    context = {
        'profile_user': profile_user,
        'followers': followers,
        'current_user_following': current_user_following,
        'count': followers.count(),
        'list_type': 'Followers',
    }
    return render(request, 'social/followers.html', context)


@login_required
def following_list(request, username):
    """View users that a user is following."""
    profile_user = get_object_or_404(User, username=username)
    following = Follow.objects.filter(follower=profile_user).select_related(
        'following', 'following__profile'
    ).order_by('-created_at')

    current_user_following = set(
        Follow.objects.filter(follower=request.user).values_list('following_id', flat=True)
    )

    context = {
        'profile_user': profile_user,
        'following': following,
        'current_user_following': current_user_following,
        'count': following.count(),
        'list_type': 'Following',
    }
    return render(request, 'social/following.html', context)


# ─────────────────────────────────────────────
#  SEARCH
# ─────────────────────────────────────────────

def search(request):
    """Search users and posts."""
    form = SearchForm(request.GET)
    query = ''
    search_type = 'all'
    user_results = []
    post_results = []
    current_user_following = set()

    if form.is_valid():
        query = form.cleaned_data.get('query', '').strip()
        search_type = form.cleaned_data.get('search_type', 'all')

    if query:
        if search_type in ('all', 'users'):
            user_results = User.objects.filter(
                Q(username__icontains=query) |
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query)
            ).select_related('profile').exclude(pk=request.user.pk if request.user.is_authenticated else None).distinct()[:20]

        if search_type in ('all', 'posts'):
            post_results = Post.objects.filter(
                Q(content__icontains=query)
            ).select_related('author', 'author__profile').prefetch_related('likes', 'comments').order_by('-created_at')[:20]

        if request.user.is_authenticated:
            current_user_following = set(
                Follow.objects.filter(follower=request.user).values_list('following_id', flat=True)
            )

    liked_post_ids = set()
    if request.user.is_authenticated and post_results:
        liked_post_ids = set(
            Like.objects.filter(user=request.user).values_list('post_id', flat=True)
        )

    context = {
        'form': form,
        'query': query,
        'search_type': search_type,
        'user_results': user_results,
        'post_results': post_results,
        'current_user_following': current_user_following,
        'liked_post_ids': liked_post_ids,
        'total_results': len(user_results) + len(post_results),
    }
    return render(request, 'social/search.html', context)
