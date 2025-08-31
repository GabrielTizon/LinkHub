from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

from core.views import (
    home_page,
    profile_create,
    profile_page,
    redirect_link,
    analytics_page,
    profile_qr,
    link_create,       
    link_move,  
)

urlpatterns = [
    path('', home_page, name='home'),
    path('create/', profile_create, name='profile-create'),

    path('@<slug:slug>/add-link/', link_create, name='link-create'),
    path('@<slug:slug>/', profile_page, name='public-profile'),
    path('a/<slug:slug>/', analytics_page, name='analytics'),
    path('qr/<slug:slug>.png', profile_qr, name='profile-qr'),

    path('r/<int:link_id>/', redirect_link, name='redirect-link'),

    path('admin/', admin.site.urls),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
