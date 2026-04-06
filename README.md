# Security Log Analyzer API 🔒

![Version](https://img.shields.io/badge/version-1.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-green.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-009688.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Tests](https://img.shields.io/badge/tests-27%2F32%20passing-yellow.svg)
![Deploy](https://img.shields.io/badge/deploy-Render-46E3B7.svg)

> **API de análise automatizada de logs de autenticação** desenvolvida em FastAPI para detecção de ameaças de segurança em tempo real através de padrões regex avançados.

🌐 **Demo ao vivo:** https://security-log-analyser.onrender.com
📖 **Documentação interativa:** https://security-log-analyser.onrender.com/docs

> ⚠️ **Nota:** A API está hospedada no plano gratuito do Render. A primeira requisição pode demorar até **50 segundos** para responder (cold start) — após isso, as respostas são normais.

---

## 🟢 Status do Projeto

| | |
|---|---|
| **Versão Atual** | v1.0 |
| **Status** | 🟢 Em desenvolvimento ativo |
| **Última atualização** | 19/01/2026 |
| **Próxima release** | v1.1 - Relatórios Automatizados |
| **Cobertura de Testes** | 84.4% (27/32 testes passando) |
| **Tecnologia Principal** | FastAPI + SQLite + Docker |
| **Deploy** | Render (plano gratuito) |

## 📋 O que essa API faz?

Analisa logs de autenticação (como `/var/log/auth.log` do Linux) e detecta **3 tipos de ameaças**:

1. **Força Bruta** (brute_force) - Múltiplas tentativas de login
2. **Usuário Inválido** (invalid_user) - Tentativas com usuários inexistentes
3. **Abuso de Sudo** (sudo_abuse) - Uso suspeito de privilégios administrativos

## 🛠️ Tecnologias

- **Python 3.11**
- **FastAPI** - Framework web moderno e rápido
- **SQLite** - Banco de dados simples em arquivo
- **SQLAlchemy** - ORM para Python
- **Docker** - Containerização
- **Regex** - Detecção de padrões nos logs
- **Render** - Plataforma de deploy em nuvem

## 📁 Estrutura do Projeto

```
Security_Log_Analyser/
├── app/
│   ├── __init__.py
│   ├── main.py          # Endpoints da API
│   ├── models.py        # Modelos do banco (2 tabelas)
│   ├── schemas.py       # Validação com Pydantic
│   ├── database.py      # Configuração do banco
│   ├── config.py        # Configurações da app
│   └── analyzer.py      # Lógica de análise com REGEX
├── tests/
│   ├── __init__.py
│   ├── test_analyzer.py # Testes do analyzer
│   └── test_api.py      # Testes dos endpoints
├── requirements.txt     # Dependências Python
├── pytest.ini           # Configuração de testes
├── Dockerfile           # Imagem Docker da API
├── docker-compose.yml   # Orquestração containers
├── .env.example         # Exemplo de variáveis de ambiente
├── .gitignore
└── README.md
```

## 🗄️ Banco de Dados (2 Tabelas)

### Tabela `logs`
| Campo | Tipo | Descrição |
|-------|------|-----------|
| id | Integer | ID único |
| timestamp | DateTime | Data/hora do log |
| raw_log | Text | Log completo original |
| ip_address | String | IP extraído do log |
| username | String | Usuário extraído |
| created_at | DateTime | Quando foi salvo |

### Tabela `alerts`
| Campo | Tipo | Descrição |
|-------|------|-----------|
| id | Integer | ID único |
| alert_type | String | Tipo: brute_force, invalid_user, sudo_abuse |
| severity | String | Gravidade: low, medium, high, critical |
| description | Text | Descrição do alerta |
| ip_address | String | IP do atacante |
| username | String | Usuário alvo |
| raw_log | Text | Log que gerou o alerta |
| detected_at | DateTime | Quando foi detectado |

## 🚀 Como Usar

### 🌐 Opção A: API em Produção (sem instalação)

A API já está disponível publicamente:

```
Base URL:      https://security-log-analyser.onrender.com
Documentação:  https://security-log-analyser.onrender.com/docs
```

> ⚠️ **Cold Start:** A API "dorme" após 15 minutos de inatividade no plano gratuito. A primeira requisição pode levar até 50 segundos. As seguintes são imediatas.

---

### 🐳 Opção B: Com Docker (Recomendado para local)

```bash
# 1. Subir a aplicação
docker-compose up -d --build

# 2. Verificar se está rodando
docker-compose ps

# 3. Acessar
# http://localhost:8000
# http://localhost:8000/docs

# 4. Parar
docker-compose down
```

---

### 💻 Opção C: Sem Docker

```bash
# 1. Criar e ativar ambiente virtual
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# 2. Instalar dependências
pip install -r requirements.txt

# 3. Configurar variáveis de ambiente
cp .env.example .env

# 4. Iniciar servidor
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 📡 Endpoints da API

### POST /analyze — Analisar Logs
```json
// Request
{
  "content": "Jan 15 10:30:45 server sshd[1234]: Failed password for root from 192.168.1.100 port 22"
}

// Response
{
  "total_lines": 1,
  "alerts_found": 1,
  "brute_force_count": 1,
  "invalid_user_count": 0,
  "sudo_abuse_count": 0,
  "alerts": [...]
}
```

### GET /alerts — Listar todos os alertas
```bash
curl https://security-log-analyser.onrender.com/alerts
```

### GET /alerts/{tipo} — Filtrar por tipo
```bash
curl https://security-log-analyser.onrender.com/alerts/brute_force
curl https://security-log-analyser.onrender.com/alerts/invalid_user
curl https://security-log-analyser.onrender.com/alerts/sudo_abuse
```

### GET /stats — Estatísticas
```bash
curl https://security-log-analyser.onrender.com/stats
```

### DELETE /alerts/{id} — Deletar alerta
```bash
curl -X DELETE https://security-log-analyser.onrender.com/alerts/1
```

## 🔍 Como Funciona o REGEX?

### Força Bruta
```python
r'Failed password for (?:invalid user )?(\w+) from ([\d.]+)'
# Detecta: Failed password for admin from 192.168.1.50
```

### Usuário Inválido
```python
r'Invalid user (\w+) from ([\d.]+)'
# Detecta: Invalid user hacker from 10.0.0.5
```

### Abuso de Sudo
```python
r'sudo:.*NOT in sudoers.*user=(\w+)'
# Detecta: sudo: user NOT in sudoers
```

## 🧪 Testes

```bash
# Rodar todos os testes
pytest tests/ -v

# Com cobertura
pytest tests/ -v --cov=app --cov-report=html
```

**Resultado atual:** 27/32 testes passando (84.4%)

## ✅ Funcionalidades Implementadas

- [x] API REST com FastAPI
- [x] Detecção de 3 tipos de ameaças
- [x] Análise de logs com Regex avançado
- [x] Banco de dados SQLite com 2 tabelas
- [x] Docker + docker-compose funcionais
- [x] Testes automatizados (84.4%)
- [x] Documentação interativa (Swagger UI e ReDoc)
- [x] Validação de dados com Pydantic
- [x] Sistema de severidade (low, medium, high, critical)
- [x] Deploy em produção (Render)

---

## 🚧 Roadmap

### 🔵 Fase 2 — Deploy e Infraestrutura
- [ ] CI/CD com GitHub Actions
- [ ] Pipeline de testes automatizado
- [ ] Monitoramento básico de logs

### 🟡 Fase 3 — Otimização e Qualidade
- [ ] Melhorar regex (100% de cobertura)
- [ ] Relatórios automatizados em PDF/HTML
- [ ] Sistema de notificações (Email, Slack, Discord)

### 🟠 Fase 4 — Interface e Experiência
- [ ] Dashboard web com React
- [ ] Gráficos interativos em tempo real
- [ ] Mapa de ataques por geolocalização

### 🔴 Fase 5 — Segurança Avançada
- [ ] Autenticação JWT com RBAC
- [ ] Rate limiting por usuário
- [ ] Logs de auditoria

### 🟣 Fase 6 — Inteligência Artificial
- [ ] Machine Learning para detecção de anomalias
- [ ] Score de risco por IP (0-100)
- [ ] Integração com VirusTotal API

---

## 🤝 Contribuindo

Projeto pessoal de portfólio — sugestões e feedback são bem-vindos!

## 📝 Licença

MIT License — veja [LICENSE](LICENSE) para detalhes.

## 👤 Autor

**Ivan Suiyama Silva**
- 🌐 Portfólio: [portifolio-responsivo-nine.vercel.app](https://portifolio-responsivo-nine.vercel.app/)
- 💼 LinkedIn: [ivan-suiyama-silva](https://www.linkedin.com/in/ivan-suiyama-silva-248042186/)

---

⭐ Se esse projeto te ajudou, deixe uma estrela no GitHub!