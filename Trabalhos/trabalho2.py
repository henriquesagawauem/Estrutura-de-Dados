# Henrique Tutomu Sagawa - RA152725
# Controle de supermercado com escolha da estrutura de dados:
# Árvore Binária de Busca Iterativa (ABB) ou Árvore AVL Recursiva.
# Arquivo único: contém o item, a pilha, as duas árvores e o menu.

from copy import deepcopy
from dataclasses import dataclass


@dataclass
class TipoItem:
    """
    Tipo para os itens do mercado
    """
    nome: str = ""
    tipo: int = 0
    quantidade_estoque: int = 0
    quantidade_vendida: int = 0
    valor_custo: float = 0.0
    valor_venda: float = 0.0
    total_bruto: float = 0.0
    total_liquido: float = 0.0


@dataclass
class TipoNo:
    """
    Nó da árvore: guarda o item, os ponteiros para os filhos
    esquerdo (_esq) e direito (_dir),
    e o fator de balanceamento _bal (usado apenas pela AVL: altura da
    direita - altura da esquerda)
    """
    item: TipoItem | None = None
    _esq: "TipoNo | None" = None
    _dir: "TipoNo | None" = None
    _bal: int = 0


# Catalogo do mercado marcado por constantes
ACOUGUE = 1
PADARIA = 2
FRIOSELATICINIOS = 3
HIGIENECORPORAL = 4
LIMPEZA = 5
HORTIFRUTI = 6
GRAOSFARINACEOSECAFE = 7
BEBIDAS = 8
UTENSILIOS = 9
DIVERSOS = 10

# Status das operações da árvore
ARVOREVAZIA = 1
ARVORECHEIA = 2
ITEMEXISTENTE = 3
ITEMINEXISTENTE = 4
ITEMINSERIDO = 5
ITEMREMOVIDO = 6
ITEMATUALIZADO = 7

# Operações aplicadas a cada item durante o percurso em ordem.
# Cada relatório percorre a árvore uma única vez e informa qual
# dessas operações deve ser feita em cada nó visitado.
OP_ESTOQUE_TOTAL = 1
OP_ESTOQUE_TIPO = 2
OP_ESGOTADOS = 3
OP_ESTOQUE_BAIXO = 4
OP_QTD_VENDIDA = 5
OP_TOTAL_BRUTO = 6
OP_TOTAL_LIQUIDO = 7
OP_REAJUSTE = 8
OP_REINICIA = 9
OP_MOSTRA = 10



class NoPilha:
    """
    Nó da pilha dinâmica: guarda um elemento e o ponteiro para o
    nó que está logo abaixo dele
    """
    def __init__(self, elemento, abaixo):
        self.elemento = elemento
        self.abaixo = abaixo


class PilhaDinamica:
    """
    Pilha dinâmica encadeada, usada pela ABB para percorrer a árvore
    em ordem sem recursão
    """
    def __init__(self):
        """
        Inicializa a pilha vazia
        """
        self._topo: NoPilha | None = None

    def vazia(self) -> bool:
        """
        Retorna se a pilha está vazia
        """
        return self._topo == None

    def topo(self):
        """
        Retorna o elemento do topo (sem remover) ou None se vazia
        """
        if self.vazia():
            return None
        return self._topo.elemento

    def empilha(self, elemento) -> None:
        """
        Coloca um elemento no topo da pilha
        """
        self._topo = NoPilha(elemento, self._topo)

    def desempilha(self) -> None:
        """
        Remove o elemento do topo da pilha (se existir)
        """
        if not self.vazia():
            self._topo = self._topo.abaixo


