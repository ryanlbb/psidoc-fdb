"""Interface de linha de comando (argparse) do PsiDoc.

Converte argumentos em modelos Pydantic, aciona os serviços e formata a saída
como tabela ou JSON (--json). Não contém SQL.

Códigos de saída:
  0  sucesso
  1  erro de validação, regra de domínio ou esquema ausente
  2  uso incorreto dos argumentos (argparse)
  3  banco de dados indisponível
"""

import argparse
import json
import logging
import os
import sys
from dataclasses import asdict, fields, is_dataclass
from datetime import date, datetime, time
from decimal import Decimal

import psycopg
from psycopg_pool import PoolTimeout
from pydantic import ValidationError

from psidoc import banco
from psidoc.config import carregar
from psidoc.db import criar_pool
from psidoc.dto import (
    AgendamentoAlteracao,
    AgendamentoNovo,
    AtendimentoNovo,
    EnderecoAlteracao,
    EnderecoNovo,
    EspecialidadeAlteracao,
    EspecialidadeNova,
    PacienteAlteracao,
    PacienteNovo,
    PacienteRef,
)
from psidoc.erros import ESQUEMA_AUSENTE, DadosInvalidos, ErroDominio
from psidoc.mensagens import mensagens
from psidoc.servicos import Servicos
from psidoc.validacao import normalizar_decimal


# ------------------------------------------------------------------ formatação
def formatar(v) -> str:
    if v is None:
        return ""
    if isinstance(v, bool):
        return "Sim" if v else "Não"
    if isinstance(v, Decimal):
        return f"{v:,f}".replace(",", "_").replace(".", ",").replace("_", ".")
    if isinstance(v, datetime):
        return v.strftime("%d/%m/%Y %H:%M")
    if isinstance(v, date):
        return v.strftime("%d/%m/%Y")
    if isinstance(v, time):
        return v.strftime("%H:%M")
    return str(v)


def tabela(linhas: list) -> str:
    if not linhas:
        return "(nenhum registro)"
    nomes = [f.name for f in fields(linhas[0])]
    dados = [[formatar(getattr(x, n)) for n in nomes] for x in linhas]
    larg = [max(len(n), *(len(d[i]) for d in dados)) for i, n in enumerate(nomes)]
    fmt = "  ".join(f"{{:<{w}}}" for w in larg)
    return "\n".join(
        [fmt.format(*nomes), fmt.format(*("-" * w for w in larg))]
        + [fmt.format(*d) for d in dados]
    )


def exibir(res, como_json: bool) -> None:
    if res is None:
        return
    if como_json:
        if isinstance(res, list):
            obj = [asdict(x) if is_dataclass(x) else x for x in res]
        else:
            obj = asdict(res) if is_dataclass(res) else res
        print(json.dumps(obj, default=str, ensure_ascii=False, indent=2))
    elif isinstance(res, str):
        print(res)
    elif isinstance(res, list):
        print(tabela(res))
    elif is_dataclass(res):
        for f in fields(res):
            print(f"{f.name:<25} {formatar(getattr(res, f.name))}")
    else:
        print(res)


# ------------------------------------------------------------------ auxiliares
def parse_data(texto: str | None, campo: str) -> date | None:
    if texto is None:
        return None
    try:
        return date.fromisoformat(texto)
    except ValueError as e:
        raise DadosInvalidos(f"{campo}: data inválida (use AAAA-MM-DD)") from e


def add_ref_paciente(
    c: argparse.ArgumentParser,
    opcao_id: str = "--id",
    opcao_cpf: str = "--cpf",
    obrigatorio: bool = True,
) -> None:
    """Paciente indicado por id ou por CPF (exatamente um)."""
    g = c.add_mutually_exclusive_group(required=obrigatorio)
    g.add_argument(opcao_id, type=int, help="id do paciente")
    g.add_argument(opcao_cpf, help="CPF do paciente")


