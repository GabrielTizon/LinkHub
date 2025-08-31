from django.contrib import admin
from .models import Profile, Link, LinkClick

class LinkInline(admin.TabularInline):
    model = Link
    extra = 1
    fields = ('title', 'url', 'order', 'clicks')
    readonly_fields = ('clicks',)

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [LinkInline]

@admin.register(Link)
class LinkAdmin(admin.ModelAdmin):
    list_display = ('id', 'profile', 'title', 'order', 'clicks')
    list_filter = ('profile',)

@admin.register(LinkClick)
class LinkClickAdmin(admin.ModelAdmin):
    list_display = ('id', 'link', 'created_at')
    readonly_fields = ('created_at',)
    list_filter = ('link__profile',)