class ControleMercado:
    """
    Operações do mercado (consulta, atualização, vendas e relatórios),
    comuns às duas árvores. As classes filhas fornecem a estrutura
    (inserção, remoção, _buscaNo e _percorreEmOrdem).
    """
    def vazia(self) -> bool:
        """
        Retorna se a árvore está vazia
        """
        return self._numItens == 0

    def cheia(self) -> bool:
        """
        Retorna se a árvore está cheia (nunca, pois é dinâmica)
        """
        return False

    def opStatus(self) -> int:
        """
        Retorna o status da última operação realizada
        """
        return self._opStatus

    def totalItens(self) -> int:
        """
        Retorna a quantidade de itens da árvore
        """
        return self._numItens

    def consulta(self, nome: str) -> TipoItem | None:
        """
        Busca um item na árvore e retorna uma cópia do item
        ou None caso não encontrado
        """
        if self.vazia():
            self._opStatus = ARVOREVAZIA
            return None

        no = self._buscaNo(nome)

        if no == None:
            self._opStatus = ITEMINEXISTENTE
            return None

        return deepcopy(no.item)

    def atualiza(self, itemAtualizado: TipoItem) -> bool:
        """
        Atualiza os dados (tipo, estoque, custo e venda) de um item da árvore.
        O nome é a chave e, por isso, não pode ser alterado
        """
        if self.vazia():
            self._opStatus = ARVOREVAZIA
            return False

        no = self._buscaNo(itemAtualizado.nome)

        if no == None:
            self._opStatus = ITEMINEXISTENTE
            return False

        no.item.tipo = itemAtualizado.tipo
        no.item.quantidade_estoque = itemAtualizado.quantidade_estoque
        no.item.valor_custo = itemAtualizado.valor_custo
        no.item.valor_venda = itemAtualizado.valor_venda

        self._opStatus = ITEMATUALIZADO
        return True

    def registraVenda(self, nome: str, quantidade: int) -> bool:
        """
        Registra uma venda de um produto com a quantidade informada.
        Retorna False se o produto não existir, se a quantidade for
        inválida ou se o estoque for insuficiente
        """
        if self.vazia():
            self._opStatus = ARVOREVAZIA
            return False

        if quantidade <= 0:
            return False

        no = self._buscaNo(nome)

        if no == None:
            self._opStatus = ITEMINEXISTENTE
            return False

        if no.item.quantidade_estoque < quantidade:
            return False

        no.item.quantidade_estoque -= quantidade
        no.item.quantidade_vendida += quantidade

        no.item.total_bruto += quantidade * no.item.valor_venda
        no.item.total_liquido += quantidade * (no.item.valor_venda - no.item.valor_custo)

        self._opStatus = ITEMATUALIZADO
        return True

    def _imprimeNome(self, texto: str) -> None:
        """
        Imprime um texto de relatório, colocando ", " antes de todos
        os textos, exceto o primeiro
        """
        if not self._primeiro:
            print(", ", end="")
        print(texto, end="")
        self._primeiro = False

    def _processaNo(self, item: TipoItem, operacao: int, parametro: float) -> None:
        """
        Aplica ao item visitado a operação pedida (OP_...).
        O parametro é usado apenas por algumas operações:
        tipo (OP_ESTOQUE_TIPO), limite (OP_ESTOQUE_BAIXO) e
        percentual (OP_REAJUSTE)
        """
        if operacao == OP_ESTOQUE_TOTAL:
            if item.quantidade_estoque > 0:
                self._imprimeNome(item.nome)
        elif operacao == OP_ESTOQUE_TIPO:
            if item.tipo == parametro and item.quantidade_estoque > 0:
                self._imprimeNome(item.nome)
        elif operacao == OP_ESGOTADOS:
            if item.quantidade_estoque == 0:
                self._imprimeNome(item.nome)
        elif operacao == OP_ESTOQUE_BAIXO:
            if item.quantidade_estoque < parametro:
                self._imprimeNome(item.nome)
        elif operacao == OP_QTD_VENDIDA:
            if item.quantidade_vendida > 0:
                self._imprimeNome(f"{item.nome} ({item.quantidade_vendida})")
        elif operacao == OP_TOTAL_BRUTO:
            self._acumulado += item.total_bruto
        elif operacao == OP_TOTAL_LIQUIDO:
            self._acumulado += item.total_liquido
        elif operacao == OP_REAJUSTE:
            item.valor_venda *= 1 + parametro / 100
        elif operacao == OP_REINICIA:
            item.quantidade_vendida = 0
            item.total_bruto = 0.0
            item.total_liquido = 0.0
        elif operacao == OP_MOSTRA:
            print(f"{self._contador} - {item.nome}")
            self._contador += 1

    def relatorioEstoqueTotal(self) -> None:
        """
        Imprime todos os itens da árvore que estão em estoque
        """
        if self.vazia():
            print("Sem produtos!")
            return

        print("Relatório de produtos em estoque: ")
        self._primeiro = True
        self._percorreEmOrdem(OP_ESTOQUE_TOTAL, 0)

        if self._primeiro:
            print("Nenhum produto em estoque.")

        print()

    def relatorioEstoqueTipo(self, tipo: int) -> None:
        """
        Imprime todos os itens de *tipo* que estão em estoque
        """
        if self.vazia():
            print("Sem produtos!")
            return

        print(f"Relatório de produtos em estoque do tipo {mostrarTipo(tipo)}: ")
        self._primeiro = True
        self._percorreEmOrdem(OP_ESTOQUE_TIPO, tipo)

        if self._primeiro:
            print(f"Nenhum produto do tipo {mostrarTipo(tipo)}")

        print()

    def relatorioProdutosEsgotados(self) -> None:
        """
        Imprime todos os itens com estoque igual a 0
        """
        if self.vazia():
            print("Sem produtos!")
            return

        print("Relatório de produtos esgotados: ")
        self._primeiro = True
        self._percorreEmOrdem(OP_ESGOTADOS, 0)

        if self._primeiro:
            print("Nenhum produto esgotado.")

        print()

    def relatorioProdutosEstoqueBaixo(self, limite: int) -> None:
        """
        Imprime os itens que estão com estoque abaixo de *limite*
        """
        if self.vazia():
            print("Sem produtos!")
            return

        if limite < 0:
            print("Limite inválido.")
            return

        print(f"Relatório de produtos com estoque abaixo de {limite}: ")
        self._primeiro = True
        self._percorreEmOrdem(OP_ESTOQUE_BAIXO, limite)

        if self._primeiro:
            print(f"Nenhum produto com estoque abaixo de {limite}")

        print()

    def relatorioQuantidadeVendida(self) -> None:
        """
        Imprime os itens que foram vendidos e a quantidade vendida
        """
        if self.vazia():
            print("Sem produtos!")
            return

        print("Relatório de quantidade vendida: ")
        self._primeiro = True
        self._percorreEmOrdem(OP_QTD_VENDIDA, 0)

        if self._primeiro:
            print("Nenhum produto vendido.")

        print()

    def relatorioTotalBruto(self) -> None:
        """
        Imprime o total bruto de vendas
        """
        if self.vazia():
            print("Sem produtos!")
            return

        self._acumulado = 0.0
        self._percorreEmOrdem(OP_TOTAL_BRUTO, 0)

        print(f"Relatório de total bruto: R$ {self._acumulado:.2f}")

    def relatorioTotalLiquido(self) -> None:
        """
        Imprime o total líquido de vendas
        """
        if self.vazia():
            print("Sem produtos!")
            return

        self._acumulado = 0.0
        self._percorreEmOrdem(OP_TOTAL_LIQUIDO, 0)

        print(f"Relatório de total líquido: R$ {self._acumulado:.2f}")

    def reajustePercentual(self, percentual: float) -> None:
        """
        Reajusta o preço de venda de todos os itens
        """
        if self.vazia():
            print("Sem produtos!")
            return

        self._percorreEmOrdem(OP_REAJUSTE, percentual)

    def mostra(self) -> None:
        """
        Imprime o nome de todos os produtos em ordem alfabética, numerados
        """
        self._contador = 1
        self._percorreEmOrdem(OP_MOSTRA, 0)

    def reiniciaVendas(self) -> None:
        """
        Reinicia todos os dados de vendas
        """
        self._percorreEmOrdem(OP_REINICIA, 0)


