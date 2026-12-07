import pytest
from fastapi.testclient import TestClient

from psidoc.api import app

CLARA_JSON = {
    "endereco_id": 1,
    "nome": "Clara Nunes Mendes",
    "data_nascimento": "1995-04-10",
    "telefone": "(88) 99999-1234",
    "cpf": "529.982.247-25",
    "genero": "FEMININO",
}


@pytest.fixture
def cliente(banco_teste, dados):
    with TestClient(app) as c:
        yield c


def test_dados_invalidos_retorna_422_em_portugues(cliente):
    r = cliente.post(
        "/pacientes",
        json={
            "endereco_id": 0,
            "nome": "",
            "data_nascimento": "1890-01-01",
            "cpf": "123",
            "genero": "X",
        },
    )
    assert r.status_code == 422
    erros = r.json()["erros"]
    assert any("endereco_id" in e and "maior que 0" in e for e in erros)
    assert any("CPF deve ter 11 dígitos" in e for e in erros)


@pytest.mark.parametrize(
    ("metodo", "rota", "entrada", "mensagem"),
    [
        ("POST", "/especialidades", {"nome": []}, "body.nome: informe um texto"),
        ("PATCH", "/enderecos/1", {"estado": None}, "body.estado: não pode ser nulo"),
        ("PATCH", "/pacientes/4", {"nome": None}, "body.nome: não pode ser nulo"),
        ("PATCH", "/agendamentos/26", {"hora_fim": None}, "body.hora_fim: não pode ser nulo"),
        (
            "PATCH",
            "/agendamentos/26",
            {"hora_inicio": "08:00-03:00"},
            "body.hora_inicio: informe o horário local sem fuso (use HH:MM)",
        ),
        (
            "POST",
            "/agendamentos/26/atendimento",
            {
                "status_presenca": "PRESENTE",
                "inicio_real": "2026-11-09T08:00:00-03:00",
                "fim_real": "2026-11-09T08:50:00",
            },
            "body.fim_real: informe o fuso no horário (por exemplo, -03:00 ou Z)",
        ),
    ],
)
def test_api_rejeita_tipos_nulos_e_horarios_invalidos(cliente, metodo, rota, entrada, mensagem):
    r = cliente.request(metodo, rota, json=entrada)
    assert r.status_code == 422
    assert r.json() == {"erros": [mensagem]}


def test_patch_rejeita_campo_desconhecido_sem_gravar_outros_campos(cliente):
    paciente = cliente.get("/pacientes/4").json()
    r = cliente.patch("/pacientes/4", json={"nome": "Outro nome", "tefelone": "88"})
    assert r.status_code == 422
    assert r.json() == {"erros": ["body.tefelone: campo não permitido"]}
    assert cliente.get("/pacientes/4").json() == paciente


def test_patch_aceita_limpar_campo_opcional(cliente):
    paciente = cliente.get("/pacientes/4").json()
    assert paciente["telefone"] is not None
    r = cliente.patch("/pacientes/4", json={"telefone": None})
    assert r.status_code == 200
    assert r.json() == {**paciente, "telefone": None}


def test_inexistente_retorna_404(cliente):
    assert cliente.get("/pacientes/999").status_code == 404
    assert cliente.get("/pacientes/cpf/52998224725").status_code == 404
    assert cliente.get("/enderecos/999").status_code == 404
    assert cliente.get("/especialidades/999").status_code == 404
    assert cliente.get("/agendamentos/999").status_code == 404


def test_crud_paciente_api_e_duplicidade_409(cliente):
    r = cliente.post("/pacientes", json=CLARA_JSON)
    assert r.status_code == 201
    criado = r.json()
    assert (criado["id"], criado["cpf"]) == (15, "52998224725")

    assert cliente.get("/pacientes/15").json() == criado
    assert cliente.get("/pacientes/cpf/529.982.247-25").json() == criado
    assert cliente.post("/pacientes", json=CLARA_JSON).status_code == 409

    r_patch = cliente.patch("/pacientes/cpf/52998224725", json={"telefone": "(88) 97777-0000"})
    assert r_patch.status_code == 200
    assert r_patch.json()["telefone"] == "(88) 97777-0000"

    assert cliente.delete("/pacientes/15").status_code == 204
    assert cliente.get("/pacientes/15").status_code == 404


