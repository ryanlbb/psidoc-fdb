"""Exceções de domínio independentes do driver e tradução dos erros do banco."""

from psycopg import errors


class ErroDominio(Exception): ...


class Duplicidade(ErroDominio): ...


class ReferenciaInvalida(ErroDominio): ...


class DadosInvalidos(ErroDominio): ...


class RegraViolada(ErroDominio): ...


class NaoEncontrado(ErroDominio):
    def __init__(self, recurso: str, chave):
        super().__init__(f"{recurso} não encontrado: {chave}")
        self.recurso, self.chave = recurso, chave


# Chave: nome da restrição ou trigger no DDL (psidoc/sql/01_esquema.sql)
MENSAGENS = {
    # Endereço
    "ck_endereco_uf": "Estado (UF) deve conter exatamente 2 letras maiúsculas",
    "ck_endereco_cep": "CEP deve conter exatamente 8 dígitos numéricos",
    # Paciente
    "uq_paciente_cpf": "Já existe paciente cadastrado com este CPF",
    "ck_paciente_cpf": "CPF do paciente deve conter 11 dígitos numéricos",
    "ck_paciente_nascimento": "Data de nascimento do paciente não pode ser anterior a 1900-01-01",
    "fk_paciente_endereco": "Endereço informado não existe ou ainda está em uso por paciente",
    # Prontuário
    "uq_prontuario_paciente": "Este paciente já possui prontuário cadastrado",
    "ck_prontuario_renda": "Renda familiar não pode ser negativa",
    "fk_prontuario_paciente": "Paciente informado não existe ou possui prontuário vinculado",
    # Responsável legal e vínculos
    "uq_responsavel_cpf": "Já existe responsável legal cadastrado com este CPF",
    "ck_responsavel_cpf": "CPF do responsável deve conter 11 dígitos numéricos",
    "fk_responsavel_endereco": "Endereço informado não existe ou ainda está em uso por responsável",
    "pk_vinculo_paciente_responsavel": "Vínculo entre paciente e responsável já existe",
    "fk_vpr_paciente": "Paciente informado não existe ou possui responsável vinculado",
    "fk_vpr_responsavel": "Responsável informado não existe ou possui paciente vinculado",
    # Usuário, psicólogo e gestor
    "uq_usuario_cpf": "Já existe usuário cadastrado com este CPF",
    "uq_usuario_email": "Já existe usuário cadastrado com este e-mail",
    "ck_usuario_cpf": "CPF do usuário deve conter 11 dígitos numéricos",
    "ck_usuario_email": "Formato de e-mail inválido",
    "ck_usuario_especializacao": "Usuário deve ser especializado como psicólogo e/ou gestor",
    "uq_psicologo_crp": "Já existe psicólogo cadastrado com este número de CRP",
    "fk_psicologo_usuario": "Usuário informado não existe ou está vinculado como psicólogo",
    "fk_gestor_usuario": "Usuário informado não existe ou está vinculado como gestor",
    # Especialidade e disponibilidade
    "uq_especialidade_nome": "Já existe especialidade cadastrada com este nome",
    "uq_vinculo_especialidade_psicologo": "Psicólogo já possui esta especialidade vinculada",
    "fk_vep_especialidade": "Especialidade informada não existe ou está vinculada a psicólogos",
    "fk_vep_psicologo": "Psicólogo informado não existe ou possui especialidades vinculadas",
    "uq_disponibilidade_janela": "Já existe janela cadastrada neste dia e horário para o psicólogo",
    "ck_disponibilidade_janela": "Horário final da janela deve ser posterior ao inicial",
    "fk_disponibilidade_psicologo": "Psicólogo informado não existe ou possui janelas na agenda",
    # Vínculo terapêutico
    "uq_vpp_periodo": "Vínculo terapêutico duplicado para este período",
    "uq_vpp_vinculo_aberto": (
        "Já existe vínculo terapêutico em aberto entre este psicólogo e paciente"
    ),
    "ck_vpp_periodo": "Data de fim do vínculo não pode ser anterior à data de início",
    "ck_vpp_motivo": "Motivo de encerramento só pode ser informado com data de fim preenchida",
    "fk_vpp_psicologo": "Psicólogo informado não existe ou possui vínculos terapêuticos",
    "fk_vpp_paciente": "Paciente informado não existe ou possui vínculos terapêuticos",
    # Agendamento
    "ck_agendamento_valor": "Valor cobrado não pode ser negativo",
    "ck_agendamento_horario": "Hora de fim do agendamento deve ser posterior à hora de início",
    "ck_agendamento_cancelamento": "Data de cancelamento exige status CANCELADO e vice-versa",
    "uq_agendamento_sem_conflito": (
        "Já existe agendamento ativo neste horário para a janela informada"
    ),
    "fk_agendamento_paciente": "Paciente informado não existe ou possui agendamentos vinculados",
    "fk_agendamento_disponibilidade": "Disponibilidade de agenda informada não existe",
    "fk_agendamento_vinculo_especialidade": (
        "Vínculo de especialidade do psicólogo informado não existe"
    ),
    "ck_agendamento_psicologo_divergente": (
        "Disponibilidade de agenda e vínculo de especialidade pertencem a psicólogos diferentes"
    ),
    "ck_agendamento_dia_semana": "A data do agendamento não corresponde ao dia da disponibilidade",
    "ck_agendamento_fora_janela": "O horário do agendamento está fora da janela de disponibilidade",
    # Pagamento
    "uq_pagamento_agendamento": "Este agendamento já possui cobrança registrada",
    "ck_pagamento_parcelas": "Quantidade de parcelas deve ficar entre 1 e 12",
    "ck_pagamento_parcelas_forma": (
        "Parcelamento acima de 1 vez é permitido apenas no cartão de crédito"
    ),
    "ck_pagamento_data": "Data de pagamento só pode ser informada quando o status for PAGO",
    "fk_pagamento_agendamento": "Agendamento informado não existe ou possui pagamento vinculado",
    # Sessão e evolução
    "uq_sessao_agendamento": "Já existe sessão de atendimento registrada para este agendamento",
    "ck_sessao_periodo": "Fim real da sessão não pode ser anterior ao início real",
    "ck_sessao_presente": "Horários reais de início e fim são obrigatórios quando presente",
    "ck_sessao_justificativa": "Justificativa de falta só pode ser informada quando ausente",
    "fk_sessao_agendamento": "Agendamento informado não existe ou possui sessão registrada",
    "uq_evolucao_sessao": "Já existe evolução psicológica registrada para esta sessão",
    "ck_evolucao_texto": "Texto da evolução psicológica não pode ficar vazio",
    "fk_evolucao_sessao": "Sessão informada não existe ou possui evolução psicológica registrada",
}

