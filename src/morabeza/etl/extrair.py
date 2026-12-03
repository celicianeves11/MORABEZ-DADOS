"""Lab 5 · Extrair de quatro fontes.

As fontes estão em data/fontes_s1_2025/. Testa com:
    pytest tests/test_etl_lab5.py -v
"""

import json  # noqa: F401  (vais precisar)
import sqlite3  # noqa: F401

from matplotlib.path import Path
import pandas as pd  # noqa: F401


def ler_vendas_csv(caminho: str | Path) -> pd.DataFrame:
    return pd.read_csv(caminho, dtype=str) 
"""Lê o CSV de vendas com TUDO como texto (dtype=str), para não perder
 informação antes de limpar."""
  


def ler_produtos_excel(caminho: str | Path) -> pd.DataFrame:
    return pd.read_excel(caminho, sheet_name="produtos")
    """Lê a folha 'produtos' do Excel."""



def ler_clientes_sqlite(caminho: str | Path) -> pd.DataFrame:
    with sqlite3.connect(caminho) as conn:
        return pd.read_sql_query("SELECT * FROM clientes", conn)
    """SELECT * FROM clientes. Dica: pd.read_sql_query(sql, conn)"""


def ler_promocoes_json(caminho: str | Path) -> list[dict]:
    with open(caminho, mode="r", encoding="utf-8") as f:
        resposta = json.load(f)
    if resposta.get("estado") != "ok":
        raise ValueError(f"Estado inválido na resposta da API: {resposta.get('estado')}")
    return pd.DataFrame(resposta["dados"])
    """O ficheiro imita a resposta de uma API: os registos estão em 'dados'.
    Se 'estado' não for 'ok', levanta ValueError."""

