from datetime import UTC, date, datetime, time
from decimal import Decimal

import pytest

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
from psidoc.erros import (
    DadosInvalidos,
    Duplicidade,
    NaoEncontrado,
    ReferenciaInvalida,
    RegraViolada,
)
from psidoc.repositorios import AgendamentoRepositorio

# Paciente 4 (Ana Beatriz Costa) está ativa e sem cobranças atrasadas
ANA_REF_ID = PacienteRef(id=4)
ANA_REF_CPF = PacienteRef(cpf="298.369.579-44")

CLARA = PacienteNovo(
    endereco_id=1,
    nome="Clara Nunes Mendes",
    data_nascimento=date(1995, 4, 10),
    telefone="(88) 99999-1234",
    cpf="52998224725",
    genero="FEMININO",
)


# ------------------------------------------------------------------ CRUD: Endereço
def test_crud_endereco(servicos):
    criado = servicos.enderecos.criar(
        EnderecoNovo(
            logradouro="Rua das Flores",
            numero="100",
            bairro="Centro",
            municipio="Sobral",
            estado="ce",
            cep="62010-000",
        )
    )
    assert criado.id == 15
    assert servicos.enderecos.obter(15) == criado

    atualizado = servicos.enderecos.atualizar(15, EnderecoAlteracao(numero="200"))
    assert atualizado.numero == "200"
    assert atualizado.logradouro == "Rua das Flores"

    pag1 = servicos.enderecos.listar(municipio="Quixadá", limite=3, pagina=1)
    pag2 = servicos.enderecos.listar(municipio="Quixadá", limite=3, pagina=2)
    assert len(pag1) == 3 and len(pag2) == 3
    assert {e.id for e in pag1}.isdisjoint({e.id for e in pag2})

    servicos.enderecos.remover(15)
    with pytest.raises(NaoEncontrado):
        servicos.enderecos.obter(15)


def test_remover_endereco_em_uso_falha_com_referencia_invalida(servicos):
    with pytest.raises(ReferenciaInvalida, match="em uso"):
        servicos.enderecos.remover(1)


# ------------------------------------------------------------------ CRUD: Especialidade
def test_crud_especialidade(servicos):
    criada = servicos.especialidades.criar(EspecialidadeNova(nome="Psicologia Jurídica"))
    assert criada.id == 11
    assert servicos.especialidades.obter(11) == criada

    with pytest.raises(Duplicidade, match="especialidade"):
        servicos.especialidades.criar(EspecialidadeNova(nome="Psicologia Jurídica"))

    alterada = servicos.especialidades.atualizar(
        11, EspecialidadeAlteracao(nome="Psicologia Forense")
    )
    assert alterada.nome == "Psicologia Forense"

    filtradas = servicos.especialidades.listar(nome="Forense")
    assert [e.id for e in filtradas] == [11]

    servicos.especialidades.remover(11)
    with pytest.raises(NaoEncontrado):
        servicos.especialidades.obter(11)


# ------------------------------------------------------------------ CRUD: Paciente
def test_crud_paciente_por_id_e_cpf(servicos):
    criado = servicos.pacientes.criar(CLARA)
    assert criado.id == 15
    assert servicos.pacientes.obter(PacienteRef(id=15)) == criado
    assert servicos.pacientes.obter(PacienteRef(cpf="529.982.247-25")) == criado

    with pytest.raises(Duplicidade, match="CPF"):
        servicos.pacientes.criar(CLARA)

    atualizado = servicos.pacientes.atualizar(
        PacienteRef(cpf="52998224725"),
        PacienteAlteracao(telefone="(88) 98888-0000"),
    )
    assert atualizado.telefone == "(88) 98888-0000"
    assert atualizado.nome == "Clara Nunes Mendes"

    lista = servicos.pacientes.listar(municipio="Quixadá", esta_ativo=True, limite=5, pagina=1)
    assert len(lista) == 5

    servicos.pacientes.remover(PacienteRef(id=15))
    with pytest.raises(NaoEncontrado):
        servicos.pacientes.obter(PacienteRef(id=15))


