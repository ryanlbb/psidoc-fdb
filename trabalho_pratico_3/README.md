# PsiDoc - TP3 (Fundamentos de Banco de Dados)

Aplicação em Python para o sistema da clínica de psicologia **PsiDoc** (do Trabalho Prático 2), usando Psycopg 3 com SQL explícito (sem ORM), validação com Pydantic e duas interfaces compartilhando os mesmos serviços: CLI (`argparse`) e API web (`FastAPI`).

## Requisitos

- `uv` (gerencia dependências e Python 3.12 via `pyproject.toml`, `uv.lock` e `.python-version`)
- PostgreSQL 14+ (local, na nuvem ou pelo Docker Compose)

## Instalação e configuração

```bash
cd trabalho_pratico_3
uv sync --locked
cp .env.example .env
```

Edite o `.env` com os dados do seu banco e troque a senha:

```env
PGHOST=localhost
PGPORT=5432
PGDATABASE=psidoc
PGUSER=psidoc_app
PGPASSWORD=sua-senha
```

Se estiver usando banco na nuvem (Neon, Supabase, RDS), adicione `PGSSLMODE=require`. Com pooler em modo transação, adicione também `PREPARE_THRESHOLD=off` e um `POOL_MAX` baixo (ex: `3`).

## Criação do esquema e povoamento

Para um PostgreSQL local vazio, um administrador pode executar os comandos abaixo no `psql` conectado ao banco `postgres`. O comando `\password` solicita a senha de forma interativa. Use essa mesma senha no `.env`.

```sql
CREATE ROLE psidoc_app LOGIN;
\password psidoc_app
CREATE DATABASE psidoc OWNER psidoc_app;
```

Em um banco já provisionado, por exemplo na nuvem, o usuário da aplicação deve ter acesso ao banco e privilégios `USAGE` e `CREATE` no esquema de destino. Use o mesmo usuário para criar o esquema e povoar o banco, pois o povoamento também ajusta as sequências das tabelas. No Docker, o Compose provisiona o banco e o usuário do `.env`.

```bash
uv run psidoc banco criar
uv run psidoc banco povoar
```

- `banco criar` aplica tabelas, restrições, triggers e visões numa única transação. Se o banco ainda precisar ser provisionado, o comando exige conexão ao banco administrativo `postgres` e privilégio `CREATEDB`. Essa criação ocorre antes da transação do esquema.
- O comando preserva objetos preexistentes por padrão. `uv run psidoc banco criar --recriar` apaga os objetos e dados do PsiDoc e recria o esquema.
- `banco povoar` insere os dados iniciais do TP2 e ajusta as sequências numa única transação. A carga é opcional. Em um banco com dados, `uv run psidoc banco povoar --limpar` substitui os dados pelos exemplos.

## Usando com Docker

O `compose.yaml` sobe `db` (PostgreSQL 17 com volume `pgdata`) e `app` (imagem construída pelo `Dockerfile` com `uv` a partir do `uv.lock`). O serviço `app` acessa o banco pelo nome `db` e inicia depois que o `pg_isready` confirma conexão TCP.

```bash
cp .env.example .env                  # ajuste o PGPASSWORD
docker compose up -d --build          # sobe o banco e a API na porta 8000
docker compose exec app psidoc banco criar
docker compose exec app psidoc banco povoar
```

Para rodar apenas comandos da CLI sem subir a API:

```bash
docker compose up -d db
docker compose run --rm app psidoc banco criar
docker compose run --rm app psidoc paciente listar --municipio Quixadá
```

Para parar tudo: `docker compose down` (ou `docker compose down -v` para apagar o volume do banco também).

## Linha de comando (CLI)

Use `uv run psidoc --help` para ver todos os subcomandos. Passando `--json` antes do comando, a saída sai em JSON.

Códigos de saída: `0` (ok), `1` (erro de validação ou regra de negócio), `2` (erro de uso/argumentos), `3` (banco indisponível).

Principais comandos:

```bash
# Endereços
uv run psidoc endereco criar --logradouro "Rua das Flores" --numero 120 --bairro Centro --municipio Sobral --estado ce --cep 62010-000
uv run psidoc endereco listar --municipio Quixadá --limite 5 --pagina 1
uv run psidoc endereco atualizar 15 --numero 125
uv run psidoc endereco remover 15

# Especialidades
uv run psidoc especialidade criar --nome "Psicologia Jurídica"
uv run psidoc especialidade listar --nome Psicologia
uv run psidoc especialidade atualizar 11 --nome "Psicologia Forense"
uv run psidoc especialidade remover 11

# Pacientes (aceita --id ou --cpf)
uv run psidoc paciente criar --endereco-id 1 --nome "Clara Nunes Mendes" --nascimento 1995-04-10 --cpf 529.982.247-25 --genero FEMININO
uv run psidoc paciente obter --cpf 298.369.579-44
uv run psidoc paciente listar --municipio Quixadá --limite 5
uv run psidoc paciente atualizar --cpf 52998224725 --telefone "(88) 98888-0000"
uv run psidoc paciente remover --id 15

# Agendamentos e atendimento (transações)
uv run psidoc agendamento criar --paciente-cpf 298.369.579-44 --disponibilidade 1 --vinculo-especialidade 1 --valor 190,00 --data 2026-11-16 --inicio 10:00 --fim 10:50 --forma-pagamento CREDITO --parcelas 2
uv run psidoc agendamento atender 33 --presenca PRESENTE --inicio-real 2026-11-16T10:02:00-03:00 --fim-real 2026-11-16T10:52:00-03:00 --evolucao "Boa evolução." --pago
uv run psidoc agendamento cancelar 26

# Relatórios do TP2
uv run psidoc relatorio faturamento-psicologos --min-agendamentos 0
uv run psidoc relatorio pacientes-sem-prontuario
uv run psidoc relatorio sessoes-sem-evolucao
uv run psidoc relatorio taxa-faltas --min-sessoes 2
uv run psidoc relatorio inadimplentes
uv run psidoc relatorio psicologos-especialidades
uv run psidoc relatorio ocupacao-janelas --max-agendamentos 0
uv run psidoc relatorio menores-responsaveis
uv run psidoc relatorio resumo-especialidades --min-agendamentos 0
uv run psidoc relatorio financeiro-mensal --mes 2026-10
```

