# PsiDoc — Sistema de Gestão para Clínica de Psicologia (TP3)

Aplicação em Python integrada ao banco de dados **PsiDoc** (desenvolvido no Trabalho Prático 2),
seguindo a arquitetura de referência da disciplina (`fbd2026-cli-api`): **SQL explícito com
Psycopg 3** (sem ORM), **transações controladas pela aplicação**, **validação de entrada com
Pydantic** (mensagens em português) e **duas interfaces sobre o mesmo núcleo** — linha de comando
(`argparse`) e API web (`FastAPI`).

O banco de dados pode rodar localmente, na nuvem ou via Docker Compose: a aplicação lê apenas as
variáveis `PG*` do ambiente (ou do arquivo `.env`), sem credenciais no código.

## Pré-requisitos

- [uv](https://docs.astral.sh/uv/): gerencia o projeto, as dependências (`pyproject.toml` e
  `uv.lock`) e o Python `3.12` (`.python-version`).
- Um servidor PostgreSQL 14 ou superior: local, na nuvem ou em contêiner com Docker Compose.

## Instalação e configuração do `.env`

```bash
cd trabalho_pratico_3
uv sync --locked
cp .env.example .env
```

Edite o arquivo `.env` com os dados do seu PostgreSQL e defina uma senha segura. O mesmo arquivo
`.env` é lido automaticamente pela aplicação (`python-dotenv`, com `override=False`) e pelo
Docker Compose.

Variáveis suportadas:

- `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, `PGPASSWORD`: conexão padrão `libpq`.
- `PGSSLMODE=require`: obrigatório em servidores na nuvem (Neon, Supabase, RDS etc.).
- `PGCONNECT_TIMEOUT`: tempo limite de conexão em segundos (padrão: `5`).
- `POOL_MAX`: tamanho máximo do pool de conexões (padrão: `10`).
- `PREPARE_THRESHOLD=off`: desliga o preparo automático de comandos ao usar poolers em modo
  transação na nuvem (padrão: `5`).

## Onde fica o banco

| Modo                | Banco                    | Aplicação       | Como subir                                       |
| ------------------- | ------------------------ | --------------- | ------------------------------------------------ |
| Local               | PostgreSQL na máquina    | `uv run`        | serviço PostgreSQL local                         |
| Nuvem               | Neon, Supabase, RDS etc. | `uv run`        | configurar `PG*` e `PGSSLMODE=require` no `.env` |
| Docker (só o banco) | contêiner `db`           | `uv run`        | `docker compose up -d db`                        |
| Docker (tudo)       | contêiner `db`           | contêiner `app` | `docker compose up -d`                           |

## Criação do esquema e povoamento

Com o servidor PostgreSQL acessível, crie o esquema e, opcionalmente, carregue os dados iniciais
do Trabalho Prático 2:

```bash
uv run psidoc banco criar     # cria o banco (se não existir) e o esquema numa única transação
uv run psidoc banco povoar    # carrega os dados iniciais do TP2 numa única transação (opcional)
```

Ambos são **tudo ou nada** (uma única transação cada) e recusam sobrescrever estruturas ou duplicar
dados existentes sem confirmação explícita:

| Comando                               | Efeito                                                              |
| ------------------------------------- | ------------------------------------------------------------------- |
| `uv run psidoc banco criar --recriar` | remove tipos, tabelas, triggers e visões e recria do zero           |
| `uv run psidoc banco povoar --limpar` | executa `TRUNCATE ... RESTART IDENTITY` e recarrega os dados do TP2 |

Se a CLI ou a API forem acionadas antes de `psidoc banco criar`, a aplicação informa que o esquema
ainda não foi criado (na API, com status HTTP `503`).

## Uso com Docker Compose

O `compose.yaml` define dois serviços:

- `db`: PostgreSQL 17 com volume persistente (`pgdata`) e verificação de saúde (`pg_isready`).
- `app`: imagem construída pelo `Dockerfile` com `uv sync --locked --no-dev`, que só sobe após
  `db` atingir `service_healthy` (`depends_on`), acessa o banco pelo nome interno do serviço
  (`PGHOST=db`, `PGPORT=5432`) e publica a API FastAPI na porta `8000`.

```bash
cp .env.example .env                             # ajuste PGPASSWORD antes de subir
docker compose up -d --build                     # sobe db e app (API em http://localhost:8000/docs)
docker compose exec app psidoc banco criar       # cria tabelas, restrições, triggers e visões
docker compose exec app psidoc banco povoar      # carrega dados iniciais do TP2 (opcional)
docker compose exec app psidoc relatorio resumo-especialidades --min-agendamentos 0
```

Para usar apenas a CLI de forma pontual sem manter a API rodando:

```bash
docker compose up -d db
docker compose run --rm app psidoc banco criar
docker compose run --rm app psidoc paciente listar --municipio Quixadá
```

Para encerrar os contêineres (ou apagar também o volume de dados):

```bash
docker compose down        # mantém o volume pgdata
docker compose down -v     # remove contêineres e apaga os dados do volume
```

## Execução pela linha de comando (CLI)

A CLI usa `argparse`, aceita `--json` antes do subcomando para saída em JSON e devolve códigos de
saída distintos:

- `0`: sucesso
- `1`: erro de validação (Pydantic), erro de regra/domínio ou esquema ausente
- `2`: uso incorreto dos argumentos (`argparse`)
- `3`: banco de dados indisponível (`OperationalError` ou `PoolTimeout`)

```bash
uv run psidoc --help
```

### CRUD de Endereços, Especialidades, Pacientes e Agendamentos

```bash
# Endereços
uv run psidoc endereco criar --logradouro "Rua das Flores" --numero 120 --bairro Centro --municipio Sobral --estado ce --cep 62010-000
uv run psidoc endereco listar --municipio Quixadá --limite 5 --pagina 1
uv run psidoc endereco obter 1
uv run psidoc endereco atualizar 15 --numero 125 --complemento "Sala 2"
uv run psidoc endereco remover 15

