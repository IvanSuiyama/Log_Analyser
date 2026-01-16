# Security Log Analyzer API 🔒

API desenvolvida em **FastAPI** para análise automatizada de logs de autenticação. Detecta ameaças de segurança através de padrões regex e armazena alertas em PostgreSQL.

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

### Opção 1: Com Docker (Recomendado)

```bash
# 1. Clone o repositório
git clone https://github.com/IvanSuiyama/security-log-analyzer
cd Security_Log_Analyser

# 2. Copie o arquivo de ambiente
cp .env.example .env

# 3. Suba o container da API
docker-compose up -d

# 4. Acesse a API
# Navegador: http://localhost:8000
# Documentação: http://localhost:8000/docs
```

### Opção 2: Sem Docker (Local)

```bash
# 1. Crie um ambiente virtual Python
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Configure o .env (opcional, já tem valor padrão)
cp .env.example .env

# 4. Execute a API
uvicorn app.main:app --reload

# 5. Acesse: http://localhost:8000
# O arquivo security_logs.db será criado automaticamente
```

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
pytest

# Rodar com cobertura
pytest --cov=app --cov-report=html

# Rodar testes específicos
pytest tests/test_analyzer.py
pytest tests/test_api.py -v
```

### Teste 1: Enviar log de força bruta
```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Failed password for admin from 192.168.1.100 port 22"
  }'
