# Estrela, galáxia ou quasar? – MVP de Sistemas Inteligentes

MVP da Pós-graduação em Engenharia de Software da PUC-Rio (sprint *Qualidade de Software, Segurança e Sistemas Inteligentes*).

O projeto treina um modelo de *machine learning* que classifica objetos do céu como **estrela**, **galáxia** ou **quasar** a partir das magnitudes nos cinco filtros do telescópio (u, g, r, i, z) e do redshift. Os dados vêm do *Sloan Digital Sky Survey – DR17*. O modelo é embarcado em uma aplicação *full stack* simples.

- **Notebook no Colab:** [`LINK DO COLAB`](https://colab.research.google.com/github/Sofififififia/star_galaxy_quasar/blob/main/notebook/MVP_Classificacao_SDSS.ipynb?authuser=2#scrollTo=29eecac2)
- **Vídeo de apresentação:** [`LINK DO VIDEO`](https://youtu.be/QBheuDskT9Y)

## Estrutura do repositório

```
├── notebook/
│   └── MVP_Classificacao_SDSS.ipynb   # criação do modelo (Colab)
├── data/
│   └── star_classification.csv        # dataset SDSS17 (lido pelo notebook via URL)
├── api/                               # back-end (Flask)
│   ├── app.py                         # rotas da API
│   ├── gerar_hash.py                  # registra o SHA-256 do modelo
│   ├── model/
│   │   ├── carregador.py              # classe Carregador: carga do modelo (com hash) e dos dados
│   │   ├── modelo.py                  # classe Modelo: predição
│   │   └── avaliador.py               # classe Avaliador: métricas de desempenho
│   ├── schemas/                       # validação das entradas (pydantic)
│   ├── ml_model/
│   │   ├── modelo_sdss.pkl            # pipeline exportado pelo notebook
│   │   ├── modelo_sdss.sha256         # hash do modelo (integridade)
│   │   └── golden_dataset_sdss.csv    # conjunto de teste usado pelo PyTest
│   ├── tests/
│   │   ├── test_modelo.py             # teste de desempenho do modelo
│   │   └── test_api.py                # testes da rota de predição
│   └── requirements.txt
└── front/                             # front-end (HTML, CSS e JavaScript)
    ├── index.html                     # 5 páginas: classificação e páginas explicativas
    ├── styles.css
    ├── scripts.js                     # navegação, menu, classificação e gráfico da SED
    ├── img/                           # fundo (Hubble) e ícone do menu
    └── fonts/                         # fonte Pacifico (licença SIL OFL)
```

## O modelo

| Item | Detalhe |
|---|---|
| Algoritmo escolhido | Árvore de Classificação (`criterion="entropy"`, `max_depth=15`, `min_samples_leaf=10`) |
| Entradas | `u`, `g`, `r`, `i`, `z`, `redshift` |
| Pré-processamento (dentro do pipeline) | Criação de 4 atributos de cor (diferenças entre filtros vizinhos) |
| Desempenho no teste (20 mil objetos) | Acurácia 0,975 · F1 macro 0,971 · Recall de quasar 0,921 |

Os quatro algoritmos pedidos (KNN, Árvore, Naive Bayes e SVM) foram comparados com normalização e padronização, otimização de hiperparâmetros e validação cruzada. O processo completo está no notebook.

## Como executar

Pré-requisito: **Python 3.10 ou superior**.

### 1. Back-end (API)

Na pasta `api`, crie um ambiente virtual e instale as dependências:

```bash
cd api
python -m venv .venv

# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

> Se você usa conda, o equivalente é `conda create -n mvp-sdss python=3.12 -y`, depois `conda activate mvp-sdss` e `pip install -r requirements.txt`.

Inicie a API:

```bash
python app.py
```

A API sobe em `http://127.0.0.1:5000`. Abrindo esse endereço no navegador, você vê a documentação **Swagger**, onde dá para testar a rota `POST /predicao`.

### 2. Front-end

Com a API rodando, abra o arquivo `front/index.html` no navegador (duplo clique). Clique em um dos exemplos (Estrela, Galáxia ou Quasar) e depois em **Classificar objeto**.

Passe o mouse sobre a galáxia no canto superior esquerdo para abrir o menu com as páginas explicativas: conceitos (redshift, SED e magnitude), as três classes de objetos, o SDSS e os dados, e o modelo.

Imagem de fundo: Abell 2744, NASA, ESA, J. Lotz, M. Mountain, A. Koekemoer e HFF Team (STScI).

### 3. Testes automatizados (PyTest)

Na pasta `api`, com o ambiente ativado:

```bash
pytest -v
```

| Arquivo | O que verifica |
|---|---|
| `test_modelo.py` | Se o modelo atende aos **requisitos de desempenho** no Golden dataset (acurácia ≥ 0,96, F1 macro ≥ 0,95 e recall de quasar ≥ 0,90) e aos **requisitos operacionais** (tempo de inferência ≤ 100 ms por objeto e arquivo do modelo ≤ 5 MB) |
| `test_api.py` | Se a API classifica uma entrada válida e **rejeita entradas inválidas** (campo ausente, campo extra, magnitude -9999, redshift fora da faixa) |

### Requisitos verificados

| Requisito | Limite | Valor atual |
|---|---|---|
| Acurácia | ≥ 0,96 | 0,975 |
| F1 macro | ≥ 0,95 | 0,971 |
| Recall de quasar | ≥ 0,90 | 0,921 |
| Tempo de inferência (1 objeto) | ≤ 100 ms | ~3 ms |
| Tamanho do arquivo do modelo | ≤ 5 MB | ~0,16 MB |

Os requisitos de desempenho foram definidos no notebook (seção 13). Os operacionais garantem que o modelo continue adequado para rodar embarcado no back-end. Um SVM, por exemplo, tem desempenho parecido, mas gera um arquivo bem maior e é mais lento para treinar.

**Golden dataset:** as predições são avaliadas no `golden_dataset_sdss.csv`, que reúne os ~20 mil objetos do conjunto de teste (holdout) separados no notebook. O modelo nunca viu esses objetos no treino, e as classes deles foram confirmadas pela análise espectroscópica do SDSS, ou seja, são rótulos validados por especialistas do domínio.

## Substituindo o modelo

O teste de desempenho funciona como uma **barreira antes da implantação**. Para trocar o modelo:

1. Copie o novo `modelo_sdss.pkl` (baixado do Colab) para `api/ml_model/`.
2. Registre o hash do novo arquivo: `python gerar_hash.py`.
3. Rode `pytest`. **Se algum teste falhar, o novo modelo não atende aos requisitos e não deve ser implantado.** Por exemplo, o Naive Bayes do notebook (acurácia 0,931) seria barrado.

O modelo foi treinado com o **scikit-learn 1.10.0**, a mesma versão fixada no `requirements.txt`. Versões diferentes podem não conseguir carregar o arquivo `.pkl`.

## Segurança

- **Validação de entradas:** a API só aceita magnitudes entre 5 e 35 e redshift entre -0,02 e 8, que são faixas físicas plausíveis em torno do que o modelo viu no treino. Também rejeita campos extras (código 422). O front-end faz a mesma validação antes de enviar.
- **Integridade do modelo:** arquivos `.pkl` podem executar código ao serem carregados. Por isso, a API confere o **SHA-256** do arquivo antes do `joblib.load` e não inicia se o hash não bater.
- **Privilégio mínimo:** a API expõe só a rota de predição. Não há rotas para treinar, substituir ou baixar o modelo.
- **Erros sem detalhes internos:** falhas inesperadas são registradas no log do servidor, e o cliente recebe só uma mensagem genérica.
- **Dados:** o dataset não contém dados pessoais. Os identificadores das observações foram descartados no notebook (minimização de dados).
