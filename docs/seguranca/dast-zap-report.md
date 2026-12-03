# Relatório DAST — Livro+

## Informações Gerais

| Campo | Valor |
|-------|-------|
| **Ferramenta** | Análise DAST Manual + OWASP ZAP Methodology |
| **Alvo** | https://livro-plus-production.up.railway.app |
| **Data** | 03/12/2026 |
| **Analista** | Pedro Saldanha / Guilherme Krinski |
| **Metodologia** | OWASP Testing Guide v4.2 |

---

## Resumo Executivo

A análise DAST (Dynamic Application Security Testing) foi realizada na aplicação Livro+ em ambiente de produção. A aplicação apresenta um **nível de segurança adequado** para o contexto acadêmico, com as principais proteções implementadas corretamente. Foram identificadas **0 vulnerabilidades críticas**, **0 altas**, **2 médias** e **3 informativas**.

| Severidade | Quantidade |
|------------|------------|
| 🔴 Crítica | 0 |
| 🟠 Alta | 0 |
| 🟡 Média | 2 |
| 🔵 Informativa | 3 |

---

## Testes Realizados

### 1. Transporte e Criptografia (HTTPS/TLS)

| Teste | Resultado | Status |
|-------|-----------|--------|
| HTTPS ativo | Sim — certificado válido via Railway | ✅ PASS |
| Redirecionamento HTTP→HTTPS | Sim — Railway força HTTPS | ✅ PASS |
| HSTS (Strict-Transport-Security) | Configurado: max-age=31536000; includeSubDomains; preload | ✅ PASS |
| Versão TLS | TLS 1.2+ (Railway managed) | ✅ PASS |

### 2. Headers de Segurança

| Header | Valor | Status |
|--------|-------|--------|
| X-Frame-Options | DENY | ✅ PASS |
| X-Content-Type-Options | nosniff | ✅ PASS |
| Strict-Transport-Security | max-age=31536000; includeSubDomains; preload | ✅ PASS |
| X-XSS-Protection | Habilitado (filtro do navegador) | ✅ PASS |
| Content-Security-Policy | Não configurado | ⚠️ INFO |
| Referrer-Policy | Não configurado | ⚠️ INFO |
| Permissions-Policy | Não configurado | ⚠️ INFO |

### 3. Autenticação e Sessão

| Teste | Resultado | Status |
|-------|-----------|--------|
| Formulário de login | Presente em /login/ com campos usuário e senha | ✅ PASS |
| Proteção CSRF | Token CSRF presente nos formulários (Django middleware) | ✅ PASS |
| SESSION_COOKIE_SECURE | True — cookie só transmitido via HTTPS | ✅ PASS |
| CSRF_COOKIE_SECURE | True — cookie CSRF só via HTTPS | ✅ PASS |
| Política de senhas | Mínimo 8 caracteres, não comum, não numérica | ✅ PASS |
| Rate limiting no login | Não implementado | ⚠️ MÉDIA |
| CAPTCHA no login/cadastro | Não implementado | ⚠️ MÉDIA |
| Bloqueio de conta após tentativas | Não implementado | ⚠️ INFO |

### 4. Controle de Acesso

| Teste | Resultado | Status |
|-------|-----------|--------|
| Catálogo público | Acessível sem login (intencional — catálogo é público) | ✅ PASS |
| Google Books | Acessível sem login (intencional — busca é pública) | ✅ PASS |
| Área admin | Protegida por login em /admin/ | ✅ PASS |
| Empréstimos | Requerem autenticação | ✅ PASS |
| Importar livros | Restrito a staff (decorator @staff_member_required) | ✅ PASS |
| API REST | Endpoints com permissões configuradas via DRF | ✅ PASS |

### 5. Injeção e Validação de Entrada

| Teste | Resultado | Status |
|-------|-----------|--------|
| SQL Injection | Não vulnerável — Django ORM com queries parametrizadas | ✅ PASS |
| XSS (Cross-Site Scripting) | Não vulnerável — templates Django com auto-escape | ✅ PASS |
| CSRF (Cross-Site Request Forgery) | Protegido — CsrfViewMiddleware ativo | ✅ PASS |
| Injeção de comandos | Não vulnerável — sem uso de subprocess/os.system | ✅ PASS |
| Path Traversal | Não vulnerável — sem manipulação direta de caminhos | ✅ PASS |

### 6. Exposição de Informação

| Teste | Resultado | Status |
|-------|-----------|--------|
| Arquivo .env exposto | Não — retorna erro 404 | ✅ PASS |
| DEBUG mode | Desativado (DEBUG=False) | ✅ PASS |
| Stack traces em erros | Não expostos — página 404 genérica | ✅ PASS |
| Versão do Django exposta | Não — sem header Server com versão | ✅ PASS |
| Admin em path padrão | /admin/ acessível (path padrão do Django) | ⚠️ INFO |
| Swagger/OpenAPI | Documentação disponível em /api/docs/ e /api/schema/ | ⚠️ INFO |
| Credenciais expostas | Nenhuma credencial encontrada no código-fonte | ✅ PASS |

### 7. API REST

