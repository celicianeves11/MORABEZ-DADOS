"""Laboratório 8 (Sessão 12): segmentação dos clientes da Morabeza.

Calcula indicadores RFM por cliente (recência, frequência, valor), agrupa os clientes
com K-means e resume cada grupo para que a direção o consiga interpretar.
"""
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERICAS = ["recencia", "frequencia", "valor", "ticket_medio"]
CATEGORICAS = ["tipo"]
SEMENTE = 42


def calcular_rfm(vendas: pd.DataFrame, clientes: pd.DataFrame, data_ref: str = "2026-01-01") -> pd.DataFrame:
    rfm = (
        vendas.assign(total=vendas["quantidade"] * vendas["preco_unitario"])
        .groupby("cliente_id")
        .agg(
            ultima=("data", "max"),
            frequencia=("venda_id", "count"),
            valor=("total", "sum"),
        )
        .reset_index()
    )

    ref = pd.Timestamp("2026-01-01")
    rfm["recencia"] = (ref - pd.to_datetime(rfm["ultima"])).dt.days
    rfm["ticket_medio"] = (rfm["valor"] / rfm["frequencia"]).round(1)

    rfm = rfm.merge(clientes[["cliente_id", "tipo"]], on="cliente_id", how="left")
    return rfm[["recencia", "frequencia", "valor", "ticket_medio", "tipo"]]

    """Uma linha por cliente com compras: recencia (dias desde a última compra até data_ref),
    frequencia (número de compras), valor (faturação total), ticket_medio e tipo."""
    # TODO 1: cria a coluna total = quantidade * preco_unitario (usa vendas.assign).
    # TODO 2: agrupa por cliente_id e calcula com agg: ultima (data máxima),
    #         frequencia (contagem de venda_id) e valor (soma do total).
    # TODO 3: recencia = (pd.Timestamp(data_ref) - ultima) em dias (.dt.days);
    #         ticket_medio = valor / frequencia, arredondado a 1 casa.
    # TODO 4: junta o tipo de cada cliente (join com clientes.set_index("cliente_id")[["tipo"]])
    #         e devolve só as colunas NUMERICAS + CATEGORICAS.



def criar_preprocessador() -> ColumnTransformer:
    return ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUMERICAS),
            ("cat", OneHotEncoder(sparse_output=False), CATEGORICAS),
        ]
    )
    """Normaliza as colunas numéricas e codifica o tipo de cliente em colunas 0/1."""
    # TODO 5: ColumnTransformer com dois passos:
    #         ("numericas", StandardScaler(), NUMERICAS) e
    #         ("categoricas", OneHotEncoder(handle_unknown="ignore"), CATEGORICAS)



def avaliar_k(rfm: pd.DataFrame, ks=range(2, 9)) -> pd.DataFrame:
    X = criar_preprocessador().fit_transform(rfm)
    resultados = []
    for k in range(2, 9):
        modelo = KMeans(n_clusters=k, n_init=10, random_state=SEMENTE)
        rotulos = modelo.fit_predict(X)
        resultados.append({
            "k": k,
            "inercia": modelo.inertia_,
            "silhueta": silhouette_score(X, rotulos),
        })
    return pd.DataFrame(resultados)
    """Para cada k, a inércia (método do cotovelo) e o coeficiente de silhueta."""
    # TODO 6: transforma o rfm com o pré-processador (fit_transform) e, para cada k,
    #         treina KMeans(n_clusters=k, n_init=10, random_state=SEMENTE).
    #         Guarda {"k": k, "inercia": km.inertia_, "silhueta": silhouette_score(X, km.labels_)}
    #         numa lista e devolve pd.DataFrame(lista).



def segmentar(rfm: pd.DataFrame, k: int) -> pd.Series:
    pipe = Pipeline([
        ("prep", criar_preprocessador()),
        ("kmeans", KMeans(n_clusters=k, n_init=10, random_state=SEMENTE)),
    ])
    rotulos = pipe.fit_predict(rfm)
    return pd.Series(rotulos, index=rfm.index, name="segmento")

    """Rótulo de segmento (0 a k-1) para cada cliente, com um Pipeline pré-processamento + K-means."""
    # TODO 7: Pipeline com ("prep", criar_preprocessador()) e
    #         ("kmeans", KMeans(n_clusters=k, n_init=10, random_state=SEMENTE)).
    #         Devolve pd.Series(modelo.fit_predict(rfm), index=rfm.index, name="segmento").


def perfil_segmentos(rfm: pd.DataFrame, segmentos: pd.Series) -> pd.DataFrame:
    df = rfm.copy()
    df["segmento"] = segmentos
    df["pct_horeca"] = (df["tipo"] == "HORECA") * 100

    return (
        df.groupby("segmento")
        .agg(
            clientes=("recencia", "count"),
            recencia=("recencia", "mean"),
            frequencia=("frequencia", "mean"),
            valor=("valor", "mean"),
            ticket_medio=("ticket_medio", "mean"),
            pct_horeca=("pct_horeca", "mean"),
        )
        .round(1)
    )
    """Média das variáveis numéricas, número de clientes e % de HORECA em cada segmento."""
    # TODO 8: junta ao rfm as colunas segmento e horeca (tipo == "HORECA") com assign,
    #         agrupa por segmento e calcula: clientes (size), médias de recencia, frequencia,
    #         valor e ticket_medio, e pct_horeca (média de horeca × 100). Arredonda a 1 casa.



# ---------------------------------------------------------------- Extensão (opcional)

def pca_2d(rfm: pd.DataFrame) -> tuple[pd.DataFrame, list[float]]:
    X = criar_preprocessador().fit_transform(rfm)
    pca = PCA(n_components=2, random_state=SEMENTE)
    coords = pd.DataFrame(
        pca.fit_transform(X),
        index=rfm.index,
        columns=["pc1", "pc2"],
    )
    return coords, pca.explained_variance_ratio_
    """Coordenadas dos clientes nas 2 primeiras componentes principais e a variância explicada de cada uma."""
    # EXTENSÃO: transforma com o pré-processador, aplica PCA(n_components=2, random_state=SEMENTE)
    #           e devolve (DataFrame com colunas pc1 e pc2, lista com a variância explicada arredondada a 3 casas).
    raise NotImplementedError("Extensão por fazer")


def grafico_segmentos(coords: pd.DataFrame, segmentos: pd.Series, caminho: str) -> None:
    """Gráfico de dispersão dos clientes nas duas componentes, com uma cor por segmento, gravado em PNG."""
    # EXTENSÃO: com matplotlib, um scatter por segmento (pc1 no eixo x, pc2 no eixo y),
    #           legenda, títulos dos eixos, e fig.savefig(caminho). Usa matplotlib.use("Agg") para gravar sem abrir janela.
    raise NotImplementedError("Extensão por fazer")
