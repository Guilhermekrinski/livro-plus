# 📚 Livro+

**Sistema de Gerenciamento de Biblioteca** desenvolvido como projeto acadêmico para a disciplina de Desenvolvimento Web do curso de Análise e Desenvolvimento de Sistemas (ADS) no CEUB — Centro Universitário de Brasília.

**Professor:** Felippe Pires Ferreira


URL da aplicação: https://livro-plus-production.up.railway.app

URL da documentação da API: https://livro-plus-production.up.railway.app/api/docs/


## 👥 Equipe

| Nome | Função |
|------|--------|
| Guilherme Krinski | Apoio e Suporte |
| Pedro Saldanha | Desenvolvedor Principal |

## 🛠️ Tecnologias

| Tecnologia | Versão | Uso |
|-----------|--------|-----|
| Python | 3.12 | Linguagem principal |
| Django | 5.1.4 | Framework web |
| Django REST Framework | 3.15.2 | API REST |
| drf-spectacular | 0.28.0 | Documentação Swagger/OpenAPI |
| PostgreSQL | 16+ | Banco de dados (produção) |
| SQLite | — | Banco de dados (desenvolvimento) |
| Bootstrap | 5.3 | Interface visual |
| WhiteNoise | 6.8 | Arquivos estáticos |
| Gunicorn | 23.0 | Servidor WSGI |
| Railway | — | Hospedagem com HTTPS |

## 📋 Funcionalidades

### Usuário (Leitor)
- ✅ Cadastro e login
- ✅ Visualizar catálogo de livros com busca
- ✅ Ver detalhes de um livro (descrição, avaliações, disponibilidade)
- ✅ Solicitar empréstimo
- ✅ Acompanhar empréstimos
- ✅ Avaliar livros (nota 1-5 + comentário)
- ✅ Registrar e atualizar status de leitura (lendo/lido/abandonado)
- ✅ Buscar livros na Google Books API

### Administrador (Bibliotecário)
- ✅ Dashboard com indicadores
- ✅ CRUD completo de livros
- ✅ Registrar e gerenciar empréstimos
- ✅ Registrar devoluções
- ✅ Relatório de empréstimos com filtros
- ✅ Exportar relatório como CSV
- ✅ Importar livros do Google Books para o acervo
- ✅ Painel Django Admin

### API REST
- ✅ CRUD de Livros (`/api/livros/`)
- ✅ Empréstimos com devolução (`/api/emprestimos/`)
- ✅ Avaliações (`/api/avaliacoes/`)
- ✅ Leituras (`/api/leituras/`)
- ✅ Busca Google Books (`/api/google-books/busca/`)
- ✅ Importação Google Books (`/api/google-books/importar/`)
- ✅ Documentação Swagger UI (`/api/docs/`)
- ✅ Documentação ReDoc (`/api/redoc/`)

### Integração Externa
- ✅ Google Books API — busca por título, autor ou ISBN
- ✅ Importação direta para o acervo

## 🚀 Como Executar (Desenvolvimento)

### 1. Clonar o repositório

```bash
git clone https://github.com/Guilhermekrinski/livro-plus.git
cd livro-plus
```

