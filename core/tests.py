"""
Testes automatizados do Livro+.
"""
from datetime import timedelta
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework import status

from .models import Livro, Emprestimo, Avaliacao, Leitura


# ─── Testes de Models ─────────────────────────────────────────────

class LivroModelTest(TestCase):
    def setUp(self):
        self.livro = Livro.objects.create(
            titulo='Dom Casmurro',
            autor='Machado de Assis',
            isbn='9788525406552',
            quantidade=3,
            disponivel=2,
        )

    def test_str(self):
        self.assertEqual(str(self.livro), 'Dom Casmurro - Machado de Assis')

    def test_esta_disponivel_true(self):
        self.assertTrue(self.livro.esta_disponivel)

    def test_esta_disponivel_false(self):
        self.livro.disponivel = 0
        self.livro.save()
        self.assertFalse(self.livro.esta_disponivel)

    def test_media_avaliacoes_sem_avaliacoes(self):
        self.assertEqual(self.livro.media_avaliacoes, 0)

    def test_media_avaliacoes_com_avaliacoes(self):
        user1 = User.objects.create_user('user1', password='pass1234')
        user2 = User.objects.create_user('user2', password='pass1234')
        Avaliacao.objects.create(usuario=user1, livro=self.livro, nota=4)
        Avaliacao.objects.create(usuario=user2, livro=self.livro, nota=5)
        self.assertEqual(self.livro.media_avaliacoes, 4.5)


class EmprestimoModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('leitor', password='pass1234')
        self.livro = Livro.objects.create(
            titulo='O Cortiço',
            autor='Aluísio Azevedo',
            quantidade=2,
            disponivel=1,
        )
        self.emprestimo = Emprestimo.objects.create(
            usuario=self.user,
            livro=self.livro,
            data_devolucao_prevista=timezone.now().date() + timedelta(days=14),
        )

    def test_str(self):
        self.assertIn('O Cortiço', str(self.emprestimo))

    def test_devolver(self):
        self.emprestimo.devolver()
        self.emprestimo.refresh_from_db()
        self.livro.refresh_from_db()
        self.assertEqual(self.emprestimo.status, 'devolvido')
        self.assertIsNotNone(self.emprestimo.data_devolucao)
        self.assertEqual(self.livro.disponivel, 2)  # voltou ao original


class AvaliacaoModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('avaliador', password='pass1234')
        self.livro = Livro.objects.create(
            titulo='Memórias Póstumas',
            autor='Machado de Assis',
            quantidade=1,
            disponivel=1,
        )

    def test_avaliacao_unica_por_usuario_livro(self):
        Avaliacao.objects.create(usuario=self.user, livro=self.livro, nota=5)
        with self.assertRaises(Exception):
            Avaliacao.objects.create(usuario=self.user, livro=self.livro, nota=3)


# ─── Testes de Views (Web) ────────────────────────────────────────

class ViewsWebTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_user(
            'admin', password='admin1234', is_staff=True,
        )
        self.user = User.objects.create_user('leitor', password='leitor1234')
        self.livro = Livro.objects.create(
            titulo='Vidas Secas',
            autor='Graciliano Ramos',
            quantidade=5,
            disponivel=5,
        )

    def test_home_status_200(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Livro+')

    def test_catalogo_status_200(self):
        response = self.client.get(reverse('catalogo'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Vidas Secas')

    def test_catalogo_busca(self):
        response = self.client.get(reverse('catalogo'), {'q': 'Graciliano'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Vidas Secas')

    def test_catalogo_busca_sem_resultado(self):
        response = self.client.get(reverse('catalogo'), {'q': 'XYZ123'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Nenhum livro encontrado')

    def test_livro_detalhe(self):
        response = self.client.get(reverse('livro_detalhe', args=[self.livro.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Vidas Secas')

    def test_cadastro_usuario(self):
        response = self.client.post(reverse('cadastro'), {
            'username': 'novo_user',
            'first_name': 'Novo',
            'last_name': 'Usuário',
            'email': 'novo@email.com',
            'password1': 'SenhaForte123!',
            'password2': 'SenhaForte123!',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='novo_user').exists())

    def test_livro_criar_requer_staff(self):
        self.client.login(username='leitor', password='leitor1234')
        response = self.client.get(reverse('livro_criar'))
        self.assertEqual(response.status_code, 302)  # redirect

    def test_livro_criar_admin(self):
        self.client.login(username='admin', password='admin1234')
        response = self.client.post(reverse('livro_criar'), {
            'titulo': 'Novo Livro',
            'autor': 'Autor Teste',
            'quantidade': 3,
            'disponivel': 3,
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Livro.objects.filter(titulo='Novo Livro').exists())

    def test_solicitar_emprestimo(self):
        self.client.login(username='leitor', password='leitor1234')
        response = self.client.post(
            reverse('solicitar_emprestimo', args=[self.livro.pk]),
            {'data_devolucao_prevista': (timezone.now().date() + timedelta(days=14)).isoformat()},
        )
        self.assertEqual(response.status_code, 302)
        self.livro.refresh_from_db()
        self.assertEqual(self.livro.disponivel, 4)

    def test_solicitar_emprestimo_requer_login(self):
        response = self.client.get(reverse('solicitar_emprestimo', args=[self.livro.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertIn('login', response.url)


# ─── Testes de API REST ───────────────────────────────────────────

class APILivroTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_user(
            'admin', password='admin1234', is_staff=True,
        )
        self.user = User.objects.create_user('leitor', password='leitor1234')
        self.livro = Livro.objects.create(
            titulo='Grande Sertão',
            autor='Guimarães Rosa',
            isbn='9788520923111',
            quantidade=2,
            disponivel=2,
        )

    def test_listar_livros_sem_autenticacao(self):
        response = self.client.get('/api/livros/')
        self.assertEqual(response.status_code, 200)

    def test_criar_livro_sem_autenticacao(self):
        response = self.client.post('/api/livros/', {
            'titulo': 'Teste',
            'autor': 'Autor',
            'quantidade': 1,
            'disponivel': 1,
        })
        self.assertEqual(response.status_code, 403)

    def test_criar_livro_como_admin(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post('/api/livros/', {
            'titulo': 'Capitães da Areia',
            'autor': 'Jorge Amado',
            'quantidade': 4,
            'disponivel': 4,
        })
        self.assertEqual(response.status_code, 201)
        self.assertTrue(Livro.objects.filter(titulo='Capitães da Areia').exists())

    def test_buscar_livros(self):
        response = self.client.get('/api/livros/', {'search': 'Guimarães'})
        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(len(response.data['results']), 1)

    def test_detalhe_livro(self):
        response = self.client.get(f'/api/livros/{self.livro.pk}/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['titulo'], 'Grande Sertão')


class APIEmprestimoTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user('leitor', password='leitor1234')
        self.livro = Livro.objects.create(
            titulo='Iracema',
            autor='José de Alencar',
            quantidade=2,
            disponivel=2,
        )

    def test_criar_emprestimo_autenticado(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/api/emprestimos/', {
            'livro': self.livro.pk,
            'data_devolucao_prevista': (timezone.now().date() + timedelta(days=14)).isoformat(),
        })
        self.assertEqual(response.status_code, 201)
        self.livro.refresh_from_db()
        self.assertEqual(self.livro.disponivel, 1)

    def test_criar_emprestimo_sem_autenticacao(self):
        response = self.client.post('/api/emprestimos/', {
            'livro': self.livro.pk,
            'data_devolucao_prevista': (timezone.now().date() + timedelta(days=14)).isoformat(),
        })
        self.assertEqual(response.status_code, 403)

    def test_devolver_emprestimo(self):
        self.client.force_authenticate(user=self.user)
        emprestimo = Emprestimo.objects.create(
            usuario=self.user,
            livro=self.livro,
            data_devolucao_prevista=timezone.now().date() + timedelta(days=14),
        )
        response = self.client.post(f'/api/emprestimos/{emprestimo.pk}/devolver/')
        self.assertEqual(response.status_code, 200)
        emprestimo.refresh_from_db()
        self.assertEqual(emprestimo.status, 'devolvido')


class APIAvaliacaoTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user('avaliador', password='pass1234')
        self.livro = Livro.objects.create(
            titulo='A Moreninha',
            autor='Joaquim Manuel de Macedo',
            quantidade=1,
            disponivel=1,
        )

    def test_criar_avaliacao(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/api/avaliacoes/', {
            'livro': self.livro.pk,
            'nota': 5,
            'comentario': 'Excelente leitura!',
        })
        self.assertEqual(response.status_code, 201)

    def test_listar_avaliacoes_publica(self):
        response = self.client.get('/api/avaliacoes/')
        self.assertEqual(response.status_code, 200)