class ArvoreBinariaDeBuscaIterativa(ControleMercado):
    def __init__(self):
        """
        Inicializa a estrutura, começando com a árvore vazia
        """
        self._raiz: TipoNo | None = None
        self._numItens: int = 0
        self.item: TipoItem | None = None   # último item removido
        self._opStatus: int = ARVOREVAZIA

        # Variáveis auxiliares usadas pelos relatórios
        self._primeiro: bool = True
        self._acumulado: float = 0.0
        self._contador: int = 0

    def insere(self, item: TipoItem) -> bool:
        """
        Insere um item na árvore, ordenado pelo nome (sem diferenciar
        maiúsculas de minúsculas). Retorna False se o nome já existir
        """
        if self.cheia():
            self._opStatus = ARVORECHEIA
            return False

        if self.vazia():
            self._raiz = TipoNo(item=deepcopy(item))
            self._opStatus = ITEMINSERIDO
            self._numItens += 1
            return True

        chave = item.nome.lower()
        anterior: TipoNo | None = None
        atual: TipoNo | None = self._raiz

        while atual != None:
            if chave > atual.item.nome.lower():
                anterior = atual
                atual = atual._dir
            elif chave < atual.item.nome.lower():
                anterior = atual
                atual = atual._esq
            else:
                self._opStatus = ITEMEXISTENTE
                return False

        novoNo = TipoNo(item=deepcopy(item))

        if chave < anterior.item.nome.lower():
            anterior._esq = novoNo
        else:
            anterior._dir = novoNo

        self._opStatus = ITEMINSERIDO
        self._numItens += 1
        return True

    def _maiorDosMenores(self, no: TipoNo) -> TipoItem:
        """
        Procura o maior item da subárvore esquerda de *no*, desliga esse
        nó da árvore e retorna uma cópia do item dele
        """
        anterior = None
        atual = no._esq

        while atual._dir != None:
            anterior = atual
            atual = atual._dir

        if anterior == None:
            no._esq = atual._esq
        else:
            anterior._dir = atual._esq

        return deepcopy(atual.item)

    def remover(self, nome: str) -> bool:
        """
        Remove o item associado a *nome* da árvore.
        O item removido fica guardado em self.item
        """
        if self.vazia():
            self._opStatus = ARVOREVAZIA
            self.item = None
            return False

        chave = nome.lower()
        anterior = None
        atual = self._raiz

        # Procura o nó a ser removido, guardando o pai dele
        while atual != None and atual.item.nome.lower() != chave:
            if chave > atual.item.nome.lower():
                anterior = atual
                atual = atual._dir
            else:
                anterior = atual
                atual = atual._esq

        if atual == None:
            self._opStatus = ITEMINEXISTENTE
            self.item = None
            return False

        self.item = deepcopy(atual.item)

        if anterior == None:
            if atual._esq == None:
                self._raiz = atual._dir
            elif atual._dir == None:
                self._raiz = atual._esq
            else:
                atual.item = self._maiorDosMenores(atual)
        else:
            if chave > anterior.item.nome.lower():
                if atual._esq == None:
                    anterior._dir = atual._dir
                elif atual._dir == None:
                    anterior._dir = atual._esq
                else:
                    atual.item = self._maiorDosMenores(atual)
            else:
                if atual._esq == None:
                    anterior._esq = atual._dir
                elif atual._dir == None:
                    anterior._esq = atual._esq
                else:
                    atual.item = self._maiorDosMenores(atual)

        self._opStatus = ITEMREMOVIDO
        self._numItens -= 1
        return True

    def _buscaNo(self, nome: str) -> TipoNo | None:
        """
        Retorna o nó que contém o item de nome *nome* (ou None se
        não existir). Usado pelas operações que alteram o item no lugar
        """
        chave = nome.lower()
        atual = self._raiz

        while atual != None and atual.item.nome.lower() != chave:
            if chave > atual.item.nome.lower():
                atual = atual._dir
            else:
                atual = atual._esq

        return atual

    def _percorreEmOrdem(self, operacao: int, parametro: float) -> None:
        """
        Percorre a árvore em ordem (iterativamente, com uma pilha) e
        aplica a *operacao* a cada item visitado
        """
        pilhaAux = PilhaDinamica()
        aux = self._raiz

        while not pilhaAux.vazia() or aux != None:
            if aux == None:
                aux = pilhaAux.topo()
                pilhaAux.desempilha()

                self._processaNo(aux.item, operacao, parametro)

                aux = aux._dir
            else:
                pilhaAux.empilha(aux)
                aux = aux._esq



