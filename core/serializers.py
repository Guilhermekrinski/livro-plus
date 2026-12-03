"""
Serializers da API REST do Livro+.
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Livro, Emprestimo, Avaliacao, Leitura


class UsuarioResumoSerializer(serializers.ModelSerializer):
    """Serializer resumido do usuário (para exibição em outros objetos)."""
    nome_completo = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'nome_completo']

    def get_nome_completo(self, obj):
        return obj.get_full_name() or obj.username


class LivroSerializer(serializers.ModelSerializer):
    """Serializer completo do Livro."""
    esta_disponivel = serializers.BooleanField(read_only=True)
    media_avaliacoes = serializers.FloatField(read_only=True)

    class Meta:
        model = Livro
        fields = [
            'id', 'titulo', 'autor', 'isbn', 'capa_url', 'descricao',
            'ano_publicacao', 'quantidade', 'disponivel',
            'esta_disponivel', 'media_avaliacoes',
            'criado_em', 'atualizado_em',
        ]
        read_only_fields = ['criado_em', 'atualizado_em']


class LivroResumoSerializer(serializers.ModelSerializer):
    """Serializer resumido do Livro (para listagens)."""

    class Meta:
        model = Livro
        fields = ['id', 'titulo', 'autor', 'isbn', 'capa_url', 'ano_publicacao', 'disponivel']


class EmprestimoSerializer(serializers.ModelSerializer):
    """Serializer de Empréstimo."""
    usuario = UsuarioResumoSerializer(read_only=True)
    livro_detalhe = LivroResumoSerializer(source='livro', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Emprestimo
        fields = [
            'id', 'usuario', 'livro', 'livro_detalhe',
            'data_emprestimo', 'data_devolucao_prevista',
            'data_devolucao', 'status', 'status_display',
        ]
        read_only_fields = ['data_emprestimo', 'data_devolucao', 'status']

    def validate_livro(self, value):
        if not value.esta_disponivel:
            raise serializers.ValidationError('Este livro não está disponível para empréstimo.')
        return value

    def create(self, validated_data):
        livro = validated_data['livro']
        livro.disponivel -= 1
        livro.save()
        return super().create(validated_data)


class DevolucaoSerializer(serializers.Serializer):
    """Serializer para ação de devolução."""
    pass


class AvaliacaoSerializer(serializers.ModelSerializer):
    """Serializer de Avaliação."""
    usuario = UsuarioResumoSerializer(read_only=True)
    livro_titulo = serializers.CharField(source='livro.titulo', read_only=True)

    class Meta:
        model = Avaliacao
        fields = [
            'id', 'usuario', 'livro', 'livro_titulo',
            'nota', 'comentario', 'data_avaliacao',
        ]
        read_only_fields = ['data_avaliacao']

    def validate_nota(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError('A nota deve ser entre 1 e 5.')
        return value

    def validate(self, data):
        request = self.context.get('request')
        if request and request.user:
            livro = data.get('livro')
            if livro and Avaliacao.objects.filter(usuario=request.user, livro=livro).exists():
                raise serializers.ValidationError('Você já avaliou este livro.')
        return data


class LeituraSerializer(serializers.ModelSerializer):
    """Serializer de Leitura."""
    usuario = UsuarioResumoSerializer(read_only=True)
    livro_titulo = serializers.CharField(source='livro.titulo', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Leitura
        fields = [
            'id', 'usuario', 'livro', 'livro_titulo',
            'status', 'status_display', 'data_inicio', 'data_fim',
        ]
        read_only_fields = ['data_inicio']


class GoogleBooksSearchSerializer(serializers.Serializer):
    """Serializer para busca no Google Books."""
    q = serializers.CharField(required=True, help_text='Termo de busca (título, autor ou ISBN)')
    max_results = serializers.IntegerField(required=False, default=10, min_value=1, max_value=40)


class GoogleBooksImportSerializer(serializers.Serializer):
    """Serializer para importar livro do Google Books."""
    titulo = serializers.CharField(required=True)
    autores = serializers.CharField(required=False, default='')
    isbn = serializers.CharField(required=False, default='')
    capa_url = serializers.URLField(required=False, default='')
    descricao = serializers.CharField(required=False, default='')
    ano_publicacao = serializers.IntegerField(required=False, allow_null=True, default=None)
    quantidade = serializers.IntegerField(required=False, default=1)
