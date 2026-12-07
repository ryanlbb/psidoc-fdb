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


# le o .env, confere as variaveis obrigatorias e monta a conexao do psycopg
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
