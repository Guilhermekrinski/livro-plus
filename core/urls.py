"""
URLs do app core (interface web).
"""
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Páginas públicas
    path('', views.home, name='home'),
    path('catalogo/', views.catalogo, name='catalogo'),
    path('livro/<int:pk>/', views.livro_detalhe, name='livro_detalhe'),

    # Autenticação
    path('cadastro/', views.cadastro_usuario, name='cadastro'),
    path('login/', auth_views.LoginView.as_view(template_name='core/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # Google Books
    path('google-books/', views.busca_google_books, name='busca_google_books'),
    path('google-books/importar/', views.importar_google_books, name='importar_google_books'),

    # Ações do leitor
    path('livro/<int:livro_id>/emprestar/', views.solicitar_emprestimo, name='solicitar_emprestimo'),
    path('livro/<int:livro_id>/avaliar/', views.avaliar_livro, name='avaliar_livro'),
    path('livro/<int:livro_id>/leitura/', views.registrar_leitura, name='registrar_leitura'),
    path('meus-emprestimos/', views.meus_emprestimos, name='meus_emprestimos'),
    path('minhas-leituras/', views.minhas_leituras, name='minhas_leituras'),

    # Administração — Livros
    path('livro/novo/', views.livro_criar, name='livro_criar'),
    path('livro/<int:pk>/editar/', views.livro_editar, name='livro_editar'),
    path('livro/<int:pk>/excluir/', views.livro_excluir, name='livro_excluir'),

    # Administração — Empréstimos
    path('emprestimos/', views.lista_emprestimos, name='lista_emprestimos'),
    path('emprestimos/registrar/', views.registrar_emprestimo, name='registrar_emprestimo'),
    path('emprestimos/<int:emprestimo_id>/devolver/', views.registrar_devolucao, name='registrar_devolucao'),

    # Administração — Relatórios e Dashboard
    path('relatorio/', views.relatorio_emprestimos, name='relatorio_emprestimos'),
    path('dashboard/', views.dashboard_admin, name='dashboard_admin'),
]
