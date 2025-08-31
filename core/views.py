# core/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.utils import timezone
from django.db.models import Count
from django.db.models.functions import TruncDate
from django import forms
from django.utils.text import slugify
from urllib.parse import urlparse  # normalizar URLs (https://)

from datetime import timedelta
import qrcode
from io import BytesIO

from .models import Profile, Link, LinkClick


# =========================
# Forms
# =========================
class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = [
            'name', 'slug', 'bio', 'avatar',
            'theme_primary', 'theme',          # <- inclui o tema salvo no modelo
            'instagram', 'youtube', 'whatsapp'
        ]

    def clean_slug(self):
        raw = (self.cleaned_data.get('slug') or '').strip()
        s = slugify(raw).lower()
        if not s:
            raise forms.ValidationError("Informe um slug (ex.: gabs, meuperfil).")
        qs = Profile.objects.filter(slug=s)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("Esse @slug já está em uso.")
        return s


class LinkForm(forms.ModelForm):
    class Meta:
        model = Link
        fields = ['title', 'url', 'order']

    # Garante https:// se o usuário digitar só "instagram.com/..."
    def clean_url(self):
        u = (self.cleaned_data.get('url') or '').strip()
        if not urlparse(u).scheme:
            u = 'https://' + u
        return u


# =========================
# Views
# =========================
def home_page(request):
    profiles = Profile.objects.order_by('name')
    return render(request, 'home.html', {'profiles': profiles})


def profile_create(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES)
        if form.is_valid():
            profile = form.save()
            # preserva ?theme= se ainda estiver usando query string
            theme_qs = f"?theme={request.GET.get('theme')}" if request.GET.get('theme') else ""
            return redirect(profile.get_absolute_url() + theme_qs)
    else:
        form = ProfileForm()
    return render(request, 'profile_form.html', {'form': form})


def profile_page(request, slug):
    profile = get_object_or_404(Profile, slug=slug)

    # Permitimos alterar e salvar o tema via ?set_theme=neon|glass|minimal
    set_theme = request.GET.get('set_theme')
    if set_theme in dict(Profile.THEME_CHOICES):
        profile.theme = set_theme
        profile.save(update_fields=['theme'])
        return redirect(profile.get_absolute_url())

    links = profile.links.all()
    return render(request, 'public/profile.html', {'profile': profile, 'links': links})


def link_create(request, slug):
    profile = get_object_or_404(Profile, slug=slug)
    if request.method == 'POST':
        form = LinkForm(request.POST)
        if form.is_valid():
            link = form.save(commit=False)
            link.profile = profile
            # Se não informar ordem, envia para o final
            if not link.order or link.order == 0:
                last = Link.objects.filter(profile=profile).order_by('-order').first()
                link.order = (last.order + 1) if last else 1
            link.save()
            theme_qs = f"?theme={request.GET.get('theme')}" if request.GET.get('theme') else ""
            return redirect(profile.get_absolute_url() + theme_qs)
    else:
        form = LinkForm()
    return render(request, 'link_form.html', {'form': form, 'profile': profile})


def link_move(request, slug, link_id, direction):
    """
    direction: 'up' ou 'down'
    Troca a 'order' do link com o vizinho acima/abaixo.
    """
    profile = get_object_or_404(Profile, slug=slug)
    link = get_object_or_404(Link, id=link_id, profile=profile)

    if direction == 'up':
        neighbor = (Link.objects
                    .filter(profile=profile, order__lt=link.order)
                    .order_by('-order')
                    .first())
    else:  # 'down'
        neighbor = (Link.objects
                    .filter(profile=profile, order__gt=link.order)
                    .order_by('order')
                    .first())

    if neighbor:
        link.order, neighbor.order = neighbor.order, link.order
        link.save(update_fields=['order'])
        neighbor.save(update_fields=['order'])

    suffix = "?edit=1" if request.GET.get("edit") else ""
    return redirect(profile.get_absolute_url() + suffix)


def redirect_link(request, link_id):
    link = get_object_or_404(Link, id=link_id)
    LinkClick.objects.create(
        link=link,
        user_agent=request.META.get('HTTP_USER_AGENT', '')[:200]
    )
    link.clicks = link.clicks + 1
    link.save(update_fields=['clicks'])
    return redirect(link.url)


def analytics_page(request, slug):
    profile = get_object_or_404(Profile, slug=slug)
    today = timezone.localdate()
    start_day = today - timedelta(days=6)

    qs = (LinkClick.objects
          .filter(link__profile=profile, created_at__date__gte=start_day)
          .annotate(day=TruncDate('created_at'))
          .values('day')
          .annotate(total=Count('id'))
          .order_by('day'))

    totals = {row['day'].isoformat(): row['total'] for row in qs}
    labels = [(start_day + timedelta(days=i)).isoformat() for i in range(7)]
    data = [totals.get(d, 0) for d in labels]

    top_links = profile.links.order_by('-clicks')[:5]
    return render(request, 'analytics.html', {
        'profile': profile,
        'labels': labels,
        'data': data,
        'top_links': top_links,
    })


def profile_qr(request, slug):
    profile = get_object_or_404(Profile, slug=slug)
    url = request.build_absolute_uri(profile.get_absolute_url())
    img = qrcode.make(url)
    buf = BytesIO()
    img.save(buf, format='PNG')
    return HttpResponse(buf.getvalue(), content_type='image/png')
