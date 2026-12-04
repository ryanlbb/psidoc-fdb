"""Camada de repositórios: SQL explícito (arquivos .sql) e mapeamento em DTOs."""

from psidoc.repositorios.agendamento import AgendamentoRepositorio
from psidoc.repositorios.endereco import EnderecoRepositorio
from psidoc.repositorios.especialidade import EspecialidadeRepositorio
from psidoc.repositorios.paciente import PacienteRepositorio
from psidoc.repositorios.relatorio import RelatorioRepositorio

__all__ = [
    "AgendamentoRepositorio",
    "EnderecoRepositorio",
    "EspecialidadeRepositorio",
    "PacienteRepositorio",
    "RelatorioRepositorio",
]
