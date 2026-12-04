from datetime import date, time
from decimal import Decimal

import pytest
from pydantic import ValidationError

from psidoc.dto import (
    AgendamentoNovo,
    AtendimentoNovo,
    EnderecoNovo,
    PacienteNovo,
    PacienteRef,
)
from psidoc.mensagens import mensagens
from psidoc.validacao import (
    escapar_like,
    normalizar_cep,
    normalizar_cpf,
    normalizar_decimal,
    normalizar_uf,
    validar_cpf,
)


def test_cpf_normalizacao_e_validacao():
    assert normalizar_cpf("298.369.579-44") == "29836957944"
    assert validar_cpf("529.982.247-25") == "52998224725"
    with pytest.raises(ValueError, match="11 dígitos"):
        normalizar_cpf("123")
    with pytest.raises(ValueError, match="11 dígitos válidos"):
        validar_cpf("111.111.111-11")
    with pytest.raises(ValueError, match="dígito verificador"):
        validar_cpf("52998224720")


def test_cep_uf_decimal_e_like():
    assert normalizar_cep("63900-000") == "63900000"
    assert normalizar_uf(" ce ") == "CE"
    assert normalizar_decimal("1.250,50") == "1250.50"
    assert normalizar_decimal("180.00") == "180.00"
    assert escapar_like(r"100%_a\b") == r"100\%\_a\\b"
    with pytest.raises(ValueError, match="8 dígitos"):
        normalizar_cep("6390")
    with pytest.raises(ValueError, match="2 letras"):
        normalizar_uf("CE1")


def test_paciente_ref_exige_exatamente_um_identificador():
    assert PacienteRef(id=4).descricao() == "id 4"
    assert PacienteRef(cpf="298.369.579-44").cpf == "29836957944"
    with pytest.raises(ValidationError) as exc:
        PacienteRef()
    assert "informe o id ou o CPF" in mensagens(exc.value.errors())[0]
    with pytest.raises(ValidationError):
        PacienteRef(id=4, cpf="29836957944")


def test_modelos_validam_e_traduzem_erros_em_portugues():
    with pytest.raises(ValidationError) as exc:
        PacienteNovo(
            endereco_id=0,
            nome="",
            data_nascimento=date(1890, 1, 1),
            cpf="123",
            genero="INVALIDO",
        )
    erros = mensagens(exc.value.errors())
    assert any("endereco_id: deve ser maior que 0" == e for e in erros)
    assert any("nome: não pode ficar vazio" == e for e in erros)
    assert any("1900-01-01" in e for e in erros)
    assert any("CPF deve ter 11 dígitos" in e for e in erros)
    assert any("valores aceitos" in e for e in erros)


def test_endereco_normaliza_cep_e_uf():
    e = EnderecoNovo(
        logradouro="Rua Nova",
        numero="10",
        bairro="Centro",
        municipio="Quixadá",
        estado="ce",
        cep="63900-123",
    )
    assert (e.estado, e.cep) == ("CE", "63900123")


def test_agendamento_valida_horario_e_parcelas():
    with pytest.raises(ValidationError) as exc:
        AgendamentoNovo(
            paciente=PacienteRef(id=4),
            disponibilidade_id=1,
            vinculo_especialidade_id=1,
            valor_cobrado=Decimal("180.00"),
            data_agendamento=date(2026, 11, 16),
            hora_inicio=time(10, 0),
            hora_fim=time(9, 0),
            forma_pagamento="PIX",
            quantidade_parcelas=1,
        )
    assert "hora_fim deve ser posterior" in mensagens(exc.value.errors())[0]

    with pytest.raises(ValidationError) as exc2:
        AgendamentoNovo(
            paciente=PacienteRef(id=4),
            disponibilidade_id=1,
            vinculo_especialidade_id=1,
            valor_cobrado=Decimal("180.00"),
            data_agendamento=date(2026, 11, 16),
            hora_inicio=time(10, 0),
            hora_fim=time(10, 50),
            forma_pagamento="PIX",
            quantidade_parcelas=3,
        )
    assert "cartão de crédito" in mensagens(exc2.value.errors())[0]


def test_atendimento_presente_exige_horarios_reais():
    with pytest.raises(ValidationError) as exc:
        AtendimentoNovo(status_presenca="PRESENTE")
    assert "inicio_real e fim_real" in mensagens(exc.value.errors())[0]