def test_paciente_erros_fk_e_inexistente(servicos):
    with pytest.raises(ReferenciaInvalida, match="Endereço informado não existe"):
        servicos.pacientes.criar(CLARA.model_copy(update={"endereco_id": 999}))

    with pytest.raises(ReferenciaInvalida, match="referenciado"):
        servicos.pacientes.remover(ANA_REF_ID)

    with pytest.raises(NaoEncontrado):
        servicos.pacientes.obter(PacienteRef(id=999))


# ------------------------------------------------------------------ Transação 1: Agendar
def test_agendar_consulta_cria_agendamento_e_pagamento_atomicamente(servicos):
    # 2026-11-16 é SEGUNDA; disponibilidade 1 pertence ao psicólogo 1 (08:00-12:00)
    criado = servicos.agendamentos.criar(
        AgendamentoNovo(
            paciente=ANA_REF_CPF,
            disponibilidade_id=1,
            vinculo_especialidade_id=1,
            valor_cobrado=Decimal("190.00"),
            data_agendamento=date(2026, 11, 16),
            hora_inicio=time(10, 0),
            hora_fim=time(10, 50),
            forma_pagamento="CREDITO",
            quantidade_parcelas=2,
        )
    )
    assert criado.agendamento_id == 33
    assert criado.status_agendamento == "AGENDADO"
    assert criado.pagamento_id is not None
    assert criado.forma_pagamento == "CREDITO"
    assert criado.quantidade_parcelas == 2
    assert criado.status_pagamento == "PENDENTE"


def test_agendar_rejeita_paciente_inativo(servicos):
    # Paciente 10 (Camila) está inativa nos dados do TP2
    with pytest.raises(RegraViolada, match="inativo"):
        servicos.agendamentos.criar(
            AgendamentoNovo(
                paciente=PacienteRef(id=10),
                disponibilidade_id=1,
                vinculo_especialidade_id=1,
                valor_cobrado=Decimal("180.00"),
                data_agendamento=date(2026, 11, 16),
                hora_inicio=time(10, 0),
                hora_fim=time(10, 50),
                forma_pagamento="PIX",
            )
        )
    assert len(servicos.agendamentos.listar(data_inicio=date(2026, 11, 16))) == 0


def test_agendar_rejeita_paciente_com_cobranca_atrasada(servicos):
    # Paciente 1 (Lucas) possui cobrança ATRASADO nos dados do TP2
    with pytest.raises(RegraViolada, match="atrasada"):
        servicos.agendamentos.criar(
            AgendamentoNovo(
                paciente=PacienteRef(id=1),
                disponibilidade_id=1,
                vinculo_especialidade_id=1,
                valor_cobrado=Decimal("180.00"),
                data_agendamento=date(2026, 11, 16),
                hora_inicio=time(10, 0),
                hora_fim=time(10, 50),
                forma_pagamento="PIX",
            )
        )
    assert len(servicos.agendamentos.listar(data_inicio=date(2026, 11, 16))) == 0


def test_agendar_rejeita_sobreposicao_de_intervalo(servicos):
    # Agendamento 26 já ocupa 2026-11-09 08:00-08:50 para paciente 4 e psicólogo 1
    with pytest.raises(RegraViolada, match="horário sobreposto"):
        servicos.agendamentos.criar(
            AgendamentoNovo(
                paciente=PacienteRef(id=5),
                disponibilidade_id=1,
                vinculo_especialidade_id=1,
                valor_cobrado=Decimal("180.00"),
                data_agendamento=date(2026, 11, 9),
                hora_inicio=time(8, 30),
                hora_fim=time(9, 20),
                forma_pagamento="PIX",
            )
        )


