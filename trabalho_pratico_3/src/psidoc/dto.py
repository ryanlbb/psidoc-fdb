"""Objetos de transferência de dados (DTOs) do PsiDoc.

Entrada: modelos Pydantic (BaseModel imutáveis), validados antes de tocar o SQL.
Saída: dataclasses imutáveis preenchidas por psycopg.rows.class_row.
"""

from dataclasses import dataclass
from datetime import date, datetime, time
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from psidoc.validacao import normalizar_cep, normalizar_cpf, normalizar_uf, validar_cpf

ENTRADA = ConfigDict(frozen=True, str_strip_whitespace=True)

Id = Annotated[int, Field(gt=0)]
Valor = Annotated[Decimal, Field(ge=0, max_digits=10, decimal_places=2)]
Parcelas = Annotated[int, Field(ge=1, le=12)]

Genero = Literal["FEMININO", "MASCULINO", "OUTRO"]
StatusAgendamento = Literal["AGENDADO", "CANCELADO", "CONCLUIDO"]
FormaPagamento = Literal["PIX", "CREDITO", "DEBITO", "DINHEIRO"]
StatusPresenca = Literal["PRESENTE", "AUSENTE"]

DATA_MINIMA_NASCIMENTO = date(1900, 1, 1)


# ------------------------------------------------------------------ entrada: endereço
class EnderecoNovo(BaseModel):
    model_config = ENTRADA
    logradouro: Annotated[str, Field(min_length=1, max_length=120)]
    numero: Annotated[str, Field(min_length=1, max_length=10)]
    bairro: Annotated[str, Field(min_length=1, max_length=80)]
    municipio: Annotated[str, Field(min_length=1, max_length=80)]
    estado: str
    cep: str
    complemento: Annotated[str | None, Field(max_length=60)] = None

    @field_validator("estado")
    @classmethod
    def uf_valida(cls, v: str) -> str:
        return normalizar_uf(v)

    @field_validator("cep")
    @classmethod
    def cep_valido(cls, v: str) -> str:
        return normalizar_cep(v)


class EnderecoAlteracao(BaseModel):
    """Atualização parcial de endereço: apenas campos informados entram no UPDATE."""

    model_config = ENTRADA
    logradouro: Annotated[str | None, Field(min_length=1, max_length=120)] = None
    numero: Annotated[str | None, Field(min_length=1, max_length=10)] = None
    complemento: Annotated[str | None, Field(max_length=60)] = None
    bairro: Annotated[str | None, Field(min_length=1, max_length=80)] = None
    municipio: Annotated[str | None, Field(min_length=1, max_length=80)] = None
    estado: str | None = None
    cep: str | None = None

    @field_validator("estado")
    @classmethod
    def uf_valida(cls, v: str | None) -> str | None:
        return None if v is None else normalizar_uf(v)

    @field_validator("cep")
    @classmethod
    def cep_valido(cls, v: str | None) -> str | None:
        return None if v is None else normalizar_cep(v)


# ------------------------------------------------------------------ entrada: especialidade
class EspecialidadeNova(BaseModel):
    model_config = ENTRADA
    nome: Annotated[str, Field(min_length=1, max_length=80)]


class EspecialidadeAlteracao(BaseModel):
    model_config = ENTRADA
    nome: Annotated[str, Field(min_length=1, max_length=80)]


# ------------------------------------------------------------------ entrada: paciente
class PacienteRef(BaseModel):
    """Identifica um paciente já cadastrado por id ou por CPF (exatamente um)."""

    model_config = ENTRADA
    id: Id | None = None
    cpf: str | None = None

    @field_validator("cpf")
    @classmethod
    def cpf_formato(cls, v: str | None) -> str | None:
        return None if v is None else normalizar_cpf(v)

    @model_validator(mode="after")
    def um_dos_dois(self) -> "PacienteRef":
        if (self.id is None) == (self.cpf is None):
            raise ValueError("informe o id ou o CPF do paciente (um dos dois)")
        return self

    def descricao(self) -> str:
        return f"id {self.id}" if self.id is not None else f"CPF {self.cpf}"


