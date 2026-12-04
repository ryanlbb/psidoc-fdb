"""Configuração lida das variáveis de ambiente PG*.

A libpq lê PGHOST, PGPORT, PGDATABASE, PGUSER, PGPASSWORD e PGSSLMODE sozinha
quando a conninfo omite esses parâmetros. O mesmo código funciona em banco
local, na nuvem (com PGSSLMODE=require) ou no Docker Compose.

Em desenvolvimento, o .env da pasta atual é carregado com override=False, de
modo que variáveis já presentes no ambiente (Docker Compose, nuvem ou
`uv run --env-file`) sempre têm prioridade.
"""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from psycopg.conninfo import make_conninfo


@dataclass(frozen=True)
class Config:
    conninfo: str
    pool_max: int = 10
    prepare_threshold: int | None = 5


def carregar() -> Config:
    load_dotenv(Path.cwd() / ".env", override=False)
    obrig = ("PGHOST", "PGDATABASE", "PGUSER")
    faltando = [v for v in obrig if v not in os.environ]
    if faltando:
        raise SystemExit("Variáveis ausentes: " + ", ".join(faltando))
    conninfo = make_conninfo(
        application_name="psidoc-app",
        connect_timeout=os.getenv("PGCONNECT_TIMEOUT", "5"),
    )
    limiar = os.getenv("PREPARE_THRESHOLD", "5")
    return Config(
        conninfo=conninfo,
        pool_max=int(os.getenv("POOL_MAX", "10")),
        prepare_threshold=None if limiar.lower() == "off" else int(limiar),
    )
