import json

import pytest

from psidoc.cli import main


def test_listar_especialidades_e_json(banco_teste, dados, capsys):
    main(["especialidade", "listar"])
    saida = capsys.readouterr().out
    assert "Neuropsicologia" in saida and "Psicologia Social" in saida

    main(["--json", "especialidade", "obter", "1"])
    obj = json.loads(capsys.readouterr().out)
    assert obj == {"id": 1, "nome": "Psicologia Clínica"}


@pytest.mark.parametrize("ref", [["--id", "4"], ["--cpf", "298.369.579-44"]])
def test_obter_paciente_por_id_ou_cpf(banco_teste, dados, capsys, ref):
    main(["paciente", "obter", *ref])
    assert "Ana Beatriz Costa" in capsys.readouterr().out


# testa se a CLI mostra as janelas vazias quando passa --max-agendamentos 0
def test_relatorio_ocupacao_janelas_vazias(banco_teste, dados, capsys):
    main(["relatorio", "ocupacao-janelas", "--max-agendamentos", "0"])
    saida = capsys.readouterr().out
    assert "Larissa Monteiro Alencar" in saida
    assert "Beatriz Holanda Sampaio" in saida


def test_erro_de_dominio_sai_com_codigo_1(banco_teste, dados):
    with pytest.raises(SystemExit) as exc:
        main(
            [
                "agendamento",
                "criar",
                "--paciente-id",
                "10",
                "--disponibilidade",
                "1",
                "--vinculo-especialidade",
                "1",
                "--valor",
                "180,00",
                "--data",
                "2026-11-16",
                "--inicio",
                "10:00",
                "--fim",
                "10:50",
            ]
        )
    assert "inativo" in str(exc.value.code)


def test_validacao_exibe_erros_em_portugues(banco_teste, dados):
    with pytest.raises(SystemExit) as exc:
        main(
            [
                "paciente",
                "criar",
                "--endereco-id",
                "1",
                "--nome",
                "Teste",
                "--nascimento",
                "1850-01-01",
                "--cpf",
                "123",
                "--genero",
                "FEMININO",
            ]
        )
    assert "CPF deve ter 11 dígitos" in str(exc.value.code)


@pytest.mark.parametrize(
    "argv",
    [
        ["paciente"],
        ["paciente", "obter"],
        ["paciente", "obter", "--id", "4", "--cpf", "29836957944"],
    ],
)
def test_uso_incorreto_sai_com_codigo_2(argv):
    with pytest.raises(SystemExit) as exc:
        main(argv)
    assert exc.value.code == 2


def test_banco_criar_e_povoar_via_cli(banco_teste, capsys):
    with pytest.raises(SystemExit) as exc:
        main(["banco", "criar"])
    assert "--recriar" in str(exc.value.code)

    main(["banco", "povoar", "--limpar"])
    assert "14 pacientes" in capsys.readouterr().out


def test_esquema_ausente_orienta_criar(banco_descartavel, monkeypatch):
    monkeypatch.setenv("PGDATABASE", banco_descartavel())
    with pytest.raises(SystemExit) as exc:
        main(["especialidade", "listar"])
    assert "psidoc banco criar" in str(exc.value.code)


def test_banco_indisponivel_sai_com_codigo_3(monkeypatch):
    monkeypatch.setenv("PGHOST", "127.0.0.1")
    monkeypatch.setenv("PGPORT", "1")
    monkeypatch.setenv("PGDATABASE", "psidoc")
    monkeypatch.setenv("PGUSER", "psidoc_app")
    monkeypatch.setenv("PGCONNECT_TIMEOUT", "1")
    with pytest.raises(SystemExit) as exc:
        main(["especialidade", "listar"])
    assert exc.value.code == 3
