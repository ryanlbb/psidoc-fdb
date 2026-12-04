from datetime import date

from psycopg import errors
from psycopg_pool import ConnectionPool

from psidoc.dto import (
    AgendamentoAlteracao,
    AgendamentoDetalhe,
    AgendamentoNovo,
    AtendimentoNovo,
    AtendimentoRegistrado,
    PacienteRef,
)
from psidoc.erros import (
    DadosInvalidos,
    NaoEncontrado,
    ReferenciaInvalida,
    RegraViolada,
)
from psidoc.repositorios import AgendamentoRepositorio, PacienteRepositorio
from psidoc.servicos.base import id_paciente, transacao, validar_paginacao

STATUS_VALIDOS = frozenset({"AGENDADO", "CANCELADO", "CONCLUIDO"})
LIMITE_COBRANCAS_ATRASADAS = 1


class AgendamentoServico:
    """CRUD de agendamentos e operações de negócio transacionais da clínica."""

    def __init__(self, pool: ConnectionPool):
        self.pool = pool

    def criar(self, novo: AgendamentoNovo) -> AgendamentoDetalhe:
        """Operação transacional 1: agenda consulta e gera a cobrança inicial.

        Regras de domínio que uma restrição de tabela não garante sozinha:
        - bloqueio FOR UPDATE no paciente para serializar agendamentos concorrentes;
        - paciente precisa estar ativo;
        - paciente com cobrança ATRASADA em aberto não pode abrir novo agendamento;
        - psicólogo da disponibilidade precisa estar ativo;
        - não pode haver sobreposição de intervalo de horário (paciente ou psicólogo).

        Insere em `agendamento` e em `pagamento` na mesma transação: se qualquer
        etapa falhar, nada fica gravado.
        """
        with transacao(self.pool) as conn:
            pac_repo = PacienteRepositorio(conn)
            ag_repo = AgendamentoRepositorio(conn)

            pid = id_paciente(conn, novo.paciente)
            linha_pac = pac_repo.bloquear(pid)
            if linha_pac is None:
                raise NaoEncontrado("paciente", novo.paciente.descricao())
            _, paciente_ativo = linha_pac
            if not paciente_ativo:
                raise RegraViolada(
                    f"Paciente ({novo.paciente.descricao()}) está inativo e não pode agendar"
                )

            atrasados = ag_repo.contar_atrasados_paciente(pid)
            if atrasados >= LIMITE_COBRANCAS_ATRASADAS:
                raise RegraViolada(
                    f"Paciente ({novo.paciente.descricao()}) possui {atrasados} "
                    "cobrança(s) atrasada(s) em aberto; regularize antes de agendar"
                )

            psi = ag_repo.psicologo_da_disponibilidade(novo.disponibilidade_id)
            if psi is None:
                raise ReferenciaInvalida("Disponibilidade de agenda informada não existe")
            psicologo_id, psicologo_ativo = psi
            if not psicologo_ativo:
                raise RegraViolada("Psicólogo vinculado à disponibilidade está inativo")

            if ag_repo.existe_conflito_paciente(
                paciente_id=pid,
                data_agendamento=novo.data_agendamento,
                hora_inicio=novo.hora_inicio,
                hora_fim=novo.hora_fim,
            ):
                raise RegraViolada(
                    "Paciente já possui outro agendamento ativo com horário sobreposto nesta data"
                )

            if ag_repo.existe_conflito_psicologo(
                psicologo_id=psicologo_id,
                data_agendamento=novo.data_agendamento,
                hora_inicio=novo.hora_inicio,
                hora_fim=novo.hora_fim,
            ):
                raise RegraViolada(
                    "Psicólogo já possui outro agendamento ativo com horário sobreposto nesta data"
                )

            ag_id = ag_repo.inserir(
                paciente_id=pid,
                disponibilidade_id=novo.disponibilidade_id,
                vinculo_especialidade_id=novo.vinculo_especialidade_id,
                valor_cobrado=novo.valor_cobrado,
                data_agendamento=novo.data_agendamento,
                hora_inicio=novo.hora_inicio,
                hora_fim=novo.hora_fim,
            )
            ag_repo.inserir_pagamento(
                agendamento_id=ag_id,
                forma_pagamento=novo.forma_pagamento,
                quantidade_parcelas=novo.quantidade_parcelas,
            )
            return ag_repo.obter(ag_id)

    def obter(self, id: int) -> AgendamentoDetalhe:
        with transacao(self.pool) as conn:
            ag = AgendamentoRepositorio(conn).obter(id)
        if ag is None:
            raise NaoEncontrado("agendamento", id)
        return ag

    def listar(
        self,
        *,
        paciente: PacienteRef | None = None,
        psicologo_id: int | None = None,
        status: str | None = None,
        data_inicio: date | None = None,
        data_fim: date | None = None,
        limite: int = 20,
        pagina: int = 1,
    ) -> list[AgendamentoDetalhe]:
        offset = validar_paginacao(limite, pagina)
        st = None
        if status is not None:
            st = status.strip().upper()
            if st not in STATUS_VALIDOS:
                raise DadosInvalidos("Status inválido; use AGENDADO, CANCELADO ou CONCLUIDO")
        if data_inicio is not None and data_fim is not None and data_fim < data_inicio:
            raise DadosInvalidos("data_fim não pode ser anterior a data_inicio")
        with transacao(self.pool) as conn:
            pid = None if paciente is None else id_paciente(conn, paciente)
            return AgendamentoRepositorio(conn).buscar(
                paciente_id=pid,
                psicologo_id=psicologo_id,
                status=st,
                data_inicio=data_inicio,
                data_fim=data_fim,
                limite=limite,
                offset=offset,
            )

    def atualizar(self, id: int, alteracao: AgendamentoAlteracao) -> AgendamentoDetalhe:
        mudancas = alteracao.model_dump(exclude_unset=True)
        if not mudancas:
            raise DadosInvalidos("Informe ao menos um campo para atualizar")
        with transacao(self.pool) as conn:
            ag_repo = AgendamentoRepositorio(conn)
            atual = ag_repo.bloquear(id)
            if atual is None:
                raise NaoEncontrado("agendamento", id)
            if atual["status_agendamento"] != "AGENDADO":
                raise RegraViolada(
                    "Só é possível alterar agendamentos com status AGENDADO "
                    f"(atual: {atual['status_agendamento']})"
                )

            nova_disp = mudancas.get("disponibilidade_id", atual["disponibilidade_id"])
            nova_data = mudancas.get("data_agendamento", atual["data_agendamento"])
            nova_ini = mudancas.get("hora_inicio", atual["hora_inicio"])
            nova_fim = mudancas.get("hora_fim", atual["hora_fim"])
            if nova_fim <= nova_ini:
                raise DadosInvalidos("hora_fim deve ser posterior a hora_inicio")

            psi = ag_repo.psicologo_da_disponibilidade(nova_disp)
            if psi is None:
                raise ReferenciaInvalida("Disponibilidade de agenda informada não existe")
            psicologo_id, psicologo_ativo = psi
            if not psicologo_ativo:
                raise RegraViolada("Psicólogo vinculado à disponibilidade está inativo")

            if ag_repo.existe_conflito_paciente(
                paciente_id=atual["paciente_id"],
                data_agendamento=nova_data,
                hora_inicio=nova_ini,
                hora_fim=nova_fim,
                ignorar_id=id,
            ):
                raise RegraViolada(
                    "Paciente já possui outro agendamento ativo com horário sobreposto nesta data"
                )

            if ag_repo.existe_conflito_psicologo(
                psicologo_id=psicologo_id,
                data_agendamento=nova_data,
                hora_inicio=nova_ini,
                hora_fim=nova_fim,
                ignorar_id=id,
            ):
                raise RegraViolada(
                    "Psicólogo já possui outro agendamento ativo com horário sobreposto nesta data"
                )

            ag_repo.atualizar(id, mudancas)
            return ag_repo.obter(id)

    def cancelar(self, id: int) -> AgendamentoDetalhe:
        """Operação transacional 2: cancela agendamento e remove cobrança em aberto.

        Impede cancelar agendamentos já concluídos/cancelados ou já pagos.
        Altera `pagamento` e `agendamento` atomicamente na mesma transação.
        """
        with transacao(self.pool) as conn:
            ag_repo = AgendamentoRepositorio(conn)
            atual = ag_repo.bloquear(id)
            if atual is None:
                raise NaoEncontrado("agendamento", id)
            if atual["status_agendamento"] != "AGENDADO":
                raise RegraViolada(
                    "Só é possível cancelar agendamentos com status AGENDADO "
                    f"(atual: {atual['status_agendamento']})"
                )
            if atual["status_pagamento"] == "PAGO":
                raise RegraViolada(
                    "Não é possível cancelar um agendamento cujo pagamento já foi quitado"
                )
            ag_repo.remover_pagamento(id)
            ag_repo.cancelar(id)
            return ag_repo.obter(id)

    def registrar_atendimento(
        self, id: int, atendimento: AtendimentoNovo
    ) -> AtendimentoRegistrado:
        """Operação transacional 3: conclui consulta, grava sessão, evolução e quitação.

        Altera até quatro tabelas numa única transação (`agendamento`,
        `sessao_atendimento`, `evolucao_psicologica` e `pagamento`):
        - só aceita agendamentos com status AGENDADO;
        - proíbe evolução psicológica quando status_presenca é AUSENTE;
        - em qualquer erro, todo o bloco sofre ROLLBACK (agendamento segue AGENDADO).
        """
        with transacao(self.pool) as conn:
            ag_repo = AgendamentoRepositorio(conn)
            atual = ag_repo.bloquear(id)
            if atual is None:
                raise NaoEncontrado("agendamento", id)
            if atual["status_agendamento"] != "AGENDADO":
                raise RegraViolada(
                    "Só é possível registrar atendimento para agendamentos com status AGENDADO "
                    f"(atual: {atual['status_agendamento']})"
                )

            ag_repo.concluir(id)
            sessao_id = ag_repo.inserir_sessao(
                agendamento_id=id,
                inicio_real=atendimento.inicio_real,
                fim_real=atendimento.fim_real,
                status_presenca=atendimento.status_presenca,
                justificativa_falta=atendimento.justificativa_falta,
            )

            evolucao_id: int | None = None
            if atendimento.texto_evolucao is not None:
                if atendimento.status_presenca != "PRESENTE":
                    raise RegraViolada(
                        "Não é permitido registrar evolução psicológica "
                        "quando o paciente esteve AUSENTE"
                    )
                evolucao_id = ag_repo.inserir_evolucao(
                    sessao_id=sessao_id,
                    texto_evolucao=atendimento.texto_evolucao,
                )

            status_pag = atual["status_pagamento"]
            if atendimento.marcar_pago:
                if status_pag is None:
                    raise RegraViolada("Agendamento não possui cobrança registrada para quitação")
                status_pag = ag_repo.marcar_pagamento_pago(id)

            return AtendimentoRegistrado(
                agendamento_id=id,
                status_agendamento="CONCLUIDO",
                sessao_id=sessao_id,
                status_presenca=atendimento.status_presenca,
                evolucao_id=evolucao_id,
                status_pagamento=status_pag,
            )

    def remover(self, id: int) -> None:
        try:
            with transacao(self.pool) as conn:
                if not AgendamentoRepositorio(conn).remover(id):
                    raise NaoEncontrado("agendamento", id)
        except ReferenciaInvalida as e:
            causa = e.__cause__
            tabela = causa.diag.table_name if isinstance(causa, errors.Error) else None
            raise ReferenciaInvalida(
                f"Agendamento {id} ainda é referenciado em {tabela or 'outra tabela'}"
            ) from causa
