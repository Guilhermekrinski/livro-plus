# Deploy no Railway — Livro+

## Pré-requisitos

- Conta no [Railway](https://railway.app/)
- Repositório no GitHub com o código do projeto
- Conta no Google Cloud (para a API Key do Google Books — opcional)

## Passo a Passo

### 1. Criar projeto no Railway

1. Acesse [railway.app](https://railway.app/) e faça login
2. Clique em **New Project**
3. Selecione **Deploy from GitHub repo**
4. Autorize o Railway a acessar seu repositório
5. Selecione o repositório `livro-plus`

### 2. Adicionar banco de dados PostgreSQL

1. No dashboard do projeto, clique em **+ New**
2. Selecione **Database → PostgreSQL**
3. O Railway criará o banco e disponibilizará a variável `DATABASE_URL` automaticamente

### 3. Configurar variáveis de ambiente

No painel do serviço web, vá em **Variables** e adicione:

| Variável | Valor | Obrigatória |
|----------|-------|-------------|
| `SECRET_KEY` | Gere com: `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"` | ✅ Sim |
| `DEBUG` | `False` | ✅ Sim |
| `ALLOWED_HOSTS` | `*.railway.app,seudominio.com` | ✅ Sim |
| `DATABASE_URL` | (preenchida automaticamente pelo PostgreSQL) | ✅ Automática |
| `GOOGLE_BOOKS_API_KEY` | Sua chave da Google Books API | ❌ Opcional |
| `CSRF_TRUSTED_ORIGINS` | `https://*.railway.app,https://seudominio.com` | ✅ Sim |

### 4. Deploy

O Railway faz deploy automaticamente ao detectar push no branch `main`. O `railway.toml` na raiz do projeto configura:

- **Build:** Nixpacks (detecta Python automaticamente)
- **Start:** Roda `migrate`, `collectstatic` e inicia o Gunicorn

### 5. Criar superusuário

Após o deploy, abra o terminal do Railway:

1. No dashboard, clique no serviço web
2. Vá na aba **Settings → Run Command** ou use o **Railway CLI**:

```bash
railway run python manage.py createsuperuser
```

Ou via CLI local:
```bash
npm install -g @railway/cli
railway login
railway link
railway run python manage.py createsuperuser
```

### 6. Verificar HTTPS

O Railway fornece HTTPS automaticamente para todos os deployments em `*.railway.app`. Verifique:

- ✅ Acesse `https://seu-projeto.railway.app`
- ✅ O cadeado aparece no navegador
- ✅ Redirecionamento HTTP → HTTPS funciona (configurado no `settings.py` com `SECURE_SSL_REDIRECT`)

### 7. Domínio customizado (opcional)

1. No Railway, vá em **Settings → Domains**
2. Clique em **Custom Domain**
3. Adicione seu domínio (ex: `livroplus.seudominio.com`)
4. Configure o DNS do seu domínio com o CNAME fornecido
5. Atualize `ALLOWED_HOSTS` e `CSRF_TRUSTED_ORIGINS` com o novo domínio

## Checklist de Produção

- [ ] `SECRET_KEY` única e secreta configurada
- [ ] `DEBUG = False`
- [ ] `ALLOWED_HOSTS` configurado
- [ ] `CSRF_TRUSTED_ORIGINS` configurado
- [ ] PostgreSQL conectado
- [ ] `collectstatic` executado (automático pelo `railway.toml`)
- [ ] Superusuário criado
- [ ] HTTPS funcionando
- [ ] Testou login/cadastro
- [ ] Testou CRUD de livros
- [ ] Testou empréstimos
- [ ] API Swagger acessível em `/api/docs/`
- [ ] Google Books buscando (se API Key configurada)

## Estrutura de Custos

O Railway oferece um **trial gratuito** com $5 de crédito. Para projetos acadêmicos:

- **Hobby Plan:** $5/mês (suficiente para o projeto)
- Inclui: 8 GB RAM, 8 vCPU, 100 GB de disco
- PostgreSQL incluso no preço

## Troubleshooting

### Erro 500 após deploy
- Verifique os logs: Railway Dashboard → Serviço → **Deployments → View Logs**
- Certifique-se de que `DATABASE_URL` está configurada
- Certifique-se de que `ALLOWED_HOSTS` inclui o domínio do Railway

### Static files não carregam
- Verifique se `collectstatic` rodou no deploy (ver logs)
- O `WhiteNoise` serve os arquivos estáticos em produção

### Erro CSRF
- Adicione o domínio em `CSRF_TRUSTED_ORIGINS` com `https://`

### Migrations não rodam
- O `railway.toml` já executa `migrate` antes de iniciar o server
- Se precisar rodar manualmente: `railway run python manage.py migrate`

## Obter Google Books API Key (Opcional)

1. Acesse [Google Cloud Console](https://console.cloud.google.com/)
2. Crie um novo projeto
3. Ative a **Books API** em "APIs & Services → Library"
4. Crie uma **API Key** em "Credentials"
5. Adicione a key na variável `GOOGLE_BOOKS_API_KEY` no Railway

> **Nota:** A busca no Google Books funciona sem API Key, mas com limites de requisição mais baixos.