class AVLRecursiva(ControleMercado):
    def __init__(self):
        """
        Inicializa a estrutura, começando com a árvore vazia
        """
        self._raiz: TipoNo | None = None
        self.item: TipoItem | None = None   # último item removido
        self._numItens: int = 0
        self._opStatus: int = ARVOREVAZIA
        self._cresceu: bool = False   # a subárvore aumentou de altura?
        self._diminiu: bool = False   # a subárvore diminuiu de altura?

        # Variáveis auxiliares usadas pelos relatórios
        self._primeiro: bool = True
        self._acumulado: float = 0.0
        self._contador: int = 0

    # ---------------------------- INSERÇÃO ----------------------------

    def _balanceiaEsqIns(self, raiz: TipoNo) -> TipoNo:
        """
        Rebalanceia *raiz* após a inserção ter aumentado a subárvore
        esquerda. Retorna a nova raiz da subárvore
        """
        if raiz._bal == 0:
            raiz._bal -= 1
        elif raiz._bal == 1:
            raiz._bal = 0
            self._cresceu = False
        elif raiz._bal == -1:
            p1 = raiz._esq

            if p1._bal == 1:
                # Rotação dupla esquerda-direita
                p2 = p1._dir

                raiz._esq = p2._dir
                p1._dir = p2._esq

                p2._dir = raiz
                p2._esq = p1

                if p2._bal == 1:
                    raiz._bal = 0
                    p1._bal = -1
                elif p2._bal == -1:
                    raiz._bal = 1
                    p1._bal = 0
                else:
                    raiz._bal = 0
                    p1._bal = 0
                p2._bal = 0
                raiz = p2
            else:
                # Rotação simples à direita
                raiz._esq = p1._dir
                p1._dir = raiz

                raiz._bal = 0
                p1._bal = 0

                raiz = p1
            self._cresceu = False

        return raiz

    def _balanceiaDirIns(self, raiz: TipoNo) -> TipoNo:
        """
        Rebalanceia *raiz* após a inserção ter aumentado a subárvore
        direita. Retorna a nova raiz da subárvore
        """
        if raiz._bal == 0:
            raiz._bal += 1
        elif raiz._bal == -1:
            raiz._bal = 0
            self._cresceu = False
        elif raiz._bal == 1:
            p1 = raiz._dir

            if p1._bal == -1:
                # Rotação dupla direita-esquerda
                p2 = p1._esq

                raiz._dir = p2._esq
                p1._esq = p2._dir

                p2._esq = raiz
                p2._dir = p1

                if p2._bal == 1:
                    raiz._bal = -1
                    p1._bal = 0
                elif p2._bal == -1:
                    raiz._bal = 0
                    p1._bal = 1
                else:
                    raiz._bal = 0
                    p1._bal = 0
                p2._bal = 0
                raiz = p2
            else:
                # Rotação simples à esquerda
                raiz._dir = p1._esq
                p1._esq = raiz

                raiz._bal = 0
                p1._bal = 0

                raiz = p1
            self._cresceu = False

        return raiz

    def _insereAVL2(self, raiz: TipoNo | None, item: TipoItem, chave: str) -> TipoNo:
        """
        Insere recursivamente o item na subárvore *raiz* e rebalanceia
        no caminho de volta. *chave* é o nome do item em minúsculas
        """
        if raiz == None:
            raiz = TipoNo(item=deepcopy(item))
            self._numItens += 1
            self._opStatus = ITEMINSERIDO
            self._cresceu = True
            return raiz

        if chave > raiz.item.nome.lower():
            raiz._dir = self._insereAVL2(raiz._dir, item, chave)
            if self._cresceu:
                raiz = self._balanceiaDirIns(raiz)
        elif chave < raiz.item.nome.lower():
            raiz._esq = self._insereAVL2(raiz._esq, item, chave)
            if self._cresceu:
                raiz = self._balanceiaEsqIns(raiz)
        else:
            self._opStatus = ITEMEXISTENTE

        return raiz

    def insereAVL(self, item: TipoItem) -> bool:
        """
        Insere um item na árvore, ordenado pelo nome (sem diferenciar
        maiúsculas de minúsculas). Retorna False se o nome já existir
        """
        if self.cheia():
            self._opStatus = ARVORECHEIA
            return False

        self._opStatus = ITEMEXISTENTE
        self._cresceu = False
        self._raiz = self._insereAVL2(self._raiz, item, item.nome.lower())
        return self._opStatus == ITEMINSERIDO

    def insere(self, item: TipoItem) -> bool:
        """
        Nome comum de inserção (usado pelo menu): chama insereAVL
        """
        return self.insereAVL(item)

    # ----------------------------- REMOÇÃO ----------------------------

    def _balanceiaDirRem(self, raiz: TipoNo) -> TipoNo:
        """
        Rebalanceia *raiz* após a remoção ter diminuído a subárvore
        esquerda (a direita fica mais pesada). Retorna a nova raiz
        """
        if raiz._bal == 0:
            raiz._bal += 1
            self._diminiu = False
        elif raiz._bal == -1:
            raiz._bal = 0
        elif raiz._bal == 1:
            p1 = raiz._dir

            if p1._bal == -1:
                # Rotação dupla direita-esquerda
                p2 = p1._esq

                raiz._dir = p2._esq
                p1._esq = p2._dir

                p2._esq = raiz
                p2._dir = p1

                if p2._bal == 1:
                    raiz._bal = -1
                    p1._bal = 0
                elif p2._bal == -1:
                    raiz._bal = 0
                    p1._bal = 1
                else:
                    raiz._bal = 0
                    p1._bal = 0
                p2._bal = 0
                raiz = p2
            else:
                # Rotação simples à esquerda
                raiz._dir = p1._esq
                p1._esq = raiz

                if p1._bal == 0:
                    raiz._bal = 1
                    p1._bal = -1
                    self._diminiu = False
                else:
                    raiz._bal = 0
                    p1._bal = 0
                raiz = p1
        return raiz

    def _balanceiaEsqRem(self, raiz: TipoNo) -> TipoNo:
        """
        Rebalanceia *raiz* após a remoção ter diminuído a subárvore
        direita (a esquerda fica mais pesada). Retorna a nova raiz
        """
        if raiz._bal == 0:
            raiz._bal -= 1
            self._diminiu = False
        elif raiz._bal == 1:
            raiz._bal = 0
        elif raiz._bal == -1:
            p1 = raiz._esq

            if p1._bal == 1:
                # Rotação dupla esquerda-direita
                p2 = p1._dir

                raiz._esq = p2._dir
                p1._dir = p2._esq

                p2._dir = raiz
                p2._esq = p1

                if p2._bal == 1:
                    raiz._bal = 0
                    p1._bal = -1
                elif p2._bal == -1:
                    raiz._bal = 1
                    p1._bal = 0
                else:
                    raiz._bal = 0
                    p1._bal = 0
                p2._bal = 0
                raiz = p2
            else:
                # Rotação simples à direita
                raiz._esq = p1._dir
                p1._dir = raiz

                if p1._bal == 0:
                    raiz._bal = -1
                    p1._bal = 1
                    self._diminiu = False
                else:
                    raiz._bal = 0
                    p1._bal = 0
                raiz = p1
        return raiz

    def _maiorDosMenores(self, raiz: TipoNo) -> TipoNo | None:
        """
        Remove o maior nó da subárvore *raiz*, guardando uma cópia do
        item em self.item, e rebalanceia no caminho de volta
        """
        if raiz._dir != None:
            raiz._dir = self._maiorDosMenores(raiz._dir)
            if self._diminiu:
                raiz = self._balanceiaEsqRem(raiz)
        else:
            self.item = deepcopy(raiz.item)
            raiz = raiz._esq
            self._diminiu = True
        return raiz

    def _menorDosMaiores(self, raiz: TipoNo) -> TipoNo | None:
        """
        Remove o menor nó da subárvore *raiz*, guardando uma cópia do
        item em self.item, e rebalanceia no caminho de volta
        """
        if raiz._esq != None:
            raiz._esq = self._menorDosMaiores(raiz._esq)
            if self._diminiu:
                raiz = self._balanceiaDirRem(raiz)
        else:
            self.item = deepcopy(raiz.item)
            raiz = raiz._dir
            self._diminiu = True
        return raiz

    def _removeAVL2(self, raiz: TipoNo | None, chave: str) -> TipoNo | None:
        """
        Remove recursivamente o item de chave *chave* (nome em minúsculas)
        da subárvore *raiz* e rebalanceia no caminho de volta
        """
        if raiz == None:
            self._opStatus = ITEMINEXISTENTE
            return raiz

        if chave > raiz.item.nome.lower():
            raiz._dir = self._removeAVL2(raiz._dir, chave)
            if self._diminiu:
                raiz = self._balanceiaEsqRem(raiz)
        elif chave < raiz.item.nome.lower():
            raiz._esq = self._removeAVL2(raiz._esq, chave)
            if self._diminiu:
                raiz = self._balanceiaDirRem(raiz)
        else:
            itemAux = deepcopy(raiz.item)

            if raiz._dir == None:
                raiz = raiz._esq
                self._diminiu = True
            elif raiz._esq == None:
                raiz = raiz._dir
                self._diminiu = True
            else:
                # Dois filhos: usa o maior dos menores ou o menor dos
                # maiores, conforme o lado mais alto
                if raiz._bal == -1:
                    raiz._esq = self._maiorDosMenores(raiz._esq)

                    raiz.item = self.item

                    if self._diminiu:
                        raiz = self._balanceiaDirRem(raiz)
                else:
                    raiz._dir = self._menorDosMaiores(raiz._dir)

                    raiz.item = self.item

                    if self._diminiu:
                        raiz = self._balanceiaEsqRem(raiz)
            self.item = itemAux
            self._numItens -= 1
            self._opStatus = ITEMREMOVIDO

        return raiz

    def removeAVL(self, nome: str) -> bool:
        """
        Remove o item associado a *nome* da árvore.
        O item removido fica guardado em self.item
        """
        if self.vazia():
            self._opStatus = ARVOREVAZIA
            self.item = None
            return False

        self._diminiu = False
        self._opStatus = ITEMINEXISTENTE
        self._raiz = self._removeAVL2(self._raiz, nome.lower())

        if self._opStatus != ITEMREMOVIDO:
            self.item = None

        return self._opStatus == ITEMREMOVIDO

    def remover(self, nome: str) -> bool:
        """
        Nome comum de remoção (usado pelo menu): chama removeAVL
        """
        return self.removeAVL(nome)

    # ------------------------ BUSCA E PERCURSO ------------------------

    def _buscaNo2(self, raiz: TipoNo | None, chave: str) -> TipoNo | None:
        """
        Busca recursivamente o nó de chave *chave* (nome em minúsculas)
        na subárvore *raiz*. Retorna None se não existir
        """
        if raiz == None:
            return None

        if chave > raiz.item.nome.lower():
            return self._buscaNo2(raiz._dir, chave)
        elif chave < raiz.item.nome.lower():
            return self._buscaNo2(raiz._esq, chave)

        return raiz

    def _buscaNo(self, nome: str) -> TipoNo | None:
        """
        Retorna o nó que contém o item de nome *nome* (ou None se
        não existir). Usado pelas operações que alteram o item no lugar
        """
        return self._buscaNo2(self._raiz, nome.lower())

    def _percorreEmOrdem2(self, raiz: TipoNo | None, operacao: int, parametro: float) -> None:
        """
        Percorre recursivamente a subárvore *raiz* em ordem, aplicando
        a *operacao* a cada item visitado
        """
        if raiz != None:
            self._percorreEmOrdem2(raiz._esq, operacao, parametro)
            self._processaNo(raiz.item, operacao, parametro)
            self._percorreEmOrdem2(raiz._dir, operacao, parametro)

    def _percorreEmOrdem(self, operacao: int, parametro: float) -> None:
        """
        Percorre a árvore toda em ordem, aplicando a *operacao*
        a cada item
        """
        self._percorreEmOrdem2(self._raiz, operacao, parametro)


