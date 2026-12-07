from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, time
from decimal import Decimal
from threading import Event
from time import monotonic, sleep

import psycopg
import pytest

from psidoc.config import carregar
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


def test_agendar_consulta_cria_agendamento_e_pagamento_atomicamente(servicos):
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


@pytest.mark.parametrize("remarcar", [False, True], ids=["criar", "atualizar"])
def test_psicologo_nao_aceita_horarios_sobrepostos_concorrentes(servicos, monkeypatch, remarcar):
    primeira_insercao = Event()
    liberar_commit = Event()
    segunda_tentativa = Event()
    segunda_conexao = None
    criar_pagamento = AgendamentoRepositorio.inserir_pagamento
    bloquear_psicologo = AgendamentoRepositorio.bloquear_psicologo

    def aguardar_commit(self, **kwargs):
        if kwargs["agendamento_id"] == 33:
            primeira_insercao.set()
            assert liberar_commit.wait(timeout=10)
        return criar_pagamento(self, **kwargs)

    def observar_segunda_tentativa(self, disponibilidade_id):
        nonlocal segunda_conexao
        if primeira_insercao.is_set():
            segunda_conexao = self.conn.info.backend_pid
            segunda_tentativa.set()
        return bloquear_psicologo(self, disponibilidade_id)

    monkeypatch.setattr(AgendamentoRepositorio, "inserir_pagamento", aguardar_commit)
    monkeypatch.setattr(AgendamentoRepositorio, "bloquear_psicologo", observar_segunda_tentativa)
    dia = date(2026, 11, 16)

    def criar(paciente_id, inicio, fim):
        return servicos.agendamentos.criar(
            AgendamentoNovo(
                paciente=PacienteRef(id=paciente_id),
                disponibilidade_id=1,
                vinculo_especialidade_id=1,
                valor_cobrado=Decimal("180.00"),
                data_agendamento=dia,
                hora_inicio=inicio,
                hora_fim=fim,
                forma_pagamento="PIX",
            )
        )

    def concorrer():
        inicio, fim = time(10, 30), time(11, 20)
        if remarcar:
            return servicos.agendamentos.atualizar(
                27,
                AgendamentoAlteracao(
                    disponibilidade_id=1, data_agendamento=dia, hora_inicio=inicio, hora_fim=fim
                ),
            )
        return criar(5, inicio, fim)

    with ThreadPoolExecutor(max_workers=2) as executor:
        primeira = executor.submit(criar, 4, time(10), time(10, 50))
        try:
            assert primeira_insercao.wait(timeout=5)
            segunda = executor.submit(concorrer)
            assert segunda_tentativa.wait(timeout=5)
            with psycopg.connect(carregar().conninfo, autocommit=True) as conn:
                prazo = monotonic() + 5
                while monotonic() < prazo and not segunda.done():
                    (bloqueada,) = conn.execute(
                        "SELECT cardinality(pg_blocking_pids(%s)) > 0", (segunda_conexao,)
                    ).fetchone()
                    if bloqueada:
                        break
                    sleep(0.01)
                else:
                    pytest.fail("A segunda gravação deveria aguardar a primeira transação")
        finally:
            liberar_commit.set()
        assert primeira.result(timeout=5).status_pagamento == "PENDENTE"
        with pytest.raises(RegraViolada, match="Psicólogo.*horário sobreposto"):
            segunda.result(timeout=5)

    assert len(servicos.agendamentos.listar(data_inicio=dia, data_fim=dia)) == 1
    if remarcar:
        assert servicos.agendamentos.obter(27).data_agendamento == date(2026, 11, 11)


def test_agendar_rejeita_paciente_inativo(servicos):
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

    assert servicos.agendamentos.listar(data_inicio=date(2026, 11, 16)) == []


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
    assert cancelado.pagamento_id is None

    with pytest.raises(RegraViolada, match="AGENDADO"):
        servicos.agendamentos.cancelar(26)


def test_registrar_atendimento_completo_e_rollback_em_erro(servicos):
    with pytest.raises(RegraViolada, match="AUSENTE"):
        servicos.agendamentos.registrar_atendimento(
            26,
            AtendimentoNovo(
                status_presenca="AUSENTE",
                justificativa_falta="Chuva forte",
                texto_evolucao="Não deveria gravar",
            ),
        )
    ag = servicos.agendamentos.obter(26)
    assert ag.status_agendamento == "AGENDADO"
    assert ag.sessao_id is None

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


def test_relatorios_tp2_e_juncao_externa_com_having(servicos):
    fat_todos = servicos.relatorios.faturamento_psicologos(min_agendamentos=0)
    assert len(fat_todos) == 10
    fat_min2 = servicos.relatorios.faturamento_psicologos(min_agendamentos=2)
    assert all(r.total_agendamentos >= 2 for r in fat_min2)

    sem_pront = servicos.relatorios.pacientes_sem_prontuario()
    assert [p.id for p in sem_pront] == [14, 13]
    assert [p.id for p in servicos.relatorios.pacientes_sem_prontuario("Fortaleza")] == [14]

    sem_ev = servicos.relatorios.sessoes_sem_evolucao()
    assert [s.sessao_id for s in sem_ev] == [21, 22]

    faltas = servicos.relatorios.taxa_faltas(min_sessoes=2)
    assert len(faltas) > 0
    assert all(f.sessoes_registradas >= 2 for f in faltas)

    inad = servicos.relatorios.inadimplentes()
    assert len(inad) >= 1
    assert inad[0].total_devido >= inad[-1].total_devido

    ps_esp = servicos.relatorios.psicologos_especialidades()
    assert len(ps_esp) == 4

    vazias = servicos.relatorios.ocupacao_janelas(min_agendamentos=0, max_agendamentos=0)
    assert [j.disponibilidade_id for j in vazias] == [14, 10]
    assert all(j.total_agendamentos == 0 for j in vazias)

    menores = servicos.relatorios.menores_responsaveis(min_responsaveis=0)
    assert len(menores) == 6
    com_dois = servicos.relatorios.menores_responsaveis(min_responsaveis=2)
    assert all(m.qtd_responsaveis >= 2 for m in com_dois)

    resumo_todas = servicos.relatorios.resumo_especialidades(min_agendamentos=0)
    assert len(resumo_todas) == 10
    zeradas = {r.especialidade for r in resumo_todas if r.total_agendamentos == 0}
    assert zeradas == {"Psicologia Organizacional", "Psicologia Social"}

    fin_out = servicos.relatorios.financeiro_mensal(mes="2026-10")
    assert len(fin_out) > 0
    assert all(f.mes == "2026-10" for f in fin_out)

    with pytest.raises(DadosInvalidos):
        servicos.relatorios.financeiro_mensal(mes="10/2026")
