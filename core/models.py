from django.db import models
from django.urls import reverse

class Profile(models.Model):
    name = models.CharField(max_length=80)
    slug = models.SlugField(max_length=50, unique=True)
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)

    # cor principal usada nos temas (ex.: #9333ea)
    theme_primary = models.CharField(max_length=7, default='#9333ea')

    # redes
    instagram = models.URLField(blank=True)
    youtube = models.URLField(blank=True)
    whatsapp = models.URLField(blank=True)

    # tema salvo no banco
    THEME_CHOICES = [
        ('neon', 'Neon'),
        ('glass', 'Vidro fosco'),
        ('minimal', 'Minimal'),
    ]
    theme = models.CharField(max_length=10, choices=THEME_CHOICES, default='neon')

    class Meta:
        ordering = ['name']  # lista de perfis fica organizada

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('public-profile', args=[self.slug])


class Link(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='links')
    title = models.CharField(max_length=80)
    url = models.URLField()
    order = models.PositiveSmallIntegerField(default=0)
    clicks = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f'{self.profile.name} · {self.title}'


class LinkClick(models.Model):
    link = models.ForeignKey(Link, on_delete=models.CASCADE, related_name='click_events')
    created_at = models.DateTimeField(auto_now_add=True)
    user_agent = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f'{self.link.title} @ {self.created_at:%Y-%m-%d %H:%M}'
