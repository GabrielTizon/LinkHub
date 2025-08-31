# LinkHub

Mini “árvore de links” em Django:
- Perfis com slug, avatar, bio e cor de tema
- 3 temas: neon, vidro fosco, minimal
- Links ordenáveis (↑/↓), contador de cliques e redirecionamento
- Analytics simples (últimos 7 dias)
- QR code do perfil

## Rodar local
python -m venv .venv
.venv\Scripts\activate    # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