def mostrarTipo(tipo: int) -> str:
    """ Recebe o tipo do produto por meio de um inteiro e retorna a string associada a ele """
    if tipo == ACOUGUE:
        return "Açougue"
    elif tipo == PADARIA:
        return "Padaria"
    elif tipo == FRIOSELATICINIOS:
        return "Frios e Laticínios"
    elif tipo == HIGIENECORPORAL:
        return "Higiene e Corporal"
    elif tipo == LIMPEZA:
        return "Limpeza"
    elif tipo == HORTIFRUTI:
        return "Hortifruti"
    elif tipo == GRAOSFARINACEOSECAFE:
        return "Grãos, Farináceos e Café"
    elif tipo == BEBIDAS:
        return "Bebidas"
    elif tipo == UTENSILIOS:
        return "Utensílios"
    elif tipo == DIVERSOS:
        return "Diversos"
    else:
        return "Tipo inválido"

def mostrarTipos() -> None:
    """ Mostra todos os tipos """
    print("Tipos de produtos:")
    print(f"{ACOUGUE} - Açougue")
    print(f"{PADARIA} - Padaria")
    print(f"{FRIOSELATICINIOS} - Frios e Laticínios")
    print(f"{HIGIENECORPORAL} - Higiene e Corporal")
    print(f"{LIMPEZA} - Limpeza")
    print(f"{HORTIFRUTI} - Hortifruti")
    print(f"{GRAOSFARINACEOSECAFE} - Grãos, Farináceos e Café")
    print(f"{BEBIDAS} - Bebidas")
    print(f"{UTENSILIOS} - Utensílios")
    print(f"{DIVERSOS} - Diversos")

