# SocialSphere — Social Media Platform

**CodeAlpha Full Stack Development Internship — Task 2: Social Media Platform**

---

## Project Description

SocialSphere is a complete, fully-functional social media web application built as part of the **CodeAlpha Full Stack Development Internship (Task 2)**. It demonstrates end-to-end full-stack development using Python, Django, HTML, CSS, and Vanilla JavaScript — with no frontend frameworks.

Users can register, build a profile, create posts, comment, like posts, follow other users, and discover content through search — all backed by a real Django ORM database.

---

## CodeAlpha Task 2 Requirements

> *Create a social media platform with user profiles, posts and comments, a like/follow system, an HTML/CSS/JavaScript frontend, a Django backend, and a database storing users, posts, comments, and followers.*

All six requirements are fully implemented and verified.

---

## Features

### Authentication
- User registration with username, email, password, and confirmation
- Secure login / logout using Django's built-in authentication system
- Django session management
- Duplicate username and email detection
- Secure password hashing (Django's PBKDF2)

### User Profiles
- Auto-created Profile for every new user (via Django signals)
- Profile page showing avatar, bio, post count, follower count, following count
- Edit profile: name, email, bio, avatar upload
- Default SVG avatar when no image is uploaded

### Posts
- Create, read, update, delete posts (with permission enforcement)
- Optional image upload per post
- Posts display author, avatar, content, image, timestamp, like count, comment count
- Edit/delete only permitted for post owner

### Social Feed
- Paginated feed showing all posts newest-first
- Quick-create post bar
- Profile sidebar with user stats
- Empty state for new users

### Comments
- Threaded comments on post detail page
- Add and delete comments (owner-only delete)
- Empty comment validation
- Comment count displayed on post cards

### Like System
- Like / unlike toggle with real-time AJAX update (no page reload)
- Unique database constraint prevents duplicate likes
- Like count shown on post cards and post detail

### Follow System
- Follow / unfollow toggle with real-time AJAX update
- Self-follow prevention
- Unique database constraint prevents duplicate follows
- Followers list and Following list pages
- Follower/following counts on profile page

### Search
- Search users by username, first name, or last name
- Search posts by content
- Filter by type: All / Users / Posts
- Case-insensitive matching
- Available to unauthenticated users

### Navigation
- Responsive navbar with hamburger menu for mobile
- Context-aware links (different for logged-in vs logged-out users)
- Authenticated user's username and avatar in navbar

### Admin Panel
- Full Django admin for all models (Profile, Post, Comment, Like, Follow)
- List displays, search fields, filters, ordering
- User admin extended with inline Profile editor
- Custom branding

---

## Technology Stack

| Layer      | Technology                        |
|------------|-----------------------------------|
| Backend    | Python 3.x, Django 6.1            |
| Database   | SQLite (Django ORM)               |
| Frontend   | HTML5, CSS3, Vanilla JavaScript   |
| Auth       | Django built-in authentication    |
| Media      | Pillow (image handling)           |
| Admin      | Django Admin                      |

**No frontend frameworks used** — no Bootstrap, Tailwind, React, Vue, or Angular.

---

## Architecture

```
Browser (HTML/CSS/JS)
        │
        │  HTTP requests
        ▼
  Django URL Router (socialmedia/urls.py → social/urls.py)
        │
        ▼
  Django Views (social/views.py)
        │         │
        │         ▼
        │   Django Forms (social/forms.py)
        │         │
        ▼         ▼
  Django ORM (social/models.py)
        │
        ▼
   SQLite Database (db.sqlite3)
        │
        ▼
  Django Templates (social/templates/)
        │
        ▼
  Static Files (social/static/) → CSS + JS
```

---

## Project Structure

```
CodeAlpha_SocialMediaPlatform/
│
├── manage.py                          # Django management entry point
│
├── socialmedia/                       # Django project package
│   ├── __init__.py
│   ├── settings.py                    # Project settings
│   ├── urls.py                        # Root URL configuration
│   ├── wsgi.py
│   └── asgi.py
│
├── social/                            # Main application
│   ├── migrations/                    # Database migrations
│   │   └── __init__.py
│   │
│   ├── templates/
│   │   └── social/
│   │       ├── base.html              # Base template (navbar, footer, messages)
│   │       ├── home.html              # Landing / hero page
│   │       ├── login.html             # Login form
│   │       ├── register.html          # Registration form
│   │       ├── feed.html              # Paginated social feed
│   │       ├── profile.html           # User profile page
│   │       ├── edit_profile.html      # Edit profile form
│   │       ├── create_post.html       # Create post form
│   │       ├── edit_post.html         # Edit post form
│   │       ├── post_detail.html       # Post + comments
│   │       ├── search.html            # Search page
│   │       ├── followers.html         # Followers list
│   │       ├── following.html         # Following list
│   │       └── partials/
│   │           └── post_card.html     # Reusable post card partial
│   │
│   ├── static/
│   │   └── social/
│   │       ├── css/
│   │       │   └── style.css          # Complete stylesheet (~750 lines)
│   │       ├── js/
│   │       │   └── main.js            # Vanilla JS (AJAX likes/follows, nav, UX)
│   │       └── images/
│   │           └── default_avatar.svg # Default profile image
│   │
│   ├── management/
│   │   └── commands/
│   │       └── seed_data.py           # Database seed command
│   │
│   ├── __init__.py
│   ├── admin.py                       # Django admin configuration
│   ├── apps.py                        # App config + signal registration
│   ├── forms.py                       # Django forms
│   ├── models.py                      # Database models
│   ├── signals.py                     # Auto-create Profile signal
│   ├── tests.py                       # Test suite (70+ tests)
│   ├── urls.py                        # App URL patterns
│   └── views.py                       # All views
│
├── static/                            # Project-level static files root
├── media/                             # User-uploaded files (gitignored)
├── db.sqlite3                         # SQLite database (gitignored)
├── requirements.txt                   # Python dependencies
├── .gitignore
└── README.md
```

---

## Database Models

### Profile
| Field      | Type              | Description                    |
|------------|-------------------|--------------------------------|
| user       | OneToOneField     | Links to Django User           |
| bio        | TextField         | User biography (max 500 chars) |
| avatar     | ImageField        | Profile photo (optional)       |
| created_at | DateTimeField     | Auto-set on creation           |
| updated_at | DateTimeField     | Auto-updated on save           |

### Post
| Field      | Type          | Description                      |
|------------|---------------|----------------------------------|
| author     | ForeignKey    | User who created the post        |
| content    | TextField     | Post text (max 2000 chars)       |
| image      | ImageField    | Optional post image              |
| created_at | DateTimeField | Auto-set on creation             |
| updated_at | DateTimeField | Auto-updated on save             |

### Comment
| Field      | Type          | Description                      |
|------------|---------------|----------------------------------|
| post       | ForeignKey    | Post the comment belongs to      |
| author     | ForeignKey    | User who wrote the comment       |
| content    | TextField     | Comment text (max 1000 chars)    |
| created_at | DateTimeField | Auto-set on creation             |
| updated_at | DateTimeField | Auto-updated on save             |

### Like
| Field      | Type          | Description                      |
|------------|---------------|----------------------------------|
| user       | ForeignKey    | User who liked                   |
| post       | ForeignKey    | Post that was liked              |
| created_at | DateTimeField | Auto-set on creation             |

*Unique constraint: (user, post) — prevents duplicate likes.*

### Follow
| Field      | Type          | Description                      |
|------------|---------------|----------------------------------|
| follower   | ForeignKey    | User who is following            |
| following  | ForeignKey    | User being followed              |
| created_at | DateTimeField | Auto-set on creation             |

*Unique constraint: (follower, following) — prevents duplicate follows.*

---

## Prerequisites

- Python 3.10 or higher (tested on Python 3.14)
- pip

---

## Setup Instructions

### 1. Clone / navigate to the project

```bash
cd CodeAlpha_SocialMediaPlatform
```

### 2. Create and activate a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run database migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Load sample data

```bash
python manage.py seed_data
```

To clear all social data and re-seed:

```bash
python manage.py seed_data --clear
```

Sample seed accounts (all share the same password):

| Username     | Password             |
|--------------|----------------------|
| alice_dev    | SocialSphere2024!    |
| bob_design   | SocialSphere2024!    |
| carol_data   | SocialSphere2024!    |
| dave_mobile  | SocialSphere2024!    |
| emma_cloud   | SocialSphere2024!    |
| frank_sec    | SocialSphere2024!    |
| grace_oss    | SocialSphere2024!    |

### 6. Create a superuser (for Django admin)

```bash
python manage.py createsuperuser
```

### 7. Run the development server

```bash
python manage.py runserver
```

The application will be available at: **http://127.0.0.1:8000/**

---

## Django Admin

Access the admin panel at: **http://127.0.0.1:8000/admin/**

Log in with your superuser credentials to inspect and manage:
- Users and Profiles
- Posts
- Comments
- Likes
- Follow relationships

---

## Running Tests

```bash
python manage.py test social
```

To see verbose output:

```bash
python manage.py test social --verbosity=2
```

The test suite covers:

| Area           | Tests                                                          |
|----------------|----------------------------------------------------------------|
| Authentication | Registration, duplicate username, login, invalid login, logout |
| Profiles       | Auto-creation, display, editing, permission enforcement        |
| Posts          | CRUD, empty post rejection, 404 handling, permissions          |
| Comments       | Add, empty rejection, delete, permission enforcement           |
| Likes          | Like, unlike, duplicate prevention, AJAX JSON response         |
| Follows        | Follow, unfollow, self-follow prevention, duplicate prevention |
| Feed           | Loads, post visibility, newest-first ordering, pagination      |
| Search         | User search, post search, case-insensitive, empty state        |
| Models         | String representations, cascade deletes, helper methods        |
| Security       | CSRF enforcement, HTTP method enforcement, auth requirements   |

---

## Application Usage

1. Visit **http://127.0.0.1:8000/** — the landing page
2. Click **Get Started** to register a new account, or **Sign In** to use a seed account
3. After login you land on the **Feed** — all posts, newest first
4. Click **New Post** to write a post (with optional image)
5. Click a post to view its detail page — like it, read and add comments
6. Click a username to visit their profile — follow/unfollow from there
7. Click **Search** to find users or posts
8. Click your username in the navbar to go to your own profile
9. Click **✎ Edit Profile** to update your bio, name, and avatar
10. Access **Followers / Following** from your profile stats row

---

## Main URLs

| URL                               | View / Purpose                     |
|-----------------------------------|------------------------------------|
| `/`                               | Home / landing page                |
| `/register/`                      | User registration                  |
| `/login/`                         | User login                         |
| `/logout/`                        | User logout (POST)                 |
| `/feed/`                          | Social feed (paginated)            |
| `/profile/<username>/`            | User profile page                  |
| `/profile/edit/me/`               | Edit own profile                   |
| `/posts/create/`                  | Create new post                    |
| `/posts/<pk>/`                    | Post detail + comments             |
| `/posts/<pk>/edit/`               | Edit own post                      |
| `/posts/<pk>/delete/`             | Delete own post (POST)             |
| `/posts/<pk>/like/`               | Like/unlike toggle (POST/AJAX)     |
| `/posts/<pk>/comment/`            | Add comment (POST)                 |
| `/comments/<pk>/delete/`          | Delete own comment (POST)          |
| `/users/<username>/follow/`       | Follow/unfollow toggle (POST/AJAX) |
| `/users/<username>/followers/`    | Followers list                     |
| `/users/<username>/following/`    | Following list                     |
| `/search/`                        | Search users and posts             |
| `/admin/`                         | Django admin panel                 |

---

## Screenshots

> *Add screenshots here after running the application.*

| Page            | Screenshot              |
|-----------------|-------------------------|
| Landing page    | `screenshots/home.png`  |
| Feed            | `screenshots/feed.png`  |
| Profile         | `screenshots/profile.png` |
| Post detail     | `screenshots/post.png`  |
| Search          | `screenshots/search.png` |
| Admin panel     | `screenshots/admin.png` |

---

## Future Improvements

- Real-time notifications (Django Channels / WebSockets)
- Direct messaging between users
- Post sharing / reposting
- Hashtag support and trending topics
- Email verification on registration
- Password reset via email
- Profile privacy settings (public / private)
- Rich text / Markdown in posts
- Post bookmarks / saved posts
- OAuth login (Google, GitHub)
- REST API (Django REST Framework)
- Docker / deployment configuration

---

## Notes

- `DEBUG = True` and `SECRET_KEY` are set for **development only**. Change both before any production deployment.
- Media files (uploaded images) are stored in the `media/` directory and are excluded from version control.
- The SQLite database file (`db.sqlite3`) is excluded from version control.

---

## Development Info

**Project:** CodeAlpha Full Stack Development Internship — Task 2: Social Media Platform  
**Stack:** Python · Django · SQLite · HTML · CSS · Vanilla JavaScript  
**Author:** CodeAlpha Intern  
