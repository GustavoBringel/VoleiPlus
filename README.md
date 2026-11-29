# Vôlei+ — Gestão e Desenvolvimento Esportivo

Solução web/mobile para ajudar equipes e projetos de voleibol de Palmas-TO a organizar atletas, treinos, presenças e avaliações, e a acompanhar a evolução de cada atleta ao longo do tempo.

> Projeto de extensão da disciplina **Prática Extensionista I** (UFT, 2026/2).

---

## 📋 Sumário

- [Tecnologias](#tecnologias)
- [Pré-requisitos](#pré-requisitos)
- [Instalação](#instalação)
- [Configuração](#configuração)
- [Banco de Dados](#banco-de-dados)
- [Executando](#executando)
- [Testes](#testes)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Documentação](#documentação)
- [Equipe](#equipe)
- [Licença](#licença)

---

## 🛠 Tecnologias

| Camada | Tecnologia |
|--------|------------|
| **Linguagem** | Python 3.12+ |
| **Framework API** | FastAPI 0.115+ |
| **Banco de Dados** | PostgreSQL 16 |
| **ORM** | SQLAlchemy 2.0 |
| **Migrações** | Alembic |
| **Autenticação** | JWT (python-jose) + bcrypt (passlib) |
| **Validação** | Pydantic 2 |
| **Testes** | pytest + httpx |
| **Lint/Format** | Ruff + Black |
| **Type Checking** | mypy |
| **Containerização** | Docker + Docker Compose |

---

## 📦 Pré-requisitos

- **Python 3.12+** (recomendado 3.12 ou 3.13)
- **PostgreSQL 16+** (local ou via Docker)
- **Git**
- **Make** (opcional, para usar `Makefile`)

---

## ⚙️ Instalação

### 1. Clone o repositório
```bash
git clone https://github.com/seu-usuario/voleiPlus.git
cd voleiPlus
```

### 2. Crie ambiente virtual e instale dependências
```bash
# Linux/macOS
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Windows (PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

### 3. Configure variáveis de ambiente
```bash
cp .env.example .env
# Edite .env com suas configurações
```

---

## 🔧 Configuração

Edite o arquivo `.env` com suas configurações:
| Documento                                | Conteúdo                                                                             |
| ---------------------------------------- | ------------------------------------------------------------------------------------ |
| [docs/descoberta.md](docs/descoberta.md) | Diagnóstico com a comunidade: roteiros, registros e necessidades identificadas       |
| [docs/requisitos.md](docs/requisitos.md) | Perfis, requisitos funcionais e não funcionais, regras de negócio e priorização      |
| [docs/api.md](docs/api.md)               | Rascunho do contrato entre o front-end e o back-end                                  |
| [docs/manual.md](docs/manual.md)         | Guia de uso do front-end (versão de trabalho)                                        |
| [docs/prototypes.md](docs/prototypes.md) | Fluxos e acesso ao protótipo navegável local                                         |
| [CONTRIBUTING.md](CONTRIBUTING.md)       | Guia de contribuição: branches, commits, pull requests, revisão e cuidados com dados |
| [issues.md](issues.md)                   | Backlog de issues por milestone, com responsável e critérios de aceite               |

```env
# Banco de Dados (PostgreSQL)
DATABASE_URL=postgresql://volei_user:volei_pass@localhost:5432/volei_plus

# Segurança
SECRET_KEY=gere-uma-chave-secreta-forte-com-openssl-rand-base64-32
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# Aplicação
APP_NAME=Vôlei+
APP_ENV=development
DEBUG=true
API_V1_PREFIX=/api/v1

# CORS (origens permitidas para o frontend)
CORS_ORIGINS=["http://localhost:3000", "http://localhost:5173"]
```

> **Dica:** Gere `SECRET_KEY` com: `openssl rand -base64 32` ou `python -c "import secrets; print(secrets.token_urlsafe(32))"`

---

## 🗄 Banco de Dados

### Opção A: PostgreSQL Local
1. Instale PostgreSQL 16+
2. Crie usuário e banco:
```sql
CREATE USER volei_user WITH PASSWORD 'volei_pass';
CREATE DATABASE volei_plus OWNER volei_user;
GRANT ALL PRIVILEGES ON DATABASE volei_plus TO volei_user;
```
Stack definida na issue #1 (back-end e front-end em projetos separados):

| Camada                            | Tecnologia                                      | Situação                                 |
| --------------------------------- | ----------------------------------------------- | ---------------------------------------- |
| Back-end                          | Python com FastAPI                              | Definido                                 |
| Acesso a dados                    | SQLAlchemy e migrações com Alembic              | Definido                                 |
| Banco de dados                    | PostgreSQL                                      | Definido (plano de trabalho)             |
| Front-end                         | React com Vite                                  | Definido                                 |
| Linguagem do front-end            | JavaScript                                      | Definido                                 |
| Validação                         | Pydantic (back-end)                             | Padrão do FastAPI                        |
| Autenticação                      | JWT, com hash seguro de senha                   | Definido (biblioteca de hash a escolher) |
| Testes                            | pytest (back-end)                               | Definido                                 |
| Testes do front-end               | Vitest                                          | Definido                                 |
| Lint e formatação                 | Ruff (back-end) e ESLint + Prettier (front-end) | Definido                                 |
| Gráficos                          | Recharts                                        | Definido                                 |
| Hospedagem do front-end           | Vercel                                          | Definido                                 |
| Hospedagem do back-end e do banco | Railway                                         | Definido (configuração na issue #29)     |
| Versionamento                     | Git e GitHub                                    | Definido                                 |

O FastAPI gera a documentação da API automaticamente (OpenAPI), que serve de base para o contrato da issue #5.

## Como executar

**Pré-requisitos:** Node.js 22 e npm

**Front-end** (`frontend/`)

1. Instalar as dependências:
   ```bash
   cd frontend
   npm install
   ```
2. Copiar `.env.example` para `.env` e informar o endereço da API:
   ```bash
   cp .env.example .env
   # Editar .env com a URL da API (ex: VITE_API_URL=http://localhost:8000/api/v1)
   ```
3. Iniciar o servidor de desenvolvimento do Vite:

   ```bash
   npm run dev
   ```

   A aplicação estará disponível em `http://localhost:5173`

4. Rodar os testes:

   ```bash
   npm run test
   ```

5. Rodar o linter:

   ```bash
   npm run lint
   ```

6. Formatar o código com Prettier:

   ```bash
   npm run format
   ```

7. Build de produção:
   ```bash
   npm run build
   ```
   Os arquivos otimizados serão gerados na pasta `dist/`.

**Back-end** (`backend/`)

_EM DESENVOLVIMENTO - aguardando issue #3_

1. Criar e ativar o ambiente virtual e instalar as dependências.
2. Copiar `.env.example` para `.env` e preencher a conexão com o banco.
3. Aplicar as migrações do Alembic.
4. Iniciar a API (a documentação interativa fica em `/docs`).
5. Rodar os testes com `pytest`.

### Opção B: Docker (recomendado para desenvolvimento)
```bash
# Sobe apenas o banco
docker compose up -d db

# Ou sobe tudo (API + banco)
docker compose up -d
```

### Migrações (Alembic)
```bash
# Aplica todas as migrações
alembic upgrade head

# Cria nova migração após alterar models
alembic revision --autogenerate -m "descrição da mudança"

# Reverte última migração
alembic downgrade -1

# Ver histórico
alembic history
.
├── README.md
├── CONTRIBUTING.md
├── issues.md
├── docs/
│   ├── descoberta.md
│   ├── api.md
│   ├── manual.md
│   └── requisitos.md
├── backend/     # FastAPI, SQLAlchemy e Alembic
└── frontend/    # React com Vite
```

---

## 🚀 Executando

### Desenvolvimento (com reload automático)
```bash
# Via Makefile
make dev
- Branch principal protegida: `develop`.
- Cada tarefa em uma branch própria (`feat/nome`, `fix/nome`, `docs/nome`).
- Alterações entram por _pull request_, revisado pelo outro integrante.
- Mensagens de commit objetivas, de preferência no padrão _Conventional Commits_ (`feat:`, `fix:`, `docs:`).
- Tarefas acompanhadas por _Issues_ ligadas aos requisitos (ex.: `RF-05`).

# Ou direto
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Produção
```bash
# Via Makefile
make run
| Nome                           | Papel                                                | GitHub                                               |
| ------------------------------ | ---------------------------------------------------- | ---------------------------------------------------- |
| Flavio Henrique Alves da Silva | Dev A: banco de dados, autenticação e API (back-end) | [@flaviohen16](https://github.com/flaviohen16)       |
| Gustavo Leite Bringel          | Dev B: telas, usabilidade e gráficos (front-end)     | [@GustavoBringel](https://github.com/GustavoBringel) |

# Ou direto
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Docker
```bash
# Build e sobe tudo
docker compose up --build -d

# Logs
docker compose logs -f api

# Para
docker compose down
```

### Acessos
- **API**: http://localhost:8000
- **Docs (Swagger)**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

---

## 🧪 Testes

```bash
# Todos os testes
make test
# ou
pytest

# Com coverage
make test-cov
# ou
pytest --cov=src --cov-report=term-missing --cov-report=html

# Testes específicos
pytest tests/test_auth.py -v
pytest tests/test_business_rules.py -v

# Modo watch (re-executa ao salvar)
pytest --watch
```

### Cobertura mínima alvo: **70%**

---

## 📁 Estrutura do Projeto

```
voleiPlus/
├── .github/
│   ├── ISSUE_TEMPLATE/      # Templates de issues
│   ├── workflows/           # CI/CD (GitHub Actions)
│   └── pull_request_template.md
├── docs/
│   ├── descoberta.md        # Diagnóstico com parceiro
│   └── requisitos.md        # Requisitos funcionais e não-funcionais
├── migrations/              # Migrações Alembic
│   ├── versions/
│   │   └── 001_initial_schema.py
│   ├── env.py
│   └── script.py.mako
├── src/
│   ├── app/
│   │   ├── api/
│   │   │   ├── deps.py          # Dependências (DB, auth, etc)
│   │   │   └── v1/              # Rotas da API v1
│   │   │       ├── auth.py      # Login, register, token
│   │   │       ├── teams.py     # CRUD equipes
│   │   │       ├── athletes.py  # CRUD atletas
│   │   │       ├── trainings.py # CRUD treinos
│   │   │       ├── attendances.py # Presença (chamada)
│   │   │       └── evaluations.py # Avaliações + evolução
│   │   ├── core/
│   │   │   ├── config.py        # Settings (Pydantic Settings)
│   │   │   ├── security.py      # Hash senha, JWT
│   │   │   └── database.py      # SQLAlchemy engine/session
│   │   ├── models/              # Models SQLAlchemy
│   │   │   ├── user.py
│   │   │   ├── team.py
│   │   │   ├── athlete.py
│   │   │   ├── training.py
│   │   │   ├── attendance.py
│   │   │   └── evaluation.py
│   │   ├── schemas/             # Schemas Pydantic (request/response)
│   │   │   ├── user.py
│   │   │   ├── team.py
│   │   │   ├── athlete.py
│   │   │   ├── training.py
│   │   │   ├── attendance.py
│   │   │   └── evaluation.py
│   │   ├── services/            # Camada de negócio
│   │   │   ├── auth_service.py
│   │   │   ├── team_service.py
│   │   │   ├── athlete_service.py
│   │   │   ├── training_service.py
│   │   │   ├── attendance_service.py
│   │   │   └── evaluation_service.py
│   │   ├── main.py              # App FastAPI
│   │   └── __init__.py
│   └── tests/                   # Testes automatizados
│       ├── conftest.py          # Fixtures pytest
│       ├── test_auth.py
│       ├── test_teams.py
│       ├── test_athletes.py
│       ├── test_trainings.py
│       ├── test_attendances.py
│       ├── test_evaluations.py
│       └── test_business_rules.py
├── .env.example                 # Exemplo de variáveis de ambiente
├── .gitignore
├── alembic.ini                  # Config Alembic
├── docker-compose.yml
├── Dockerfile
├── Makefile                     # Comandos úteis
├── pyproject.toml               # Dependências e config tools
├── CONTRIBUTING.md              # Guia de contribuição
├── issues.md                    # Backlog de issues
└── README.md                    # Este arquivo
```

---

## 📚 Documentação

| Documento | Descrição |
|-----------|-----------|
| [README.md](README.md) | Visão geral, instalação, execução |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Guia de contribuição (branches, commits, PRs, revisão) |
| [issues.md](issues.md) | Backlog completo com milestones e responsáveis |
| [docs/descoberta.md](docs/descoberta.md) | Diagnóstico com comunidade parceira |
| [docs/requisitos.md](docs/requisitos.md) | Requisitos funcionais, não-funcionais, regras de negócio |
| [API Docs (Swagger)](http://localhost:8000/docs) | Documentação interativa da API |

---

## 👥 Equipe

| Nome | Papel | GitHub | Responsabilidades |
|------|-------|--------|-------------------|
| **Flavio Henrique Alves da Silva** | Dev A (Back-end) | [@flaviohen16](https://github.com/flaviohen16) | Banco de dados, autenticação, API, migrações, testes back-end |
| **Gustavo Leite Bringel** | Dev B (Front-end) | [@GustavoBringel](https://github.com/GustavoBringel) | Telas, usabilidade, gráficos, integração front-end |

> **Regra de ouro:** Quem desenvolve não aprova o próprio PR. O outro integrante revisa.

---

## 📄 Licença

A definir.

---

## 🤝 Contribuindo

Leia o [CONTRIBUTING.md](CONTRIBUTING.md) para entender o fluxo de trabalho, padrões de commit, revisão de código e como abrir issues/PRs.

### Resumo rápido:
1. Escolha uma issue (ou crie uma) e atribua a você
2. Atualize `main` local: `git checkout main && git pull origin main`
3. Crie branch: `git checkout -b feat/nome-da-feature`
4. Desenvolva com commits pequenos (Conventional Commits)
5. Rode testes e lint: `make check`
6. Push e abra PR: `git push -u origin feat/nome-da-feature`
7. Aguarde revisão do colega
8. Merge após aprovação