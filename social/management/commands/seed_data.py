"""
Management command: seed_data
Populates the database with realistic sample data for demonstration.

Usage:
    python manage.py seed_data
    python manage.py seed_data --clear   # wipe social data first

Safe to run multiple times — will not create duplicate users/relationships.
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.db import transaction

from social.models import Profile, Post, Comment, Like, Follow


# ── Sample data ────────────────────────────────────────────────

USERS = [
    {
        'username': 'alice_dev',
        'email': 'alice@example.com',
        'password': 'SocialSphere2024!',
        'first_name': 'Alice',
        'last_name': 'Thompson',
        'bio': 'Full-stack developer passionate about open-source and clean code. Coffee enthusiast ☕',
    },
    {
        'username': 'bob_design',
        'email': 'bob@example.com',
        'password': 'SocialSphere2024!',
        'first_name': 'Bob',
        'last_name': 'Martinez',
        'bio': 'UI/UX designer crafting beautiful digital experiences. Loves hiking and photography 🏔️',
    },
    {
        'username': 'carol_data',
        'email': 'carol@example.com',
        'password': 'SocialSphere2024!',
        'first_name': 'Carol',
        'last_name': 'Chen',
        'bio': 'Data scientist & ML engineer. Turning numbers into insights, one model at a time 📊',
    },
    {
        'username': 'dave_mobile',
        'email': 'dave@example.com',
        'password': 'SocialSphere2024!',
        'first_name': 'Dave',
        'last_name': 'Kumar',
        'bio': 'Mobile developer building apps for iOS and Android. Guitar player on weekends 🎸',
    },
    {
        'username': 'emma_cloud',
        'email': 'emma@example.com',
        'password': 'SocialSphere2024!',
        'first_name': 'Emma',
        'last_name': 'Wilson',
        'bio': 'Cloud architect & DevOps enthusiast. Automating everything I can get my hands on 🚀',
    },
    {
        'username': 'frank_sec',
        'email': 'frank@example.com',
        'password': 'SocialSphere2024!',
        'first_name': 'Frank',
        'last_name': 'Okafor',
        'bio': 'Cybersecurity researcher. Ethical hacker by day, CTF player by night 🔐',
    },
    {
        'username': 'grace_oss',
        'email': 'grace@example.com',
        'password': 'SocialSphere2024!',
        'first_name': 'Grace',
        'last_name': 'Nakamura',
        'bio': 'Open-source advocate and community builder. Python core contributor 🐍',
    },
]

POSTS = [
    {
        'author': 'alice_dev',
        'content': (
            "Just shipped a major refactor of our authentication system. "
            "Moved from JWT to session-based auth and the code is so much cleaner. "
            "Sometimes the old ways really are better!\n\n"
            "Key takeaway: don't add complexity just because it's trendy. "
            "Choose the right tool for the job. 💡"
        ),
    },
    {
        'author': 'bob_design',
        'content': (
            "Design tip of the day: whitespace is not wasted space — it's breathing room for your UI.\n\n"
            "I've been auditing our product and found 23 places where we were cramming elements too close. "
            "After adding proper padding and margins, user testing scores went up 18%. "
            "Less is genuinely more. ✨"
        ),
    },
    {
        'author': 'carol_data',
        'content': (
            "Spent the morning debugging a data pipeline that was silently dropping ~3% of records. "
            "Turned out to be a timezone conversion issue between PostgreSQL and Python. "
            "UTC everywhere, always. This is the way. 🕐\n\n"
            "Always add data quality checks at every stage of your pipeline!"
        ),
    },
    {
        'author': 'dave_mobile',
        'content': (
            "Hot take: mobile-first design isn't just about screen size — it's about context. "
            "Users on mobile are often multitasking, distracted, or in a hurry.\n\n"
            "Design for the most constrained context and your desktop experience will be better too. 📱"
        ),
    },
    {
        'author': 'emma_cloud',
        'content': (
            "Just finished migrating our infrastructure to infrastructure-as-code. "
            "All 47 servers now defined in Terraform. "
            "Our deployment time went from 2 hours of manual clicks to 12 minutes automated. "
            "This is what DevOps is all about! 🚀\n\n"
            "The initial investment in IaC always pays off."
        ),
    },
    {
        'author': 'frank_sec',
        'content': (
            "Reminder: your threat model matters.\n\n"
            "Before spending a week on a complex security feature, ask: "
            "what is the actual attack vector we're protecting against? "
            "Who are our adversaries? What's the impact if this fails?\n\n"
            "Security engineering is risk management, not just adding encryption everywhere. 🔐"
        ),
    },
    {
        'author': 'grace_oss',
        'content': (
            "Open source contribution tip: start with documentation.\n\n"
            "I know everyone wants to write code, but fixing a confusing README or "
            "adding a missing example is incredibly valuable and often gets merged fast. "
            "It also helps you understand the project deeply before touching the code. 📖"
        ),
    },
    {
        'author': 'alice_dev',
        'content': (
            "Code review culture matters more than code review tools.\n\n"
            "I've seen teams with great tooling who give terrible reviews, "
            "and teams with just GitHub that do phenomenal, constructive reviews.\n\n"
            "Be specific. Be kind. Focus on the code, not the person. "
            "Ask questions instead of making demands. 🤝"
        ),
    },
    {
        'author': 'bob_design',
        'content': (
            "Typography accounts for ~95% of web design.\n\n"
            "Get your font pairing, line height, letter spacing, and contrast right "
            "before touching layout. "
            "I use this rule: if the text looks good, the design is halfway there. ✍️"
        ),
    },
    {
        'author': 'carol_data',
        'content': (
            "The best feature of pandas 2.0 nobody talks about: Copy-on-Write.\n\n"
            "It solves the chained assignment confusion that has caused so many subtle bugs "
            "over the years. "
            "Upgrading legacy data pipelines to pandas 2.0 is genuinely worth the effort. 🐼"
        ),
    },
    {
        'author': 'dave_mobile',
        'content': (
            "Accessibility is not an afterthought — it's a feature.\n\n"
            "This week I added proper content descriptions to our app's images "
            "and keyboard navigation to our custom components. "
            "Our accessibility score jumped from 61 to 94. "
            "It took one day. Why did we wait so long? ♿"
        ),
    },
    {
        'author': 'emma_cloud',
        'content': (
            "Monitoring lesson learned the hard way:\n\n"
            "Alert on symptoms, not causes. "
            "Nobody cares that CPU is at 80% — they care that response time is degraded.\n\n"
            "Set up SLO-based alerting and your on-call life will dramatically improve. "
            "Your team will thank you. 📊"
        ),
    },
    {
        'author': 'grace_oss',
        'content': (
            "Excited to share that my first PEP (Python Enhancement Proposal) draft is out for community feedback!\n\n"
            "It proposes a small syntax improvement for structural pattern matching that would "
            "reduce boilerplate in common cases.\n\n"
            "The Python community is incredibly welcoming — if you've been thinking about contributing, "
            "now is a great time to start. 🐍"
        ),
    },
]

COMMENTS = [
    # post index 0 (alice_dev post 1)
    ('bob_design',  0, "Totally agree! I see so many projects over-engineer their auth. Sessions FTW."),
    ('carol_data',  0, "What was the performance difference? We're evaluating the same switch."),
    ('alice_dev',   0, "Carol — actually faster! No more token verification overhead on every request."),
    ('emma_cloud',  0, "This is the way. Stateless sounds cool until you need to revoke access instantly."),

    # post index 1 (bob_design post 1)
    ('alice_dev',  1, "This is so true. Our dashboard redesign saw similar results after spacing improvements."),
    ('dave_mobile', 1, "On mobile, touch targets also need breathing room. 44pt minimum is the rule."),

    # post index 2 (carol_data)
    ('alice_dev',  2, "Timezone bugs are the gift that keeps on giving. We store everything in UTC too."),
    ('frank_sec',  2, "Also watch out for DST transitions in scheduled jobs. Caught us badly once."),
    ('carol_data', 2, "Frank — yes! Cron and DST is a nightmare. We now use UTC-only cron expressions."),

    # post index 3 (dave_mobile)
    ('bob_design',  3, "Strong agree. Mobile-first forces you to prioritise ruthlessly."),
    ('emma_cloud',  3, "The offline-first mindset is the next evolution of this thinking."),

    # post index 4 (emma_cloud)
    ('alice_dev',  4, "What Terraform modules did you end up settling on? We're evaluating this now."),
    ('dave_mobile', 4, "How long did it take to write the initial IaC? That always scares teams off."),
    ('emma_cloud', 4, "Alice — mostly official providers. Dave — ~3 weeks, but we'd never go back."),

    # post index 5 (frank_sec)
    ('alice_dev',   5, "This. So many security reviews are just 'add bcrypt' without threat modelling."),
    ('grace_oss',   5, "Do you have a threat model template you'd recommend for smaller OSS projects?"),
    ('frank_sec',   5, "Grace — OWASP has a great starter. DM me and I'll share our internal template."),

    # post index 6 (grace_oss)
    ('carol_data', 6, "This is genuinely the best first-contribution advice I've seen. Sharing this."),
    ('alice_dev',  6, "I merged three doc PRs this week. All from first-time contributors. It matters!"),

    # post index 9 (carol_data post 2)
    ('alice_dev', 9, "Switching to CoW broke a few of our internal utilities but it was worth fixing."),
    ('dave_mobile', 9, "Is this relevant for polars too or just pandas?"),

    # post index 12 (grace_oss PEP post)
    ('alice_dev',  12, "Congrats! What's the PEP number? Would love to follow the discussion."),
    ('carol_data', 12, "The Python community is so good. Good luck with the review process!"),
    ('bob_design', 12, "Fascinating process — I had no idea PEPs went through this much community input."),
]

# (follower_username, following_username)
FOLLOWS = [
    ('bob_design',  'alice_dev'),
    ('carol_data',  'alice_dev'),
    ('dave_mobile', 'alice_dev'),
    ('emma_cloud',  'alice_dev'),
    ('alice_dev',   'bob_design'),
    ('carol_data',  'bob_design'),
    ('frank_sec',   'bob_design'),
    ('alice_dev',   'carol_data'),
    ('bob_design',  'carol_data'),
    ('grace_oss',   'carol_data'),
    ('alice_dev',   'dave_mobile'),
    ('emma_cloud',  'dave_mobile'),
    ('alice_dev',   'emma_cloud'),
    ('carol_data',  'emma_cloud'),
    ('dave_mobile', 'emma_cloud'),
    ('grace_oss',   'emma_cloud'),
    ('alice_dev',   'frank_sec'),
    ('carol_data',  'frank_sec'),
    ('alice_dev',   'grace_oss'),
    ('carol_data',  'grace_oss'),
    ('frank_sec',   'grace_oss'),
    ('grace_oss',   'alice_dev'),
    ('frank_sec',   'alice_dev'),
    ('dave_mobile', 'carol_data'),
    ('bob_design',  'grace_oss'),
]

# (liker_username, post_index)
LIKES = [
    ('bob_design',  0),
    ('carol_data',  0),
    ('dave_mobile', 0),
    ('emma_cloud',  0),
    ('frank_sec',   0),
    ('alice_dev',   1),
    ('carol_data',  1),
    ('emma_cloud',  1),
    ('alice_dev',   2),
    ('bob_design',  2),
    ('dave_mobile', 2),
    ('alice_dev',   3),
    ('carol_data',  3),
    ('frank_sec',   3),
    ('alice_dev',   4),
    ('bob_design',  4),
    ('carol_data',  4),
    ('dave_mobile', 4),
    ('alice_dev',   5),
    ('carol_data',  5),
    ('grace_oss',   5),
    ('carol_data',  6),
    ('alice_dev',   6),
    ('frank_sec',   6),
    ('bob_design',  7),
    ('dave_mobile', 7),
    ('carol_data',  8),
    ('alice_dev',   9),
    ('emma_cloud',  10),
    ('alice_dev',   10),
    ('carol_data',  11),
    ('alice_dev',   12),
    ('carol_data',  12),
    ('bob_design',  12),
    ('frank_sec',   12),
]


class Command(BaseCommand):
    help = 'Seed the database with realistic sample social media data.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Delete all existing social data before seeding (keeps superusers).',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write(self.style.WARNING('Clearing existing social data...'))
            Like.objects.all().delete()
            Comment.objects.all().delete()
            Follow.objects.all().delete()
            Post.objects.all().delete()
            # Remove only non-superuser seed accounts
            User.objects.filter(username__in=[u['username'] for u in USERS]).delete()
            self.stdout.write(self.style.SUCCESS('Cleared.'))

        with transaction.atomic():
            self._create_users()
            posts = self._create_posts()
            self._create_comments(posts)
            self._create_follows()
            self._create_likes(posts)

        self.stdout.write(self.style.SUCCESS(
            '\n✔ Seed complete!\n'
            f'  Users    : {User.objects.count()}\n'
            f'  Posts    : {Post.objects.count()}\n'
            f'  Comments : {Comment.objects.count()}\n'
            f'  Likes    : {Like.objects.count()}\n'
            f'  Follows  : {Follow.objects.count()}\n'
            '\nSample login credentials:\n'
            '  username: alice_dev   password: SocialSphere2024!\n'
            '  username: bob_design  password: SocialSphere2024!\n'
            '  (all seed users share the same password)\n'
        ))

    def _create_users(self):
        created = 0
        for data in USERS:
            user, is_new = User.objects.get_or_create(
                username=data['username'],
                defaults={
                    'email':      data['email'],
                    'first_name': data['first_name'],
                    'last_name':  data['last_name'],
                }
            )
            if is_new:
                user.set_password(data['password'])
                user.save()
                created += 1
                self.stdout.write(f'  Created user: {user.username}')
            else:
                self.stdout.write(f'  Existing user: {user.username} (skipped)')

            # Ensure profile exists and update bio
            profile, _ = Profile.objects.get_or_create(user=user)
            if not profile.bio:
                profile.bio = data['bio']
                profile.save()

        self.stdout.write(self.style.SUCCESS(f'Users: {created} created.'))

    def _create_posts(self):
        posts = []
        created = 0
        for data in POSTS:
            try:
                author = User.objects.get(username=data['author'])
            except User.DoesNotExist:
                self.stdout.write(self.style.WARNING(f"  User {data['author']} not found, skipping post."))
                posts.append(None)
                continue

            # Avoid exact-duplicate posts
            existing = Post.objects.filter(author=author, content=data['content']).first()
            if existing:
                posts.append(existing)
                self.stdout.write(f'  Existing post by {author.username} (skipped)')
            else:
                post = Post.objects.create(author=author, content=data['content'])
                posts.append(post)
                created += 1
                self.stdout.write(f'  Created post by {author.username}')

        self.stdout.write(self.style.SUCCESS(f'Posts: {created} created.'))
        return posts

    def _create_comments(self, posts):
        created = 0
        for username, post_idx, content in COMMENTS:
            if post_idx >= len(posts) or posts[post_idx] is None:
                continue
            try:
                author = User.objects.get(username=username)
            except User.DoesNotExist:
                continue

            post = posts[post_idx]
            existing = Comment.objects.filter(author=author, post=post, content=content).first()
            if not existing:
                Comment.objects.create(author=author, post=post, content=content)
                created += 1

        self.stdout.write(self.style.SUCCESS(f'Comments: {created} created.'))

    def _create_follows(self):
        created = 0
        for follower_name, following_name in FOLLOWS:
            try:
                follower  = User.objects.get(username=follower_name)
                following = User.objects.get(username=following_name)
            except User.DoesNotExist:
                continue

            if follower == following:
                continue

            _, is_new = Follow.objects.get_or_create(follower=follower, following=following)
            if is_new:
                created += 1

        self.stdout.write(self.style.SUCCESS(f'Follows: {created} created.'))

    def _create_likes(self, posts):
        created = 0
        for username, post_idx in LIKES:
            if post_idx >= len(posts) or posts[post_idx] is None:
                continue
            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist:
                continue

            post = posts[post_idx]
            _, is_new = Like.objects.get_or_create(user=user, post=post)
            if is_new:
                created += 1

        self.stdout.write(self.style.SUCCESS(f'Likes: {created} created.'))