REGRAS_TRIGGER = frozenset(
    {
        "ck_usuario_especializacao",
        "ck_agendamento_psicologo_divergente",
        "ck_agendamento_dia_semana",
        "ck_agendamento_fora_janela",
    }
)

# Mensagem padrão quando psycopg.errors.UndefinedTable ocorre antes de `psidoc banco criar`
ESQUEMA_AUSENTE = "O banco não tem o esquema da aplicação; rode: psidoc banco criar"


def traduzir(e: errors.Error) -> ErroDominio:
    """Converte IntegrityError ou DataError do PostgreSQL em exceção de domínio."""
    if isinstance(e, errors.DataError):
        return DadosInvalidos("Dado inválido: " + (e.diag.message_primary or str(e)))
    nome = e.diag.constraint_name or ""
    msg = MENSAGENS.get(nome)
    if msg is None:
        if isinstance(e, errors.CheckViolation) and e.diag.message_primary:
            msg = e.diag.message_primary
        else:
            msg = "Operação viola uma regra do banco"
    if isinstance(e, errors.UniqueViolation):
        return Duplicidade(msg)
    if isinstance(e, (errors.ForeignKeyViolation, errors.RestrictViolation)):
        return ReferenciaInvalida(msg)
    if nome in REGRAS_TRIGGER:
        return RegraViolada(msg)
    return DadosInvalidos(msg)
