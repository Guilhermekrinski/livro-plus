"""
Configuração do Django Admin para o Livro+.
"""
from django.contrib import admin
from .models import Livro, Emprestimo, Avaliacao, Leitura


@admin.register(Livro)
class LivroAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'autor', 'isbn', 'quantidade', 'disponivel', 'ano_publicacao']
    search_fields = ['titulo', 'autor', 'isbn']
    list_filter = ['ano_publicacao']


@admin.register(Emprestimo)
class EmprestimoAdmin(admin.ModelAdmin):
    list_display = ['livro', 'usuario', 'data_emprestimo', 'data_devolucao_prevista', 'status']
    list_filter = ['status', 'data_emprestimo']
    search_fields = ['livro__titulo', 'usuario__username']


@admin.register(Avaliacao)
class AvaliacaoAdmin(admin.ModelAdmin):
    list_display = ['livro', 'usuario', 'nota', 'data_avaliacao']
    list_filter = ['nota']
    search_fields = ['livro__titulo', 'usuario__username']


@admin.register(Leitura)
class LeituraAdmin(admin.ModelAdmin):
    list_display = ['livro', 'usuario', 'status', 'data_inicio', 'data_fim']
    list_filter = ['status']
    search_fields = ['livro__titulo', 'usuario__username']