# Especialidades
uv run psidoc especialidade criar --nome "Psicologia Jurídica"
uv run psidoc especialidade listar --nome Psicologia --limite 10 --pagina 1
uv run psidoc especialidade atualizar 11 --nome "Psicologia Forense"
uv run psidoc especialidade remover 11

# Pacientes (aceita --id ou --cpf)
uv run psidoc paciente criar --endereco-id 1 --nome "Clara Nunes Mendes" --nascimento 1995-04-10 --cpf 529.982.247-25 --genero FEMININO --telefone "(88) 99999-1234"
uv run psidoc paciente obter --cpf 298.369.579-44
uv run psidoc paciente obter --id 4
uv run psidoc paciente listar --municipio Quixadá --ativo --limite 5 --pagina 1
uv run psidoc paciente atualizar --cpf 52998224725 --telefone "(88) 98888-0000"
uv run psidoc paciente remover --id 15

# Agendamentos e operações transacionais
uv run psidoc agendamento criar --paciente-cpf 298.369.579-44 --disponibilidade 1 --vinculo-especialidade 1 --valor 190,00 --data 2026-11-16 --inicio 10:00 --fim 10:50 --forma-pagamento CREDITO --parcelas 2
uv run psidoc agendamento listar --status AGENDADO --limite 10 --pagina 1
uv run psidoc agendamento atualizar 33 --valor 200,00
uv run psidoc agendamento atender 33 --presenca PRESENTE --inicio-real 2026-11-16T10:02:00-03:00 --fim-real 2026-11-16T10:52:00-03:00 --evolucao "Boa adesão terapêutica." --pago
uv run psidoc agendamento cancelar 26
```

### Relatórios (10 consultas e 2 visões do TP2)

```bash
uv run psidoc relatorio faturamento-psicologos --min-agendamentos 0
uv run psidoc relatorio pacientes-sem-prontuario --municipio Fortaleza
uv run psidoc relatorio sessoes-sem-evolucao
uv run psidoc relatorio taxa-faltas --min-sessoes 2
uv run psidoc relatorio inadimplentes
uv run psidoc relatorio psicologos-especialidades --especialidade Neuropsicologia "Psicologia Infantil"
uv run psidoc relatorio ocupacao-janelas --max-agendamentos 0
uv run psidoc relatorio menores-responsaveis --min-responsaveis 0
uv run psidoc relatorio resumo-especialidades --min-agendamentos 0
uv run psidoc relatorio financeiro-mensal --mes 2026-10
```

### Exemplos reais de saída

```text
$ uv run psidoc banco criar
Banco psidoc criado. Esquema, triggers e visões criados.

