from psycopg import errors
from psycopg_pool import ConnectionPool

from psidoc.dto import (
    Paciente,
    PacienteAlteracao,
    PacienteNovo,
    PacienteRef,
    PacienteResumo,
)
from psidoc.erros import DadosInvalidos, NaoEncontrado, ReferenciaInvalida
from psidoc.repositorios import PacienteRepositorio
from psidoc.servicos.base import id_paciente, transacao, validar_paginacao

GENEROS_VALIDOS = frozenset({"FEMININO", "MASCULINO", "OUTRO"})


class PacienteServico:
    def __init__(self, pool: ConnectionPool):
        self.pool = pool

    def criar(self, novo: PacienteNovo) -> Paciente:
        with transacao(self.pool) as conn:
            return PacienteRepositorio(conn).inserir(novo)

    # busca paciente por id ou cpf; da erro 404/NaoEncontrado se nao achar
    def obter(self, ref: PacienteRef) -> Paciente:
        with transacao(self.pool) as conn:
            repo = PacienteRepositorio(conn)
            pac = repo.obter(ref.id) if ref.id is not None else repo.obter_por_cpf(ref.cpf)
        if pac is None:
            raise NaoEncontrado("paciente", ref.descricao())
        return pac

    def listar(
        self,
        *,
        nome: str | None = None,
        municipio: str | None = None,
        genero: str | None = None,
        esta_ativo: bool | None = None,
        limite: int = 20,
        pagina: int = 1,
    ) -> list[PacienteResumo]:
        offset = validar_paginacao(limite, pagina)
        gen = None
        if genero is not None:
            gen = genero.strip().upper()
            if gen not in GENEROS_VALIDOS:
                raise DadosInvalidos("Gênero inválido; use FEMININO, MASCULINO ou OUTRO")
        with transacao(self.pool) as conn:
            return PacienteRepositorio(conn).buscar(
                nome=nome,
                municipio=municipio,
                genero=gen,
                esta_ativo=esta_ativo,
                limite=limite,
                offset=offset,
            )

    def atualizar(self, ref: PacienteRef, alteracao: PacienteAlteracao) -> Paciente:
        mudancas = alteracao.model_dump(exclude_unset=True)
        if not mudancas:
            raise DadosInvalidos("Informe ao menos um campo para atualizar")
        with transacao(self.pool) as conn:
            pid = id_paciente(conn, ref)
            return PacienteRepositorio(conn).atualizar(pid, mudancas)

    def remover(self, ref: PacienteRef) -> None:
        try:
            with transacao(self.pool) as conn:
                PacienteRepositorio(conn).remover(id_paciente(conn, ref))
        except ReferenciaInvalida as e:
            causa = e.__cause__
            tabela = causa.diag.table_name if isinstance(causa, errors.Error) else None
            raise ReferenciaInvalida(
                f"Paciente ({ref.descricao()}) ainda é referenciado em {tabela or 'outra tabela'}"
            ) from causa
