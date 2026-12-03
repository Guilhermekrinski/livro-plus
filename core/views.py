"""
Views do sistema Livro+.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.db.models import Q, Count, Avg
from django.utils import timezone
from django.http import HttpResponse
import csv
import io

from .models import Livro, Emprestimo, Avaliacao, Leitura
from .forms import (
    LivroForm, EmprestimoForm, SolicitarEmprestimoForm,
    AvaliacaoForm, LeituraForm, CadastroUsuarioForm, RelatorioFiltroForm,
)
from .google_books import buscar_livros


# ─── Páginas públicas ─────────────────────────────────────────────

def home(request):
    """Página inicial com destaques."""
    livros_recentes = Livro.objects.order_by('-criado_em')[:6]
    total_livros = Livro.objects.count()
    total_emprestimos = Emprestimo.objects.filter(status='ativo').count()
    context = {
        'livros_recentes': livros_recentes,
        'total_livros': total_livros,
        'total_emprestimos_ativos': total_emprestimos,
    }
    return render(request, 'core/home.html', context)


def catalogo(request):
    """Catálogo de livros com busca."""
    query = request.GET.get('q', '').strip()
    livros = Livro.objects.all()

    if query:
        livros = livros.filter(
            Q(titulo__icontains=query) |
            Q(autor__icontains=query) |
            Q(isbn__icontains=query)
        )

    context = {
        'livros': livros,
        'query': query,
    }
    return render(request, 'core/catalogo.html', context)


def livro_detalhe(request, pk):
    """Detalhes de um livro."""
    livro = get_object_or_404(Livro, pk=pk)
    avaliacoes = livro.avaliacoes.select_related('usuario').all()[:10]

    # Verificar se o usuário já avaliou
    usuario_avaliou = False
    leitura_usuario = None
    if request.user.is_authenticated:
        usuario_avaliou = livro.avaliacoes.filter(usuario=request.user).exists()
        leitura_usuario = Leitura.objects.filter(usuario=request.user, livro=livro).first()

    context = {
        'livro': livro,
        'avaliacoes': avaliacoes,
        'usuario_avaliou': usuario_avaliou,
        'leitura_usuario': leitura_usuario,
    }
    return render(request, 'core/livro_detalhe.html', context)


def cadastro_usuario(request):
    """Cadastro de novo usuário."""
    if request.method == 'POST':
        form = CadastroUsuarioForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Conta criada com sucesso! Bem-vindo ao Livro+.')
            return redirect('home')
    else:
        form = CadastroUsuarioForm()
    return render(request, 'core/cadastro.html', {'form': form})


# ─── Google Books ─────────────────────────────────────────────────

def busca_google_books(request):
    """Busca livros na Google Books API."""
    query = request.GET.get('q', '').strip()
    resultados = []
    erro_debug = ''

    if query:
        import requests as req
        try:
            resp = req.get(
                'https://www.googleapis.com/books/v1/volumes',
                params={'q': query, 'maxResults': 10},
                timeout=10,
            )
            resp.raise_for_status()
            data = resp.json()
            if 'items' in data:
                resultados = buscar_livros(query)
            else:
                erro_debug = f'API retornou sem items. Keys: {list(data.keys())}. Total: {data.get("totalItems", "N/A")}'
        except Exception as e:
            erro_debug = f'Erro na requisição: {type(e).__name__}: {str(e)}'

    context = {
        'query': query,
        'resultados': resultados,
        'erro_debug': erro_debug,
    }
    return render(request, 'core/google_books.html', context)


@staff_member_required
def importar_google_books(request):
    """Importa um livro da Google Books para o acervo."""
    if request.method == 'POST':
        titulo = request.POST.get('titulo', '')
        autor = request.POST.get('autores', '')
        isbn = request.POST.get('isbn', '')
        capa_url = request.POST.get('capa_url', '')
        descricao = request.POST.get('descricao', '')
        ano = request.POST.get('ano_publicacao', '')

        livro = Livro.objects.create(
            titulo=titulo,
            autor=autor,
            isbn=isbn,
            capa_url=capa_url,
            descricao=descricao,
            ano_publicacao=int(ano) if ano else None,
            quantidade=1,
            disponivel=1,
        )
        messages.success(request, f'Livro "{livro.titulo}" importado com sucesso!')
        return redirect('livro_detalhe', pk=livro.pk)

    return redirect('busca_google_books')


# ─── Ações do leitor ──────────────────────────────────────────────

@login_required
def solicitar_emprestimo(request, livro_id):
    """Leitor solicita empréstimo de um livro."""
    livro = get_object_or_404(Livro, pk=livro_id)

    if not livro.esta_disponivel:
        messages.error(request, 'Este livro não está disponível para empréstimo.')
        return redirect('livro_detalhe', pk=livro.pk)

    # Verificar se já tem empréstimo ativo desse livro
    emprestimo_ativo = Emprestimo.objects.filter(
        usuario=request.user, livro=livro, status='ativo'
    ).exists()
    if emprestimo_ativo:
        messages.warning(request, 'Você já possui um empréstimo ativo deste livro.')
        return redirect('livro_detalhe', pk=livro.pk)

    if request.method == 'POST':
        form = SolicitarEmprestimoForm(request.POST)
        if form.is_valid():
            emprestimo = form.save(commit=False)
            emprestimo.usuario = request.user
            emprestimo.livro = livro
            livro.disponivel -= 1
            livro.save()
            emprestimo.save()
            messages.success(request, f'Empréstimo de "{livro.titulo}" registrado!')
            return redirect('meus_emprestimos')
    else:
        from datetime import timedelta
        form = SolicitarEmprestimoForm(initial={
            'data_devolucao_prevista': timezone.now().date() + timedelta(days=14),
        })

    context = {'form': form, 'livro': livro}
    return render(request, 'core/solicitar_emprestimo.html', context)


@login_required
def meus_emprestimos(request):
    """Lista de empréstimos do usuário logado."""
    emprestimos = Emprestimo.objects.filter(
        usuario=request.user
    ).select_related('livro').order_by('-data_emprestimo')

    context = {'emprestimos': emprestimos}
    return render(request, 'core/meus_emprestimos.html', context)


@login_required
def avaliar_livro(request, livro_id):
    """Leitor avalia um livro."""
    livro = get_object_or_404(Livro, pk=livro_id)

    if Avaliacao.objects.filter(usuario=request.user, livro=livro).exists():
        messages.warning(request, 'Você já avaliou este livro.')
        return redirect('livro_detalhe', pk=livro.pk)

    if request.method == 'POST':
        form = AvaliacaoForm(request.POST)
        if form.is_valid():
            avaliacao = form.save(commit=False)
            avaliacao.usuario = request.user
            avaliacao.livro = livro
            avaliacao.save()
            messages.success(request, 'Avaliação registrada!')
            return redirect('livro_detalhe', pk=livro.pk)
    else:
        form = AvaliacaoForm()

    context = {'form': form, 'livro': livro}
    return render(request, 'core/avaliar_livro.html', context)


@login_required
def minhas_leituras(request):
    """Lista de leituras do usuário."""
    leituras = Leitura.objects.filter(
        usuario=request.user
    ).select_related('livro').order_by('-data_inicio')

    context = {'leituras': leituras}
    return render(request, 'core/minhas_leituras.html', context)


@login_required
def registrar_leitura(request, livro_id):
    """Registra ou atualiza o status de leitura."""
    livro = get_object_or_404(Livro, pk=livro_id)
    leitura, created = Leitura.objects.get_or_create(
        usuario=request.user,
        livro=livro,
        defaults={'status': 'lendo'},
    )

    if request.method == 'POST':
        form = LeituraForm(request.POST, instance=leitura)
        if form.is_valid():
            leitura = form.save(commit=False)
            if leitura.status == 'lido' and not leitura.data_fim:
                leitura.data_fim = timezone.now().date()
            leitura.save()
            messages.success(request, 'Status de leitura atualizado!')
            return redirect('livro_detalhe', pk=livro.pk)
    else:
        form = LeituraForm(instance=leitura)

    context = {'form': form, 'livro': livro, 'leitura': leitura}
    return render(request, 'core/registrar_leitura.html', context)


# ─── Administração (staff) ────────────────────────────────────────

@staff_member_required
def livro_criar(request):
    """Cadastrar novo livro."""
    if request.method == 'POST':
        form = LivroForm(request.POST)
        if form.is_valid():
            livro = form.save()
            messages.success(request, f'Livro "{livro.titulo}" cadastrado!')
            return redirect('livro_detalhe', pk=livro.pk)
    else:
        form = LivroForm()
    return render(request, 'core/livro_form.html', {'form': form, 'acao': 'Cadastrar'})


@staff_member_required
def livro_editar(request, pk):
    """Editar livro existente."""
    livro = get_object_or_404(Livro, pk=pk)
    if request.method == 'POST':
        form = LivroForm(request.POST, instance=livro)
        if form.is_valid():
            form.save()
            messages.success(request, f'Livro "{livro.titulo}" atualizado!')
            return redirect('livro_detalhe', pk=livro.pk)
    else:
        form = LivroForm(instance=livro)
    return render(request, 'core/livro_form.html', {'form': form, 'acao': 'Editar', 'livro': livro})


@staff_member_required
def livro_excluir(request, pk):
    """Excluir livro."""
    livro = get_object_or_404(Livro, pk=pk)
    if request.method == 'POST':
        titulo = livro.titulo
        livro.delete()
        messages.success(request, f'Livro "{titulo}" excluído.')
        return redirect('catalogo')
    return render(request, 'core/livro_confirmar_exclusao.html', {'livro': livro})


@staff_member_required
def registrar_emprestimo(request):
    """Admin registra empréstimo."""
    if request.method == 'POST':
        form = EmprestimoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Empréstimo registrado!')
            return redirect('lista_emprestimos')
    else:
        form = EmprestimoForm()
    return render(request, 'core/registrar_emprestimo_admin.html', {'form': form})


@staff_member_required
def registrar_devolucao(request, emprestimo_id):
    """Admin registra devolução."""
    emprestimo = get_object_or_404(Emprestimo, pk=emprestimo_id, status='ativo')
    if request.method == 'POST':
        emprestimo.devolver()
        messages.success(request, f'Devolução de "{emprestimo.livro.titulo}" registrada!')
        return redirect('lista_emprestimos')
    return render(request, 'core/confirmar_devolucao.html', {'emprestimo': emprestimo})


@staff_member_required
def lista_emprestimos(request):
    """Lista de todos os empréstimos (admin)."""
    emprestimos = Emprestimo.objects.select_related('livro', 'usuario').all()

    status_filtro = request.GET.get('status', '')
    if status_filtro:
        emprestimos = emprestimos.filter(status=status_filtro)

    context = {
        'emprestimos': emprestimos,
        'status_filtro': status_filtro,
    }
    return render(request, 'core/lista_emprestimos.html', context)


@staff_member_required
def relatorio_emprestimos(request):
    """Relatório de empréstimos com filtros e exportação."""
    form = RelatorioFiltroForm(request.GET or None)
    emprestimos = Emprestimo.objects.select_related('livro', 'usuario').all()

    if form.is_valid():
        data_inicio = form.cleaned_data.get('data_inicio')
        data_fim = form.cleaned_data.get('data_fim')
        status = form.cleaned_data.get('status')

        if data_inicio:
            emprestimos = emprestimos.filter(data_emprestimo__gte=data_inicio)
        if data_fim:
            emprestimos = emprestimos.filter(data_emprestimo__lte=data_fim)
        if status:
            emprestimos = emprestimos.filter(status=status)

    # Indicadores
    total = emprestimos.count()
    ativos = emprestimos.filter(status='ativo').count()
    devolvidos = emprestimos.filter(status='devolvido').count()

    # Livros mais emprestados
    livros_populares = (
        Livro.objects
        .annotate(total_emprestimos=Count('emprestimos'))
        .order_by('-total_emprestimos')[:5]
    )

    # Exportar CSV
    if request.GET.get('exportar') == 'csv':
        return _exportar_relatorio_csv(emprestimos)

    context = {
        'form': form,
        'emprestimos': emprestimos[:50],
        'total': total,
        'ativos': ativos,
        'devolvidos': devolvidos,
        'livros_populares': livros_populares,
    }
    return render(request, 'core/relatorio.html', context)


def _exportar_relatorio_csv(emprestimos):
    """Exporta o relatório de empréstimos como CSV."""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="relatorio_emprestimos.csv"'
    response.write('﻿')  # BOM para Excel

    writer = csv.writer(response)
    writer.writerow(['Livro', 'Usuário', 'Data Empréstimo', 'Devolução Prevista', 'Data Devolução', 'Status'])

    for e in emprestimos:
        writer.writerow([
            e.livro.titulo,
            e.usuario.get_full_name() or e.usuario.username,
            e.data_emprestimo.strftime('%d/%m/%Y'),
            e.data_devolucao_prevista.strftime('%d/%m/%Y'),
            e.data_devolucao.strftime('%d/%m/%Y') if e.data_devolucao else '—',
            e.get_status_display(),
        ])

    return response


@staff_member_required
def dashboard_admin(request):
    """Dashboard administrativo."""
    total_livros = Livro.objects.count()
    total_disponiveis = Livro.objects.filter(disponivel__gt=0).count()
    emprestimos_ativos = Emprestimo.objects.filter(status='ativo').count()
    total_usuarios = Leitura.objects.values('usuario').distinct().count()
    media_avaliacoes = Avaliacao.objects.aggregate(Avg('nota'))['nota__avg']

    livros_populares = (
        Livro.objects
        .annotate(total_emprestimos=Count('emprestimos'))
        .order_by('-total_emprestimos')[:5]
    )

    emprestimos_recentes = (
        Emprestimo.objects
        .select_related('livro', 'usuario')
        .order_by('-data_emprestimo')[:10]
    )

    context = {
        'total_livros': total_livros,
        'total_disponiveis': total_disponiveis,
        'emprestimos_ativos': emprestimos_ativos,
        'total_usuarios': total_usuarios,
        'media_avaliacoes': round(media_avaliacoes, 1) if media_avaliacoes else 0,
        'livros_populares': livros_populares,
        'emprestimos_recentes': emprestimos_recentes,
    }
    return render(request, 'core/dashboard.html', context)