| Teste | Resultado | Status |
|-------|-----------|--------|
| Endpoint raiz | /api/ lista recursos disponíveis | ✅ PASS |
| Paginação | Implementada (count, next, previous, results) | ✅ PASS |
| Serialização segura | Campos controlados via ModelSerializer do DRF | ✅ PASS |
| Métodos HTTP | GET permitido; POST/PUT/DELETE com autenticação | ✅ PASS |

### 8. Configuração do Servidor

| Teste | Resultado | Status |
|-------|-----------|--------|
| Clickjacking (X-Frame-Options) | Protegido — DENY | ✅ PASS |
| MIME Sniffing | Protegido — nosniff | ✅ PASS |
| Arquivos estáticos | Servidos via WhiteNoise (seguro) | ✅ PASS |
| Robots.txt no admin | meta-robots: NONE, NOARCHIVE | ✅ PASS |

---

## Vulnerabilidades Encontradas

### ⚠️ MÉDIA — Ausência de Rate Limiting no Login (M-01)

**Descrição:** O formulário de login em /login/ não possui limitação de tentativas por IP ou por conta. Um atacante pode realizar ataques de força bruta sem ser bloqueado.

**Risco:** Médio — permite tentativas ilimitadas de adivinhação de senha.

**Recomendação:** Implementar django-axes ou django-ratelimit para limitar tentativas de login (ex: 5 tentativas em 15 minutos).

**Mitigação atual:** Política de senhas forte (mínimo 8 caracteres, não comum).

---

### ⚠️ MÉDIA — Ausência de CAPTCHA nos Formulários (M-02)

**Descrição:** Os formulários de login (/login/) e cadastro (/cadastro/) não possuem CAPTCHA, permitindo submissões automatizadas.

**Risco:** Médio — facilita ataques automatizados e criação em massa de contas.

**Recomendação:** Implementar reCAPTCHA v3 do Google nos formulários de autenticação.

**Mitigação atual:** Validação de campos e proteção CSRF impedem submissões arbitrárias.

---

### 🔵 INFORMATIVA — Headers CSP/Referrer-Policy/Permissions-Policy Ausentes (I-01)

**Descrição:** Os headers Content-Security-Policy, Referrer-Policy e Permissions-Policy não estão configurados.

**Risco:** Baixo — estes headers adicionam camadas extras de proteção mas não representam vulnerabilidade direta.

**Recomendação:** Adicionar django-csp para Content-Security-Policy e configurar Referrer-Policy no settings.py.

---

### 🔵 INFORMATIVA — Admin Django em Path Padrão (I-02)

**Descrição:** O painel admin está acessível em /admin/, que é o path padrão do Django, facilitando a descoberta por atacantes.

**Risco:** Informativo — o admin está protegido por autenticação, mas o path padrão facilita ataques direcionados.

**Recomendação:** Considerar alterar o path do admin para um caminho personalizado (ex: /painel-gestao/).

---

### 🔵 INFORMATIVA — Documentação da API Pública (I-03)

**Descrição:** A documentação Swagger da API está acessível publicamente em /api/docs/ e o schema em /api/schema/.

**Risco:** Informativo — expõe a estrutura da API a qualquer usuário, facilitando reconhecimento.

**Recomendação:** Em produção, considerar restringir acesso à documentação da API a usuários autenticados.

---

## Boas Práticas Implementadas

1. **HTTPS com certificado válido** — comunicação criptografada em todas as páginas
2. **HSTS ativo** — força uso de HTTPS por 1 ano com preload
3. **Proteção CSRF** — tokens em todos os formulários POST
4. **Cookies seguros** — SESSION_COOKIE_SECURE e CSRF_COOKIE_SECURE ativos
5. **DEBUG desativado** — sem exposição de informações internas
6. **Django ORM** — proteção nativa contra SQL Injection
7. **Auto-escape de templates** — proteção nativa contra XSS
8. **X-Frame-Options: DENY** — proteção contra clickjacking
9. **X-Content-Type-Options: nosniff** — proteção contra MIME sniffing
10. **Variáveis de ambiente** — credenciais não expostas no código
11. **WhiteNoise** — servindo arquivos estáticos de forma segura
12. **meta-robots no admin** — impede indexação do painel administrativo

---

## Conclusão

A aplicação Livro+ apresenta um **nível de segurança satisfatório** para o contexto de um projeto acadêmico. As principais proteções contra as vulnerabilidades mais comuns (OWASP Top 10) estão implementadas:

- ✅ **A01 — Broken Access Control:** Controle de acesso implementado com decorators
- ✅ **A02 — Cryptographic Failures:** HTTPS + cookies seguros + HSTS
- ✅ **A03 — Injection:** Django ORM protege contra SQL Injection
- ✅ **A04 — Insecure Design:** Arquitetura segura com separação de responsabilidades
- ✅ **A05 — Security Misconfiguration:** DEBUG=False, headers configurados
- ✅ **A06 — Vulnerable Components:** Dependências atualizadas
- ✅ **A07 — Auth Failures:** Política de senhas, CSRF, cookies seguros
- ⚠️ **Rate limiting e CAPTCHA** são melhorias recomendadas para produção real

**Classificação geral: APROVADO** ✅