def ref_paciente(a: argparse.Namespace, attr_id: str = "id", attr_cpf: str = "cpf") -> PacienteRef:
    return PacienteRef(id=getattr(a, attr_id), cpf=getattr(a, attr_cpf))


def ref_paciente_opcional(
    a: argparse.Namespace, attr_id: str, attr_cpf: str
) -> PacienteRef | None:
    if getattr(a, attr_id) is None and getattr(a, attr_cpf) is None:
        return None
    return ref_paciente(a, attr_id, attr_cpf)


def informados(a: argparse.Namespace, mapa: dict[str, str]) -> dict:
    """Retorna apenas os argumentos informados, preservando exclude_unset."""
    return {campo: getattr(a, arg) for arg, campo in mapa.items() if getattr(a, arg) is not None}


# ------------------------------------------------------------------ comandos: banco
def banco_criar(_, a) -> str:
    cfg = carregar()
    nome = os.environ["PGDATABASE"]
    criado = banco.criar_banco(cfg.conninfo, nome)
    banco.criar_esquema(cfg.conninfo, recriar=a.recriar)
    inicio = f"Banco {nome} criado. " if criado else ""
    return inicio + "Esquema, triggers e visões criados."


def banco_povoar(_, a) -> str:
    totais = banco.povoar(carregar().conninfo, limpar=a.limpar)
    return (
        "Dados iniciais do TP2 carregados "
        f"({totais['pacientes']} pacientes, {totais['psicologos']} psicólogos, "
        f"{totais['agendamentos']} agendamentos)."
    )


# ------------------------------------------------------------------ comandos: endereço
def end_criar(s: Servicos, a):
    novo = EnderecoNovo(
        logradouro=a.logradouro,
        numero=a.numero,
        complemento=a.complemento,
        bairro=a.bairro,
        municipio=a.municipio,
        estado=a.estado,
        cep=a.cep,
    )
    return s.enderecos.criar(novo)


def end_atualizar(s: Servicos, a):
    campos = informados(
        a,
        {
            "logradouro": "logradouro",
            "numero": "numero",
            "complemento": "complemento",
            "bairro": "bairro",
            "municipio": "municipio",
            "estado": "estado",
            "cep": "cep",
        },
    )
    return s.enderecos.atualizar(a.id, EnderecoAlteracao(**campos))


def end_remover(s: Servicos, a) -> str:
    s.enderecos.remover(a.id)
    return f"Endereço {a.id} removido."


# ------------------------------------------------------------------ comandos: especialidade
def esp_remover(s: Servicos, a) -> str:
    s.especialidades.remover(a.id)
    return f"Especialidade {a.id} removida."


# ------------------------------------------------------------------ comandos: paciente
def pac_criar(s: Servicos, a):
    novo = PacienteNovo(
        endereco_id=a.endereco_id,
        nome=a.nome,
        data_nascimento=a.nascimento,
        telefone=a.telefone,
        cpf=a.cpf,
        esta_ativo=not a.inativo,
        genero=a.genero.upper(),
    )
    return s.pacientes.criar(novo)


def pac_listar(s: Servicos, a):
    ativo = True if a.ativo else (False if a.inativo else None)
    return s.pacientes.listar(
        nome=a.nome,
        municipio=a.municipio,
        genero=a.genero,
        esta_ativo=ativo,
        limite=a.limite,
        pagina=a.pagina,
    )


def pac_atualizar(s: Servicos, a):
    campos = informados(
        a,
        {
            "endereco_id": "endereco_id",
            "nome": "nome",
            "nascimento": "data_nascimento",
            "telefone": "telefone",
        },
    )
    if a.genero is not None:
        campos["genero"] = a.genero.upper()
    if a.ativo:
        campos["esta_ativo"] = True
    elif a.inativo:
        campos["esta_ativo"] = False
    return s.pacientes.atualizar(ref_paciente(a), PacienteAlteracao(**campos))


def pac_remover(s: Servicos, a) -> str:
    r = ref_paciente(a)
    s.pacientes.remover(r)
    return f"Paciente ({r.descricao()}) removido."