$ uv run psidoc banco povoar
Dados iniciais do TP2 carregados (14 pacientes, 10 psicólogos, 32 agendamentos).

$ uv run psidoc paciente listar --municipio Quixadá --limite 5
id  cpf          nome                    data_nascimento  telefone         esta_ativo  genero     municipio  estado  status_prontuario
--  -----------  ----------------------  ---------------  ---------------  ----------  ---------  ---------  ------  -----------------
4   29836957944  Ana Beatriz Costa       18/05/1994       (88) 99266-3797  Sim         FEMININO   Quixadá    CE      EM_ATENDIMENTO
6   70283822228  Fernanda Ribeiro Gomes  14/01/1991       (88) 99777-4088  Sim         FEMININO   Quixadá    CE      EM_ATENDIMENTO
3   75475177902  João Pedro Santos       02/11/2010       (88) 98052-9362  Sim         MASCULINO  Quixadá    CE      EM_ATENDIMENTO
1   62294866282  Lucas Almeida Rocha     12/03/2015       (88) 98595-2383  Sim         MASCULINO  Quixadá    CE      EM_ATENDIMENTO
2   60161055036  Maria Eduarda Lima      25/07/2012       (88) 99065-4222  Sim         FEMININO   Quixadá    CE      EM_ATENDIMENTO

$ uv run psidoc relatorio ocupacao-janelas --max-agendamentos 0
disponibilidade_id  psicologo                 dia_semana  inicio  fim    total_agendamentos  sessoes_realizadas  sessoes_futuras  cancelamentos
------------------  ------------------------  ----------  ------  -----  ------------------  ------------------  ---------------  -------------
14                  Beatriz Holanda Sampaio   QUINTA      14:00   18:00  0                   0                   0                0
10                  Larissa Monteiro Alencar  SEXTA       14:00   18:00  0                   0                   0                0

$ uv run psidoc relatorio resumo-especialidades --min-agendamentos 0
especialidade_id  especialidade                     total_agendamentos  concluidos  presentes_sem_evolucao  receita_paga  receita_em_aberto
----------------  --------------------------------  ------------------  ----------  ----------------------  ------------  -----------------
1                 Psicologia Clínica                10                  7           2                       710,00        890,00
3                 Psicologia Infantil               8                   4           0                       320,00        640,00
2                 Neuropsicologia                   4                   3           0                       500,00        490,00
8                 Terapia de Casal e Família        3                   2           0                       220,00        220,00
7                 Psicologia Hospitalar             2                   1           0                       200,00        200,00
9                 Psicologia do Esporte             2                   2           0                       210,00        0
5                 Terapia Cognitivo-Comportamental  2                   2           0                       390,00        0
4                 Psicologia Escolar                1                   1           0                       150,00        0
6                 Psicologia Organizacional         0                   0           0                       0             0
10                Psicologia Social                 0                   0           0                       0             0

$ uv run psidoc agendamento criar --paciente-id 1 --disponibilidade 1 --vinculo-especialidade 1 --valor 180,00 --data 2026-11-16 --inicio 10:00 --fim 10:50
Erro: Paciente (id 1) possui 1 cobrança(s) atrasada(s) em aberto; regularize antes de agendar