### 2. Criar e ativar ambiente virtual

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou: venv\Scripts\activate  # Windows
```

### 3. Instalar dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar variáveis de ambiente

```bash
cp .env.example .env
# Edite o .env com suas configurações
```

### 5. Executar migrations e criar superusuário

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 6. Iniciar servidor

```bash
python manage.py runserver
```

Acesse: [http://localhost:8000](http://localhost:8000)

## 🧪 Testes

```bash
python manage.py test
```

Os testes cobrem:
- Models (Livro, Emprestimo, Avaliacao)
- Views web (home, catálogo, cadastro, CRUD, empréstimos)
- API REST (listagem, criação, permissões, devolução)

## 📡 API REST

### Endpoints

| Método | Endpoint | Descrição | Autenticação |
|--------|----------|-----------|-------------|
| GET | `/api/livros/` | Listar livros | Não |
| POST | `/api/livros/` | Cadastrar livro | Admin |
| GET | `/api/livros/{id}/` | Detalhes do livro | Não |
| PUT/PATCH | `/api/livros/{id}/` | Atualizar livro | Admin |
| DELETE | `/api/livros/{id}/` | Excluir livro | Admin |
| GET | `/api/emprestimos/` | Listar empréstimos | Sim |
| POST | `/api/emprestimos/` | Criar empréstimo | Sim |
| POST | `/api/emprestimos/{id}/devolver/` | Devolver livro | Sim |
| GET | `/api/avaliacoes/` | Listar avaliações | Não |
| POST | `/api/avaliacoes/` | Criar avaliação | Sim |
| GET | `/api/leituras/` | Listar leituras | Sim |
| POST | `/api/leituras/` | Registrar leitura | Sim |
| GET | `/api/google-books/busca/?q=termo` | Buscar Google Books | Não |
| POST | `/api/google-books/importar/` | Importar livro | Admin |

### Documentação Interativa

- **Swagger UI:** `/api/docs/`
- **ReDoc:** `/api/redoc/`
- **Schema OpenAPI:** `/api/schema/`

## 🌐 Deploy (Railway)

Consulte o guia completo em [`docs/deploy-railway.md`](docs/deploy-railway.md).

Resumo rápido:
1. Crie um projeto no Railway conectado ao GitHub
2. Adicione um PostgreSQL
3. Configure as variáveis de ambiente
4. O deploy é automático a cada push

O Railway fornece **HTTPS automático** em todos os deployments.

## 🔒 Segurança

### SAST (Static Application Security Testing)
- Ferramenta: **Bandit**
- Relatório: [`docs/seguranca/sast-bandit.md`](docs/seguranca/sast-bandit.md)
- Resultado: 0 vulnerabilidades de alta/média severidade

### DAST (Dynamic Application Security Testing)
- Ferramenta: **OWASP ZAP**
- Relatório: [`docs/seguranca/dast-owasp-zap.md`](docs/seguranca/dast-owasp-zap.md)
- Resultado: 0 vulnerabilidades de alta severidade

### Medidas implementadas:
- Variáveis de ambiente para secrets
- CSRF Protection em todos os formulários
- ORM Django (prevenção SQL Injection)
- Auto-escaping (prevenção XSS)
- HTTPS forçado em produção
- HSTS habilitado
- Cookies seguros
- Validação de senha robusta
- Permissões granulares na API

## 📁 Estrutura do Projeto

```
livro-plus/
├── core/                     # App principal
│   ├── templates/core/       # Templates HTML
│   ├── models.py             # Models (Livro, Emprestimo, Avaliacao, Leitura)
│   ├── views.py              # Views web
│   ├── forms.py              # Formulários
│   ├── api_views.py          # Views da API REST
│   ├── api_urls.py           # URLs da API
│   ├── serializers.py        # Serializers DRF
│   ├── google_books.py       # Integração Google Books API
│   ├── admin.py              # Admin Django
│   ├── urls.py               # URLs web
│   └── tests.py              # Testes automatizados
├── livroplus/                # Configuração Django
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── docs/                     # Documentação
│   ├── seguranca/
│   │   ├── sast-bandit.md
│   │   └── dast-owasp-zap.md
│   ├── deploy-railway.md
│   ├── api/                  # Contrato API (Fase 1)
│   ├── modelagem/            # Diagramas (Fase 1)
│   └── ...
├── static/                   # Arquivos estáticos
├── manage.py
├── requirements.txt
├── Procfile
├── railway.toml
├── runtime.txt
└── .env.example
```

## 📚 Documentação Fase 1

- [Documento de Visão](docs/documento-de-visao.md)
- [Contrato API](docs/api/contrato-api.md)
- [Integração Google Books](docs/api/integracao-google-books.md)
- [Modelo de Banco](docs/modelagem/modelo-banco.puml)
- [Arquitetura](docs/modelagem/arquitetura.puml)
- [Casos de Uso](docs/casos-de-uso.puml)

## 📝 Licença

Projeto acadêmico — CEUB 2026
