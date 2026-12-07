<div align="center">

# Estrutura de Dados

**Listas, pilhas, filas, árvores e tabela hash escritas à mão em Python.**

Repositório da disciplina Estrutura de Dados (9893), do curso de Engenharia de Software da Universidade Estadual de Maringá.

<br>

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![UEM](https://img.shields.io/badge/UEM-Engenharia%20de%20Software-0B5FA5?style=for-the-badge)
![Disciplina](https://img.shields.io/badge/Disciplina-9893-6C4AB6?style=for-the-badge)
![Arquivos](https://img.shields.io/badge/Arquivos%20.py-34-2EA44F?style=for-the-badge)
![Linhas](https://img.shields.io/badge/Linhas%20de%20c%C3%B3digo-~7.500-F28C28?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Aprovado-2dc653?style=for-the-badge)
![Nota](https://img.shields.io/badge/Nota-100-6ede8a?style=for-the-badge)

<br>

[Sobre](#sobre-o-repositório) •
[Estrutura](#como-o-repositório-está-organizado) •
[Pastas](#o-que-tem-em-cada-pasta) •
[Trabalho 1](#trabalho-1-estoque-com-lista-encadeada) •
[Trabalho 2](#trabalho-2-o-mesmo-mercado-agora-com-árvores) •
[Como rodar](#como-rodar) •
[Autor](#autor)

</div>

---

## Sobre o repositório

Aqui está o que eu fiz em Estrutura de Dados durante o semestre: desafios de aula, práticas de laboratório, as implementações que escrevi para estudar e os dois trabalhos avaliativos.

A disciplina tinha uma regra que no começo me irritou bastante: não vale `list.sort()`, não vale `collections.deque`, não vale nenhum atalho da linguagem. Tudo sai do zero, com vetor de tamanho fixo, índice que volta para o começo quando chega no fim e nó apontando para nó. Dá mais trabalho, claro. Mas foi assim que eu parei de pensar em fila e pilha como "coisa que o Python já tem" e comecei a entender o que acontece por baixo.

Todo o código é Python e cada arquivo roda sozinho no terminal.

### Em números

| | |
|---|:---:|
| Pastas de conteúdo | 4 |
| Arquivos Python | 34 |
| Linhas de código (aproximado) | 7.500 |
| Estruturas diferentes | 7 |
| Verificações automáticas no Trabalho 2 | 38.317 |

---

## Como o repositório está organizado

```text
Estrutura-de-Dados/
│
├── Desafios/        Exercícios propostos em aula
│   ├── 01-fibonnaci.py
│   ├── 02-fatorial.py
│   ├── 03-produto-escalar.py
│   ├── 04-encontramenor.py
│   ├── 05-multiplica-matriz.py
│   ├── 09-filaBancaria.py
│   └── 11-listaEstEnc.py
│
├── Práticas/        Atividades de laboratório
│   ├── Pratica04-localizaDeletaSubstituiSubvetor.py
│   ├── pilha-estatica.py
│   ├── pilha-dinamica.py
│   ├── filaEstaticaCircular.py
│   ├── filaDinamica.py
│   └── testaFilaEstDin.py
│
├── Estudos/         Implementações completas, com testadores
│   ├── pilhaEstatica.py · pilhaDinamica.py · pilhaComFila.py · pilha-testador.py
│   ├── filaEstaticaCircular.py · filaDinamica.py · filaComPilha.py · fila-testador.py
│   ├── listaEstEncOrd.py · listaEstEncOrdBid.py
│   ├── listaDinEncOrd.py · listaDinEncOrdBid.py · lista-testador.py
│   ├── ABBIterativa.py · AVLRecursiva.py
│   └── tabelhaHash.py · tabelaHash-testador.py
│
└── Trabalhos/       Trabalhos avaliativos
    ├── trabalho1.py · testes_da_estrutura.py
    └── trabalho2.py · teste_mercado.py
```

---

## O que tem em cada pasta

### Desafios

Exercícios que o professor passava em aula. Alguns cabem em poucas linhas; outros cresceram até virar programa com menu. A numeração é a mesma dos desafios originais, por isso tem buraco entre o 05 e o 09.

| Arquivo | O que faz |
|---|---|
| `01-fibonnaci.py` | Imprime os `n` primeiros termos de Fibonacci e a soma deles |
| `02-fatorial.py` | Calcula o fatorial com `while`, com `for` e com recursão |
| `03-produto-escalar.py` | Produto escalar de dois vetores aleatórios, também nas três versões |
| `04-encontramenor.py` | Procura um vetor pequeno dentro de um maior, com menu interativo |
| `05-multiplica-matriz.py` | Multiplica matrizes, conferindo as dimensões antes |
| `09-filaBancaria.py` | Simula a fila de um banco usando fila estática circular ou dinâmica |
| `11-listaEstEnc.py` | Lista estática encadeada, em que os "ponteiros" são índices de um vetor |

O meu preferido é o simulador de fila bancária. Você escolhe quantos ciclos a simulação dura, o tamanho máximo da fila, a chance de chegar cliente novo e o tempo máximo de atendimento. No fim aparece quantos clientes foram atendidos e quantos voltaram para casa porque a fila estava cheia.

### Práticas

Atividades de laboratório. A que mais me deu trabalho foi a Prática 04: localizar, apagar e substituir subvetores dentro de um vetor maior, empurrando elemento por elemento, sem fatiamento.

O resto são as primeiras versões de pilha e fila, estáticas e dinâmicas. O `testaFilaEstDin.py` roda a mesma sequência de operações nas duas filas; para trocar de uma para a outra basta mudar uma linha de `import`.

### Estudos

As versões mais caprichadas de cada estrutura. Os arquivos `*-testador.py` abrem um menu no terminal para testar as operações na mão.

| Estrutura | O que tem |
|---|---|
| Pilha | estática, dinâmica e uma pilha feita em cima de uma fila |
| Fila | estática circular, dinâmica e uma fila feita em cima de uma pilha |
| Lista ordenada | estática encadeada e dinâmica encadeada |
| Lista ordenada bidirecional | estática e dinâmica, com ponteiro para o anterior e para o próximo |
| Árvore binária de busca | versão iterativa, sem nenhuma chamada recursiva |
| Árvore AVL | versão recursiva, com rotações e fator de balanceamento em cada nó |
| Tabela hash | encadeamento separado, com o tamanho da tabela escolhido na hora |

As duas árvores guardam pessoas (nome, CPF e idade) e usam o nome como chave. Dá para inserir, remover, consultar e mostrar em ordem, pré-ordem, pós-ordem e em largura. A ABB iterativa precisa de uma pilha e de uma fila para fazer os percursos sem recursão, e usa as versões dinâmicas que estão na mesma pasta. Gosto de ver um arquivo aproveitando o outro desse jeito.

A tabela hash também guarda pessoas, mas a chave é o CPF. Cada posição da tabela aponta para uma pequena lista encadeada, então duas chaves que caem no mesmo lugar simplesmente ficam na mesma lista. (Sim, o arquivo se chama `tabelhaHash.py`, com o "h" sobrando. Ficou assim.)

### Trabalhos

Os dois trabalhos avaliativos e os testes de cada um. Eles têm seção própria logo abaixo.

---

## Como as estruturas se relacionam

Alguns arquivos importam outros. O mapa mostra quem depende de quem:

```mermaid
flowchart LR
    FD[FilaDinamica] --> PCF[PilhaComFila]
    PD[PilhaDinamica] --> ABB[ABBIterativa]
    FD --> ABB
    FEC[FilaEstaticaCircular] --> FCP[FilaComPilha]
    PE[PilhaEstatica] --> FCP
    FEC --> FB[Fila bancária]
    FD --> FB

    style ABB fill:#0B5FA5,color:#fff,stroke:#083d6b
    style FB fill:#6C4AB6,color:#fff,stroke:#46307a
    style PCF fill:#2EA44F,color:#fff,stroke:#1c6b32
    style FCP fill:#2EA44F,color:#fff,stroke:#1c6b32
```

O `trabalho2.py` não aparece aí porque é autossuficiente: ele carrega a própria pilha dinâmica dentro do arquivo.

---

## Trabalho 1: estoque com lista encadeada

Arquivo: [`Trabalhos/trabalho1.py`](./Trabalhos/trabalho1.py)

Um controle de estoque de mercado em cerca de 690 linhas. Os produtos ficam numa lista dinâmica encadeada, ordenada pelo nome. Não pode haver dois produtos com o mesmo nome, e a busca não liga para maiúsculas e minúsculas.

Cada produto guarda nome, categoria, quantidade em estoque, quantidade vendida, valor de custo, valor de venda e os totais bruto e líquido.

### Categorias

| Código | Categoria | Código | Categoria |
|:---:|---|:---:|---|
| 1 | Açougue | 6 | Hortifrúti |
| 2 | Padaria | 7 | Grãos, farináceos e café |
| 3 | Frios e laticínios | 8 | Bebidas |
| 4 | Higiene corporal | 9 | Utensílios |
| 5 | Limpeza | 10 | Diversos |

### O que o programa faz

| Operação | Descrição |
|---|---|
| Cadastrar, remover, consultar e atualizar | O básico, sempre mantendo a ordem alfabética |
| Registrar venda | Tira do estoque e soma na quantidade vendida |
| Listar produtos | Mostra a lista inteira |
| Estoque total | Todos os produtos com as quantidades |
| Estoque por tipo | Só os produtos de uma categoria |
| Esgotados | Produtos com estoque zero |
| Estoque baixo | Produtos abaixo de um limite que você define |
| Quantidade vendida | Quanto saiu de cada item |
| Total bruto e líquido | Faturamento e lucro das vendas |
| Reajuste percentual | Sobe ou desce o preço de venda de tudo de uma vez |
| Reiniciar vendas | Zera os contadores de venda |

### Testes

O [`testes_da_estrutura.py`](./Trabalhos/testes_da_estrutura.py) tem 9 testes com `unittest`: lista vazia, inserção ordenada, nome duplicado, remoção, busca, venda e relatórios.

> Rodei de novo agora e 2 dos 9 ainda falham, os dois nos cálculos de total bruto e líquido. Não sei ainda se o problema está na lista ou no jeito que o teste monta os dados. Fica anotado.

---

## Trabalho 2: o mesmo mercado, agora com árvores

Arquivo: [`Trabalhos/trabalho2.py`](./Trabalhos/trabalho2.py)

O segundo trabalho pega o mercado do primeiro e troca a lista por árvore. Logo que o programa abre, ele pergunta qual estrutura você quer usar:

```text
1 - Árvore Binária de Busca Iterativa (ABB)
2 - Árvore AVL Recursiva
```

Depois disso o menu é praticamente o mesmo do Trabalho 1, com as mesmas categorias, os mesmos relatórios, as vendas e o reajuste. Muda o que está por trás.

O jeito que organizei o código foi uma classe base, `ControleMercado`, com tudo o que não depende da árvore: consulta, atualização, vendas e relatórios. As classes `ArvoreBinariaDeBuscaIterativa` e `AVLRecursiva` herdam dela e implementam só inserção, remoção, busca do nó e o percurso em ordem. Cada relatório percorre a árvore uma vez só, e o percurso recebe um código dizendo o que fazer em cada nó (somar o total, imprimir se estiver esgotado, aplicar o reajuste...). Assim não precisei escrever um percurso para cada relatório.

Na AVL, o balanceamento depois da remoção foi a parte que mais demorou para sair certa. São quatro funções só para isso, separando o lado da inserção do lado da remoção.

### Testes

O [`teste_mercado.py`](./Trabalhos/teste_mercado.py) é bem maior que o do Trabalho 1. Ele não usa `unittest`; é um script próprio que conta acertos e falhas e mostra um resumo no fim. Entre outras coisas, ele:

- testa cada operação das duas árvores nos casos chatos (árvore vazia, item que não existe, remoção de folha, de nó com um filho e com dois filhos);
- insere e remove 5 chaves em todas as ordens possíveis, 120 × 120 combinações;
- com 6 chaves, tenta todas as 720 ordens de inserção e remove cada uma das chaves;
- confere as rotações e se a AVL continua balanceada com muitos itens;
- compara as árvores com uma lista comum em operações aleatórias;
- simula a entrada do usuário para testar o menu e as funções de interface.

Na última execução foram 38.317 verificações e todas passaram.

---

## Como rodar

### O que você precisa

Python 3.10 ou mais novo, por causa das anotações no formato `X | None`. Não tem dependência nenhuma para instalar.

### Clonando

```bash
git clone https://github.com/henriquesagawauem/Estrutura-de-Dados.git
cd Estrutura-de-Dados
```

### Desafios

```bash
python Desafios/02-fatorial.py
python Desafios/09-filaBancaria.py
```

### Trabalhos

Os testes importam o arquivo do trabalho pelo nome, então rode tudo de dentro da pasta `Trabalhos`:

```bash
cd Trabalhos

python trabalho1.py
python -m unittest testes_da_estrutura -v

python trabalho2.py
python teste_mercado.py
```

O `teste_mercado.py` leva alguns segundos por causa das permutações.

### Testadores da pasta Estudos

Mesma coisa: os arquivos se importam pelo nome, então entre na pasta antes.

```bash
cd Estudos
python fila-testador.py
python pilha-testador.py
python lista-testador.py
python tabelaHash-testador.py
```

---

## Autor

<table>
  <tr>
    <td><b>Aluno</b></td>
    <td>Henrique Tutomu Sagawa</td>
  </tr>
  <tr>
    <td><b>RA</b></td>
    <td>152725</td>
  </tr>
  <tr>
    <td><b>E-mail acadêmico</b></td>
    <td><a href="mailto:ra152725@uem.br">ra152725@uem.br</a></td>
  </tr>
  <tr>
    <td><b>E-mail pessoal</b></td>
    <td><a href="mailto:henriquetutomusagawa@gmail.com">henriquetutomusagawa@gmail.com</a></td>
  </tr>
  <tr>
    <td><b>GitHub</b></td>
    <td><a href="https://github.com/HenriqueSagawa">github.com/HenriqueSagawa</a></td>
  </tr>
</table>

## Disciplina

<table>
  <tr>
    <td><b>Disciplina</b></td>
    <td>Estrutura de Dados (9893)</td>
  </tr>
  <tr>
    <td><b>Curso</b></td>
    <td>Engenharia de Software</td>
  </tr>
  <tr>
    <td><b>Professor</b></td>
    <td>Ronaldo Augusto de Lara Gonçalves</td>
  </tr>
  <tr>
    <td><b>Instituição</b></td>
    <td>Universidade Estadual de Maringá (UEM)</td>
  </tr>
</table>

---

<div align="center">

Muita coisa aqui deu errado antes de dar certo. Os commits estão aí para provar.

</div>