def cadastrarProduto(arvore: ControleMercado) -> None:
    """ Cadastra um produto no sistema """
    print("\n=== CADASTRAR PRODUTO ===")
    nome = input("Digite o nome do produto: ")
    if not nome:
        print("Nome inválido. Produto não cadastrado.")
        return
    mostrarTipos()
    tipo = int(input("Digite o tipo do produto (1-10): "))
    if tipo < 1 or tipo > 10:
        print("Tipo inválido. Produto não cadastrado.")
        return
    quantidade_estoque = int(input("Digite a quantidade em estoque: "))
    if quantidade_estoque < 0:
        print("Quantidade inválida. Produto não cadastrado.")
        return
    valor_custo = float(input("Digite o valor de custo: "))
    if valor_custo < 0:
        print("Valor de custo inválido. Produto não cadastrado.")
        return
    valor_venda = float(input("Digite o valor de venda: "))
    if valor_venda < 0:
        print("Valor de venda inválido. Produto não cadastrado.")
        return

    item = TipoItem(
        nome=nome,
        tipo=tipo,
        quantidade_estoque=quantidade_estoque,
        quantidade_vendida=0,
        valor_custo=valor_custo,
        valor_venda=valor_venda,
    )

    if arvore.insere(item):
        print(f"Produto '{nome}' cadastrado com sucesso!")
    else:
        print(f"Produto '{nome}' já existe no sistema.")


