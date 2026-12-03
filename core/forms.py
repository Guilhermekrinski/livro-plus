"""
Formulários do sistema Livro+.
"""
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Livro, Emprestimo, Avaliacao, Leitura


class LivroForm(forms.ModelForm):
    """Formulário para cadastro e edição de livros."""

    class Meta:
        model = Livro
        fields = [
            'titulo', 'autor', 'isbn', 'capa_url',
            'descricao', 'ano_publicacao', 'quantidade', 'disponivel',
        ]
        widgets = {
            'titulo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Título do livro'}),
            'autor': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nome do autor'}),
            'isbn': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ISBN (opcional)'}),
            'capa_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'URL da imagem da capa'}),
            'descricao': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Descrição do livro'}),
            'ano_publicacao': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Ano'}),
            'quantidade': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'disponivel': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
        }


class EmprestimoForm(forms.ModelForm):
    """Formulário para registro de empréstimos."""

    class Meta:
        model = Emprestimo
        fields = ['livro', 'usuario', 'data_devolucao_prevista']
        widgets = {
            'livro': forms.Select(attrs={'class': 'form-control'}),
            'usuario': forms.Select(attrs={'class': 'form-control'}),
            'data_devolucao_prevista': forms.DateInput(
                attrs={'class': 'form-control', 'type': 'date'},
                format='%Y-%m-%d',
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['livro'].queryset = Livro.objects.filter(disponivel__gt=0)
        self.fields['usuario'].queryset = User.objects.filter(is_active=True)

    def clean(self):
        cleaned_data = super().clean()
        livro = cleaned_data.get('livro')
        if livro and not livro.esta_disponivel:
            raise forms.ValidationError('Este livro não está disponível para empréstimo.')
        return cleaned_data

    def save(self, commit=True):
        emprestimo = super().save(commit=False)
        if commit:
            emprestimo.livro.disponivel -= 1
            emprestimo.livro.save()
            emprestimo.save()
        return emprestimo


class SolicitarEmprestimoForm(forms.ModelForm):
    """Formulário simplificado para o leitor solicitar empréstimo."""

    class Meta:
        model = Emprestimo
        fields = ['data_devolucao_prevista']
        widgets = {
            'data_devolucao_prevista': forms.DateInput(
                attrs={'class': 'form-control', 'type': 'date'},
                format='%Y-%m-%d',
            ),
        }


class AvaliacaoForm(forms.ModelForm):
    """Formulário para avaliação de livros."""

    class Meta:
        model = Avaliacao
        fields = ['nota', 'comentario']
        widgets = {
            'nota': forms.Select(
                choices=[(i, f'{i} estrela{"s" if i > 1 else ""}') for i in range(1, 6)],
                attrs={'class': 'form-control'},
            ),
            'comentario': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Escreva sua avaliação (opcional)',
            }),
        }


class LeituraForm(forms.ModelForm):
    """Formulário para registro de leitura."""

    class Meta:
        model = Leitura
        fields = ['status']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
        }


class CadastroUsuarioForm(UserCreationForm):
    """Formulário de cadastro de novo usuário."""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'E-mail'}),
    )
    first_name = forms.CharField(
        max_length=150,
        required=True,
        label='Nome',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nome'}),
    )
    last_name = forms.CharField(
        max_length=150,
        required=True,
        label='Sobrenome',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Sobrenome'}),
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Usuário'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Senha'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirmar senha'})


class RelatorioFiltroForm(forms.Form):
    """Formulário de filtros para o relatório de empréstimos."""
    data_inicio = forms.DateField(
        required=False,
        label='De',
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )
    data_fim = forms.DateField(
        required=False,
        label='Até',
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )
    status = forms.ChoiceField(
        required=False,
        label='Status',
        choices=[('', 'Todos')] + Emprestimo.STATUS_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
