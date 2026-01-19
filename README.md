# Security Log Analyzer API 🔒

![Version](https://img.shields.io/badge/version-1.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-green.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-009688.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Tests](https://img.shields.io/badge/tests-27%2F32%20passing-yellow.svg)

> **API de análise automatizada de logs de autenticação** desenvolvida em FastAPI para detecção de ameaças de segurança em tempo real através de padrões regex avançados.

---

## 🟢 Status do Projeto

| | |
|---|---|
| **Versão Atual** | v1.0 |
| **Status** | 🟢 Em desenvolvimento ativo |
| **Última atualização** | 19/01/2026 |
| **Próxima release** | v1.1 - Relatórios Automatizados + Deploy |
| **Cobertura de Testes** | 84.4% (27/32 testes passando) |
| **Tecnologia Principal** | FastAPI + SQLite + Docker |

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

## 📁 Estrutura do Projeto

```
Security_Log_Analyser/
├── app/
│   ├── __init__.py
│   ├── main.py          # Endpoints da API
│   ├── models.py        # Modelos do banco (2 tabelas)
│   ├── schemas.py       # Validação com Pydantic
│   ├── database.py      # Configuração PostgreSQL
│   ├── config.py        # Configurações da app
│   └── analyzer.py      # Lógica de análise com REGEX
├── tests/
│   ├── __init__.py
│   ├── test_analyzer.py # Testes do analyzer
│   └── test_api.py      # Testes dos endpoints
├── requirements.txt     # Dependências Python
├── pytest.ini           # Configuração de testes
├── Dockerfile          # Imagem Docker da API
├── docker-compose.yml  # Orquestração (API + PostgreSQL)
├── .env.example        # Exemplo de variáveis de ambiente
├── .gitignore
└── README.md
```

## 🗄️ Banco de Dados (2 Tabelas)

**SQLite** - Banco de dados simples em arquivo único (`security_logs.db`)

### Tabela `logs`
Armazena todas as linhas de log processadas.

| Campo | Tipo | Descrição |
|-------|------|-----------|
| id | Integer | ID único |
| timestamp | DateTime | Data/hora do log |
| raw_log | Text | Log completo original |
| ip_address | String | IP extraído do log |
| username | String | Usuário extraído |
| created_at | DateTime | Quando foi salvo |

### Tabela `alerts`
Armazena os alertas de segurança detectados.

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

### 📦 1. Clone o Repositório

```bash
git clone https://github.com/IvanSuiyama/security-log-analyser.git
cd security-log-analyser
```

---

### 🐳 Opção A: Com Docker (Recomendado)

**Pré-requisitos:**
- Docker instalado
- Docker Compose instalado

```bash
# 1. Subir a aplicação
docker-compose up -d --build

# 2. Verificar se está rodando
docker-compose ps

# 3. Ver logs (opcional)
docker logs security_logs_api

# 4. Acessar a API
# Interface: http://localhost:8000
# Documentação Interativa: http://localhost:8000/docs
# ReDoc: http://localhost:8000/redoc

# 5. Parar a aplicação
docker-compose down
```

**✅ Vantagens do Docker:**
- Ambiente isolado e consistente
- Não precisa instalar Python manualmente
- Fácil de compartilhar e deployar
- Banco de dados SQLite criado automaticamente

---

### 💻 Opção B: Sem Docker (Desenvolvimento Local)

**Pré-requisitos:**
- Python 3.10+ instalado
- pip (gerenciador de pacotes Python)

```bash
# 1. Criar ambiente virtual
python3 -m venv venv

# 2. Ativar ambiente virtual
source venv/bin/activate  # Linux/Mac
# OU
venv\Scripts\activate     # Windows

# 3. Instalar dependências
pip install -r requirements.txt

# 4. Configurar variáveis de ambiente
cp .env.example .env
# Edite o .env se necessário, mas já funciona com valores padrão

# 5. Iniciar servidor de desenvolvimento
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 6. Acessar a API
# Interface: http://localhost:8000
# Documentação Interativa: http://localhost:8000/docs
# ReDoc: http://localhost:8000/redoc
```

**🔧 Comandos úteis:**
```bash
# Desativar ambiente virtual
deactivate

# Reinstalar dependências (se houver problemas)
pip install --upgrade -r requirements.txt

# Verificar versão do Python
python --version  # Deve ser 3.10+

# Listar pacotes instalados
pip list
```

**✅ Vantagens do desenvolvimento local:**
- Hot reload (alterações refletem instantaneamente)
- Mais fácil para debugging
- Acesso direto ao banco SQLite (security_logs.db)
- Ideal para desenvolvimento e testes

## 📡 Endpoints da API

### 1. **POST /analyze** - Analisar Logs
Envia conteúdo de log para análise.

**Request:**
```json
{
  "content": "Jan 15 10:30:45 server sshd[1234]: Failed password for root from 192.168.1.100 port 22"
}
```

**Response:**
```json
{
  "total_lines": 1,
  "alerts_found": 1,
  "brute_force_count": 1,
  "invalid_user_count": 0,
  "sudo_abuse_count": 0,
  "alerts": [
    {
      "id": 1,
      "alert_type": "brute_force",
      "severity": "high",
      "description": "Tentativa de força bruta detectada",
      "ip_address": "192.168.1.100",
      "username": "root",
      "raw_log": "...",
      "detected_at": "2026-01-16T10:30:45"
    }
  ]
}
```

### 2. **GET /alerts** - Listar Alertas
Lista todos os alertas detectados.

```bash
curl http://localhost:8000/alerts
```

### 3. **GET /alerts/{tipo}** - Filtrar por Tipo
Filtra alertas específicos.

```bash
# Apenas força bruta
curl http://localhost:8000/alerts/brute_force

# Apenas usuário inválido
curl http://localhost:8000/alerts/invalid_user

# Apenas abuso de sudo
curl http://localhost:8000/alerts/sudo_abuse
```

### 4. **GET /stats** - Estatísticas
Retorna contadores dos alertas.

```bash
curl http://localhost:8000/stats
```

**Response:**
```json
{
  "total_alerts": 150,
  "brute_force": 80,
  "invalid_user": 50,
  "sudo_abuse": 20
}
```

### 5. **DELETE /alerts/{id}** - Deletar Alerta
Remove um alerta específico.

```bash
curl -X DELETE http://localhost:8000/alerts/1
```

## 🔍 Como Funciona o REGEX?

### 1. Força Bruta
```python
r'Failed password for (?:invalid user )?(\w+) from ([\d.]+)'
```
Detecta: `Failed password for admin from 192.168.1.50`

### 2. Usuário Inválido
```python
r'Invalid user (\w+) from ([\d.]+)'
```
Detecta: `Invalid user hacker from 10.0.0.5`

### 3. Abuso de Sudo
```python
r'sudo:.*NOT in sudoers.*user=(\w+)'
```
Detecta: `sudo: user NOT in sudoers`

## 🧪 Testando a API

### Rodar os testes automatizados

```bash
# Instalar dependências de teste
pip install -r requirements.txt

# Rodar todos os testes
pytest tests/ -v
```

**📊 Resultado Esperado:**
```
✅ 27 testes passaram (84.4%)
❌ 5 testes falharam (melhorias planejadas)

PASSED:
- Detecção de força bruta (3 variações)
- Detecção de usuários inválidos (3 variações)
- Detecção de sudo abuse (1 variação)
- Extração de IPs dos logs
- Todos os 16 testes de endpoints da API
- Validação de responses e schemas
- Tratamento de erros

FAILED (melhorias planejadas):
- test_detect_not_in_sudoers (regex precisa ajuste)
- test_detect_incorrect_password (regex precisa ajuste)
- test_analyze_multiple_logs (contagem de linhas)
- test_extract_username_from_line (extração de username)
- test_analyze_multiple_threats (detecção de sudo abuse)
```

```bash
# Rodar com cobertura
pytest tests/ -v --cov=app --cov-report=html

# Rodar testes específicos
pytest tests/test_analyzer.py -v
pytest tests/test_api.py -v
```

### 📡 Exemplos de Requisições (Copie e Cole!)

#### Teste 1: Analisar logs com múltiplas ameaças
```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"content": "Jan 19 10:15:23 server sshd[1234]: Failed password for root from 192.168.1.100 port 22\nJan 19 10:15:25 server sshd[1235]: Failed password for root from 192.168.1.100 port 22\nJan 19 10:16:01 server sshd[1237]: Invalid user hacker from 10.0.0.5 port 2222\nJan 19 10:17:45 server sudo: user NOT in sudoers ; user=guest ; TTY=pts/0"}' | jq .
```

#### Teste 2: Analisar logs reais do sistema
```bash
# Copiar logs do sistema
sudo tail -100 /var/log/auth.log > /tmp/real_auth_logs.txt

# Converter para JSON
cat /tmp/real_auth_logs.txt | python3 -c "import sys, json; print(json.dumps({'content': sys.stdin.read()}))" > /tmp/real_logs.json

# Analisar
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d @/tmp/real_logs.json | jq '{total_lines, alerts_found, brute_force_count, invalid_user_count, sudo_abuse_count}'
```

#### Teste 3: Listar alertas
```bash
# Todos os alertas
curl -s http://localhost:8000/alerts | jq .

# Apenas resumo
curl -s http://localhost:8000/alerts | jq '.[] | {id, alert_type, severity, ip_address, username}'

# Contar total
curl -s http://localhost:8000/alerts | jq 'length'
```

#### Teste 4: Filtrar por tipo
```bash
# Apenas força bruta
curl -s http://localhost:8000/alerts/brute_force | jq .

# Apenas usuários inválidos
curl -s http://localhost:8000/alerts/invalid_user | jq .

# Apenas abuso de sudo
curl -s http://localhost:8000/alerts/sudo_abuse | jq .
```

#### Teste 5: Estatísticas avançadas
```bash
# Contar por tipo
curl -s http://localhost:8000/alerts | jq 'group_by(.alert_type) | map({alert_type: .[0].alert_type, count: length})'

# Top 5 IPs atacantes
curl -s http://localhost:8000/alerts | jq '[.[] | select(.ip_address != null)] | group_by(.ip_address) | map({ip: .[0].ip_address, count: length}) | sort_by(.count) | reverse | .[0:5]'

# Alertas críticos
curl -s http://localhost:8000/alerts | jq '.[] | select(.severity == "critical")'
```

### 🎯 Teste Completo (Do Início ao Fim)

```bash
# 1. Iniciar API
docker-compose up -d --build

# 2. Aguardar inicialização
sleep 3

# 3. Testar se está funcionando
curl -s http://localhost:8000/ | jq .

# 4. Criar logs de teste
cat > /tmp/test_logs.json << 'EOF'
{
  "content": "Failed password for root from 192.168.1.100 port 22\nInvalid user hacker from 10.0.0.5 port 2222"
}
EOF

# 5. Analisar logs
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d @/tmp/test_logs.json | jq .

# 6. Ver alertas salvos
curl -s http://localhost:8000/alerts | jq .

# 7. Rodar testes automatizados
pytest tests/ -v

# 8. Parar API
docker-compose down
```

## ✅ Funcionalidades Implementadas

- [x] API REST com FastAPI
- [x] Detecção de 3 tipos de ameaças (força bruta, usuário inválido, sudo abuse)
- [x] Análise de logs com Regex avançado
- [x] Banco de dados SQLite com 2 tabelas (logs e alerts)
- [x] Endpoints completos (POST /analyze, GET /alerts, filtros por tipo)
- [x] Docker + docker-compose funcionais
- [x] Testes automatizados com pytest (84.4% de aprovação)
- [x] Documentação interativa (Swagger UI e ReDoc)
- [x] Validação de dados com Pydantic
- [x] Sistema de severidade (low, medium, high, critical)

---

## 🚧 Roadmap - Evolução do Projeto

### 📊 1. Sistema de Relatórios Automatizados
**Prioridade:** Alta | **Impacto:** Compliance & Auditoria

Implementar geração automática de relatórios executivos em PDF/HTML após cada análise de logs.

**Por que é importante:**
- 📋 **Compliance:** Atende requisitos de ISO 27001, NIST e LGPD para documentação de incidentes
- 📈 **Business Intelligence:** Permite análise de tendências e padrões de ataque ao longo do tempo
- 🎯 **Tomada de Decisão:** Fornece insights visuais para gestores e equipe de segurança
- 📤 **Automação:** Elimina trabalho manual de consolidação de dados

**Entregas:**
- Gráficos de evolução temporal (Chart.js)
- Top 10 IPs/usuários atacantes
- Timeline de eventos críticos
- Exportação em múltiplos formatos (PDF, CSV, JSON)

---

### 🚀 2. Deploy em Produção (Cloud)
**Prioridade:** Alta | **Impacto:** Portfólio & Escalabilidade

Publicar aplicação em plataforma cloud com CI/CD completo.

**Por que é importante:**
- 🌐 **Disponibilidade:** API acessível 24/7 para demonstrações e portfolio
- 🔄 **CI/CD:** Pipeline automatizado aumenta confiabilidade e velocidade de entrega
- 📊 **Monitoramento:** Logs e métricas em produção real
- 💼 **Profissionalismo:** URL pública demonstra experiência com DevOps moderno

**Plataformas candidatas:**
- Railway (Docker + PostgreSQL gratuito)
- Render (SSL automático, fácil setup)
- Fly.io (global edge deployment)

---

### ⚛️ 3. Dashboard Web React
**Prioridade:** Média | **Impacto:** UX & Visualização

Interface web moderna para visualização e gerenciamento de alertas de segurança.

**Por que é importante:**
- 👁️ **Usabilidade:** Interface amigável reduz curva de aprendizado
- 📊 **Visualização:** Dashboards interativos facilitam identificação de padrões
- 🗺️ **Geolocalização:** Mapa mundial mostra origem geográfica dos ataques
- 💾 **Export:** Facilita compartilhamento de dados com stakeholders

**Features principais:**
- Dashboard com métricas em tempo real
- Tabelas filtráveis e ordenáveis
- Mapa de ataques por geolocalização de IP
- Sistema de notificações in-app
- Dark mode / Light mode

---

### 🔐 4. Autenticação JWT & RBAC
**Prioridade:** Alta | **Impacto:** Segurança & Multi-tenancy

Sistema completo de autenticação e autorização baseado em roles.

**Por que é importante:**
- 🔒 **Segurança:** Protege endpoints críticos contra acesso não autorizado
- 👥 **Multi-usuário:** Permite múltiplas equipes usarem a mesma instância
- 🎭 **RBAC:** Roles (admin, analyst, viewer) controlam níveis de acesso
- 📝 **Auditoria:** Rastreamento de quem fez o quê e quando

**Implementação:**
- JWT tokens com refresh token
- Middleware de autenticação
- Password hashing (bcrypt)
- Rate limiting por usuário
- Logs de acesso

---

### 🔧 5. Otimização de Regex (100% Coverage)
**Prioridade:** Média | **Impacto:** Qualidade & Confiabilidade

Refatorar padrões regex para alcançar 100% de cobertura de testes.

**Por que é importante:**
- ✅ **Confiabilidade:** Reduz falsos negativos e positivos
- 🎯 **Precisão:** Detecta variações complexas de padrões de ataque
- 🧪 **Testabilidade:** Código mais robusto e manutenível
- 📈 **Métricas:** Melhora credibilidade do projeto

**Ajustes necessários:**
- Padrões de sudo abuse mais abrangentes
- Melhor extração de username em diversos formatos
- Suporte a logs de diferentes distribuições Linux

---

### 📧 6. Sistema de Notificações
**Prioridade:** Alta | **Impacto:** Resposta a Incidentes

Alertas automáticos em múltiplos canais para resposta rápida a ameaças.

**Por que é importante:**
- ⚡ **Resposta Rápida:** Equipe notificada em segundos sobre ataques críticos
- 🔔 **Multi-canal:** Email, Slack, Discord, Telegram atendem diferentes workflows
- 🎚️ **Threshold:** Evita fadiga de alertas com configurações inteligentes
- 📱 **Mobile:** Notificações push para equipe remota

**Integrações:**
- SMTP (email corporativo)
- Webhooks genéricos
- Slack/Discord/Telegram bots
- PagerDuty para escalação

---

### 🤖 7. Pipeline CI/CD (GitHub Actions)
**Prioridade:** Alta | **Impacto:** DevOps & Qualidade

Automação completa de testes, builds e deploys.

**Por que é importante:**
- 🚦 **Quality Gate:** Impede merge de código com bugs
- ⚡ **Velocidade:** Deploy em produção em minutos, não horas
- 📊 **Métricas:** Badges de status aumentam credibilidade no GitHub
- 🔄 **Rollback:** Facilita reversão em caso de problemas

**Pipeline completo:**
- Testes automatizados em cada PR
- Análise de código estático (Bandit, Pylint)
- Build de imagem Docker
- Deploy automático em staging/production
- Notificações de status

---

### 📈 8. Observabilidade (Prometheus + Grafana)
**Prioridade:** Média | **Impacto:** Performance & SRE

Monitoramento e métricas para análise de performance e saúde da aplicação.

**Por que é importante:**
- 📊 **Visibilidade:** Métricas de performance em tempo real
- 🐛 **Debugging:** Identifica gargalos e problemas antes dos usuários
- 📈 **Capacidade:** Planejamento de escala baseado em dados reais
- 🎯 **SLOs:** Define e monitora objetivos de nível de serviço

**Métricas principais:**
- Request rate e latência
- Taxa de alertas por tipo
- Uso de CPU/memória
- Taxa de erro
- Tempo de resposta do banco

---

### 🧠 9. Machine Learning para Detecção de Anomalias
**Prioridade:** Baixa | **Impacto:** Inovação & Diferenciação

Algoritmos de ML para detectar comportamentos anômalos que regex não captura.

**Por que é importante:**
- 🎯 **Precisão:** Detecta ataques zero-day e variações desconhecidas
- 🧠 **Aprendizado:** Sistema evolui com novos padrões de ataque
- 📊 **Score de Risco:** Priorização inteligente de alertas
- 🔬 **Diferenciação:** Feature avançada rara em projetos open source

**Modelos planejados:**
- Isolation Forest (detecção de outliers)
- LSTM para análise sequencial de logs
- Clustering de IPs por comportamento
- Integração com VirusTotal API

---

### 🌐 10. Suporte a Múltiplos Idiomas (i18n)
**Prioridade:** Baixa | **Impacto:** Alcance Global

Internacionalização para expandir uso da ferramenta globalmente.

**Por que é importante:**
- 🌍 **Alcance:** Atende comunidade internacional
- 💼 **Profissional:** Demonstra maturidade do projeto
- 📚 **Documentação:** README em inglês aumenta visibilidade
- 🤝 **Contribuições:** Facilita colaboração open source global

**Idiomas planejados:**
- 🇬🇧 Inglês (prioridade)
- 🇧🇷 Português (nativo)
- 🇪🇸 Espanhol

---

📧 **Contato:** ivan.suiya@gmail.com  

## 📚 Aprendendo Mais

Este projeto é perfeito para aprender:

### 🔧 **Tecnologias Core**
1. **FastAPI** - Framework web assíncrono, documentação automática (Swagger/ReDoc), validação de dados
2. **SQLAlchemy** - ORM para Python, migrations, relacionamentos entre tabelas
3. **SQLite** - Banco de dados embutido, transações ACID, queries SQL
4. **Pydantic** - Validação de schemas, type hints, serialização JSON
5. **Docker** - Containerização, docker-compose, multi-stage builds, volumes
6. **Pytest** - TDD (Test-Driven Development), fixtures, mocks, cobertura de código

### 🔐 **Segurança & DevSecOps**
7. **Análise de Logs** - Parsing de logs Linux (auth.log, syslog), extração de informações críticas
8. **Detecção de Ameaças** - Força bruta, usuários inválidos, privilege escalation
9. **Regex Avançado** - Padrões complexos, grupos de captura, lookbehind/lookahead
10. **Security Patterns** - OWASP Top 10, mitigação de ataques, boas práticas de segurança

### 🏗️ **Arquitetura & Design**
11. **REST API Design** - Verbos HTTP corretos, status codes, versionamento de API
12. **Clean Architecture** - Separação de responsabilidades (models, schemas, services, controllers)
13. **Dependency Injection** - Gerenciamento de sessões de banco, configurações
14. **Error Handling** - Tratamento de exceções, responses consistentes

### 🛠️ **DevOps & Ferramentas**
15. **Git & GitHub** - Versionamento, branches, pull requests, documentação técnica
16. **CI/CD Concepts** - Testes automatizados, deploy contínuo, pipelines
17. **Environment Variables** - Configuração por ambiente (.env), secrets management
18. **Logging & Debugging** - Logs estruturados, rastreamento de erros

### 📊 **Dados & Processamento**
19. **ETL Básico** - Extract (logs), Transform (regex), Load (database)
20. **Análise de Dados** - Agregações, filtros, estatísticas, contadores
21. **Timestamps & Timezones** - Manipulação de datas, UTC, parsing de formatos diversos

### 🌐 **Conceitos Web & HTTP**
22. **CORS** - Cross-Origin Resource Sharing, segurança em APIs públicas
23. **HTTP Methods** - GET, POST, DELETE, semântica correta
24. **JSON** - Serialização/deserialização, estruturas de dados
25. **API Documentation** - Swagger UI, OpenAPI Specification

### 🧪 **Qualidade de Software**
26. **Test Coverage** - Métricas de qualidade, identificação de gaps
27. **Code Organization** - Estrutura de projetos Python, imports, módulos
28. **Documentation** - README profissional, badges, exemplos práticos

---

## 🎯 Fases de Desenvolvimento

### 🟢 Fase 1 - Fundação (CONCLUÍDO)
- [x] API REST com FastAPI
- [x] Detecção de 3 tipos de ameaças (força bruta, usuário inválido, sudo abuse)
- [x] Regex avançado para análise de logs
- [x] Banco de dados SQLite com 2 tabelas
- [x] Endpoints completos (POST /analyze, GET /alerts)
- [x] Docker + docker-compose funcionais
- [x] Testes automatizados com pytest (84.4%)
- [x] Documentação interativa (Swagger UI)

### 🔵 Fase 2 - Deploy & Infraestrutura
- [ ] Deploy em produção (Railway/Render/Vercel)
- [ ] CI/CD com GitHub Actions
- [ ] Pipeline de testes automatizado
- [ ] URL pública para portfólio
- [ ] Monitoramento básico de logs

### 🟡 Fase 3 - Otimização & Qualidade
- [ ] Melhorar regex (100% de cobertura de testes)
- [ ] Relatórios automatizados em PDF/HTML
- [ ] Sistema de notificações (Email, Slack, Discord)
- [ ] Observabilidade com Prometheus + Grafana
- [ ] Badges de qualidade no README

### 🟠 Fase 4 - Interface & Experiência
- [ ] Dashboard web com React
- [ ] Gráficos interativos em tempo real
- [ ] Mapa de ataques por geolocalização
- [ ] Sistema de filtros avançados
- [ ] Export de dados (CSV, JSON, PDF)

### 🔴 Fase 5 - Segurança Avançada
- [ ] Autenticação JWT com RBAC
- [ ] Sistema de roles (admin, analyst, viewer)
- [ ] Rate limiting por usuário
- [ ] Logs de auditoria
- [ ] Multi-tenancy

### 🟣 Fase 6 - Inteligência Artificial
- [ ] Machine Learning para anomalias
- [ ] Score de risco por IP (0-100)
- [ ] Blacklist automática de IPs suspeitos
- [ ] Integração com VirusTotal API
- [ ] Detecção de zero-day attacks

---

## 🤝 Contribuindo

Este é um projeto pessoal de portfólio, mas sugestões e feedback são bem-vindos!

## 📝 Licença

MIT License - veja [LICENSE](LICENSE) para detalhes.

## 👤 Autor

**Ivan Suiyama**
- GitHub: [@IvanSuiyama](https://github.com/IvanSuiyama)
- Projeto: [security-log-analyzer](https://github.com/IvanSuiyama/security-log-analyzer)

---

⭐ Se esse projeto te ajudou, deixe uma estrela no GitHub!