$ uv run psidoc agendamento criar --paciente-cpf 298.369.579-44 --disponibilidade 1 --vinculo-especialidade 1 --valor 190,00 --data 2026-11-16 --inicio 10:00 --fim 10:50 --forma-pagamento CREDITO --parcelas 2
agendamento_id            33
data_agendamento          16/11/2026
dia_semana                SEGUNDA
hora_inicio               10:00
hora_fim                  10:50
status_agendamento        AGENDADO
...
pagamento_id              28
forma_pagamento           CREDITO
status_pagamento          PENDENTE
quantidade_parcelas       2
```

## Execução pela API Web (FastAPI)

```bash
uv run fastapi dev src/psidoc/api.py
```

A documentação interativa OpenAPI fica disponível em <http://127.0.0.1:8000/docs>.

| Método e rota                                                              | Operação                                                             |
| -------------------------------------------------------------------------- | -------------------------------------------------------------------- |
| `POST /enderecos`, `GET /enderecos?municipio=...&limite=20&pagina=1`       | criar e listar endereços                                             |
| `GET`, `PATCH`, `DELETE /enderecos/{id}`                                   | obter, atualizar parcialmente e remover endereço                     |
| `POST /especialidades`, `GET /especialidades?nome=...`                     | criar e listar especialidades                                        |
| `GET`, `PATCH`, `DELETE /especialidades/{id}`                              | obter, atualizar e remover especialidade                             |
| `POST /pacientes`, `GET /pacientes?nome=...&municipio=...&esta_ativo=true` | criar e listar pacientes                                             |
| `GET`, `PATCH`, `DELETE /pacientes/{id}`                                   | CRUD de paciente pelo id                                             |
| `GET`, `PATCH`, `DELETE /pacientes/cpf/{cpf}`                              | CRUD de paciente pela chave natural (CPF)                            |
| `POST /agendamentos`, `GET /agendamentos?status=AGENDADO`                  | criar consulta + cobrança (transação) e listar                       |
| `GET`, `PATCH`, `DELETE /agendamentos/{id}`                                | obter, reagendar parcialmente e remover                              |
| `POST /agendamentos/{id}/cancelamento`                                     | cancelar consulta e remover cobrança em aberto (transação)           |
| `POST /agendamentos/{id}/atendimento`                                      | concluir consulta, registrar sessão, evolução e quitação (transação) |
| `GET /relatorios/faturamento-psicologos?min_agendamentos=0`                | Relatório 1 (LEFT JOIN + GROUP BY + HAVING)                          |
| `GET /relatorios/pacientes-sem-prontuario?municipio=Fortaleza`             | Relatório 2 (anti-join)                                              |
| `GET /relatorios/sessoes-sem-evolucao?psicologo_id=1`                      | Relatório 3 (pendências de evolução)                                 |
| `GET /relatorios/taxa-faltas?min_sessoes=2`                                | Relatório 4 (taxa de faltas)                                         |
| `GET /relatorios/inadimplentes`                                            | Relatório 5 (subquery aninhada no HAVING)                            |
| `GET /relatorios/psicologos-especialidades?especialidade=Neuropsicologia`  | Relatório 6 (subqueries com `ANY` e `string_agg`)                    |
| `GET /relatorios/ocupacao-janelas?max_agendamentos=0`                      | Relatório 7 (LEFT JOIN + GROUP BY + HAVING)                          |
| `GET /relatorios/menores-responsaveis?min_responsaveis=0`                  | Relatório 8 (LEFT JOIN + GROUP BY + HAVING)                          |
| `GET /relatorios/resumo-especialidades?min_agendamentos=0`                 | Relatório 9 (Visão `v_agenda_detalhada` + LEFT JOIN + HAVING)        |
| `GET /relatorios/financeiro-mensal?mes=2026-10`                            | Relatório 10 (Visão `v_financeiro_mensal_psicologo`)                 |

Exemplo de requisição `POST /agendamentos`:

```bash
curl -s -X POST http://127.0.0.1:8000/agendamentos \
  -H "Content-Type: application/json" \
  -d '{
    "paciente": {"cpf": "298.369.579-44"},
    "disponibilidade_id": 1,
    "vinculo_especialidade_id": 1,
    "valor_cobrado": "190.00",
    "data_agendamento": "2026-11-16",
    "hora_inicio": "10:00",
    "hora_fim": "10:50",
    "forma_pagamento": "CREDITO",
    "quantidade_parcelas": 2
  }'