def removerProduto(arvore: ControleMercado) -> None:
    """ Remove um produto do sistema """
    print("\n=== REMOVER PRODUTO ===")
    nome = input("Digite o nome do produto a ser removido: ")

    if arvore.remover(nome):
        print(f"Produto '{nome}' removido com sucesso!")
    else:
        print(f"Produto '{nome}' não encontrado no sistema.")

def consultarProduto(arvore: ControleMercado) -> None:
    """ Consulta um produto no sistema """
    print("\n=== CONSULTAR PRODUTO ===")
    nome = input("Digite o nome do produto a ser consultado: ")

    item = arvore.consulta(nome)

    if item != None:

        print(f"Nome: {item.nome}")
        print(f"Tipo: {mostrarTipo(item.tipo)}")
        print(f"Quantidade em estoque: {item.quantidade_estoque}")
        print(f"Quantidade vendida: {item.quantidade_vendida}")
        print(f"Valor de custo: {item.valor_custo}")
        print(f"Valor de venda: {item.valor_venda:.2f}")
    else:
        print(f"Produto '{nome}' não encontrado no sistema.")

def atualizarProduto(arvore: ControleMercado) -> None:
    """ Atualiza um produto no sistema """
    print("\n=== ATUALIZAR PRODUTO ===")
    nome = input("Digite o nome do produto a ser atualizado: ")

    item = arvore.consulta(nome)

    if item != None:
        print(f"Nome: {item.nome}")
        print(f"Tipo: {mostrarTipo(item.tipo)}")
        print(f"Quantidade em estoque: {item.quantidade_estoque}")
        print(f"Valor de custo: {item.valor_custo}")
        print(f"Valor de venda: {item.valor_venda:.2f}")

        mostrarTipos()
        tipo = int(input("Digite o novo tipo do produto (1-10): "))
        if tipo < 1 or tipo > 10:
            print("Tipo inválido. Produto não atualizado.")
            return
        quantidade_estoque = int(input("Digite a nova quantidade em estoque: "))
        if quantidade_estoque < 0:
            print("Quantidade inválida. Produto não atualizado.")
            return
        valor_custo = float(input("Digite o novo valor de custo: "))
        if valor_custo < 0:
            print("Valor de custo inválido. Produto não atualizado.")
            return
        valor_venda = float(input("Digite o novo valor de venda: "))
        if valor_venda < 0:
            print("Valor de venda inválido. Produto não atualizado.")
            return

        itemAtualizado = TipoItem(
            nome=nome,
            tipo=tipo,
            quantidade_estoque=quantidade_estoque,
            quantidade_vendida=item.quantidade_vendida,
            valor_custo=valor_custo,
            valor_venda=valor_venda,
        )

        if arvore.atualiza(itemAtualizado):
            print(f"Produto '{nome}' atualizado com sucesso!")
        else:
            print(f"Erro ao atualizar o produto '{nome}'.")
    else:
        print(f"Produto '{nome}' não encontrado no sistema.")

def listarProdutos(arvore: ControleMercado) -> None:
    """ Imprime os produtos do sistema """
    print("\n=== LISTAR PRODUTOS ===")
    arvore.mostra()

