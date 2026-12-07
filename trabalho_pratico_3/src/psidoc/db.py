import atexit

from psycopg_pool import ConnectionPool

from psidoc.config import carregar


# abre o pool de conexoes do psycopg 3 e fecha automatico quando o programa sair
def criar_pool(min_size: int = 2, espera: float = 10) -> ConnectionPool:
    cfg = carregar()
    pool = ConnectionPool(
        conninfo=cfg.conninfo,
        min_size=min_size,
        max_size=max(min_size, cfg.pool_max),
        max_idle=300,
        timeout=10,
        check=ConnectionPool.check_connection,
        kwargs={"prepare_threshold": cfg.prepare_threshold},
        open=False,
    )
    pool.open(wait=True, timeout=espera)
    atexit.register(pool.close)
    return pool