```

Status HTTP retornados em caso de erro (sempre no formato `{"erros": [...]}` em português):

- `404`: recurso não encontrado (`NaoEncontrado`)
- `409`: violação de unicidade (`Duplicidade`) ou integridade referencial (`ReferenciaInvalida`)
- `422`: validação Pydantic (`RequestValidationError`/`ValidationError`), dados inválidos ou regra de negócio violada (`DadosInvalidos`/`RegraViolada`)
- `503`: esquema ainda não criado (`UndefinedTable`) ou banco indisponível

## Testes automatizados e verificação de código

```bash
uv run pytest -v
uv run ruff check .
```

Os testes rodam contra um **PostgreSQL real** configurado pelas mesmas variáveis `PG*` do `.env`:

1. Criam bancos descartáveis `psidoc_teste_<hex>` por sessão (removidos automaticamente ao final).
2. Testam criação do esquema, recriação, povoamento e rollback em falhas no meio da execução (`tests/test_banco.py`).
3. Testam repositórios em transações sempre revertidas (`tests/test_repositorios.py`).
4. Testam CRUD de todas as 4 entidades, as 3 operações transacionais (incluindo rollback verificado quando há erro no meio), tradução de erros `UNIQUE`/`FK`/`RESTRICT`/`CHECK`/triggers e todos os 10 relatórios (`tests/test_servicos.py`).
5. Testam ambas as interfaces ponta a ponta (`tests/test_api.py` e `tests/test_cli.py`) e a validação pura (`tests/test_validacao.py`).

O usuário definido em `.env` precisa de permissão `CREATEDB` para criar o banco descartável dos testes (o usuário criado pelo Docker Compose já possui essa permissão).

## Estrutura do projeto

```text
trabalho_pratico_3/
├── pyproject.toml           # metadados, dependências, script `psidoc` e ruff/pytest
├── uv.lock                  # versões exatas das dependências
├── .python-version          # Python 3.12
├── .env.example             # modelo de variáveis PG* sem senha real
├── compose.yaml             # serviços db (PostgreSQL 17) e app (API + CLI)
├── Dockerfile               # imagem construída com uv a partir do uv.lock
├── .dockerignore
├── README.md
├── divisao_tarefas.txt
├── src/psidoc/
│   ├── cli.py               # interface de linha de comando (argparse, sem SQL)
│   ├── api.py               # interface web (FastAPI, sem SQL)
│   ├── config.py            # leitura de variáveis PG* e .env (override=False)
│   ├── db.py                # ConnectionPool do Psycopg 3
│   ├── banco.py             # criação do banco, esquema e povoamento transacional
│   ├── dto.py               # modelos de entrada (Pydantic) e saída (dataclasses)
│   ├── validacao.py         # CPF, CEP, UF, decimal brasileiro e escape de LIKE
│   ├── erros.py             # exceções de domínio e tradução de erros PostgreSQL
│   ├── mensagens.py         # tradução dos erros Pydantic para português
│   ├── sql/                 # 01_esquema, 02_visoes, 03_dados_exemplo, limpar_dados, remover
│   ├── consultas/           # todos os arquivos .sql das operações e relatórios + sql_de()
│   ├── repositorios/        # endereco, especialidade, paciente, agendamento, relatorio
│   └── servicos/            # regras de negócio e fronteiras de transação
└── tests/
    ├── conftest.py
    ├── test_validacao.py
    ├── test_banco.py
    ├── test_repositorios.py
    ├── test_servicos.py
    ├── test_api.py
    └── test_cli.py
