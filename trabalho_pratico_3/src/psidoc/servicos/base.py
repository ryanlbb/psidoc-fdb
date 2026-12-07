from collections.abc import Iterator
from contextlib import contextmanager

from psycopg import Connection, errors
from psycopg_pool import ConnectionPool

from psidoc.dto import PacienteRef
from psidoc.erros import DadosInvalidos, NaoEncontrado, traduzir
from psidoc.repositorios import PacienteRepositorio

LIMITE_MAXIMO = 100


# pega conexao do pool, abre transacao e traduz erros do postgres pra portugues
@contextmanager
def transacao(pool: ConnectionPool) -> Iterator[Connection]:
    try:
        with pool.connection() as conn, conn.transaction():
            yield conn
    except (errors.IntegrityError, errors.DataError) as e:
        raise traduzir(e) from e


def validar_paginacao(limite: int, pagina: int) -> int:
    if not 1 <= limite <= LIMITE_MAXIMO or pagina < 1:
        raise DadosInvalidos(f"Use limite entre 1 e {LIMITE_MAXIMO} e página a partir de 1")
    return (pagina - 1) * limite


def id_paciente(conn: Connection, ref: PacienteRef) -> int:
    repo = PacienteRepositorio(conn)
    if ref.cpf is not None:
        pid = repo.id_por_cpf(ref.cpf)
    else:
        pid = ref.id if repo.obter(ref.id) is not None else None
    if pid is None:
        raise NaoEncontrado("paciente", ref.descricao())
    return pid
