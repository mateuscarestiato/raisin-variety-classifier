# Guia técnico

Este guia descreve o fluxo de predição, o contrato HTTP e a verificação de novas versões do modelo. Para instalação local e acesso ao Colab, veja o [README](../README.md).

## Arquitetura

```mermaid
flowchart LR
    UCI["CSV Raisin da UCI"] --> Notebook["Notebook de treinamento"]
    Notebook --> Modelo["Pipeline Joblib"]
    Notebook --> Holdout["Holdout rotulado"]
    Modelo --> Flask["Back-end Flask"]
    Formulario["Formulário no navegador"] -->|"POST /api/predicao"| Flask
    Flask -->|"Classe estimada em JSON"| Formulario
    Modelo --> Pytest["Teste de desempenho"]
    Holdout --> Pytest
```

O Flask carrega o arquivo `modelos/modelo.joblib` quando inicia e confere os nomes das colunas e das classes. Para cada requisição, valida as medidas e monta um `DataFrame` de uma linha na ordem aprendida no treino. O pipeline aplica a transformação de escala e a classificação. O formulário e a API são servidos pelo mesmo processo. As medidas são processadas em memória durante a requisição. [Implementação do back-end](../app.py) · [Código da interface](../static/classificador.js)

## API de predição

`GET /` serve o formulário HTML. Use `POST /api/predicao` com `Content-Type: application/json` para classificar um grão por requisição. Envie um objeto JSON com exatamente as sete chaves abaixo. Envie valores numéricos finitos, com ponto como separador decimal. A ordem das chaves no JSON é livre.

| Chave | Medida | Valores aceitos |
| --- | --- | --- |
| `Area` | Área do grão em px² | Inteiro de 1 a 1.000.000.000 |
| `MajorAxisLength` | Comprimento do eixo maior em px | Maior que 0, até 1.000.000.000 |
| `MinorAxisLength` | Comprimento do eixo menor em px | Maior que 0, até 1.000.000.000 e menor ou igual ao eixo maior |
| `Eccentricity` | Excentricidade da elipse | De 0 a 1 |
| `ConvexArea` | Área do fecho convexo em px² | Inteiro de 1 a 1.000.000.000, maior ou igual à área do grão |
| `Extent` | Fração do retângulo delimitador ocupada pelo grão | De 0 a 1 |
| `Perimeter` | Comprimento do contorno em px | Maior que 0, até 1.000.000.000 |

Os limites de entrada validam o formato e a coerência básica das medidas. A comparabilidade com o treino depende da escala da imagem e do método de extração.

### Exemplo de chamada

Com o servidor local em execução, salve este objeto em um arquivo `medicoes.json` e rode o comando no diretório do arquivo.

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

```sh
curl -i -H "Content-Type: application/json" --data-binary "@medicoes.json" http://127.0.0.1:5000/api/predicao
```

No PowerShell, use `curl.exe` no mesmo comando. O exemplo retorna HTTP 200 com o corpo `{"classe":"Kecimen"}` no modelo publicado.

| HTTP | Condição | Corpo JSON |
| --- | --- | --- |
| `200` | As medidas foram aceitas e classificadas. | `classe` com `Besni` ou `Kecimen` |
| `400` | O JSON está malformado, as chaves diferem das esperadas ou uma medida é inválida. | `erro` com a mensagem de validação |
| `413` | O corpo JSON excede o limite de 4.096 bytes. | `erro` com a indicação do limite |
| `415` | O tipo de conteúdo não foi reconhecido como JSON. | `erro` com a indicação do formato |

## Rastreabilidade da avaliação

O notebook usa a semente `42` e estratificação por `Class` para separar 720 grãos de treino e 180 de teste, com 90 de cada variedade no teste. A busca de hiperparâmetros e o ajuste dos transformadores ocorrem nas dobras do conjunto de treino. [CSV de origem publicado pela UCI](https://archive.ics.uci.edu/static/public/850/data.csv)

O modelo publicado liderou a validação cruzada por F1-macro. O holdout mede o desempenho após essa seleção. Use o relatório do notebook para examinar as diferenças entre modelos e os erros por classe. A versão das bibliotecas é exibida no início do treinamento. [Relatório executável](../MVP_Raisin.ipynb)

O PyTest usa `tests/dados/holdout.csv` e as predições do mesmo arquivo que a aplicação carrega. A versão passa quando o F1-macro é pelo menos 0,80 e o recall de cada variedade é pelo menos 0,75. Esses pisos detectam regressões na partição publicada. Um novo estudo de generalização deve reservar amostras independentes, especialmente se as condições de captura ou os lotes mudarem. [Teste de desempenho e integração](../tests/test_modelo.py) · [Workflow do GitHub Actions](../.github/workflows/testes.yml)

## Atualização do modelo

1. Treine o candidato mantendo as 180 amostras de `tests/dados/holdout.csv` fora do ajuste e da escolha de hiperparâmetros. O notebook reproduz a divisão a partir do CSV da UCI e exporta `artefatos/modelo.joblib`.
2. Em uma branch de trabalho, coloque o novo arquivo em `modelos/modelo.joblib`. Use um artefato de origem conhecida. Registre na revisão o conjunto de treino, os hiperparâmetros, as versões das bibliotecas e as métricas do candidato.
3. No ambiente da aplicação, rode `python -m pytest -q` com as dependências de `requirements-dev.txt`. Confira o resultado no GitHub Actions antes de integrar a alteração. Se um limite falhar, preserve a versão já aprovada enquanto investiga o candidato.
4. Reinicie o Flask após a substituição e confirme uma predição pelo formulário.

O back-end trata divergências de versão do Scikit-Learn na carga como erro. Use as versões compatíveis registradas no treinamento e valide a carga e o desempenho com as dependências da aplicação. Arquivos Joblib são baseados em pickle e podem executar código ao serem carregados. [Persistência de modelos no Scikit-Learn](https://scikit-learn.org/1.7/model_persistence.html)

## Diagnóstico local

| Sintoma | O que verificar |
| --- | --- |
| O servidor não inicia com `FileNotFoundError`. | Confirme que `modelos/modelo.joblib` está presente na cópia do repositório. |
| A inicialização informa `InconsistentVersionWarning`. | Confira se o Python em execução pertence ao ambiente virtual e se as dependências foram instaladas com `requirements.txt` ou `requirements-dev.txt`. |
| O navegador não conecta a `127.0.0.1:5000`. | Confirme que `app.py` está em execução no terminal e que a porta 5000 está disponível. |
| A API retorna `400`. | Leia `erro` na resposta e confira as chaves, os tipos numéricos e as relações entre as medidas. |
| O teste de desempenho falha após trocar o modelo. | Confira a métrica indicada pelo PyTest, as versões das bibliotecas e a origem das amostras de treino. |

`python app.py` usa o servidor de desenvolvimento do Flask no endereço de loopback. Para servir a aplicação em produção, use um servidor WSGI apropriado. [Guia de publicação do Flask](https://flask.palletsprojects.com/en/stable/deploying/)
