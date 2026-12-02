"""Valida o mesmo artefato que o back-end carrega, usando um holdout fixo."""

from pathlib import Path

import pandas as pd
import pytest
from sklearn.metrics import f1_score, recall_score

from app import ATRIBUTOS, CLASSES, carregar_modelo, criar_app


HOLDOUT = Path(__file__).resolve().parent / "dados" / "holdout.csv"
F1_MACRO_MINIMO = 0.80
RECALL_MINIMO = 0.75


def test_modelo_embarcado_atende_aos_limites_de_desempenho():
    dados = pd.read_csv(HOLDOUT)
    assert dados["Class"].value_counts().to_dict() == {classe: 90 for classe in CLASSES}

    previsoes = carregar_modelo().predict(dados.loc[:, list(ATRIBUTOS)])
    f1_macro = f1_score(dados["Class"], previsoes, labels=CLASSES, average="macro")
    recalls = recall_score(dados["Class"], previsoes, labels=CLASSES, average=None)

    falhas = []
    if f1_macro < F1_MACRO_MINIMO:
        falhas.append(f"F1-macro {f1_macro:.3f} < {F1_MACRO_MINIMO:.2f}")
    for classe, recall in zip(CLASSES, recalls, strict=True):
        if recall < RECALL_MINIMO:
            falhas.append(f"Recall de {classe} {recall:.3f} < {RECALL_MINIMO:.2f}")

    assert not falhas, " | ".join(falhas)


@pytest.fixture(scope="module")
def cliente():
    app = criar_app()
    app.config["TESTING"] = True
    return app.test_client()


@pytest.fixture
def medicoes():
    return {
        "Area": 52000,
        "MajorAxisLength": 317.4,
        "MinorAxisLength": 210.8,
        "Eccentricity": 0.747,
        "ConvexArea": 54250,
        "Extent": 0.731,
        "Perimeter": 875.6,
    }


def test_integracao_formulario_api_modelo(cliente, medicoes):
    pagina = cliente.get("/")
    assert pagina.status_code == 200
    for atributo in ATRIBUTOS:
        assert f'name="{atributo}"' in pagina.get_data(as_text=True)

    resposta = cliente.post("/api/predicao", json=medicoes)
    amostra = pd.DataFrame([medicoes], columns=ATRIBUTOS)
    esperado = str(carregar_modelo().predict(amostra)[0])
    assert resposta.status_code == 200
    assert resposta.get_json() == {"classe": esperado}


@pytest.mark.parametrize(
    ("atributo", "valor"),
    [("Extent", 1.5), ("Area", True), ("Area", 12.5), ("Perimeter", float("inf")),
     ("ConvexArea", 5), ("MinorAxisLength", 400)],
)
def test_api_rejeita_medidas_invalidas(cliente, medicoes, atributo, valor):
    medicoes[atributo] = valor
    resposta = cliente.post("/api/predicao", json=medicoes)
    assert resposta.status_code == 400
    assert "erro" in resposta.get_json()
