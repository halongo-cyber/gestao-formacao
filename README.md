# Gestão de Formação — Município de Vila Verde

Sistema de gestão do ciclo de formação profissional dos trabajadores municipais.

## Funcionalidades

- **Levantamento anual de necessidades** — inquérito participado por todos os trabalhadores
- **Validação hiérarchica** — aprovação/rejeição das necessidades pelo superior hierárquico
- **Ações de formação** — definição de ações baseadas nas necessidades diagnosticadas
- **Calendarização de sessões** — agendamento de datas, locais e formadores
- **Turmas e inscrições** — gestão de formandos por ação
- **Materiais pedagógicos** — disponibilização de documentos por ação
- **Folhas de presenças** — registo de presença/ausência por sessão
- **Certificados** — emissão após conclusão com aproveitamento
- **Avaliações** — três tipos: aprendizagens, satisfação e transferência de conhecimentos

## Stack Tecnológica

- **Backend:** Python 3.12 + FastAPI
- **Base de dados:** PostgreSQL 16
- **ORM:** SQLAlchemy 2.0
- **Migrations:** Alembic
- **Validação:** Pydantic v2

## Modelo de Dados

```
Departamento ──< Trabalhador ──< RespostaLevantamento >── Levantamento
                     │                      │
                     │                      └──< NecessidadeFormacao ──< ValidacaoNecessidade
                     │                              │
                     │                              └──< AcaoFormacao ──< Sessao
                     │                              │         │
                     │                              │         └──< Turma ──< Inscricao ──< Certificado
                     │                              │                   │         └──< Avaliacao
                     │                              │                   └──< FolhaPresencas ──< Presenca
                     │                              └──< MaterialPedagogico
                     └──< Inscricao
```

## Como Executar

### Pré-requisitos
- Python 3.12+
- Docker (para PostgreSQL) ou PostgreSQL local

### 1. Clone e instale dependências
```bash
git clone <url-do-repositorio>
cd gestao-formacao-vilaverde
pip install -r requirements.txt
```

### 2. Configure a base de dados
```bash
cp .env.example .env
# Edite .env se necessário
```

### 3. Inicie o PostgreSQL
```bash
docker compose up -d
```

### 4. Execute as migrations
```bash
alembic upgrade head
```

### 5. Inicie a API
```bash
uvicorn app.main:app --reload
```

A API estará disponível em `http://localhost:8000`
- Documentação interativa (Swagger): `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Endpoints Principais

| Recurso | Endpoint |
|---------|----------|
| Departamentos | `/api/v1/departamentos/` |
| Trabalhadores | `/api/v1/trabalhadores/` |
| Levantamentos | `/api/v1/levantamentos/` |
| Respostas | `/api/v1/respostas-levantamento/` |
| Necessidades | `/api/v1/necessidades/` |
| Validações | `/api/v1/validacoes/` |
| Ações de Formação | `/api/v1/acoes/` |
| Sessões | `/api/v1/sessoes/` |
| Turmas | `/api/v1/turmas/` |
| Inscrições | `/api/v1/inscricoes/` |
| Materiais | `/api/v1/materiais/` |
| Folhas de Presenças | `/api/v1/folhas-presencas/` |
| Presenças | `/api/v1/presencas/` |
| Certificados | `/api/v1/certificados/` |
| Avaliações | `/api/v1/avaliacoes/` |

## Estrutura do Projeto

```
├── alembic/              # Migrations da base de dados
├── alembic.ini
├── app/
│   ├── models/           # Modelos SQLAlchemy
│   ├── routers/          # Endpoints da API
│   ├── schemas/          # Schemas Pydantic
│   ├── config.py         # Configurações
│   ├── database.py       # Ligação à BD
│   └── main.py           # Aplicação FastAPI
├── docker-compose.yml    # PostgreSQL
├── requirements.txt
└── .env.example
```
