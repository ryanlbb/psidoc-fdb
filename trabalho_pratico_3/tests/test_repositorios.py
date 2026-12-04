from datetime import date

import pytest
from psycopg import errors

from psidoc.dto import EnderecoNovo, EspecialidadeNova, PacienteNovo
from psidoc.erros import DadosInvalidos, Duplicidade, ReferenciaInvalida, traduzir
from psidoc.repositorios import (
    AgendamentoRepositorio,
    EnderecoRepositorio,
    EspecialidadeRepositorio,
    PacienteRepositorio,
    RelatorioRepositorio,
)


def test_endereco_repositorio_crud_e_busca(conn):
    repo = EnderecoRepositorio(conn)
    criado = repo.inserir(
        EnderecoNovo(
            logradouro="Rua das Acácias",
            numero="42",
            bairro="Centro",
            municipio="Iguatu",
            estado="CE",
            cep="63500000",
        )
    )
    assert criado.id == 15
    assert repo.obter(criado.id) == criado

    atualizado = repo.atualizar(criado.id, {"numero": "99", "complemento": "Casa A"})
    assert atualizado.numero == "99"
    assert atualizado.complemento == "Casa A"
    assert atualizado.logradouro == "Rua das Acácias"

    achados = repo.buscar(municipio="iguatu", limite=10, offset=0)
    assert [e.id for e in achados] == [15]

    assert repo.remover(criado.id) is True
    assert repo.obter(criado.id) is None


def test_paciente_repositorio_e_filtros(conn):
    repo = PacienteRepositorio(conn)
    criado = repo.inserir(
        PacienteNovo(
            endereco_id=1,
            nome="Clara Nunes Mendes",
            data_nascimento=date(1995, 4, 10),
            telefone="(88) 99999-1234",
            cpf="52998224725",
            genero="FEMININO",
        )
    )
    assert criado.id == 15
    assert repo.obter_por_cpf("52998224725") == criado
    assert repo.id_por_cpf("52998224725") == 15

    # Escapa curinga % no filtro de nome
    assert repo.buscar(nome="%", limite=20, offset=0) == []
    assert [p.id for p in repo.buscar(nome="Clara Nunes", limite=20, offset=0)] == [15]


def test_traducao_restricoes_check_unique_e_fk(conn):
    # CHECK direta de UF na tabela endereco
    with pytest.raises(errors.CheckViolation) as exc_ck:
        with conn.transaction():
            conn.execute(
                "INSERT INTO endereco (logradouro, numero, bairro, municipio, estado, cep)"
                " VALUES ('Rua X', '1', 'Centro', 'Quixadá', 'ce', '63900000')"
            )
    err = traduzir(exc_ck.value)
    assert isinstance(err, DadosInvalidos)
    assert "2 letras maiúsculas" in str(err)

    # UNIQUE na especialidade
    esp_repo = EspecialidadeRepositorio(conn)
    with pytest.raises(errors.UniqueViolation) as exc_uq:
        with conn.transaction():
            esp_repo.inserir(EspecialidadeNova(nome="Neuropsicologia"))
    err_uq = traduzir(exc_uq.value)
    assert isinstance(err_uq, Duplicidade)
    assert "especialidade" in str(err_uq).lower()

    # FK (ON DELETE RESTRICT -> RestrictViolation) ao remover especialidade vinculada a psicólogo
    with pytest.raises((errors.ForeignKeyViolation, errors.RestrictViolation)) as exc_fk:
        with conn.transaction():
            esp_repo.remover(1)
    err_fk = traduzir(exc_fk.value)
    assert isinstance(err_fk, ReferenciaInvalida)
    assert "vinculada a psicólogos" in str(err_fk)


def test_relatorio_repositorio_janelas_ociosas(conn):
    rel = RelatorioRepositorio(conn)
    ociosas = rel.ocupacao_janelas(min_agendamentos=0, max_agendamentos=0)
    assert [j.disponibilidade_id for j in ociosas] == [14, 10]
    assert all(j.total_agendamentos == 0 for j in ociosas)


def test_agendamento_repositorio_bloquear_e_campos_invalidos(conn):
    repo = AgendamentoRepositorio(conn)
    linha = repo.bloquear(26)
    assert linha is not None
    assert linha["status_agendamento"] == "AGENDADO"
    with pytest.raises(DadosInvalidos):
        repo.atualizar(26, {"status_agendamento": "CONCLUIDO"})
