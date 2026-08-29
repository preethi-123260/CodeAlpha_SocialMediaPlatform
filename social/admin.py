from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import Profile, Post, Comment, Like, Follow


# ── Inline: Profile inside User admin ─────────────────────────
class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Profile'
    fields = ('bio', 'avatar')
    extra = 0


class UserAdmin(BaseUserAdmin):
    inlines = (ProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'date_joined')
    list_filter  = ('is_staff', 'is_superuser', 'is_active', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)


admin.site.unregister(User)
admin.site.register(User, UserAdmin)


# ── Profile ────────────────────────────────────────────────────
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display  = ('user', 'bio_preview', 'avatar_thumb', 'follower_count', 'following_count', 'post_count', 'created_at')
    list_filter   = ('created_at',)
    search_fields = ('user__username', 'user__email', 'bio')
    ordering      = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at', 'avatar_thumb')

    def bio_preview(self, obj):
        return obj.bio[:60] + '…' if len(obj.bio) > 60 else obj.bio or '—'
    bio_preview.short_description = 'Bio'

    def avatar_thumb(self, obj):
        url = obj.get_avatar_url()
        return format_html('<img src="{}" width="40" height="40" style="border-radius:50%;object-fit:cover;" />', url)
    avatar_thumb.short_description = 'Avatar'

    def follower_count(self, obj):
        return obj.follower_count()
    follower_count.short_description = 'Followers'

    def following_count(self, obj):
        return obj.following_count()
    following_count.short_description = 'Following'

    def post_count(self, obj):
        return obj.post_count()
    post_count.short_description = 'Posts'


# ── Post ───────────────────────────────────────────────────────
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display  = ('id', 'author', 'content_preview', 'has_image', 'like_count', 'comment_count', 'created_at')
    list_filter   = ('created_at', 'author')
    search_fields = ('author__username', 'content')
    ordering      = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at', 'like_count', 'comment_count')
    date_hierarchy = 'created_at'

    def content_preview(self, obj):
        return obj.content[:80] + '…' if len(obj.content) > 80 else obj.content
    content_preview.short_description = 'Content'

    def has_image(self, obj):
        return bool(obj.image)
    has_image.boolean = True
    has_image.short_description = 'Image?'

    def like_count(self, obj):
        return obj.like_count()
    like_count.short_description = 'Likes'

    def comment_count(self, obj):
        return obj.comment_count()
    comment_count.short_description = 'Comments'


# ── Comment ────────────────────────────────────────────────────
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display  = ('id', 'author', 'post_preview', 'content_preview', 'created_at')
    list_filter   = ('created_at', 'author')
    search_fields = ('author__username', 'content', 'post__content')
    ordering      = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'created_at'

    def post_preview(self, obj):
        s = str(obj.post)
        return s[:60] + '…' if len(s) > 60 else s
    post_preview.short_description = 'Post'

    def content_preview(self, obj):
        return obj.content[:80] + '…' if len(obj.content) > 80 else obj.content
    content_preview.short_description = 'Comment'


# ── Like ───────────────────────────────────────────────────────
@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display  = ('id', 'user', 'post_preview', 'created_at')
    list_filter   = ('created_at', 'user')
    search_fields = ('user__username', 'post__content')
    ordering      = ('-created_at',)
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'

    def post_preview(self, obj):
        s = str(obj.post)
        return s[:60] + '…' if len(s) > 60 else s
    post_preview.short_description = 'Post'


# ── Follow ─────────────────────────────────────────────────────
@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display  = ('id', 'follower', 'following', 'created_at')
    list_filter   = ('created_at',)
    search_fields = ('follower__username', 'following__username')
    ordering      = ('-created_at',)
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'


# ── Admin site branding ────────────────────────────────────────
admin.site.site_header  = 'SocialSphere Administration'
admin.site.site_title   = 'SocialSphere Admin'
admin.site.index_title  = 'CodeAlpha Social Media Platform — Admin Panel'