class PacienteNovo(BaseModel):
    model_config = ENTRADA
    endereco_id: Id
    nome: Annotated[str, Field(min_length=1, max_length=120)]
    data_nascimento: date
    cpf: str
    genero: Genero
    telefone: Annotated[str | None, Field(max_length=20)] = None
    esta_ativo: bool = True

    @field_validator("cpf")
    @classmethod
    def cpf_valido(cls, v: str) -> str:
        return validar_cpf(v)

    @field_validator("data_nascimento")
    @classmethod
    def nascimento_valido(cls, v: date) -> date:
        if v < DATA_MINIMA_NASCIMENTO:
            raise ValueError("data de nascimento não pode ser anterior a 1900-01-01")
        if v > date.today():
            raise ValueError("data de nascimento não pode estar no futuro")
        return v


class PacienteAlteracao(BaseModel):
    """Atualização parcial de paciente: apenas campos informados entram no UPDATE."""

    model_config = ENTRADA
    endereco_id: Id | None = None
    nome: Annotated[str | None, Field(min_length=1, max_length=120)] = None
    data_nascimento: date | None = None
    telefone: Annotated[str | None, Field(max_length=20)] = None
    esta_ativo: bool | None = None
    genero: Genero | None = None

    @field_validator("data_nascimento")
    @classmethod
    def nascimento_valido(cls, v: date | None) -> date | None:
        if v is None:
            return None
        if v < DATA_MINIMA_NASCIMENTO:
            raise ValueError("data de nascimento não pode ser anterior a 1900-01-01")
        if v > date.today():
            raise ValueError("data de nascimento não pode estar no futuro")
        return v


# ------------------------------------------------------------------ entrada: agendamento e sessão
class AgendamentoNovo(BaseModel):
    model_config = ENTRADA
    paciente: PacienteRef
    disponibilidade_id: Id
    vinculo_especialidade_id: Id
    valor_cobrado: Valor
    data_agendamento: date
    hora_inicio: time
    hora_fim: time
    forma_pagamento: FormaPagamento
    quantidade_parcelas: Parcelas = 1

    @model_validator(mode="after")
    def conferir_regras_entrada(self) -> "AgendamentoNovo":
        if self.hora_fim <= self.hora_inicio:
            raise ValueError("hora_fim deve ser posterior a hora_inicio")
        if self.forma_pagamento != "CREDITO" and self.quantidade_parcelas > 1:
            raise ValueError("parcelamento acima de 1 vez só é permitido no cartão de crédito")
        return self


class AgendamentoAlteracao(BaseModel):
    """Atualização parcial de um agendamento ainda com status AGENDADO."""

    model_config = ENTRADA
    disponibilidade_id: Id | None = None
    vinculo_especialidade_id: Id | None = None
    valor_cobrado: Valor | None = None
    data_agendamento: date | None = None
    hora_inicio: time | None = None
    hora_fim: time | None = None

    @model_validator(mode="after")
    def conferir_horario(self) -> "AgendamentoAlteracao":
        if (
            self.hora_inicio is not None
            and self.hora_fim is not None
            and self.hora_fim <= self.hora_inicio
        ):
            raise ValueError("hora_fim deve ser posterior a hora_inicio")
        return self


class AtendimentoNovo(BaseModel):
    """Registro transacional de sessão realizada (e opcionalmente evolução + quitação)."""

    model_config = ENTRADA
    status_presenca: StatusPresenca
    inicio_real: datetime | None = None
    fim_real: datetime | None = None
    justificativa_falta: Annotated[str | None, Field(max_length=255)] = None
    texto_evolucao: Annotated[str | None, Field(min_length=1)] = None
    marcar_pago: bool = False

    @model_validator(mode="after")
    def conferir_presenca(self) -> "AtendimentoNovo":
        if self.status_presenca == "PRESENTE":
            if self.inicio_real is None or self.fim_real is None:
                raise ValueError("inicio_real e fim_real são obrigatórios quando status é PRESENTE")
            if self.fim_real < self.inicio_real:
                raise ValueError("fim_real não pode ser anterior a inicio_real")
            if self.justificativa_falta is not None:
                raise ValueError("justificativa_falta só deve ser informada quando AUSENTE")
        return self


