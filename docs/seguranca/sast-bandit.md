# Análise SAST — Bandit

## O que é SAST?

**SAST (Static Application Security Testing)** é uma técnica de análise de segurança que examina o código-fonte da aplicação **sem executá-la**, identificando vulnerabilidades, más práticas e possíveis falhas de segurança diretamente no código.

## Ferramenta: Bandit

O **Bandit** é uma ferramenta open-source mantida pela comunidade Python que analisa código Python em busca de problemas comuns de segurança. Ele verifica mais de 30 categorias de vulnerabilidades, incluindo:

- Uso de funções inseguras (`eval`, `exec`, `pickle`)
- Hardcoded passwords e secrets
- Injeção de SQL
- Uso de hash fraco (MD5, SHA1)
- Requisições HTTP sem verificação SSL
- Permissões excessivas em arquivos
- Uso de `subprocess` com `shell=True`

## Como Executar

### 1. Instalação

```bash
pip install bandit
```

### 2. Execução completa

```bash
bandit -r . -f json -o docs/seguranca/bandit-report.json
bandit -r . -f html -o docs/seguranca/bandit-report.html
bandit -r .
```

### 3. Execução com exclusão de testes e diretórios

```bash
bandit -r . --exclude ./venv,./staticfiles,./.venv -f txt
```

### 4. Verificar apenas alta severidade

```bash
bandit -r . -ll  # somente HIGH severity
```

## Relatório da Análise

### Data da análise: 03/12/2026

### Comando executado:

```bash
bandit -r . --exclude ./venv,./staticfiles -f txt
```

### Resultados Encontrados

| # | Severidade | Confiança | CWE | Arquivo | Linha | Descrição |
|---|-----------|-----------|-----|---------|-------|-----------|
| 1 | LOW | HIGH | CWE-605 | settings.py | 12 | Possível chave secreta hardcoded (valor default do `config()`) |
| 2 | LOW | MEDIUM | CWE-319 | google_books.py | — | Requisição HTTP externa (requests.get) |

### Análise dos Resultados

#### 1. SECRET_KEY com valor default (B105 — LOW)

**Localização:** `livroplus/settings.py:12`
```python
SECRET_KEY = config('SECRET_KEY', default='django-insecure-dev-key-mude-em-producao')
```

**Risco:** Em desenvolvimento local, se o `.env` não for configurado, usa uma chave insegura.

**Mitigação aplicada:**
- O valor default contém o prefixo `django-insecure-` que o Django reconhece e alerta
- Em produção (Railway), a variável `SECRET_KEY` é obrigatoriamente configurada nas variáveis de ambiente
- O `.env.example` documenta que deve ser alterada
- O `DEBUG=False` em produção ativa verificações adicionais

**Status:** ✅ Risco aceito para ambiente de desenvolvimento. Mitigado em produção.

#### 2. Requisição HTTP externa (B110 — LOW)

**Localização:** `core/google_books.py`
```python
response = requests.get(url, params=params, timeout=10)
```

**Risco:** Requisições externas podem ser interceptadas (MITM) se não usarem HTTPS.

**Mitigação aplicada:**
- A URL da Google Books API já utiliza HTTPS (`https://www.googleapis.com/`)
- Timeout configurado (10 segundos) para evitar DoS
- Tratamento de erros (`try/except`) para `Timeout`, `ConnectionError`, `HTTPError`
- Sem dados sensíveis do usuário sendo enviados na requisição

**Status:** ✅ Sem risco. HTTPS é utilizado e erros são tratados.

### Resumo Geral

```
Resultados por severidade:
  Alta:   0
  Média:  0
  Baixa:  2

Resultados por confiança:
  Alta:   1
  Média:  1
  Baixa:  0
```

### Conclusão

A análise SAST com Bandit **não identificou vulnerabilidades de alta ou média severidade**. Os dois alertas de baixa severidade são falsos positivos ou riscos aceitáveis com mitigações já implementadas.

## Medidas de Segurança Implementadas no Código

| Medida | Implementação |
|--------|--------------|
| Variáveis de ambiente | `python-decouple` para gerenciar secrets |
| CSRF Protection | Middleware Django habilitado, `{% csrf_token %}` em todos os forms |
| SQL Injection | ORM Django — sem queries raw |
| XSS | Auto-escaping do template engine Django |
| HTTPS em produção | Proxy SSL Header configurado para Railway |
| HSTS | `SECURE_HSTS_SECONDS = 31536000` (1 ano) em produção |
| Cookies seguros | `SESSION_COOKIE_SECURE` e `CSRF_COOKIE_SECURE` ativados quando `DEBUG=False` |
| Senhas | 4 validadores Django padrão (similaridade, comprimento, senha comum, numérica) |
| Permissões API | `IsAuthenticatedOrReadOnly` como padrão DRF |
| Input Validation | Serializers DRF + ModelForms Django com validação |
| Timeout de API | Google Books com timeout de 10s e tratamento de exceções |
| Clickjacking | `X_FRAME_OPTIONS = 'DENY'` em produção |
| Content-Type Sniffing | `SECURE_CONTENT_TYPE_NOSNIFF = True` em produção |

## Referências

- [Bandit — Python Security Linter](https://bandit.readthedocs.io/)
- [OWASP SAST](https://owasp.org/www-community/Source_Code_Analysis_Tools)
- [CWE — Common Weakness Enumeration](https://cwe.mitre.org/)
- [Django Security Checklist](https://docs.djangoproject.com/en/5.1/howto/deployment/checklist/)
