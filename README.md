# Classificador de variedades de uvas-passas

[![Abrir no Google Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/mateuscarestiato/raisin-variety-classifier/blob/main/MVP_Raisin.ipynb)
[![Testes do modelo e da API](https://github.com/mateuscarestiato/raisin-variety-classifier/actions/workflows/testes.yml/badge.svg?branch=main)](https://github.com/mateuscarestiato/raisin-variety-classifier/actions/workflows/testes.yml)

Aplicação que estima se um grão de uva-passa pertence à variedade **Besni** ou **Kecimen** a partir de sete medidas extraídas da imagem. O formulário em HTML, CSS e JavaScript envia as medidas ao Flask. O Flask usa um pipeline Scikit-Learn para pré-processar a entrada e estimar a variedade que o navegador exibe.

MVP acadêmico da disciplina Engenharia de Sistemas de Software Inteligentes da PUC-Rio. [Notebook de treinamento](MVP_Raisin.ipynb) · [Vídeo de demonstração (50 s)](demonstracao.mp4) · [Guia técnico](docs/guia-tecnico.md)

## Resultados do modelo

O notebook compara KNN, árvore de classificação, Naive Bayes gaussiano e SVM com cinco dobras estratificadas. O **SVM linear com normalização min–max** teve a maior média de F1-macro na validação cruzada (0,8679). As métricas abaixo foram calculadas em 180 amostras reservadas para teste.

| Métrica | Resultado no holdout | Mínimo exigido |
| --- | ---: | ---: |
| F1-macro | **0,8717** | 0,80 |
| Recall de Besni | 81,11% | 75% |
| Recall de Kecimen | 93,33% | 75% |

A acurácia no holdout foi de **87,22%**. As tabelas com os quatro modelos, a matriz de confusão e a análise dos erros estão no notebook.

## Executar a aplicação

Use **Python 3.12 ou 3.13** e Git. Os exemplos criam um ambiente virtual com Python 3.12. Se usar Python 3.13, troque `py -3.12` por `py -3.13` no Windows ou `python3.12` por `python3.13` no Linux e no macOS.

```sh
git clone https://github.com/mateuscarestiato/raisin-variety-classifier.git
cd raisin-variety-classifier
```

### Windows (PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe app.py
```

### Linux ou macOS

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python app.py
```

Com o servidor em execução, selecione **Preencher exemplo** e clique em **Classificar**. A entrada de exemplo retorna **Kecimen**. O formulário também aceita a digitação das sete medidas. O modelo já acompanha o repositório e a predição é local. [Abrir a aplicação em `127.0.0.1:5000`](http://127.0.0.1:5000)

### API de predição

`POST /api/predicao` recebe um objeto JSON com as sete medidas de um grão e responde com a classe estimada, por exemplo `{"classe": "Kecimen"}`. O guia inclui uma chamada reproduzível, unidades, limites e respostas de erro. [Contrato da API](docs/guia-tecnico.md#api-de-predição)

## Treinamento e testes

No Colab, selecione **Ambiente de execução → Executar tudo**. O notebook roda de forma independente da aplicação, baixa o CSV público da UCI e exporta o pipeline e o holdout para a pasta `artefatos/`. [Abrir o notebook no Colab](https://colab.research.google.com/github/mateuscarestiato/raisin-variety-classifier/blob/main/MVP_Raisin.ipynb)

Execute o PyTest a partir da raiz do projeto com o ambiente virtual já criado. A suíte carrega o modelo embarcado, mede o desempenho no holdout fixo e verifica as respostas da API. O GitHub Actions roda a suíte em pushes e pull requests.

```powershell
# Windows (PowerShell)
.\.venv\Scripts\python.exe -m pytest -q
```

```sh
# Linux ou macOS
.venv/bin/python -m pytest -q
```

O guia descreve como preservar a independência do holdout e validar um novo artefato no ambiente da aplicação. [Procedimento de atualização do modelo](docs/guia-tecnico.md#atualização-do-modelo)

## Estrutura do repositório

| Caminho | Conteúdo |
| --- | --- |
| [`MVP_Raisin.ipynb`](MVP_Raisin.ipynb) | Relatório, treinamento, avaliação e exportação |
| [`app.py`](app.py) | Carregamento do pipeline, validação de entrada e API |
| [`templates/`](templates/) e [`static/`](static/) | Formulário HTML, estilos CSS e JavaScript |
| [`modelos/modelo.joblib`](modelos/modelo.joblib) | Pipeline embarcado com pré-processamento e classificador |
| [`tests/`](tests/) | Holdout fixo e testes de desempenho e integração |
| [`docs/guia-tecnico.md`](docs/guia-tecnico.md) | Arquitetura, contrato da API, atualização e diagnóstico |
| [`demonstracao.mp4`](demonstracao.mp4) | Predições no navegador e resultado dos testes |

## Dados e limitações

O dataset Raisin da UCI reúne 900 grãos de duas variedades, com sete medidas morfológicas por grão. Os resultados refletem as condições de captura da base original. Para uso em novos lotes, meça novamente o desempenho com as condições de captura e segmentação pretendidas. [Çinar, Koklu e Tasdemir (2020), UCI Machine Learning Repository](https://doi.org/10.24432/C5660T)

O arquivo `tests/dados/holdout.csv` é uma partição estratificada do CSV da UCI que preserva as medidas e os rótulos originais. O dataset é disponibilizado sob a licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