def test_agendar_traduz_erros_dos_triggers_do_banco(servicos):
    # Disponibilidade 1 (psicólogo 1) com vínculo de especialidade 3 (psicólogo 2)
    with pytest.raises(RegraViolada, match="psicólogos diferentes"):
        servicos.agendamentos.criar(
            AgendamentoNovo(
                paciente=ANA_REF_ID,
                disponibilidade_id=1,
                vinculo_especialidade_id=3,
                valor_cobrado=Decimal("180.00"),
                data_agendamento=date(2026, 11, 16),
                hora_inicio=time(10, 0),
                hora_fim=time(10, 50),
                forma_pagamento="PIX",
            )
        )

    # 2026-11-17 é TERCA, mas disponibilidade 1 é SEGUNDA
    with pytest.raises(RegraViolada, match="não corresponde ao dia"):
        servicos.agendamentos.criar(
            AgendamentoNovo(
                paciente=ANA_REF_ID,
                disponibilidade_id=1,
                vinculo_especialidade_id=1,
                valor_cobrado=Decimal("180.00"),
                data_agendamento=date(2026, 11, 17),
                hora_inicio=time(10, 0),
                hora_fim=time(10, 50),
                forma_pagamento="PIX",
            )
        )

    # Horário 13:00-13:50 fora da janela 08:00-12:00
    with pytest.raises(RegraViolada, match="fora da janela"):
        servicos.agendamentos.criar(
            AgendamentoNovo(
                paciente=ANA_REF_ID,
                disponibilidade_id=1,
                vinculo_especialidade_id=1,
                valor_cobrado=Decimal("180.00"),
                data_agendamento=date(2026, 11, 16),
                hora_inicio=time(13, 0),
                hora_fim=time(13, 50),
                forma_pagamento="PIX",
            )
        )


def test_agendar_faz_rollback_total_se_insercao_do_pagamento_falhar(servicos, monkeypatch):
    """Garante atomicidade: se o INSERT de pagamento falhar, o agendamento não fica gravado."""

    def falha_pagamento(self, **kwargs):
        raise RuntimeError("Falha simulada ao gerar cobrança")

    monkeypatch.setattr(AgendamentoRepositorio, "inserir_pagamento", falha_pagamento)

    with pytest.raises(RuntimeError, match="Falha simulada"):
        servicos.agendamentos.criar(
            AgendamentoNovo(
                paciente=ANA_REF_ID,
                disponibilidade_id=1,
                vinculo_especialidade_id=1,
                valor_cobrado=Decimal("180.00"),
                data_agendamento=date(2026, 11, 16),
                hora_inicio=time(10, 0),
                hora_fim=time(10, 50),
                forma_pagamento="PIX",
            )
        )

    # Nenhum agendamento para 2026-11-16 foi gravado!
    assert servicos.agendamentos.listar(data_inicio=date(2026, 11, 16)) == []


# ------------------------------------------------------------------ Transações 2 e 3
def test_atualizar_e_cancelar_agendamento(servicos):
    atualizado = servicos.agendamentos.atualizar(
        26,
        AgendamentoAlteracao(
            valor_cobrado=Decimal("210.00"),
            hora_inicio=time(10, 0),
            hora_fim=time(10, 50),
        ),
    )
    assert atualizado.valor_cobrado == Decimal("210.00")
    assert atualizado.hora_inicio == time(10, 0)

    cancelado = servicos.agendamentos.cancelar(26)
    assert cancelado.status_agendamento == "CANCELADO"
    assert cancelado.cancelado_em is not None
    assert cancelado.pagamento_id is None  # cobrança pendente removida atomicamente

    # Não pode cancelar de novo
    with pytest.raises(RegraViolada, match="AGENDADO"):
        servicos.agendamentos.cancelar(26)