```

### Teste 2: Ver alertas
```bash
curl http://localhost:8000/alerts
```

### Teste 3: Ver estatísticas
```bash
curl http://localhost:8000/stats
```

## 🚧 Roadmap & Melhorias Futuras

### 🚀 Deploy em Produção (Planejado - v1.1)

**Status:** 🔴 Não implementado ainda - Planejado para próximas sprints

Quando o deploy for implementado, as opções planejadas são:
- **Railway** (gratuito, suporta Docker + SQLite) ⭐ Mais indicado
- **Render** (gratuito, suporta Docker)
- **Fly.io** (gratuito, excelente para FastAPI)

> 💡 **Roadmap:** Deploy em produção está previsto para a **Semana 3** do plano de estudos (21-27 Jan 2026), junto com a fase de networking e portfólio profissional.

---

### 🔄 Em Desenvolvimento

**v1.1 - Autenticação & Segurança**
- [ ] Autenticação JWT para proteger endpoints
- [ ] Rate limiting por IP e por usuário
- [ ] API Keys para integração com outros sistemas
- [ ] HTTPS obrigatório em produção

**v1.2 - Análise Avançada**
- [ ] Detecção de SQL Injection em logs
- [ ] Detecção de XSS (Cross-Site Scripting)
- [ ] Path Traversal (ataques com ../)
- [ ] Port scanning detection
- [ ] Correlação de eventos (múltiplos IPs atacando)

**v1.3 - Inteligência & Automação**
- [ ] Machine Learning para detectar anomalias
- [ ] Score de risco por IP (0-100)
- [ ] Blacklist automática de IPs suspeitos
- [ ] Integração com VirusTotal API
- [ ] Geolocalização de IPs atacantes

### 🎨 Interface & Visualização

**Dashboard Web**
- [ ] Frontend React com gráficos em tempo real
- [ ] Mapa mundial de ataques (Chart.js + Leaflet)
- [ ] Timeline de eventos
- [ ] Filtros avançados (data, IP, tipo, severidade)
- [ ] Export de relatórios (PDF, CSV, JSON)

**Notificações**
- [ ] Alertas por Email (SMTP)
- [ ] Integração com Slack
- [ ] Webhooks para Discord/Telegram
- [ ] PagerDuty para alertas críticos

### 🔧 DevOps & Infraestrutura

**CI/CD**
- [ ] GitHub Actions para testes automatizados
- [ ] Deploy automático em Railway/Render
- [ ] Docker multi-stage builds (otimização)
- [ ] Kubernetes manifests (para escala)

**Observabilidade**
- [ ] Prometheus metrics (/metrics endpoint)
- [ ] Grafana dashboards
- [ ] Distributed tracing (Jaeger)
- [ ] Structured logging (JSON format)
- [ ] Health checks avançados

### 🗄️ Banco de Dados & Performance

- Deploy em Produção (Prioridade Alta - v1.1)**
- [ ] Deploy em Railway/Render/Fly.io ⭐ **Semana 3 do Roadmap**
- [ ] Configurar variáveis de ambiente em produção
- [ ] Monitoramento básico (uptime, logs)
- [ ] URL pública para portfólio/networking

**[ ] Migração para PostgreSQL (produção)
- [ ] Índices otimizados para queries rápidas
- [ ] Particionamento de tabelas (por data)
- [ ] Backup automatizado diário
- [ ] Cache com Redis (IPs conhecidos)

### 🔌 Integrações

**SIEM & Security Tools**
- [ ] Integração com Splunk
- [ ] Integração com ELK Stack (Elasticsearch)
- [ ] Suporte a Syslog (receber logs direto)
- [ ] STIX/TAXII (threat intelligence)
- [ ] MISP (threat sharing)

**Cloud Providers**
- [ ] AWS CloudWatch Logs integration
- [ ] Azure Monitor integration
- [ ] GCP Cloud Logging

### 📊 Análises & Relatórios

- [ ] Relatório diário automatizado
- [ ] Top 10 IPs atacantes
- [ ] Análise de tendências (semanal/mensal)
- [ ] Compliance reports (ISO 27001, NIST)
- [ ] Executive summary (para gestão)

### 🧪 Qualidade & Testes

- [ ] Aumentar cobertura de testes para 90%+
- [ ] Testes de integração com banco real
- [ ] Testes de carga (Locust, K6)
- [ ] Testes de segurança (Bandit, Safety)
- [ ] Documentação com Sphinx/MkDocs

### 📱 Mobile & APIs

- [ ] API GraphQL (alternativa ao REST)
- [ ] WebSocket para alertas em tempo real
- [ ] Mobile app (Flutter) para monitoramento
- [ ] CLI tool (Typer) para gerenciar via terminal

### 🌍 Internacionalização

- [ ] Suporte a múltiplos idiomas (i18n)
- [ ] Timezone handling (logs de diferentes fusos)
- [ ] Documentação em inglês

### 💡 Features Experimentais

- [ ] Auto-remediation (bloquear IP automaticamente)
- [ ] Honeypot integration (detectar scanners)
- [ ] Behavioral analysis (perfil de usuário normal)
- [ ] Zero-day detection (p(Local Development)
- **Status:** Em desenvolvimento ativo - Fase 1: Fundação (Semana 1-2)
- **Última atualização:** 16 Janeiro 2026  
- **Próxima release:** v1.1 (Deploy + Networking - Semana 3)
- **Roadmap:** Seguindo plano DevSecOps "Do Estágio à Especialização"

**📅 Timeline:**
- ✅ Semana 1-2 (7-20 Jan): Projeto base, testes, documentação
- 🔄 Semana 3 (21-27 Jan): Deploy em produção + Networking presencial
- ⏳ Semana 4-5 (28 Jan - 9 Fev): CI/CD, otimizações, 2º projeto
**🟢 Status do Projeto**

- **Versão Atual:** v1.0.0  
- **Status:** Em desenvolvimento ativo  
- **Última atualização:** 16 Janeiro 2026  
- **Próxima release:** v1.1 (Autenticação JWT + Rate Limiting)

**Contribuições são bem-vindas!** 🤝 Abra issues ou PRs no GitHub.

## 📚 Aprendendo Mais

Este projeto é perfeito para aprender:

1. **FastAPI** - Como criar APIs REST modernas
2. **SQLAlchemy** - ORM para trabalhar com bancos de dados
3. **SQLite** - Banco de dados simples e eficiente
4. **Regex** - Detecção de padrões em texto
5. **Docker** - Containerização de aplicações
6. **Pydantic** - Validação de dados
7. **Pytest** - Testes automatizados

### Implementado até agora:

- [x] API REST com FastAPI
- [x] Detecção de 3 tipos de ameaças (força bruta, usuário inválido, sudo abuse)
- [x] Regex avançado para análise de logs
- [x] Banco de dados SQLite com 2 tabelas
- [x] Docker + docker-compose
- [x🎯 Próximos Passos (Seguindo Roadmap DevSecOps):

**Semana 3 (21-27 Jan) - Deploy + Networking:**
- [ ] Deploy em Railway/Render (URL pública)
- [ ] Networking presencial no Parque Tecnológico SJC
- [ ] Portfolio profissional com projeto deployado

**Semana 4-5 (28 Jan - 9 Fev) - Otimização:**
- [ ] GitHub Actions (CI/CD automático)
- [ ] Badge "Tests Passing" no README
- [ ] 2º projeto: CVE Scanner CLI

**Fase 2 (Fev-Jun) - Consolidação:**
- [ ] Certificação: CompTIA Security+ ou Google Cybersecurity
- [ ] Projeto avançado: API de Hardening Automatizado
- [ ] Contribuições open sourcev1.1):

- [ ] Autenticação JWT
- [ ] Rate limiting avançado
- [ ] CI/CD com GitHub Actions
- [ ] Dashboard web com React
- [ ] Deploy em produção

**Veja o [Roadmap completo](#-roadmap--melhorias-futuras) para mais detalhes**

- [ ] Autenticação JWT
- [ ] Rate limiting avançado
- [ ] CI/CD com GitHub Actions
- [ ] Dashboard web com React
- [ ] Deploy em produção

**Veja o [Roadmap completo](#-roadmap--melhorias-futuras) para mais detalhes**

## 🤝 Contribuindo

Este é um projeto pessoal de portfólio, mas sugestões e feedback são bem-vindos!
Abra uma issue no GitHub se tiver ideias de melhorias.

## 📝 Licença

MIT License - veja [LICENSE](LICENSE) para detalhes.

## 👤 Autor

**Ivan Suiyama**
- GitHub: [@IvanSuiyama](https://github.com/IvanSuiyama)
- Projeto: [security-log-analyzer](https://github.com/IvanSuiyama/security-log-analyzer)

---

⭐ Se esse projeto te ajudou, deixe uma estrela no GitHub!
