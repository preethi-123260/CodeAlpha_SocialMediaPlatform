"""
Tests for CodeAlpha Social Media Platform.
Covers: Authentication, Profiles, Posts, Comments, Likes, Follows, Feed, Search.
"""

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile

from .models import Profile, Post, Comment, Like, Follow


# ── Helpers ────────────────────────────────────────────────────

def make_user(username='testuser', password='TestPass123!', email=None):
    """Create and return a User (with auto-created Profile via signal)."""
    email = email or f'{username}@example.com'
    user = User.objects.create_user(username=username, password=password, email=email)
    return user


def make_post(author, content='Test post content'):
    return Post.objects.create(author=author, content=content)


def make_comment(post, author, content='Test comment'):
    return Comment.objects.create(post=post, author=author, content=content)


# ══════════════════════════════════════════════════════════════
#  1. AUTHENTICATION
# ══════════════════════════════════════════════════════════════

class RegistrationTests(TestCase):

    def test_registration_page_loads(self):
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Create Account')

    def test_successful_registration(self):
        response = self.client.post(reverse('register'), {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password1': 'UniquePass999!',
            'password2': 'UniquePass999!',
        })
        self.assertRedirects(response, reverse('feed'))
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_registration_creates_profile(self):
        self.client.post(reverse('register'), {
            'username': 'profileuser',
            'email': 'pu@example.com',
            'password1': 'UniquePass999!',
            'password2': 'UniquePass999!',
        })
        user = User.objects.get(username='profileuser')
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_duplicate_username_rejected(self):
        make_user('existing')
        response = self.client.post(reverse('register'), {
            'username': 'existing',
            'email': 'other@example.com',
            'password1': 'UniquePass999!',
            'password2': 'UniquePass999!',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.filter(username='existing').count(), 1)

    def test_password_mismatch_rejected(self):
        response = self.client.post(reverse('register'), {
            'username': 'mismatch',
            'email': 'mm@example.com',
            'password1': 'UniquePass999!',
            'password2': 'DifferentPass!',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='mismatch').exists())

    def test_empty_username_rejected(self):
        response = self.client.post(reverse('register'), {
            'username': '',
            'email': 'empty@example.com',
            'password1': 'UniquePass999!',
            'password2': 'UniquePass999!',
        })
        self.assertEqual(response.status_code, 200)


class LoginTests(TestCase):

    def setUp(self):
        self.user = make_user('loginuser', 'CorrectPass123!')

    def test_login_page_loads(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)

    def test_successful_login(self):
        response = self.client.post(reverse('login'), {
            'username': 'loginuser',
            'password': 'CorrectPass123!',
        })
        self.assertRedirects(response, reverse('feed'))

    def test_invalid_password_rejected(self):
        response = self.client.post(reverse('login'), {
            'username': 'loginuser',
            'password': 'WrongPassword!',
        })
        self.assertEqual(response.status_code, 200)
        # User should not be authenticated
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_nonexistent_user_rejected(self):
        response = self.client.post(reverse('login'), {
            'username': 'nobody',
            'password': 'SomePassword!',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_authenticated_user_redirected_from_login(self):
        self.client.login(username='loginuser', password='CorrectPass123!')
        response = self.client.get(reverse('login'))
        self.assertRedirects(response, reverse('feed'))


class LogoutTests(TestCase):

    def setUp(self):
        self.user = make_user('logoutuser', 'Pass123!')

    def test_logout_redirects_home(self):
        self.client.login(username='logoutuser', password='Pass123!')
        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('home'))

    def test_logout_unauthenticates_user(self):
        self.client.login(username='logoutuser', password='Pass123!')
        self.client.post(reverse('logout'))
        # Accessing feed should redirect to login
        response = self.client.get(reverse('feed'))
        self.assertEqual(response.status_code, 302)


# ══════════════════════════════════════════════════════════════
#  2. PROFILES
# ══════════════════════════════════════════════════════════════

class ProfileTests(TestCase):

    def setUp(self):
        self.user  = make_user('profiletest', 'Pass123!')
        self.other = make_user('otheruser',   'Pass123!')

    def test_profile_auto_created_on_registration(self):
        self.assertTrue(Profile.objects.filter(user=self.user).exists())

    def test_profile_page_loads(self):
        response = self.client.get(reverse('profile', kwargs={'username': self.user.username}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.user.username)

    def test_profile_page_404_for_unknown_user(self):
        response = self.client.get(reverse('profile', kwargs={'username': 'doesnotexist'}))
        self.assertEqual(response.status_code, 404)

    def test_edit_profile_requires_login(self):
        response = self.client.get(reverse('edit_profile'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response['Location'])

    def test_owner_can_edit_profile(self):
        self.client.login(username='profiletest', password='Pass123!')
        response = self.client.post(reverse('edit_profile'), {
            'bio': 'My updated bio text.',
            'first_name': 'Test',
            'last_name': 'User',
            'email': 'profiletest@example.com',
        })
        self.assertRedirects(response, reverse('profile', kwargs={'username': self.user.username}))
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.bio, 'My updated bio text.')

    def test_edit_profile_url_only_accessible_to_authenticated_user(self):
        """The edit_profile URL edits only the logged-in user's profile — no other user can target it."""
        self.client.login(username='otheruser', password='Pass123!')
        # edit_profile is always for the currently logged-in user — no way to target another
        response = self.client.get(reverse('edit_profile'))
        self.assertEqual(response.status_code, 200)
        # The form should show the other user's profile, not profiletest's
        self.assertContains(response, 'otheruser')


# ══════════════════════════════════════════════════════════════
#  3. POSTS
# ══════════════════════════════════════════════════════════════

class PostTests(TestCase):

    def setUp(self):
        self.user  = make_user('postuser',  'Pass123!')
        self.other = make_user('otherpost', 'Pass123!')
        self.post  = make_post(self.user, 'Original post content')

    def test_create_post_requires_login(self):
        response = self.client.get(reverse('create_post'))
        self.assertEqual(response.status_code, 302)

    def test_authenticated_user_can_create_post(self):
        self.client.login(username='postuser', password='Pass123!')
        response = self.client.post(reverse('create_post'), {
            'content': 'A brand new post from the test.',
        })
        self.assertRedirects(response, reverse('feed'))
        self.assertTrue(Post.objects.filter(content='A brand new post from the test.').exists())

    def test_empty_post_rejected(self):
        self.client.login(username='postuser', password='Pass123!')
        count_before = Post.objects.count()
        response = self.client.post(reverse('create_post'), {'content': '   '})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Post.objects.count(), count_before)

    def test_post_detail_page_loads(self):
        response = self.client.get(reverse('post_detail', kwargs={'pk': self.post.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.post.content)

    def test_owner_can_edit_post(self):
        self.client.login(username='postuser', password='Pass123!')
        response = self.client.post(
            reverse('edit_post', kwargs={'pk': self.post.pk}),
            {'content': 'Updated post content'}
        )
        self.assertRedirects(response, reverse('post_detail', kwargs={'pk': self.post.pk}))
        self.post.refresh_from_db()
        self.assertEqual(self.post.content, 'Updated post content')

    def test_non_owner_cannot_edit_post(self):
        self.client.login(username='otherpost', password='Pass123!')
        self.client.post(
            reverse('edit_post', kwargs={'pk': self.post.pk}),
            {'content': 'Hijacked content'}
        )
        self.post.refresh_from_db()
        self.assertNotEqual(self.post.content, 'Hijacked content')

    def test_owner_can_delete_post(self):
        self.client.login(username='postuser', password='Pass123!')
        response = self.client.post(reverse('delete_post', kwargs={'pk': self.post.pk}))
        self.assertRedirects(response, reverse('feed'))
        self.assertFalse(Post.objects.filter(pk=self.post.pk).exists())

    def test_non_owner_cannot_delete_post(self):
        self.client.login(username='otherpost', password='Pass123!')
        self.client.post(reverse('delete_post', kwargs={'pk': self.post.pk}))
        # Post must still exist
        self.assertTrue(Post.objects.filter(pk=self.post.pk).exists())

    def test_unauthenticated_cannot_delete_post(self):
        response = self.client.post(reverse('delete_post', kwargs={'pk': self.post.pk}))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Post.objects.filter(pk=self.post.pk).exists())

    def test_post_404_for_invalid_pk(self):
        response = self.client.get(reverse('post_detail', kwargs={'pk': 99999}))
        self.assertEqual(response.status_code, 404)


# ══════════════════════════════════════════════════════════════
#  4. COMMENTS
# ══════════════════════════════════════════════════════════════

class CommentTests(TestCase):

    def setUp(self):
        self.user    = make_user('commentuser',  'Pass123!')
        self.other   = make_user('commentother', 'Pass123!')
        self.post    = make_post(self.user, 'Post to comment on')
        self.comment = make_comment(self.post, self.user, 'Initial comment')

    def test_authenticated_user_can_comment(self):
        self.client.login(username='commentother', password='Pass123!')
        response = self.client.post(
            reverse('add_comment', kwargs={'post_pk': self.post.pk}),
            {'content': 'A valid comment'}
        )
        self.assertRedirects(response, reverse('post_detail', kwargs={'pk': self.post.pk}))
        self.assertTrue(Comment.objects.filter(content='A valid comment').exists())

    def test_unauthenticated_cannot_comment(self):
        count_before = Comment.objects.count()
        response = self.client.post(
            reverse('add_comment', kwargs={'post_pk': self.post.pk}),
            {'content': 'Anonymous comment'}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Comment.objects.count(), count_before)

    def test_empty_comment_rejected(self):
        self.client.login(username='commentuser', password='Pass123!')
        count_before = Comment.objects.count()
        self.client.post(
            reverse('add_comment', kwargs={'post_pk': self.post.pk}),
            {'content': '   '}
        )
        self.assertEqual(Comment.objects.count(), count_before)

    def test_whitespace_only_comment_rejected(self):
        self.client.login(username='commentuser', password='Pass123!')
        count_before = Comment.objects.count()
        self.client.post(
            reverse('add_comment', kwargs={'post_pk': self.post.pk}),
            {'content': '\n\t  \n'}
        )
        self.assertEqual(Comment.objects.count(), count_before)

    def test_owner_can_delete_comment(self):
        self.client.login(username='commentuser', password='Pass123!')
        response = self.client.post(reverse('delete_comment', kwargs={'pk': self.comment.pk}))
        self.assertRedirects(response, reverse('post_detail', kwargs={'pk': self.post.pk}))
        self.assertFalse(Comment.objects.filter(pk=self.comment.pk).exists())

    def test_non_owner_cannot_delete_comment(self):
        self.client.login(username='commentother', password='Pass123!')
        self.client.post(reverse('delete_comment', kwargs={'pk': self.comment.pk}))
        self.assertTrue(Comment.objects.filter(pk=self.comment.pk).exists())

    def test_comment_displayed_on_post_detail(self):
        response = self.client.get(reverse('post_detail', kwargs={'pk': self.post.pk}))
        self.assertContains(response, self.comment.content)


# ══════════════════════════════════════════════════════════════
#  5. LIKES
# ══════════════════════════════════════════════════════════════

class LikeTests(TestCase):

    def setUp(self):
        self.user  = make_user('likeuser',  'Pass123!')
        self.other = make_user('likeother', 'Pass123!')
        self.post  = make_post(self.user, 'Post to like')

    def _like_url(self):
        return reverse('toggle_like', kwargs={'post_pk': self.post.pk})

    def test_authenticated_user_can_like(self):
        self.client.login(username='likeother', password='Pass123!')
        self.client.post(self._like_url())
        self.assertTrue(Like.objects.filter(user=self.other, post=self.post).exists())

    def test_authenticated_user_can_unlike(self):
        Like.objects.create(user=self.other, post=self.post)
        self.client.login(username='likeother', password='Pass123!')
        self.client.post(self._like_url())
        self.assertFalse(Like.objects.filter(user=self.other, post=self.post).exists())

    def test_duplicate_like_prevented(self):
        Like.objects.create(user=self.other, post=self.post)
        # Try creating another Like for the same user+post via model
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            Like.objects.create(user=self.other, post=self.post)

    def test_like_count_correct(self):
        Like.objects.create(user=self.user,  post=self.post)
        Like.objects.create(user=self.other, post=self.post)
        self.assertEqual(self.post.like_count(), 2)

    def test_unauthenticated_cannot_like(self):
        count_before = Like.objects.count()
        response = self.client.post(self._like_url())
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Like.objects.count(), count_before)

    def test_ajax_like_returns_json(self):
        self.client.login(username='likeother', password='Pass123!')
        response = self.client.post(
            self._like_url(),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('liked', data)
        self.assertIn('like_count', data)
        self.assertTrue(data['liked'])

    def test_ajax_unlike_returns_json(self):
        Like.objects.create(user=self.other, post=self.post)
        self.client.login(username='likeother', password='Pass123!')
        response = self.client.post(
            self._like_url(),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertFalse(data['liked'])
        self.assertEqual(data['like_count'], 0)

    def test_is_liked_by_method(self):
        self.assertFalse(self.post.is_liked_by(self.other))
        Like.objects.create(user=self.other, post=self.post)
        self.assertTrue(self.post.is_liked_by(self.other))


# ══════════════════════════════════════════════════════════════
#  6. FOLLOWS
# ══════════════════════════════════════════════════════════════

class FollowTests(TestCase):

    def setUp(self):
        self.user  = make_user('followeruser',  'Pass123!')
        self.other = make_user('followinguser', 'Pass123!')

    def _follow_url(self, username=None):
        return reverse('toggle_follow', kwargs={'username': username or self.other.username})

    def test_user_can_follow(self):
        self.client.login(username='followeruser', password='Pass123!')
        self.client.post(self._follow_url())
        self.assertTrue(Follow.objects.filter(follower=self.user, following=self.other).exists())

    def test_user_can_unfollow(self):
        Follow.objects.create(follower=self.user, following=self.other)
        self.client.login(username='followeruser', password='Pass123!')
        self.client.post(self._follow_url())
        self.assertFalse(Follow.objects.filter(follower=self.user, following=self.other).exists())

    def test_duplicate_follow_prevented_at_db_level(self):
        Follow.objects.create(follower=self.user, following=self.other)
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            Follow.objects.create(follower=self.user, following=self.other)

    def test_user_cannot_follow_themselves(self):
        self.client.login(username='followeruser', password='Pass123!')
        self.client.post(self._follow_url(username=self.user.username))
        self.assertFalse(Follow.objects.filter(follower=self.user, following=self.user).exists())

    def test_self_follow_ajax_returns_error(self):
        self.client.login(username='followeruser', password='Pass123!')
        response = self.client.post(
            self._follow_url(username=self.user.username),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertIn('error', data)

    def test_follower_count_correct(self):
        third = make_user('thirduser', 'Pass123!')
        Follow.objects.create(follower=self.user,  following=self.other)
        Follow.objects.create(follower=third, following=self.other)
        count = Follow.objects.filter(following=self.other).count()
        self.assertEqual(count, 2)

    def test_following_count_correct(self):
        third = make_user('thirduser2', 'Pass123!')
        Follow.objects.create(follower=self.user, following=self.other)
        Follow.objects.create(follower=self.user, following=third)
        count = Follow.objects.filter(follower=self.user).count()
        self.assertEqual(count, 2)

    def test_unauthenticated_cannot_follow(self):
        response = self.client.post(self._follow_url())
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Follow.objects.filter(follower=self.user, following=self.other).exists())

    def test_ajax_follow_returns_json(self):
        self.client.login(username='followeruser', password='Pass123!')
        response = self.client.post(
            self._follow_url(),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('is_following', data)
        self.assertTrue(data['is_following'])

    def test_followers_list_page(self):
        Follow.objects.create(follower=self.user, following=self.other)
        self.client.login(username='followeruser', password='Pass123!')
        response = self.client.get(reverse('followers', kwargs={'username': self.other.username}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.user.username)

    def test_following_list_page(self):
        Follow.objects.create(follower=self.user, following=self.other)
        self.client.login(username='followeruser', password='Pass123!')
        response = self.client.get(reverse('following', kwargs={'username': self.user.username}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.other.username)


# ══════════════════════════════════════════════════════════════
#  7. FEED
# ══════════════════════════════════════════════════════════════

class FeedTests(TestCase):

    def setUp(self):
        self.user  = make_user('feeduser',  'Pass123!')
        self.other = make_user('feedother', 'Pass123!')

    def test_feed_requires_login(self):
        response = self.client.get(reverse('feed'))
        self.assertRedirects(response, '/login/?next=/feed/')

    def test_feed_loads_for_authenticated_user(self):
        self.client.login(username='feeduser', password='Pass123!')
        response = self.client.get(reverse('feed'))
        self.assertEqual(response.status_code, 200)

    def test_posts_appear_in_feed(self):
        post = make_post(self.other, 'Visible post in feed')
        self.client.login(username='feeduser', password='Pass123!')
        response = self.client.get(reverse('feed'))
        self.assertContains(response, 'Visible post in feed')

    def test_feed_shows_newest_first(self):
        post1 = make_post(self.user, 'First post created')
        post2 = make_post(self.user, 'Second post created')
        self.client.login(username='feeduser', password='Pass123!')
        response = self.client.get(reverse('feed'))
        content = response.content.decode()
        # Second post (newer) should appear before first post
        self.assertLess(content.index('Second post created'), content.index('First post created'))

    def test_feed_pagination(self):
        # Create 15 posts (more than POSTS_PER_PAGE=10)
        for i in range(15):
            make_post(self.other, f'Paginated post number {i+1}')
        self.client.login(username='feeduser', password='Pass123!')
        response = self.client.get(reverse('feed'))
        self.assertEqual(response.status_code, 200)
        # Page 2 should exist
        response2 = self.client.get(reverse('feed') + '?page=2')
        self.assertEqual(response2.status_code, 200)

    def test_feed_empty_state(self):
        self.client.login(username='feeduser', password='Pass123!')
        response = self.client.get(reverse('feed'))
        # Should load without error even with no posts
        self.assertEqual(response.status_code, 200)


# ══════════════════════════════════════════════════════════════
#  8. SEARCH
# ══════════════════════════════════════════════════════════════

class SearchTests(TestCase):

    def setUp(self):
        self.user   = make_user('searchuser',    'Pass123!')
        self.target = make_user('findableuser',  'Pass123!')
        self.post   = make_post(self.target, 'Unique searchable post content xyz')

    def test_search_page_loads(self):
        response = self.client.get(reverse('search'))
        self.assertEqual(response.status_code, 200)

    def test_user_search_by_username(self):
        response = self.client.get(reverse('search') + '?query=findable&search_type=users')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'findableuser')

    def test_user_search_no_results(self):
        response = self.client.get(reverse('search') + '?query=zzznobodyhasthisname&search_type=users')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'No results')

    def test_post_search_by_content(self):
        response = self.client.get(reverse('search') + '?query=Unique+searchable+post&search_type=posts')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Unique searchable post content xyz')

    def test_empty_search_shows_placeholder(self):
        response = self.client.get(reverse('search'))
        self.assertEqual(response.status_code, 200)
        # No results section should show when no query
        self.assertNotContains(response, 'Found')

    def test_search_works_for_unauthenticated_users(self):
        """Search page is public."""
        response = self.client.get(reverse('search') + '?query=findable')
        self.assertEqual(response.status_code, 200)

    def test_search_case_insensitive(self):
        response = self.client.get(reverse('search') + '?query=FINDABLE&search_type=users')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'findableuser')


# ══════════════════════════════════════════════════════════════
#  9. MODEL TESTS
# ══════════════════════════════════════════════════════════════

class ModelTests(TestCase):

    def setUp(self):
        self.user  = make_user('modeluser',  'Pass123!')
        self.other = make_user('modelother', 'Pass123!')
        self.post  = make_post(self.user, 'Model test post')

    def test_post_str(self):
        self.assertIn(self.user.username, str(self.post))

    def test_comment_str(self):
        c = make_comment(self.post, self.other, 'Comment content')
        self.assertIn(self.other.username, str(c))

    def test_like_str(self):
        like = Like.objects.create(user=self.other, post=self.post)
        self.assertIn(self.other.username, str(like))

    def test_follow_str(self):
        follow = Follow.objects.create(follower=self.user, following=self.other)
        self.assertIn(self.user.username, str(follow))
        self.assertIn(self.other.username, str(follow))

    def test_profile_str(self):
        self.assertIn(self.user.username, str(self.user.profile))

    def test_profile_methods(self):
        Follow.objects.create(follower=self.other, following=self.user)
        Follow.objects.create(follower=self.user, following=self.other)
        make_post(self.user, 'Another post')
        self.assertEqual(self.user.profile.follower_count(), 1)
        self.assertEqual(self.user.profile.following_count(), 1)
        # 2 posts: setUp post + extra
        self.assertEqual(self.user.profile.post_count(), 2)

    def test_post_like_count(self):
        Like.objects.create(user=self.user,  post=self.post)
        Like.objects.create(user=self.other, post=self.post)
        self.assertEqual(self.post.like_count(), 2)

    def test_post_comment_count(self):
        make_comment(self.post, self.user,  'c1')
        make_comment(self.post, self.other, 'c2')
        self.assertEqual(self.post.comment_count(), 2)

    def test_post_get_absolute_url(self):
        url = self.post.get_absolute_url()
        self.assertIn(str(self.post.pk), url)

    def test_profile_default_avatar_url(self):
        url = self.user.profile.get_avatar_url()
        # Without an uploaded avatar, should return the default SVG path
        self.assertIn('default_avatar', url)

    def test_cascade_delete_post_removes_likes_comments(self):
        make_comment(self.post, self.other, 'will be deleted')
        Like.objects.create(user=self.other, post=self.post)
        pk = self.post.pk
        self.post.delete()
        self.assertEqual(Comment.objects.filter(post_id=pk).count(), 0)
        self.assertEqual(Like.objects.filter(post_id=pk).count(), 0)

    def test_cascade_delete_user_removes_posts(self):
        pk = self.user.pk
        self.user.delete()
        self.assertEqual(Post.objects.filter(author_id=pk).count(), 0)


# ══════════════════════════════════════════════════════════════
#  10. PERMISSIONS / SECURITY
# ══════════════════════════════════════════════════════════════

class PermissionTests(TestCase):

    def setUp(self):
        self.owner = make_user('owner', 'Pass123!')
        self.other = make_user('other', 'Pass123!')
        self.post  = make_post(self.owner, 'Owner post')

    def test_unauthenticated_cannot_create_post(self):
        response = self.client.get(reverse('create_post'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response['Location'])

    def test_unauthenticated_cannot_edit_post(self):
        response = self.client.get(reverse('edit_post', kwargs={'pk': self.post.pk}))
        self.assertEqual(response.status_code, 302)

    def test_csrf_protection_on_post_forms(self):
        """POST without CSRF token should be rejected (403) when enforcement is enabled."""
        # Django test client enforces CSRF on enforce_csrf_checks=True
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.login(username='owner', password='Pass123!')
        response = csrf_client.post(reverse('create_post'), {'content': 'CSRF test'})
        self.assertEqual(response.status_code, 403)

    def test_like_requires_post_method(self):
        """Toggle like only accepts POST."""
        self.client.login(username='other', password='Pass123!')
        response = self.client.get(reverse('toggle_like', kwargs={'post_pk': self.post.pk}))
        self.assertEqual(response.status_code, 405)

    def test_delete_post_requires_post_method(self):
        self.client.login(username='owner', password='Pass123!')
        response = self.client.get(reverse('delete_post', kwargs={'pk': self.post.pk}))
        self.assertEqual(response.status_code, 405)