# ------------------------------------------------------------------ saída: entidades
@dataclass(frozen=True, slots=True)
class Endereco:
    id: int
    logradouro: str
    numero: str
    complemento: str | None
    bairro: str
    municipio: str
    estado: str
    cep: str


@dataclass(frozen=True, slots=True)
class Especialidade:
    id: int
    nome: str


@dataclass(frozen=True, slots=True)
class Paciente:
    id: int
    endereco_id: int
    nome: str
    data_nascimento: date
    telefone: str | None
    cpf: str
    esta_ativo: bool
    genero: str


@dataclass(frozen=True, slots=True)
class PacienteResumo:
    id: int
    cpf: str
    nome: str
    data_nascimento: date
    telefone: str | None
    esta_ativo: bool
    genero: str
    municipio: str
    estado: str
    status_prontuario: str | None


@dataclass(frozen=True, slots=True)
class AgendamentoDetalhe:
    agendamento_id: int
    data_agendamento: date
    dia_semana: str
    hora_inicio: time
    hora_fim: time
    status_agendamento: str
    cancelado_em: datetime | None
    paciente_id: int
    paciente_cpf: str
    paciente: str
    psicologo_id: int
    psicologo: str
    numero_crp: str
    especialidade_id: int
    especialidade: str
    disponibilidade_id: int
    vinculo_especialidade_id: int
    valor_cobrado: Decimal
    sessao_id: int | None
    status_presenca: str | None
    possui_evolucao: bool
    pagamento_id: int | None
    forma_pagamento: str | None
    status_pagamento: str | None
    quantidade_parcelas: int | None
    data_pagamento: datetime | None


@dataclass(frozen=True, slots=True)
class AtendimentoRegistrado:
    agendamento_id: int
    status_agendamento: str
    sessao_id: int
    status_presenca: str
    evolucao_id: int | None
    status_pagamento: str | None


# ------------------------------------------------------------------ saída: relatórios (TP2)
@dataclass(frozen=True, slots=True)
class FaturamentoPsicologo:
    psicologo_id: int
    psicologo: str
    numero_crp: str
    total_agendamentos: int
    sessoes_concluidas: int
    receita_recebida: Decimal
    receita_a_receber: Decimal


@dataclass(frozen=True, slots=True)
class PacienteSemProntuario:
    id: int
    nome: str
    telefone: str | None
    esta_ativo: bool
    municipio: str


@dataclass(frozen=True, slots=True)
class SessaoSemEvolucao:
    sessao_id: int
    psicologo: str
    paciente: str
    data_sessao: date
    inicio_real: datetime | None


@dataclass(frozen=True, slots=True)
class TaxaFaltaPsicologo:
    psicologo_id: int
    psicologo: str
    sessoes_registradas: int
    faltas: int
    percentual_faltas: Decimal


@dataclass(frozen=True, slots=True)
class PacienteInadimplente:
    paciente_id: int
    paciente: str
    cobrancas_em_aberto: int
    total_devido: Decimal
    sessao_mais_antiga: date


@dataclass(frozen=True, slots=True)
class PsicologoEspecialidades:
    psicologo_id: int
    psicologo: str
    numero_crp: str
    especialidades: str | None


@dataclass(frozen=True, slots=True)
class OcupacaoJanela:
    disponibilidade_id: int
    psicologo: str
    dia_semana: str
    inicio: time
    fim: time
    total_agendamentos: int
    sessoes_realizadas: int
    sessoes_futuras: int
    cancelamentos: int


@dataclass(frozen=True, slots=True)
class MenorResponsavel:
    paciente_id: int
    paciente: str
    idade: int
    qtd_responsaveis: int
    responsaveis: str


@dataclass(frozen=True, slots=True)
class ResumoEspecialidade:
    especialidade_id: int
    especialidade: str
    total_agendamentos: int
    concluidos: int
    presentes_sem_evolucao: int
    receita_paga: Decimal
    receita_em_aberto: Decimal


@dataclass(frozen=True, slots=True)
class FinanceiroMensalPsicologo:
    mes: str
    psicologo_id: int
    psicologo: str
    numero_crp: str
    sessoes_concluidas: int
    sessoes_canceladas: int
    valor_recebido: Decimal
    total_a_receber: Decimal
    ticket_medio: Decimal | None
    percentual_recebido: Decimal | None
