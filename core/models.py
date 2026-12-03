"""
Modelos do sistema Livro+.
Seguem o modelo de dados definido na Fase 1 (modelo-banco.puml).
"""
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class Livro(models.Model):
    """Representa um livro no acervo da biblioteca."""
    titulo = models.CharField('Título', max_length=300)
    autor = models.CharField('Autor', max_length=200)
    isbn = models.CharField('ISBN', max_length=20, blank=True, default='')
    capa_url = models.URLField('URL da Capa', blank=True, default='')
    descricao = models.TextField('Descrição', blank=True, default='')
    ano_publicacao = models.IntegerField(
        'Ano de Publicação',
        null=True,
        blank=True,
        validators=[MinValueValidator(1000), MaxValueValidator(2100)],
    )
    quantidade = models.IntegerField(
        'Quantidade Total',
        default=1,
        validators=[MinValueValidator(0)],
    )
    disponivel = models.IntegerField(
        'Quantidade Disponível',
        default=1,
        validators=[MinValueValidator(0)],
    )
    criado_em = models.DateTimeField('Criado em', auto_now_add=True)
    atualizado_em = models.DateTimeField('Atualizado em', auto_now=True)

    class Meta:
        verbose_name = 'Livro'
        verbose_name_plural = 'Livros'
        ordering = ['titulo']

    def __str__(self):
        return f'{self.titulo} — {self.autor}'

    @property
    def esta_disponivel(self):
        return self.disponivel > 0

    @property
    def media_avaliacoes(self):
        avaliacoes = self.avaliacoes.all()
        if avaliacoes.exists():
            return round(avaliacoes.aggregate(models.Avg('nota'))['nota__avg'], 1)
        return None


class Emprestimo(models.Model):
    """Registra empréstimos de livros."""
    STATUS_CHOICES = [
        ('ativo', 'Ativo'),
        ('devolvido', 'Devolvido'),
        ('atrasado', 'Atrasado'),
    ]

    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='emprestimos',
        verbose_name='Usuário',
    )
    livro = models.ForeignKey(
        Livro,
        on_delete=models.CASCADE,
        related_name='emprestimos',
        verbose_name='Livro',
    )
    data_emprestimo = models.DateField('Data do Empréstimo', auto_now_add=True)
    data_devolucao_prevista = models.DateField('Devolução Prevista')
    data_devolucao = models.DateField('Data da Devolução', null=True, blank=True)
    status = models.CharField(
        'Status',
        max_length=20,
        choices=STATUS_CHOICES,
        default='ativo',
    )

    class Meta:
        verbose_name = 'Empréstimo'
        verbose_name_plural = 'Empréstimos'
        ordering = ['-data_emprestimo']

    def __str__(self):
        return f'{self.livro.titulo} → {self.usuario.get_full_name() or self.usuario.username}'

    def devolver(self):
        """Registra a devolução do livro."""
        from django.utils import timezone
        self.data_devolucao = timezone.now().date()
        self.status = 'devolvido'
        self.livro.disponivel += 1
        self.livro.save()
        self.save()


class Avaliacao(models.Model):
    """Avaliação de um livro por um leitor."""
    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='avaliacoes',
        verbose_name='Usuário',
    )
    livro = models.ForeignKey(
        Livro,
        on_delete=models.CASCADE,
        related_name='avaliacoes',
        verbose_name='Livro',
    )
    nota = models.IntegerField(
        'Nota',
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    comentario = models.TextField('Comentário', blank=True, default='')
    data_avaliacao = models.DateTimeField('Data da Avaliação', auto_now_add=True)

    class Meta:
        verbose_name = 'Avaliação'
        verbose_name_plural = 'Avaliações'
        ordering = ['-data_avaliacao']
        unique_together = ['usuario', 'livro']

    def __str__(self):
        return f'{self.livro.titulo} — {self.nota}/5 por {self.usuario.username}'


class Leitura(models.Model):
    """Acompanhamento de leitura de um livro."""
    STATUS_CHOICES = [
        ('lendo', 'Lendo'),
        ('lido', 'Lido'),
        ('abandonado', 'Abandonado'),
    ]

    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='leituras',
        verbose_name='Usuário',
    )
    livro = models.ForeignKey(
        Livro,
        on_delete=models.CASCADE,
        related_name='leituras',
        verbose_name='Livro',
    )
    status = models.CharField(
        'Status',
        max_length=20,
        choices=STATUS_CHOICES,
        default='lendo',
    )
    data_inicio = models.DateField('Data de Início', auto_now_add=True)
    data_fim = models.DateField('Data de Conclusão', null=True, blank=True)

    class Meta:
        verbose_name = 'Leitura'
        verbose_name_plural = 'Leituras'
        ordering = ['-data_inicio']
        unique_together = ['usuario', 'livro']

    def __str__(self):
        return f'{self.usuario.username} — {self.livro.titulo} ({self.get_status_display()})'