# ------------------------------------------------------------------ comandos: agendamento
def ag_criar(s: Servicos, a):
    novo = AgendamentoNovo(
        paciente=ref_paciente(a, "paciente_id", "paciente_cpf"),
        disponibilidade_id=a.disponibilidade,
        vinculo_especialidade_id=a.vinculo_especialidade,
        valor_cobrado=normalizar_decimal(a.valor),
        data_agendamento=a.data,
        hora_inicio=a.inicio,
        hora_fim=a.fim,
        forma_pagamento=a.forma_pagamento.upper(),
        quantidade_parcelas=a.parcelas,
    )
    return s.agendamentos.criar(novo)


def ag_listar(s: Servicos, a):
    return s.agendamentos.listar(
        paciente=ref_paciente_opcional(a, "paciente_id", "paciente_cpf"),
        psicologo_id=a.psicologo_id,
        status=a.status,
        data_inicio=parse_data(a.data_inicio, "data_inicio"),
        data_fim=parse_data(a.data_fim, "data_fim"),
        limite=a.limite,
        pagina=a.pagina,
    )


def ag_atualizar(s: Servicos, a):
    if a.valor is not None:
        a.valor = normalizar_decimal(a.valor)
    campos = informados(
        a,
        {
            "disponibilidade": "disponibilidade_id",
            "vinculo_especialidade": "vinculo_especialidade_id",
            "valor": "valor_cobrado",
            "data": "data_agendamento",
            "inicio": "hora_inicio",
            "fim": "hora_fim",
        },
    )
    return s.agendamentos.atualizar(a.id, AgendamentoAlteracao(**campos))


def ag_atender(s: Servicos, a):
    atendimento = AtendimentoNovo(
        status_presenca=a.presenca.upper(),
        inicio_real=a.inicio_real,
        fim_real=a.fim_real,
        justificativa_falta=a.justificativa,
        texto_evolucao=a.evolucao,
        marcar_pago=a.pago,
    )
    return s.agendamentos.registrar_atendimento(a.id, atendimento)


def ag_remover(s: Servicos, a) -> str:
    s.agendamentos.remover(a.id)
    return f"Agendamento {a.id} removido."