def test_remover_paciente_referenciado_retorna_409(cliente):
    r = cliente.delete("/pacientes/4")
    assert r.status_code == 409
    assert "referenciado" in r.json()["erros"][0]


def test_crud_endereco_e_especialidade_api(cliente):
    r_end = cliente.post(
        "/enderecos",
        json={
            "logradouro": "Rua Teste",
            "numero": "50",
            "bairro": "Centro",
            "municipio": "Quixadá",
            "estado": "ce",
            "cep": "63900-111",
        },
    )
    assert r_end.status_code == 201
    eid = r_end.json()["id"]
    assert cliente.patch(f"/enderecos/{eid}", json={"numero": "55"}).json()["numero"] == "55"
    assert cliente.delete(f"/enderecos/{eid}").status_code == 204

    r_esp = cliente.post("/especialidades", json={"nome": "Psicopedagogia"})
    assert r_esp.status_code == 201
    espid = r_esp.json()["id"]
    assert cliente.post("/especialidades", json={"nome": "Psicopedagogia"}).status_code == 409
    assert cliente.delete(f"/especialidades/{espid}").status_code == 204


def test_agendamento_transacional_e_regra_422_api(cliente):
    r_erro = cliente.post(
        "/agendamentos",
        json={
            "paciente": {"id": 10},
            "disponibilidade_id": 1,
            "vinculo_especialidade_id": 1,
            "valor_cobrado": "180.00",
            "data_agendamento": "2026-11-16",
            "hora_inicio": "10:00",
            "hora_fim": "10:50",
            "forma_pagamento": "PIX",
        },
    )
    assert r_erro.status_code == 422
    assert "inativo" in r_erro.json()["erros"][0]

    r_ok = cliente.post(
        "/agendamentos",
        json={
            "paciente": {"cpf": "298.369.579-44"},
            "disponibilidade_id": 1,
            "vinculo_especialidade_id": 1,
            "valor_cobrado": "200.00",
            "data_agendamento": "2026-11-16",
            "hora_inicio": "10:00",
            "hora_fim": "10:50",
            "forma_pagamento": "PIX",
        },
    )
    assert r_ok.status_code == 201
    ag_id = r_ok.json()["agendamento_id"]
    assert r_ok.json()["status_pagamento"] == "PENDENTE"

    r_canc = cliente.post(f"/agendamentos/{ag_id}/cancelamento")
    assert r_canc.status_code == 200
    assert r_canc.json()["status_agendamento"] == "CANCELADO"
    assert r_canc.json()["pagamento_id"] is None


# testa HTTP 200 e retorno dos relatorios na API
def test_relatorios_api(cliente):
    r_jan = cliente.get("/relatorios/ocupacao-janelas", params={"max_agendamentos": 0})
    assert r_jan.status_code == 200
    assert [j["disponibilidade_id"] for j in r_jan.json()] == [14, 10]

    r_esp = cliente.get("/relatorios/resumo-especialidades", params={"min_agendamentos": 0})
    assert r_esp.status_code == 200
    assert len(r_esp.json()) == 10

    r_fin = cliente.get("/relatorios/financeiro-mensal", params={"mes": "2026-10"})
    assert r_fin.status_code == 200
    assert len(r_fin.json()) > 0


def test_esquema_ausente_retorna_503(banco_descartavel, monkeypatch):
    monkeypatch.setenv("PGDATABASE", banco_descartavel())
    with TestClient(app) as c:
        r = c.get("/especialidades")
    assert r.status_code == 503
    assert "psidoc banco criar" in r.json()["erros"][0]
