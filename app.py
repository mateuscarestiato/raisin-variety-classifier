"""Serve as medições do formulário ao pipeline de classificação exportado."""

from dataclasses import dataclass
from pathlib import Path
from warnings import catch_warnings, simplefilter

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request
from sklearn.exceptions import InconsistentVersionWarning
from werkzeug.exceptions import RequestEntityTooLarge


@dataclass(frozen=True)
class Campo:
    nome: str
    rotulo: str
    unidade: str
    maximo: int
    inteiro: bool = False
    aceita_zero: bool = False


CAMPOS = (
    Campo("Area", "Área", "px²", 10**9, inteiro=True),
    Campo("MajorAxisLength", "Eixo maior", "px", 10**9),
    Campo("MinorAxisLength", "Eixo menor", "px", 10**9),
    Campo("Eccentricity", "Excentricidade", "0 a 1", 1, aceita_zero=True),
    Campo("ConvexArea", "Área convexa", "px²", 10**9, inteiro=True),
    Campo("Extent", "Preenchimento do retângulo", "0 a 1", 1, aceita_zero=True),
    Campo("Perimeter", "Perímetro", "px", 10**9),
)
ATRIBUTOS = tuple(campo.nome for campo in CAMPOS)
CLASSES = ("Besni", "Kecimen")
CAMINHO_MODELO = Path(__file__).resolve().parent / "modelos" / "modelo.joblib"


def carregar_modelo(caminho=CAMINHO_MODELO):
    """Carrega o artefato versionado e verifica o contrato do pipeline."""
    with catch_warnings():
        simplefilter("error", InconsistentVersionWarning)
        modelo = joblib.load(caminho)

    if tuple(modelo.feature_names_in_) != ATRIBUTOS or tuple(modelo.classes_) != CLASSES:
        raise ValueError("O modelo deve usar os sete atributos e as duas classes do projeto.")
    return modelo


def validar_medicoes(dados):
    """Valida o esquema JSON e devolve uma amostra com as colunas na ordem do treino."""
    if not isinstance(dados, dict) or set(dados) != set(ATRIBUTOS):
        raise ValueError("Envie exatamente as sete medições do formulário.")

    for campo in CAMPOS:
        valor = dados[campo.nome]
        if type(valor) not in (int, float):
            raise ValueError(f"{campo.rotulo} deve ser um número.")
        if not 0 <= valor <= campo.maximo or (valor == 0 and not campo.aceita_zero):
            minimo = "zero" if campo.aceita_zero else "um valor positivo"
            raise ValueError(f"{campo.rotulo} deve estar entre {minimo} e {campo.maximo}.")
        if campo.inteiro and valor != int(valor):
            raise ValueError(f"{campo.rotulo} deve ser um número inteiro de pixels.")

    if dados["MinorAxisLength"] > dados["MajorAxisLength"]:
        raise ValueError("O eixo menor deve ser menor ou igual ao eixo maior.")
    if dados["ConvexArea"] < dados["Area"]:
        raise ValueError("A área convexa deve ser maior ou igual à área.")

    return pd.DataFrame([dados], columns=ATRIBUTOS)


def criar_app():
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 4096
    modelo = carregar_modelo()

    @app.get("/")
    def inicio():
        return render_template("index.html", campos=CAMPOS)

    @app.post("/api/predicao")
    def predicao():
        if not request.is_json:
            return jsonify(erro="Use o formato application/json."), 415

        try:
            medicoes = validar_medicoes(request.get_json(silent=True))
        except ValueError as erro:
            return jsonify(erro=str(erro)), 400

        classe = str(modelo.predict(medicoes)[0])
        return jsonify(classe=classe)

    @app.errorhandler(RequestEntityTooLarge)
    def corpo_grande(_erro):
        return jsonify(erro="O corpo da requisição excede o limite de 4 KB."), 413

    @app.after_request
    def adicionar_cabecalhos(resposta):
        resposta.headers["X-Content-Type-Options"] = "nosniff"
        resposta.headers["Content-Security-Policy"] = (
            "default-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
        )
        resposta.headers["Referrer-Policy"] = "no-referrer"
        return resposta

    return app


if __name__ == "__main__":
    criar_app().run(host="127.0.0.1", port=5000)
