# Classificador de variedades de uvas-passas

[![Abrir no Google Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/mateuscarestiato/raisin-variety-classifier/blob/main/MVP_Raisin.ipynb)
[![Testes do modelo e da API](https://github.com/mateuscarestiato/raisin-variety-classifier/actions/workflows/testes.yml/badge.svg?branch=main)](https://github.com/mateuscarestiato/raisin-variety-classifier/actions/workflows/testes.yml)

Aplicação que estima se um grão de uva-passa pertence à variedade **Besni** ou **Kecimen**. O formulário recebe sete medidas extraídas previamente de uma imagem. O back-end em Flask carrega o pipeline treinado em Scikit-Learn e devolve a variedade estimada.

MVP acadêmico da disciplina Engenharia de Sistemas de Software Inteligentes da PUC-Rio. [Notebook de treinamento](MVP_Raisin.ipynb) · [Vídeo de demonstração (50 s)](demonstracao.mp4)

## Resultados do modelo

O notebook compara KNN, árvore de classificação, Naive Bayes gaussiano e SVM com cinco dobras estratificadas. O **SVM linear com normalização min–max** teve a maior média de F1-macro na validação cruzada (0,8679). As métricas abaixo foram calculadas em 180 amostras reservadas para teste.

| Métrica | Resultado no holdout | Mínimo exigido |
| --- | ---: | ---: |
| F1-macro | **0,8717** | 0,80 |
| Recall de Besni | 81,11% | 75% |
| Recall de Kecimen | 93,33% | 75% |

A acurácia no holdout foi de **87,22%**. As tabelas com os quatro modelos, a matriz de confusão e a análise dos erros estão no notebook.

## Executar a aplicação

Use **Python 3.12 ou 3.13** e Git. Clone o projeto e entre na pasta.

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

Se tiver Python 3.13 instalado, use `py -3.13` no primeiro comando.

### Linux ou macOS

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python app.py
```

Se tiver Python 3.13 instalado, use `python3.13` no primeiro comando.

Abra o endereço local, selecione **Preencher exemplo** ou digite suas próprias medidas e clique em **Classificar**. O modelo já vem no repositório e é carregado quando o servidor inicia. [Abrir a aplicação local](http://127.0.0.1:5000)

### API de predição

Envie as sete medidas como valores numéricos em `POST /api/predicao` com `Content-Type: application/json`.

```json
{
  "Area": 52000,
  "MajorAxisLength": 317.4,
  "MinorAxisLength": 210.8,
  "Eccentricity": 0.747,
  "ConvexArea": 54250,
  "Extent": 0.731,
  "Perimeter": 875.6
}
```

Para esse exemplo, a API retorna HTTP 200 com `{"classe": "Kecimen"}`. Medidas inválidas retornam HTTP 400 com uma mensagem em `erro`.

## Reproduzir o treinamento e validar o modelo

Abra o notebook no Colab e selecione **Ambiente de execução → Executar tudo**. O notebook carrega o CSV público da UCI, treina os pipelines e grava `modelo.joblib` e `holdout.csv` na pasta `artefatos/`. A execução do notebook é independente da aplicação. [Abrir o notebook no Colab](https://colab.research.google.com/github/mateuscarestiato/raisin-variety-classifier/blob/main/MVP_Raisin.ipynb)

Para executar os testes localmente, use um segundo terminal na raiz do projeto com o ambiente virtual já criado.

```powershell
# Windows (PowerShell)
.\.venv\Scripts\python.exe -m pytest -q
```

```sh
# Linux ou macOS
.venv/bin/python -m pytest -q
```

O PyTest avalia o artefato carregado pelo Flask com as amostras fixas de `tests/dados/holdout.csv`. O teste de desempenho falha se alguma das três métricas da tabela ficar abaixo do mínimo. A suíte também verifica a integração da API e a rejeição de entradas inválidas. O GitHub Actions executa os testes em cada push e pull request.

Para atualizar o modelo, mantenha o holdout fora do treinamento do candidato, coloque o novo `modelo.joblib` em `modelos/` e rode a suíte antes de integrar a mudança. Use artefatos de fonte confiável. A carga de um arquivo Joblib pode executar código. [Documentação de persistência do Scikit-Learn](https://scikit-learn.org/1.7/model_persistence.html)

## Estrutura do repositório

| Caminho | Conteúdo |
| --- | --- |
| [`MVP_Raisin.ipynb`](MVP_Raisin.ipynb) | Relatório, treinamento, avaliação e exportação |
| [`app.py`](app.py) | Carregamento do pipeline, validação de entrada e API |
| [`templates/`](templates/) e [`static/`](static/) | Formulário HTML, estilos CSS e JavaScript |
| [`modelos/modelo.joblib`](modelos/modelo.joblib) | Pipeline embarcado com pré-processamento e classificador |
| [`tests/`](tests/) | Holdout fixo e testes de desempenho e integração |
| [`demonstracao.mp4`](demonstracao.mp4) | Predições no navegador e resultado dos testes |

## Dados e limitações

O dataset Raisin reúne 900 grãos de duas variedades, com sete medidas morfológicas por grão. A avaliação representa a distribuição da base da UCI. Variações na resolução das imagens e na extração das medidas podem alterar o desempenho em novos lotes. O notebook também discute anonimização de dados em uma coleta industrial. [Çinar, Koklu e Tasdemir (2020), UCI Machine Learning Repository](https://doi.org/10.24432/C5660T)

O arquivo `tests/dados/holdout.csv` é uma partição estratificada do CSV da UCI que preserva as medidas e os rótulos originais. O dataset é disponibilizado sob a licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