def registraVenda(arvore: ControleMercado) -> None:
    """ Registra vendas de produtos """
    print("\n=== REGISTRAR VENDA DE PRODUTO ===")
    nome = input("Digite o nome do produto a ser vendido: ")

    item = arvore.consulta(nome)

    if item != None:
        print(f"Nome: {item.nome}")
        print(f"Tipo: {mostrarTipo(item.tipo)}")
        print(f"Quantidade em estoque: {item.quantidade_estoque}")
        print(f"Quantidade vendida: {item.quantidade_vendida}")
        print(f"Valor de custo: {item.valor_custo}")
        print(f"Valor de venda: {item.valor_venda:.2f}")

        quantidade = int(input("Digite a quantidade vendida: "))
        if quantidade <= 0:
            print("Quantidade inválida. Venda não registrada.")
            return

        if arvore.registraVenda(nome, quantidade):
            print(f"Venda de {quantidade} unidade(s) do produto '{nome}' registrada com sucesso!")
        else:
            print(f"Erro ao registrar a venda do produto '{nome}'. Verifique o estoque disponível.")
    else:
        print(f"Produto '{nome}' não encontrado no sistema.")

def escolheArvore() -> ControleMercado:
    """ Pergunta qual estrutura usar e retorna a árvore vazia escolhida """
    while True:
        print(
"""
===== ESTRUTURA DE DADOS DO MERCADO =====
1 - Árvore Binária de Busca Iterativa (ABB)
2 - Árvore AVL Recursiva
=========================================
""")
        opcao = input("Escolha a estrutura: ")

        if opcao == "1":
            print("Usando ABB Iterativa.")
            return ArvoreBinariaDeBuscaIterativa()
        elif opcao == "2":
            print("Usando AVL Recursiva.")
            return AVLRecursiva()
        else:
            print("Opção inválida. Tente novamente.")

def main():
    """ Função principal para manipular a árvore de controle do mercado """
    arvore = escolheArvore()

    while True:
        print(
"""
========== CONTROLE DE SUPERMERCADO ==========
1 - Cadastrar produto
2 - Remover produto
3 - Consultar produto
4 - Listar todos os produtos
5 - Atualizar produto
6 - Relatório completo de estoque
7 - Relatório de estoque por tipo
8 - Relatório de produtos esgotados
9 - Relatório de produtos com estoque baixo
10 - Relatório de quantidade vendida
11 - Relatório de valor total bruto
12 - Relatório de valor total líquido
13 - Reajuste percentual dos preços de venda
14 - Registrar venda de produto
15 - Reiniciar vendas
0 - Sair
==============================================
""")

        opcao = int(input("Escolha uma opção: "))

        if opcao == 1:
            cadastrarProduto(arvore)
        elif opcao == 2:
            removerProduto(arvore)
        elif opcao == 3:
            consultarProduto(arvore)
        elif opcao == 4:
            listarProdutos(arvore)
        elif opcao == 5:
            atualizarProduto(arvore)
        elif opcao == 6:
            print("\n=== RELATÓRIO COMPLETO DE ESTOQUE ===")
            arvore.relatorioEstoqueTotal()
        elif opcao == 7:
            print("\n=== RELATÓRIO DE ESTOQUE POR TIPO ===")
            mostrarTipos()
            tipo = int(input("Digite o tipo do produto (1-10): "))
            if tipo < 1 or tipo > 10:
                print("Tipo inválido.")
            else:
                arvore.relatorioEstoqueTipo(tipo)
        elif opcao == 8:
            print("\n=== RELATÓRIO DE PRODUTOS ESGOTADOS ===")
            arvore.relatorioProdutosEsgotados()
        elif opcao == 9:
            print("\n=== RELATÓRIO DE PRODUTOS COM ESTOQUE BAIXO ===")
            limite = int(input("Digite o limite de estoque: "))
            arvore.relatorioProdutosEstoqueBaixo(limite)
        elif opcao == 10:
            print("\n=== RELATÓRIO DE QUANTIDADE VENDIDA ===")
            arvore.relatorioQuantidadeVendida()
        elif opcao == 11:
            print("\n=== RELATÓRIO DE VALOR TOTAL BRUTO ===")
            arvore.relatorioTotalBruto()
        elif opcao == 12:
            print("\n=== RELATÓRIO DE VALOR TOTAL LÍQUIDO ===")
            arvore.relatorioTotalLiquido()
        elif opcao == 13:
            print("\n=== REAJUSTE PERCENTUAL DOS PREÇOS DE VENDA ===")
            percentual = float(input("Digite o percentual de reajuste: "))
            if percentual < -100:
                print("Percentual inválido.")
            else:
                arvore.reajustePercentual(percentual)
                print("Valores reajustados.")
        elif opcao == 14:
            registraVenda(arvore)
        elif opcao == 15:
            print("\n=== REINICIAR VENDAS ===")
            arvore.reiniciaVendas()
            print("Vendas reiniciadas.")
        elif opcao == 0:
            print("Saindo do programa...")
            break
        else:
            print("Opção inválida. Tente novamente.")

if __name__ == "__main__":
    main()