```

## Decisões de projeto

- **Migração de chaves substitutas para `BIGINT GENERATED ALWAYS AS IDENTITY`**: no TP2, as tabelas
  usavam `UUID`. Seguindo a recomendação da disciplina, as entidades principais passaram a usar
  `id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY`, preservando todas as chaves naturais como
  `UNIQUE` (`paciente.cpf`, `usuario.cpf`, `lower(usuario.email)`, `psicologo.numero_crp`,
  `especialidade.nome`, `responsavel_legal.cpf`). As tabelas de especialização (`psicologo`,
  `gestor`) mantêm `usuario_id` como PK/FK 1:1 e `vinculo_paciente_responsavel` mantém chave
  composta `(paciente_id, responsavel_id)`. No povoamento (`03_dados_exemplo.sql`), os ids `1..N`
  são preservados com `OVERRIDING SYSTEM VALUE` seguidos de `setval(...)`.
- **Portabilidade local / nuvem / Docker**: os comandos `CREATE DATABASE`, `\connect` e
  `CREATE ROLE` com senhas fixas do TP2 foram removidos de `01_esquema.sql`. A criação do banco
  (quando necessária) ocorre fora de transação em `banco.py`, permitindo executar exatamente o
  mesmo código em bancos gerenciados na nuvem (que não permitem criar roles) e no Docker.
- **SQL 100% em arquivos `.sql` e zero ORM**: todas as consultas — inclusive os templates de busca
  dinâmica e `UPDATE` parcial compostos com `psycopg.sql.SQL`, `sql.Identifier` e
  `sql.Placeholder` sobre listas brancas — ficam em `src/psidoc/consultas/*.sql`.
- **Tradução de `RestrictViolation` (`23001`) e triggers nomeados (`23514`)**: como o esquema do
  TP2 define chaves estrangeiras com `ON DELETE RESTRICT`, exclusões bloqueadas no PostgreSQL
  disparam `RestrictViolation` (`23001`), além de `ForeignKeyViolation` (`23503`) em inserções com
  chave inexistente; ambos são traduzidos para `ReferenciaInvalida` (HTTP `409`). Os triggers
  PL/pgSQL (`fn_agendamento_valida`, `fn_usuario_total`) usam `USING ERRCODE = '23514',
CONSTRAINT = '...'`, permitindo tradução determinística pelo dicionário `MENSAGENS` em `erros.py`.
- **Três operações transacionais multi-tabela**:
  1. `AgendamentoServico.criar`: bloqueia a linha do paciente (`SELECT ... FOR UPDATE`), valida
     paciente ativo, ausência de cobranças `ATRASADO`, psicólogo ativo e ausência de sobreposição
     de intervalos de horário (para paciente e psicólogo), e insere `agendamento` + `pagamento`
     numa única transação.
  2. `AgendamentoServico.cancelar`: bloqueia o agendamento (`FOR UPDATE`), verifica status
     `AGENDADO` e pagamento não quitado, remove o pagamento pendente e marca o agendamento como
     `CANCELADO` com `cancelado_em = NOW()` atomicamente.
  3. `AgendamentoServico.registrar_atendimento`: bloqueia o agendamento (`FOR UPDATE`), atualiza
     para `CONCLUIDO`, insere `sessao_atendimento`, valida que `evolucao_psicologica` não pode ser
     registrada para `AUSENTE` (revertendo tudo em caso de erro) e opcionalmente quita o pagamento.
- **Junções externas com `GROUP BY` e `HAVING`**: os relatórios `ocupacao-janelas`,
  `resumo-especialidades`, `faturamento-psicologos` e `menores-responsaveis` usam `LEFT JOIN` com
  `COUNT(coluna_da_direita)` e `HAVING`, preservando registros sem par (como as janelas ociosas 10
  e 14 e as especialidades _Psicologia Organizacional_ e _Psicologia Social_ com zero consultas).

## Limitações conhecidas

- A paginação das listagens usa `LIMIT`/`OFFSET`, simples para CLI e API; em tabelas de grande
  volume, paginação por chave (_keyset_) seria mais eficiente.
- As regras de negócio implementadas na camada de serviços (bloqueio por cobrança atrasada,
  detecção de intervalos sobrepostos e proibição de evolução em caso de falta) aplicam-se a
  escritas feitas pela aplicação; clientes escrevendo SQL direto no banco não passam por elas.
- A API não implementa autenticação nem controle de perfis de usuário.
