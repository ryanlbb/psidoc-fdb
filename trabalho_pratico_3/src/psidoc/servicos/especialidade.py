from psycopg_pool import ConnectionPool

from psidoc.dto import Especialidade, EspecialidadeAlteracao, EspecialidadeNova
from psidoc.erros import DadosInvalidos, NaoEncontrado
from psidoc.repositorios import EspecialidadeRepositorio
from psidoc.servicos.base import transacao, validar_paginacao


class EspecialidadeServico:
    def __init__(self, pool: ConnectionPool):
        self.pool = pool

    def criar(self, nova: EspecialidadeNova) -> Especialidade:
        with transacao(self.pool) as conn:
            return EspecialidadeRepositorio(conn).inserir(nova)

    def obter(self, id: int) -> Especialidade:
        with transacao(self.pool) as conn:
            esp = EspecialidadeRepositorio(conn).obter(id)
        if esp is None:
            raise NaoEncontrado("especialidade", id)
        return esp

    # valida paginacao e busca as especialidades no banco
    def listar(
        self,
        *,
        nome: str | None = None,
        limite: int = 20,
        pagina: int = 1,
    ) -> list[Especialidade]:
        offset = validar_paginacao(limite, pagina)
        with transacao(self.pool) as conn:
            return EspecialidadeRepositorio(conn).buscar(
                nome=nome,
                limite=limite,
                offset=offset,
            )

    def atualizar(self, id: int, alteracao: EspecialidadeAlteracao) -> Especialidade:
        mudancas = alteracao.model_dump(exclude_unset=True)
        if not mudancas:
            raise DadosInvalidos("Informe ao menos um campo para atualizar")
        with transacao(self.pool) as conn:
            esp = EspecialidadeRepositorio(conn).atualizar(id, mudancas)
        if esp is None:
            raise NaoEncontrado("especialidade", id)
        return esp

    def remover(self, id: int) -> None:
        with transacao(self.pool) as conn:
            if not EspecialidadeRepositorio(conn).remover(id):
                raise NaoEncontrado("especialidade", id)
