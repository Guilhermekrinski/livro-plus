"""
URLs da API REST do Livro+.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import api_views

router = DefaultRouter()
router.register(r'livros', api_views.LivroViewSet, basename='livro')
router.register(r'emprestimos', api_views.EmprestimoViewSet, basename='emprestimo')
router.register(r'avaliacoes', api_views.AvaliacaoViewSet, basename='avaliacao')
router.register(r'leituras', api_views.LeituraViewSet, basename='leitura')

urlpatterns = [
    path('', include(router.urls)),
    path('google-books/busca/', api_views.api_google_books_busca, name='api_google_books_busca'),
    path('google-books/importar/', api_views.api_google_books_importar, name='api_google_books_importar'),
]