Exemplos de saída:

```text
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

$ uv run psidoc agendamento criar --paciente-id 1 --disponibilidade 1 --vinculo-especialidade 1 --valor 180,00 --data 2026-11-16 --inicio 10:00 --fim 10:50
Erro: Paciente (id 1) possui 1 cobrança(s) atrasada(s) em aberto; regularize antes de agendar
```

## API Web (FastAPI)

Para rodar localmente em modo dev:

```bash
uv run fastapi dev src/psidoc/api.py
```

A documentação automática fica em `http://127.0.0.1:8000/docs`.

Depois do povoamento, consulte a primeira especialidade.

```bash
curl -i http://127.0.0.1:8000/especialidades/1
```

A API retorna HTTP 200 com o seguinte JSON.

```json
{"id": 1, "nome": "Psicologia Clínica"}
```

Os horários planejados usam o horário local sem fuso, como `08:00`. Informe o fuso nos horários de início e fim do atendimento, como `2026-11-09T08:00:00-03:00`. Em um `PATCH`, omita campos que devem manter seu valor. Use `null` para limpar campos opcionais, como o telefone do paciente.

Rotas disponíveis:
- `POST`, `GET /enderecos` e `GET`, `PATCH`, `DELETE /enderecos/{id}`
- `POST`, `GET /especialidades` e `GET`, `PATCH`, `DELETE /especialidades/{id}`
- `POST`, `GET /pacientes` e `GET`, `PATCH`, `DELETE /pacientes/{id}` (ou `/pacientes/cpf/{cpf}`)
- `POST`, `GET /agendamentos`, `GET`, `PATCH`, `DELETE /agendamentos/{id}`
- `POST /agendamentos/{id}/cancelamento` e `POST /agendamentos/{id}/atendimento`
- `GET /relatorios/...` (`faturamento-psicologos`, `pacientes-sem-prontuario`, `sessoes-sem-evolucao`, `taxa-faltas`, `inadimplentes`, `psicologos-especialidades`, `ocupacao-janelas`, `menores-responsaveis`, `resumo-especialidades`, `financeiro-mensal`)

Os erros retornam em JSON (`{"erros": [...]}`) com status `404` (não encontrado), `409` (duplicidade ou chave estrangeira/restrict), `422` (validação ou regra de negócio) e `503` (banco indisponível ou esquema não criado).

## Testes

```bash
uv run pytest -v
uv run ruff check .
```

Os testes conectam no PostgreSQL configurado no `.env`, criam um banco temporário `psidoc_teste_*`, rodam o esquema/povoamento e apagam o banco ao terminar (por isso o usuário do `.env` precisa de permissão para criar bancos).

## Estrutura e decisões de projeto

```text
trabalho_pratico_3/
├── pyproject.toml / uv.lock / .python-version
├── .env.example
├── compose.yaml / Dockerfile / .dockerignore
├── divisao_tarefas.txt
├── src/psidoc/
│   ├── cli.py / api.py          # interfaces (sem SQL)
│   ├── config.py / db.py        # leitura de PG* e pool Psycopg 3
│   ├── banco.py / sql/          # criação do esquema e carga do TP2
│   ├── dto.py / validacao.py    # modelos Pydantic (entrada) e dataclasses (saída)
│   ├── erros.py / mensagens.py  # tradução de erros do banco e Pydantic
│   ├── consultas/               # arquivos .sql das operações, administração e relatórios
│   ├── repositorios/            # execução de SQL e mapeamento
│   └── servicos/                # regras de negócio e controle de transação
└── tests/
```

Decisões principais:
- **Chaves substitutas.** Trocamos os UUIDs do TP2 por `BIGINT GENERATED ALWAYS AS IDENTITY` e mantivemos as chaves naturais como `UNIQUE` (`cpf`, `email`, `numero_crp`, `especialidade.nome`). A carga insere os IDs iniciais com `OVERRIDING SYSTEM VALUE` e reinicia as sequências com `ALTER SEQUENCE ... RESTART` na mesma transação.
- **Portabilidade:** removemos `CREATE DATABASE`, `\connect` e `CREATE ROLE` de `01_esquema.sql` para que o mesmo script funcione no Docker, local ou na nuvem.
- **Erros do banco:** todas as constraints e os triggers PL/pgSQL usam nomes explícitos, mapeados para mensagens em português em `erros.py` (incluindo `RestrictViolation` para `ON DELETE RESTRICT`).
- **Operações transacionais:** além de agendar consulta + gerar cobrança (`criar`), também implementamos `cancelar` (cancela agendamento e remove cobrança pendente) e `registrar_atendimento` (conclui consulta, registra sessão, evolução e quita pagamento numa única transação).
- **Sobreposição de horários.** A criação e a alteração de agendamentos bloqueiam as linhas do paciente e do psicólogo nessa ordem. Depois dos bloqueios, os serviços conferem os horários novamente antes de gravar.
- **Junções externas:** os relatórios `ocupacao-janelas`, `resumo-especialidades`, `faturamento-psicologos` e `menores-responsaveis` usam `LEFT JOIN`, `GROUP BY` e `HAVING` para incluir registros sem associação (como janelas ociosas e especialidades sem consultas).
