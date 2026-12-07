import psycopg
import pytest

from psidoc import banco
from psidoc.config import carregar
from psidoc.erros import RegraViolada
from psidoc.repositorios import banco as repositorio_banco


def contar(conninfo: str, consulta: str):
    with psycopg.connect(conninfo) as c:
        return c.execute(consulta).fetchone()[0]


def test_criar_banco_so_cria_uma_vez(banco_descartavel):
    nome = banco_descartavel()
    assert banco.criar_banco(carregar().conninfo, nome) is False


def test_criar_esquema_e_recriar(conninfo_vazio):
    banco.criar_esquema(conninfo_vazio)
    totais = banco.povoar(conninfo_vazio)
    assert totais == {"pacientes": 14, "psicologos": 10, "agendamentos": 32}

    with pytest.raises(RegraViolada, match="--recriar"):
        banco.criar_esquema(conninfo_vazio)

    banco.criar_esquema(conninfo_vazio, recriar=True)
    assert contar(conninfo_vazio, "SELECT count(*) FROM paciente") == 0


def test_falha_no_meio_desfaz_todo_o_esquema(conninfo_vazio, monkeypatch):
    original = repositorio_banco.script

    def script_com_erro(nome):
        if nome == "02_visoes.sql":
            return "CREATE VIEW vw_quebrada AS SELECT * FROM tabela_inexistente;"
        return original(nome)

    monkeypatch.setattr(repositorio_banco, "script", script_com_erro)
    with pytest.raises(psycopg.errors.UndefinedTable):
        banco.criar_esquema(conninfo_vazio)

    assert contar(conninfo_vazio, "SELECT to_regclass('paciente')") is None


def test_criacao_preserva_visao_preexistente_ate_recriar(conninfo_vazio):
    with psycopg.connect(conninfo_vazio) as conn:
        conn.execute("CREATE VIEW v_agenda_detalhada AS SELECT 42 AS marcador")

    with pytest.raises(RegraViolada, match="--recriar"):
        banco.criar_esquema(conninfo_vazio)

    assert contar(conninfo_vazio, "SELECT marcador FROM v_agenda_detalhada") == 42
    assert contar(conninfo_vazio, "SELECT to_regclass('paciente')") is None
    banco.criar_esquema(conninfo_vazio, recriar=True)
    assert contar(conninfo_vazio, "SELECT count(*) FROM v_agenda_detalhada") == 0


def test_povoar_exige_esquema(conninfo_vazio):
    with pytest.raises(RegraViolada, match="banco criar"):
        banco.povoar(conninfo_vazio)


def test_povoar_nao_duplica_e_limpar_substitui(conninfo_vazio):
    banco.criar_esquema(conninfo_vazio)
    assert banco.povoar(conninfo_vazio)["pacientes"] == 14
    with pytest.raises(RegraViolada, match="--limpar"):
        banco.povoar(conninfo_vazio)

    assert banco.povoar(conninfo_vazio, limpar=True)["pacientes"] == 14
    assert contar(conninfo_vazio, "SELECT max(id) FROM paciente") == 14
    assert contar(conninfo_vazio, "SELECT max(id) FROM agendamento") == 32


def test_falha_na_carga_preserva_os_dados_anteriores(conninfo_vazio, monkeypatch):
    banco.criar_esquema(conninfo_vazio)
    banco.povoar(conninfo_vazio)
    original = repositorio_banco.script

    def carga_com_erro(nome):
        if nome == "03_dados_exemplo.sql":
            return "INSERT INTO especialidade (nome) VALUES (NULL);"
        return original(nome)

    monkeypatch.setattr(repositorio_banco, "script", carga_com_erro)
    with pytest.raises(psycopg.errors.NotNullViolation):
        banco.povoar(conninfo_vazio, limpar=True)

    assert contar(conninfo_vazio, "SELECT count(*) FROM paciente") == 14


def test_falha_no_fim_da_carga_desfaz_reinicio_da_sequencia(conninfo_vazio, monkeypatch):
    banco.criar_esquema(conninfo_vazio)
    original = repositorio_banco.script

    def carga_com_erro(nome):
        sql = original(nome)
        if nome == "03_dados_exemplo.sql":
            return sql + "\nSELECT 1/0;"
        return sql

    with monkeypatch.context() as m:
        m.setattr(repositorio_banco, "script", carga_com_erro)
        with pytest.raises(psycopg.errors.DivisionByZero):
            banco.povoar(conninfo_vazio)

    assert contar(conninfo_vazio, "SELECT count(*) FROM paciente") == 0
    assert contar(conninfo_vazio, "SELECT nextval('paciente_id_seq')") == 1
    banco.povoar(conninfo_vazio)
    assert contar(conninfo_vazio, "SELECT nextval('paciente_id_seq')") == 15
