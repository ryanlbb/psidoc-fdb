from psycopg_pool import ConnectionPool

from psidoc.dto import Endereco, EnderecoAlteracao, EnderecoNovo
from psidoc.erros import DadosInvalidos, NaoEncontrado
from psidoc.repositorios import EnderecoRepositorio
from psidoc.servicos.base import transacao, validar_paginacao
from psidoc.validacao import normalizar_uf


class EnderecoServico:
    def __init__(self, pool: ConnectionPool):
        self.pool = pool

    def criar(self, novo: EnderecoNovo) -> Endereco:
        with transacao(self.pool) as conn:
            return EnderecoRepositorio(conn).inserir(novo)

    def obter(self, id: int) -> Endereco:
        with transacao(self.pool) as conn:
            end = EnderecoRepositorio(conn).obter(id)
        if end is None:
            raise NaoEncontrado("endereço", id)
        return end

    def listar(
        self,
        *,
        municipio: str | None = None,
        estado: str | None = None,
        bairro: str | None = None,
        limite: int = 20,
        pagina: int = 1,
    ) -> list[Endereco]:
        offset = validar_paginacao(limite, pagina)
        uf = None
        if estado is not None:
            try:
                uf = normalizar_uf(estado)
            except ValueError as e:
                raise DadosInvalidos(str(e)) from e
        with transacao(self.pool) as conn:
            return EnderecoRepositorio(conn).buscar(
                municipio=municipio,
                estado=uf,
                bairro=bairro,
                limite=limite,
                offset=offset,
            )

    def atualizar(self, id: int, alteracao: EnderecoAlteracao) -> Endereco:
        mudancas = alteracao.model_dump(exclude_unset=True)
        if not mudancas:
            raise DadosInvalidos("Informe ao menos um campo para atualizar")
        with transacao(self.pool) as conn:
            end = EnderecoRepositorio(conn).atualizar(id, mudancas)
        if end is None:
            raise NaoEncontrado("endereço", id)
        return end

    def remover(self, id: int) -> None:
        with transacao(self.pool) as conn:
            if not EnderecoRepositorio(conn).remover(id):
                raise NaoEncontrado("endereço", id)
