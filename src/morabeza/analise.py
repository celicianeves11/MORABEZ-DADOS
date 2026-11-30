"""Laboratório 4 (Sessão 7): painel de vendas da Morabeza com pandas e NumPy.

Trabalha com as tabelas completas de 2024 e 2025: vendas, clientes e produtos.
"""
from pathlib import Path

import numpy as np
import pandas as pd


def carregar(pasta: str) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Lê vendas.csv, clientes.csv e produtos.csv da pasta, com os tipos certos."""
    pasta = Path(pasta)  # já feito: assim podes escrever pasta / "vendas.csv"
    vendas: pd.DataFrame = pd.read_csv(pasta / "vendas.csv", parse_dates=["data"])
    clientes = pd.read_csv(pasta / "clientes.csv", parse_dates=["data_registo"])
    produtos = pd.read_csv(pasta / "produtos.csv")
    return vendas, clientes, produtos
    # TODO 1: lê os três ficheiros com pd.read_csv(pasta / "nome.csv").
    #         Nas vendas usa parse_dates=["data"]; nos clientes, parse_dates=["data_registo"].
    #         Devolve (vendas, clientes, produtos), por esta ordem.



def juntar(vendas: pd.DataFrame, clientes: pd.DataFrame, produtos: pd.DataFrame) -> pd.DataFrame:
    df: pd.DataFrame = vendas.merge(
        clientes[["cliente_id", "tipo", "ilha"]],
        on="cliente_id",
        how="left",
    )
    df = df.merge(
        produtos[["produto_id", "nome", "categoria"]],
        on="produto_id",
        how="left",
    )
    df["total"] = df["quantidade"] * df["preco_unitario"]
    return df
    """Uma tabela única: cada venda com a ilha e o tipo do cliente, o produto e o total."""
    # TODO 2: junta às vendas as colunas cliente_id, tipo e ilha dos clientes (merge on="cliente_id")
    #         e as colunas produto_id, nome e categoria dos produtos (merge on="produto_id").
    # TODO 3: cria a coluna total = quantidade * preco_unitario (numa linha, sem ciclos).



def faturacao_mensal_por_ilha(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["mes"] = df["data"].dt.strftime("%Y-%m")
    return df.pivot_table(
        index="mes",
        columns="ilha",
        values="total",
        aggfunc="sum",
        fill_value=0,
    )
    """Tabela com uma linha por mês ("AAAA-MM"), uma coluna por ilha e a faturação nas células."""
    # TODO 4: cria uma coluna mes com df["data"].dt.strftime("%Y-%m") e usa
    #         pivot_table(index="mes", columns="ilha", values="total", aggfunc="sum", fill_value=0).



def top_produtos(df: pd.DataFrame, n: int = 5) -> pd.Series:
    return (
        df.groupby("nome")["total"]
        .sum()
        .sort_values(ascending=False)
        .head(n)
    )
    """Os n produtos com maior faturação, do maior para o menor."""
    # TODO 5: groupby("nome")["total"].sum(), ordena do maior para o menor e fica com os n primeiros.
  


def quota_por_tipo(df: pd.DataFrame) -> pd.Series:
    totais_tipo = df.groupby("tipo")["total"].sum()
    return (totais_tipo / df["total"].sum() * 100).round(1)
    """Percentagem da faturação por tipo de cliente, arredondada a uma casa decimal."""
    # TODO 6: soma o total por tipo, divide pela soma de tudo, multiplica por 100 e arredonda (round(1)).
  


def aplicar_desconto(df: pd.DataFrame) -> pd.DataFrame:
    """Acrescenta total_com_desconto: 5% de desconto nas linhas com 20 ou mais unidades.
    Vetorizado com np.where, sem ciclos for. """
    df = df.copy()
    df["total_com_desconto"] = np.where(
        df["quantidade"] >= 20,
        df["total"] * 0.95,
        df["total"],
    )
    return df
    # TODO 7: df["total_com_desconto"] = np.where(condição, valor_se_verdade, valor_se_falso)
    #         Condição: quantidade >= 20. Com desconto: total * 0.95. Sem desconto: total.
    


# ---------------------------------------------------------------- Extensão (opcional)

def otimizar_tipos(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in df.select_dtypes(include=["object", "string"]).columns:
        if df[col].nunique() / len(df) < 0.5:
            df[col] = df[col].astype("category")
    for col in df.select_dtypes(include=["int64", "int32"]).columns:
        df[col] = pd.to_numeric(df[col], downcast="integer")
    return df
    """Converte colunas de texto repetitivo em category e reduz os inteiros."""
    # EXTENSÃO: astype("category") nas colunas de texto que se repetem (ilha, tipo, categoria,
    #           nome, produto_id) e pd.to_numeric(..., downcast="integer") em quantidade e preco_unitario.
    


def formato_longo(tabela: pd.DataFrame) -> pd.DataFrame:
    return (
        tabela.reset_index()
        .melt(id_vars="mes", var_name="ilha", value_name="total")
    )
    """Passa a tabela mensal (uma coluna por ilha) para formato longo: mes, ilha, total."""
    # EXTENSÃO: tabela.reset_index().melt(id_vars="mes", var_name="ilha", value_name="total")
    
