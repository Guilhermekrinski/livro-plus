"""
Views da API REST do Livro+.
"""
from rest_framework import viewsets, status, permissions, filters
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter

from .models import Livro, Emprestimo, Avaliacao, Leitura
from .serializers import (
    LivroSerializer, EmprestimoSerializer, DevolucaoSerializer,
    AvaliacaoSerializer, LeituraSerializer,
    GoogleBooksSearchSerializer, GoogleBooksImportSerializer,
)
from .google_books import buscar_livros, buscar_livro_por_isbn


class IsAdminOrReadOnly(permissions.BasePermission):
    """Apenas admins podem criar/editar/excluir."""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_staff


@extend_schema_view(
    list=extend_schema(summary='Listar livros', tags=['Livros']),
    retrieve=extend_schema(summary='Detalhes de um livro', tags=['Livros']),
    create=extend_schema(summary='Cadastrar livro (admin)', tags=['Livros']),
    update=extend_schema(summary='Atualizar livro (admin)', tags=['Livros']),
    partial_update=extend_schema(summary='Atualizar parcialmente (admin)', tags=['Livros']),
    destroy=extend_schema(summary='Excluir livro (admin)', tags=['Livros']),
)
class LivroViewSet(viewsets.ModelViewSet):
    """
    API de Livros.

    list: Lista todos os livros do acervo.
    retrieve: Retorna detalhes de um livro específico.
    create: Cadastra novo livro (apenas admin).
    update/partial_update: Atualiza um livro (apenas admin).
    destroy: Exclui um livro (apenas admin).
    """
    queryset = Livro.objects.all().order_by('-criado_em')
    serializer_class = LivroSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['titulo', 'autor', 'isbn']
    filterset_fields = ['ano_publicacao']
    ordering_fields = ['titulo', 'criado_em', 'ano_publicacao']


@extend_schema_view(
    list=extend_schema(summary='Listar empréstimos', tags=['Empréstimos']),
    retrieve=extend_schema(summary='Detalhes de um empréstimo', tags=['Empréstimos']),
    create=extend_schema(summary='Registrar empréstimo', tags=['Empréstimos']),
)
class EmprestimoViewSet(viewsets.ModelViewSet):
    """
    API de Empréstimos.

    Usuários comuns veem apenas seus próprios empréstimos.
    Admins veem todos.
    """
    serializer_class = EmprestimoSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status']
    http_method_names = ['get', 'post', 'head', 'options']

    def get_queryset(self):
        if self.request.user.is_staff:
            return Emprestimo.objects.select_related('livro', 'usuario').all()
        return Emprestimo.objects.select_related('livro', 'usuario').filter(
            usuario=self.request.user
        )

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)

    @extend_schema(
        summary='Registrar devolução',
        tags=['Empréstimos'],
        request=DevolucaoSerializer,
        responses={200: EmprestimoSerializer},
    )
    @action(detail=True, methods=['post'])
    def devolver(self, request, pk=None):
        """Registra a devolução de um empréstimo."""
        emprestimo = self.get_object()
        if emprestimo.status != 'ativo':
            return Response(
                {'erro': 'Este empréstimo já foi devolvido.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        emprestimo.devolver()
        serializer = self.get_serializer(emprestimo)
        return Response(serializer.data)


@extend_schema_view(
    list=extend_schema(summary='Listar avaliações', tags=['Avaliações']),
    retrieve=extend_schema(summary='Detalhes de uma avaliação', tags=['Avaliações']),
    create=extend_schema(summary='Criar avaliação', tags=['Avaliações']),
)
class AvaliacaoViewSet(viewsets.ModelViewSet):
    """
    API de Avaliações.

    Cada usuário pode avaliar um livro apenas uma vez.
    """
    queryset = Avaliacao.objects.select_related('livro', 'usuario').all()
    serializer_class = AvaliacaoSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['livro', 'nota']
    http_method_names = ['get', 'post', 'head', 'options']

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)


@extend_schema_view(
    list=extend_schema(summary='Listar leituras', tags=['Leituras']),
    retrieve=extend_schema(summary='Detalhes de uma leitura', tags=['Leituras']),
    create=extend_schema(summary='Registrar leitura', tags=['Leituras']),
    update=extend_schema(summary='Atualizar leitura', tags=['Leituras']),
    partial_update=extend_schema(summary='Atualizar parcialmente', tags=['Leituras']),
)
class LeituraViewSet(viewsets.ModelViewSet):
    """
    API de Leituras.

    Permite ao usuário registrar e atualizar seu progresso de leitura.
    """
    serializer_class = LeituraSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'livro']
    http_method_names = ['get', 'post', 'put', 'patch', 'head', 'options']

    def get_queryset(self):
        return Leitura.objects.select_related('livro', 'usuario').filter(
            usuario=self.request.user
        )

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)


# ─── Google Books API ─────────────────────────────────────────────

@extend_schema(
    summary='Buscar livros no Google Books',
    tags=['Google Books'],
    parameters=[
        OpenApiParameter(name='q', description='Termo de busca', required=True),
        OpenApiParameter(name='max_results', description='Máximo de resultados (1-40)', required=False, type=int),
    ],
    responses={200: dict},
)
@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def api_google_books_busca(request):
    """Busca livros na API do Google Books."""
    serializer = GoogleBooksSearchSerializer(data=request.query_params)
    serializer.is_valid(raise_exception=True)

    query = serializer.validated_data['q']
    max_results = serializer.validated_data.get('max_results', 10)

    resultados = buscar_livros(query, max_results=max_results)
    return Response({
        'query': query,
        'total': len(resultados),
        'resultados': resultados,
    })


@extend_schema(
    summary='Importar livro do Google Books para o acervo',
    tags=['Google Books'],
    request=GoogleBooksImportSerializer,
    responses={201: LivroSerializer},
)
@api_view(['POST'])
@permission_classes([permissions.IsAdminUser])
def api_google_books_importar(request):
    """Importa um livro do Google Books para o acervo (apenas admin)."""
    serializer = GoogleBooksImportSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    data = serializer.validated_data
    livro = Livro.objects.create(
        titulo=data['titulo'],
        autor=data.get('autores', ''),
        isbn=data.get('isbn', ''),
        capa_url=data.get('capa_url', ''),
        descricao=data.get('descricao', ''),
        ano_publicacao=data.get('ano_publicacao'),
        quantidade=data.get('quantidade', 1),
        disponivel=data.get('quantidade', 1),
    )

    return Response(
        LivroSerializer(livro).data,
        status=status.HTTP_201_CREATED,
    )