def test_registrar_atendimento_completo_e_rollback_em_erro(servicos):
    # Erro: tentar registrar evolução para paciente AUSENTE deve reverter tudo!
    with pytest.raises(RegraViolada, match="AUSENTE"):
        servicos.agendamentos.registrar_atendimento(
            26,
            AtendimentoNovo(
                status_presenca="AUSENTE",
                justificativa_falta="Chuva forte",
                texto_evolucao="Não deveria gravar",
            ),
        )
    # Verifica ROLLBACK total: agendamento 26 continua AGENDADO e sem sessão!
    ag = servicos.agendamentos.obter(26)
    assert ag.status_agendamento == "AGENDADO"
    assert ag.sessao_id is None

    # Agora registra atendimento completo (4 tabelas numa transação)
    tz = UTC
    res = servicos.agendamentos.registrar_atendimento(
        26,
        AtendimentoNovo(
            status_presenca="PRESENTE",
            inicio_real=datetime(2026, 11, 9, 11, 0, tzinfo=tz),
            fim_real=datetime(2026, 11, 9, 11, 50, tzinfo=tz),
            texto_evolucao="Paciente demonstrou ótima evolução clínica.",
            marcar_pago=True,
        ),
    )
    assert res.status_agendamento == "CONCLUIDO"
    assert res.evolucao_id is not None
    assert res.status_pagamento == "PAGO"

    ag_depois = servicos.agendamentos.obter(26)
    assert ag_depois.status_agendamento == "CONCLUIDO"
    assert ag_depois.possui_evolucao is True
    assert ag_depois.status_pagamento == "PAGO"


# ------------------------------------------------------------------ Relatórios (TP2)
def test_relatorios_tp2_e_juncao_externa_com_having(servicos):
    # Relatório 1 (LEFT JOIN + GROUP BY + HAVING)
    fat_todos = servicos.relatorios.faturamento_psicologos(min_agendamentos=0)
    assert len(fat_todos) == 10
    fat_min2 = servicos.relatorios.faturamento_psicologos(min_agendamentos=2)
    assert all(r.total_agendamentos >= 2 for r in fat_min2)

    # Relatório 2 (anti-join pacientes sem prontuário)
    sem_pront = servicos.relatorios.pacientes_sem_prontuario()
    assert [p.id for p in sem_pront] == [14, 13]
    assert [p.id for p in servicos.relatorios.pacientes_sem_prontuario("Fortaleza")] == [14]

    # Relatório 3 (sessões realizadas sem evolução: sessões 21 e 22)
    sem_ev = servicos.relatorios.sessoes_sem_evolucao()
    assert [s.sessao_id for s in sem_ev] == [21, 22]

    # Relatório 4 (taxa de faltas)
    faltas = servicos.relatorios.taxa_faltas(min_sessoes=2)
    assert len(faltas) > 0
    assert all(f.sessoes_registradas >= 2 for f in faltas)

    # Relatório 5 (inadimplentes acima da média - subquery no HAVING)
    inad = servicos.relatorios.inadimplentes()
    assert len(inad) >= 1
    assert inad[0].total_devido >= inad[-1].total_devido

    # Relatório 6 (psicólogos por especialidade - padrão Neuro + Infantil)
    ps_esp = servicos.relatorios.psicologos_especialidades()
    assert len(ps_esp) == 4

    # Relatório 7 (LEFT JOIN + GROUP BY + HAVING: janelas vazias com 0 agendamentos!)
    vazias = servicos.relatorios.ocupacao_janelas(min_agendamentos=0, max_agendamentos=0)
    assert [j.disponibilidade_id for j in vazias] == [14, 10]
    assert all(j.total_agendamentos == 0 for j in vazias)

    # Relatório 8 (menores de idade e responsáveis - LEFT JOIN + GROUP BY + HAVING)
    menores = servicos.relatorios.menores_responsaveis(min_responsaveis=0)
    assert len(menores) == 6
    com_dois = servicos.relatorios.menores_responsaveis(min_responsaveis=2)
    assert all(m.qtd_responsaveis >= 2 for m in com_dois)

    # Relatório 9 (Visão v_agenda_detalhada + LEFT JOIN + GROUP BY + HAVING)
    resumo_todas = servicos.relatorios.resumo_especialidades(min_agendamentos=0)
    assert len(resumo_todas) == 10
    zeradas = {r.especialidade for r in resumo_todas if r.total_agendamentos == 0}
    assert zeradas == {"Psicologia Organizacional", "Psicologia Social"}

    # Relatório 10 (Visão v_financeiro_mensal_psicologo)
    fin_out = servicos.relatorios.financeiro_mensal(mes="2026-10")
    assert len(fin_out) > 0
    assert all(f.mes == "2026-10" for f in fin_out)

    with pytest.raises(DadosInvalidos):
        servicos.relatorios.financeiro_mensal(mes="10/2026")
