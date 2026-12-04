from psycopg_pool import ConnectionPool

from psidoc.servicos.agendamento import AgendamentoServico
from psidoc.servicos.endereco import EnderecoServico
from psidoc.servicos.especialidade import EspecialidadeServico
from psidoc.servicos.paciente import PacienteServico
from psidoc.servicos.relatorio import RelatorioServico


class Servicos:

    def __init__(self, pool: ConnectionPool):
        self.enderecos = EnderecoServico(pool)
        self.especialidades = EspecialidadeServico(pool)
        self.pacientes = PacienteServico(pool)
        self.agendamentos = AgendamentoServico(pool)
        self.relatorios = RelatorioServico(pool)


__all__ = [
    "AgendamentoServico",
    "EnderecoServico",
    "EspecialidadeServico",
    "PacienteServico",
    "RelatorioServico",
    "Servicos",
]