# ------------------------------------------------------------------ parser
def construir_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="psidoc", description="Gestão clínica e financeira PsiDoc")
    p.add_argument("--json", action="store_true", help="formata a saída em JSON")
    rec = p.add_subparsers(dest="recurso", required=True, metavar="RECURSO")

    def acoes(nome: str, ajuda: str):
        sp = rec.add_parser(nome, help=ajuda)
        return sp.add_subparsers(dest="acao", required=True, metavar="AÇÃO")

    def cmd(grupo, nome: str, ajuda: str, func):
        c = grupo.add_parser(nome, help=ajuda)
        c.set_defaults(func=func)
        return c

    # banco (sem pool: o banco pode ainda não existir)
    g = acoes("banco", "criação do esquema e carga de dados iniciais")
    c = cmd(g, "criar", "cria o banco, se preciso, e o esquema (uma transação)", banco_criar)
    c.add_argument("--recriar", action="store_true", help="apaga e recria tabelas, tipos e visões")
    c.set_defaults(sem_pool=True)
    c = cmd(g, "povoar", "carrega os dados iniciais do TP2 (uma transação)", banco_povoar)
    c.add_argument("--limpar", action="store_true", help="substitui os dados atuais pelos iniciais")
    c.set_defaults(sem_pool=True)

    # endereco (CRUD)
    g = acoes("endereco", "CRUD de endereços")
    c = cmd(g, "criar", "cadastra endereço (id gerado pelo banco)", end_criar)
    for op in ("--logradouro", "--numero", "--bairro", "--municipio", "--estado", "--cep"):
        c.add_argument(op, required=True)
    c.add_argument("--complemento")
    c = cmd(g, "obter", "mostra um endereço", lambda s, a: s.enderecos.obter(a.id))
    c.add_argument("id", type=int)
    c = cmd(
        g,
        "listar",
        "lista endereços com filtros e paginação",
        lambda s, a: s.enderecos.listar(
            municipio=a.municipio,
            estado=a.estado,
            bairro=a.bairro,
            limite=a.limite,
            pagina=a.pagina,
        ),
    )
    c.add_argument("--municipio")
    c.add_argument("--estado")
    c.add_argument("--bairro")
    c.add_argument("--limite", type=int, default=20)
    c.add_argument("--pagina", type=int, default=1)
    c = cmd(g, "atualizar", "altera apenas os campos informados", end_atualizar)
    c.add_argument("id", type=int)
    for op in (
        "--logradouro",
        "--numero",
        "--complemento",
        "--bairro",
        "--municipio",
        "--estado",
        "--cep",
    ):
        c.add_argument(op)
    c = cmd(g, "remover", "exclui endereço", end_remover)
    c.add_argument("id", type=int)

    # especialidade (CRUD)
    g = acoes("especialidade", "CRUD de especialidades clínicas")
    c = cmd(
        g,
        "criar",
        "cadastra especialidade (id gerado pelo banco)",
        lambda s, a: s.especialidades.criar(EspecialidadeNova(nome=a.nome)),
    )
    c.add_argument("--nome", required=True)
    c = cmd(g, "obter", "mostra uma especialidade", lambda s, a: s.especialidades.obter(a.id))
    c.add_argument("id", type=int)
    c = cmd(
        g,
        "listar",
        "lista especialidades com filtro e paginação",
        lambda s, a: s.especialidades.listar(nome=a.nome, limite=a.limite, pagina=a.pagina),
    )
    c.add_argument("--nome")
    c.add_argument("--limite", type=int, default=20)
    c.add_argument("--pagina", type=int, default=1)
    c = cmd(
        g,
        "atualizar",
        "altera o nome da especialidade",
        lambda s, a: s.especialidades.atualizar(a.id, EspecialidadeAlteracao(nome=a.nome)),
    )
    c.add_argument("id", type=int)
    c.add_argument("--nome", required=True)
    c = cmd(g, "remover", "exclui especialidade", esp_remover)
    c.add_argument("id", type=int)

    # paciente (CRUD com id ou CPF)
    g = acoes("paciente", "CRUD de pacientes (id ou CPF)")
    c = cmd(g, "criar", "cadastra paciente (id gerado pelo banco)", pac_criar)
    c.add_argument("--endereco-id", type=int, required=True)
    c.add_argument("--nome", required=True)
    c.add_argument("--nascimento", required=True, help="data AAAA-MM-DD")
    c.add_argument("--cpf", required=True)
    c.add_argument("--genero", required=True, help="FEMININO, MASCULINO ou OUTRO")
    c.add_argument("--telefone")
    c.add_argument("--inativo", action="store_true", help="cadastra como inativo")
    c = cmd(g, "obter", "mostra um paciente", lambda s, a: s.pacientes.obter(ref_paciente(a)))
    add_ref_paciente(c)
    c = cmd(g, "listar", "lista pacientes com filtros e paginação", pac_listar)
    c.add_argument("--nome")
    c.add_argument("--municipio")
    c.add_argument("--genero", help="FEMININO, MASCULINO ou OUTRO")
    est = c.add_mutually_exclusive_group()
    est.add_argument("--ativo", action="store_true", help="apenas pacientes ativos")
    est.add_argument("--inativo", action="store_true", help="apenas pacientes inativos")
    c.add_argument("--limite", type=int, default=20)
    c.add_argument("--pagina", type=int, default=1)
    c = cmd(g, "atualizar", "altera apenas os campos informados", pac_atualizar)
    add_ref_paciente(c)
    c.add_argument("--endereco-id", type=int)
    c.add_argument("--nome")
    c.add_argument("--nascimento", help="data AAAA-MM-DD")
    c.add_argument("--telefone")
    c.add_argument("--genero", help="FEMININO, MASCULINO ou OUTRO")
    est = c.add_mutually_exclusive_group()
    est.add_argument("--ativo", action="store_true")
    est.add_argument("--inativo", action="store_true")
    c = cmd(g, "remover", "exclui paciente", pac_remover)
    add_ref_paciente(c)

    # agendamento (CRUD + 3 operações transacionais)
    g = acoes("agendamento", "CRUD e operações transacionais de consultas")
    c = cmd(g, "criar", "agenda consulta e cria cobrança na mesma transação", ag_criar)
    add_ref_paciente(c, "--paciente-id", "--paciente-cpf")
    c.add_argument("--disponibilidade", type=int, required=True, help="id da janela semanal")
    c.add_argument(
        "--vinculo-especialidade", type=int, required=True, help="id do vínculo de especialidade"
    )
    c.add_argument("--valor", required=True, help="valor cobrado (ex.: 180,00)")
    c.add_argument("--data", required=True, help="data AAAA-MM-DD")
    c.add_argument("--inicio", required=True, help="horário inicial HH:MM")
    c.add_argument("--fim", required=True, help="horário final HH:MM")
    c.add_argument(
        "--forma-pagamento", default="PIX", help="PIX, CREDITO, DEBITO ou DINHEIRO (padrão: PIX)"
    )
    c.add_argument("--parcelas", type=int, default=1, help="parcelas de 1 a 12 (padrão: 1)")
    c = cmd(
        g, "obter", "mostra detalhes de um agendamento", lambda s, a: s.agendamentos.obter(a.id)
    )
    c.add_argument("id", type=int)
    c = cmd(g, "listar", "lista agendamentos com filtros e paginação", ag_listar)
    add_ref_paciente(c, "--paciente-id", "--paciente-cpf", obrigatorio=False)
    c.add_argument("--psicologo-id", type=int)
    c.add_argument("--status", help="AGENDADO, CANCELADO ou CONCLUIDO")
    c.add_argument("--data-inicio", help="AAAA-MM-DD")
    c.add_argument("--data-fim", help="AAAA-MM-DD")
    c.add_argument("--limite", type=int, default=20)
    c.add_argument("--pagina", type=int, default=1)
    c = cmd(g, "atualizar", "altera apenas os campos informados (status AGENDADO)", ag_atualizar)
    c.add_argument("id", type=int)
    c.add_argument("--disponibilidade", type=int)
    c.add_argument("--vinculo-especialidade", type=int)
    c.add_argument("--valor")
    c.add_argument("--data", help="AAAA-MM-DD")
    c.add_argument("--inicio", help="HH:MM")
    c.add_argument("--fim", help="HH:MM")
    c = cmd(
        g,
        "cancelar",
        "cancela agendamento e remove cobrança em aberto (transação)",
        lambda s, a: s.agendamentos.cancelar(a.id),
    )
    c.add_argument("id", type=int)
    c = cmd(
        g,
        "atender",
        "conclui agendamento, grava sessão, evolução e quitação (transação)",
        ag_atender,
    )
    c.add_argument("id", type=int)
    c.add_argument("--presenca", required=True, help="PRESENTE ou AUSENTE")
    c.add_argument("--inicio-real", help="data/hora ISO 8601 (ex.: 2026-11-09T08:00:00-03:00)")
    c.add_argument("--fim-real", help="data/hora ISO 8601 (ex.: 2026-11-09T08:50:00-03:00)")
    c.add_argument("--justificativa", help="justificativa quando AUSENTE")
    c.add_argument("--evolucao", help="texto da evolução clínica (somente se PRESENTE)")
    c.add_argument("--pago", action="store_true", help="quita o pagamento na mesma transação")
    c = cmd(g, "remover", "exclui agendamento", ag_remover)
    c.add_argument("id", type=int)

    # relatorios (todas as 10 consultas e 2 visões do TP2)
    g = acoes("relatorio", "consultas de negócio e visões do TP2")
    c = cmd(
        g,
        "faturamento-psicologos",
        "faturamento e sessões por psicólogo (LEFT JOIN, GROUP BY, HAVING)",
        lambda s, a: s.relatorios.faturamento_psicologos(a.min_agendamentos),
    )
    c.add_argument("--min-agendamentos", type=int, default=2)

    c = cmd(
        g,
        "pacientes-sem-prontuario",
        "pacientes cadastrados sem prontuário (anti-join)",
        lambda s, a: s.relatorios.pacientes_sem_prontuario(a.municipio),
    )
    c.add_argument("--municipio")

    c = cmd(
        g,
        "sessoes-sem-evolucao",
        "sessões com paciente presente pendentes de evolução",
        lambda s, a: s.relatorios.sessoes_sem_evolucao(a.psicologo_id),
    )
    c.add_argument("--psicologo-id", type=int)

    c = cmd(
        g,
        "taxa-faltas",
        "taxa percentual de faltas por psicólogo",
        lambda s, a: s.relatorios.taxa_faltas(a.min_sessoes),
    )
    c.add_argument("--min-sessoes", type=int, default=2)

    cmd(
        g,
        "inadimplentes",
        "pacientes com débito acima da média geral da clínica",
        lambda s, a: s.relatorios.inadimplentes(),
    )

    c = cmd(
        g,
        "psicologos-especialidades",
        "psicólogos que atendem especialidades informadas",
        lambda s, a: s.relatorios.psicologos_especialidades(a.especialidade),
    )
    c.add_argument(
        "--especialidade",
        nargs="+",
        help="nomes das especialidades (padrão: Neuropsicologia e Psicologia Infantil)",
    )

    c = cmd(
        g,
        "ocupacao-janelas",
        "ocupação das janelas semanais (LEFT JOIN, GROUP BY, HAVING)",
        lambda s, a: s.relatorios.ocupacao_janelas(
            min_agendamentos=a.min_agendamentos,
            max_agendamentos=a.max_agendamentos,
        ),
    )
    c.add_argument("--min-agendamentos", type=int, default=0)
    c.add_argument("--max-agendamentos", type=int)

    c = cmd(
        g,
        "menores-responsaveis",
        "pacientes menores de idade e responsáveis (LEFT JOIN, GROUP BY, HAVING)",
        lambda s, a: s.relatorios.menores_responsaveis(a.min_responsaveis),
    )
    c.add_argument("--min-responsaveis", type=int, default=0)

    c = cmd(
        g,
        "resumo-especialidades",
        "resumo por especialidade sobre v_agenda_detalhada (LEFT JOIN, GROUP BY, HAVING)",
        lambda s, a: s.relatorios.resumo_especialidades(a.min_agendamentos),
    )
    c.add_argument("--min-agendamentos", type=int, default=0)

    c = cmd(
        g,
        "financeiro-mensal",
        "fechamento mensal sobre v_financeiro_mensal_psicologo",
        lambda s, a: s.relatorios.financeiro_mensal(a.mes),
    )
    c.add_argument("--mes", help="mês no formato AAAA-MM (ex.: 2026-10)")

    return p


def main(argv: list[str] | None = None) -> None:
    a = construir_parser().parse_args(argv)
    logging.getLogger("psycopg.pool").setLevel(logging.CRITICAL)
    try:
        if getattr(a, "sem_pool", False):
            exibir(a.func(None, a), a.json)
        else:
            servicos = Servicos(criar_pool(min_size=1, espera=5))
            exibir(a.func(servicos, a), a.json)
    except ValidationError as e:
        sys.exit("\n".join(["Dados inválidos:"] + mensagens(e.errors())))
    except ErroDominio as e:
        sys.exit("Erro: " + str(e))
    except psycopg.errors.UndefinedTable:
        sys.exit("Erro: " + ESQUEMA_AUSENTE)
    except (PoolTimeout, psycopg.OperationalError) as e:
        print("Erro: banco de dados indisponível:", e, file=sys.stderr)
        sys.exit(3)


if __name__ == "__main__":
    main()
