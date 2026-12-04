# Henrique Tutomu Sagawa - RA152725
# Testes do controle de supermercado (mercado_arvores.py).
#
# Como rodar (com os dois arquivos na mesma pasta):
#     python teste_mercado.py
#
# O que é testado:
#   1. Tipos, constantes e a PilhaDinamica
#   2. Cada operação das árvores (ABB Iterativa e AVL Recursiva), em todos os
#      casos: árvore vazia, item inexistente, folha, um filho, dois filhos...
#   3. Todas as ordens de inserção e remoção de 5 chaves (120 x 120 sequências)
#      e todas as ordens de inserção de 6 chaves com remoção de cada chave
#   4. Rotações da AVL (inserção e remoção) e balanceamento em grande escala
#   5. Testes aleatórios comparados com um modelo simples (lista)
#   6. Relatórios, reajuste, vendas e listagem
#   7. Funções de interface (com entradas simuladas) e o menu principal
#
# Ao final é mostrado o resumo; o código de saída é 0 se tudo passou.

import builtins
import io
import math
import random
import sys
from contextlib import redirect_stdout

import trabalho2 as m

sys.setrecursionlimit(20000)

total = 0
falhas = 0
mensagens_falha = []


# ----------------------------------------------------------------------
# Ferramentas de teste
# ----------------------------------------------------------------------

def verifica(condicao: bool, descricao: str) -> None:
    """ Registra um teste. Se a condição for falsa, guarda a falha """
    global total, falhas
    total += 1
    if not condicao:
        falhas += 1
        mensagens_falha.append(descricao)
        print("  FALHOU: " + descricao)


def aprox(a: float, b: float) -> bool:
    """ Compara dois números reais com tolerância """
    return abs(a - b) < 1e-9


def secao(titulo: str) -> int:
    """ Imprime o título de uma seção e retorna o total atual de testes """
    print("\n== " + titulo)
    return total


def fim_secao(inicio: int) -> None:
    """ Imprime quantos testes a seção executou """
    print("   " + str(total - inicio) + " testes")


def novo(nome: str, tipo: int = 1, estoque: int = 10, custo: float = 2.0, venda: float = 5.0) -> m.TipoItem:
    """ Cria um item de mercado para os testes """
    return m.TipoItem(nome=nome, tipo=tipo, quantidade_estoque=estoque,
                      valor_custo=custo, valor_venda=venda)


def cria_arvore(nome: str):
    """ Cria uma árvore vazia: 'ABB' ou 'AVL' """
    if nome == "ABB":
        return m.ArvoreBinariaDeBuscaIterativa()
    return m.AVLRecursiva()


def monta(nome_arvore: str, chaves: list):
    """ Cria a árvore e insere os itens (com os nomes de 'chaves') em ordem """
    arv = cria_arvore(nome_arvore)
    for k in chaves:
        arv.insere(novo(k))
    return arv


def executa(funcao) -> str:
    """ Executa a função e devolve tudo o que ela imprimiu """
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        funcao()
    return buffer.getvalue()


# --- entradas simuladas (substitui o input) ---
entradas = []
posicao = [0]
input_original = builtins.input


def input_falso(prompt: str = "") -> str:
    """ Devolve a próxima entrada simulada (e falha se acabarem) """
    if posicao[0] >= len(entradas):
        raise AssertionError("o programa pediu mais entradas do que o teste forneceu")
    valor = entradas[posicao[0]]
    posicao[0] += 1
    return valor


def com_entradas(lista: list, funcao) -> str:
    """ Executa a função usando 'lista' como entradas; devolve a saída """
    global entradas
    entradas = lista
    posicao[0] = 0
    builtins.input = input_falso
    try:
        saida = executa(funcao)
    finally:
        builtins.input = input_original
    return saida


def entradas_consumidas() -> bool:
    """ Verifica se o último teste usou todas as entradas simuladas """
    return posicao[0] == len(entradas)


# --- verificação da estrutura de uma árvore ---

def percorre(no, eh_avl: bool, chaves: list, problemas: list) -> int:
    """
    Percorre a subárvore em ordem, guardando as chaves (minúsculas) e
    os problemas encontrados. Retorna a altura da subárvore
    """
    if no == None:
        return 0

    altura_esq = percorre(no._esq, eh_avl, chaves, problemas)
    chaves.append(no.item.nome.lower())
    altura_dir = percorre(no._dir, eh_avl, chaves, problemas)

    if eh_avl:
        if no._bal != altura_dir - altura_esq:
            problemas.append("fator de balanceamento errado em " + no.item.nome)
        if abs(altura_dir - altura_esq) > 1:
            problemas.append("árvore desbalanceada em " + no.item.nome)

    if altura_esq > altura_dir:
        return altura_esq + 1
    return altura_dir + 1


def altura(arv) -> int:
    """ Altura da árvore (0 se vazia) """
    chaves = []
    problemas = []
    return percorre(arv._raiz, False, chaves, problemas)


def estrutura_ok(arv, eh_avl: bool, esperado: list) -> bool:
    """
    Confere se a árvore é uma ABB válida (ordem estrita), se tem
    exatamente as chaves de 'esperado' e se totalItens() está correto.
    Na AVL confere também o balanceamento
    """
    chaves = []
    problemas = []
    percorre(arv._raiz, eh_avl, chaves, problemas)

    if len(problemas) > 0:
        return False
    if chaves != sorted(esperado):
        return False
    if arv.totalItens() != len(esperado):
        return False
    if arv.vazia() != (len(esperado) == 0):
        return False

    i = 0
    while i < len(chaves) - 1:
        if not chaves[i] < chaves[i + 1]:
            return False
        i += 1
    return True


def permutacoes(lista: list) -> list:
    """ Gera todas as permutações da lista (lista de listas) """
    if len(lista) <= 1:
        return [lista[:]]

    resultado = []
    for i in range(len(lista)):
        resto = lista[:i] + lista[i + 1:]
        for p in permutacoes(resto):
            resultado.append([lista[i]] + p)
    return resultado


def nomes_em_ordem(arv) -> list:
    """ Nomes dos itens da árvore em ordem (usando a listagem pública) """
    chaves = []
    problemas = []
    percorre(arv._raiz, False, chaves, problemas)
    return chaves


NOMES_ARVORES = ["ABB", "AVL"]


# ----------------------------------------------------------------------
# 1. Tipos, constantes e pilha
# ----------------------------------------------------------------------

def teste_tipos_e_constantes() -> None:
    ini = secao("Tipos, constantes e PilhaDinamica")

    # TipoItem
    item = m.TipoItem()
    verifica(item.nome == "" and item.tipo == 0, "TipoItem: nome e tipo padrão")
    verifica(item.quantidade_estoque == 0 and item.quantidade_vendida == 0, "TipoItem: quantidades padrão")
    verifica(item.valor_custo == 0.0 and item.valor_venda == 0.0, "TipoItem: valores padrão")
    verifica(item.total_bruto == 0.0 and item.total_liquido == 0.0, "TipoItem: totais padrão")
    item2 = m.TipoItem("x", 3, 4, 5, 1.5, 2.5, 6.0, 7.0)
    verifica(item2.nome == "x" and item2.tipo == 3 and item2.quantidade_estoque == 4, "TipoItem: criação posicional")
    verifica(item2.quantidade_vendida == 5 and item2.valor_custo == 1.5 and item2.valor_venda == 2.5, "TipoItem: criação posicional 2")
    verifica(item2.total_bruto == 6.0 and item2.total_liquido == 7.0, "TipoItem: criação posicional 3")

    # TipoNo
    no = m.TipoNo()
    verifica(no.item == None and no._esq == None and no._dir == None and no._bal == 0, "TipoNo: valores padrão")

    # constantes de tipo
    verifica(m.ACOUGUE == 1 and m.PADARIA == 2 and m.FRIOSELATICINIOS == 3, "constantes de tipo 1-3")
    verifica(m.HIGIENECORPORAL == 4 and m.LIMPEZA == 5 and m.HORTIFRUTI == 6, "constantes de tipo 4-6")
    verifica(m.GRAOSFARINACEOSECAFE == 7 and m.BEBIDAS == 8 and m.UTENSILIOS == 9 and m.DIVERSOS == 10, "constantes de tipo 7-10")

    # constantes de status (todas diferentes)
    status = [m.ARVOREVAZIA, m.ARVORECHEIA, m.ITEMEXISTENTE, m.ITEMINEXISTENTE,
              m.ITEMINSERIDO, m.ITEMREMOVIDO, m.ITEMATUALIZADO]
    verifica(len(status) == len(set(status)), "constantes de status são todas diferentes")

    # PilhaDinamica
    p = m.PilhaDinamica()
    verifica(p.vazia(), "pilha nova está vazia")
    verifica(p.topo() == None, "topo de pilha vazia é None")
    p.desempilha()
    verifica(p.vazia(), "desempilhar pilha vazia não dá erro")
    p.empilha(1)
    verifica(not p.vazia() and p.topo() == 1, "empilha 1")
    p.empilha(2)
    p.empilha(3)
    verifica(p.topo() == 3, "topo é o último empilhado")
    p.desempilha()
    verifica(p.topo() == 2, "desempilha remove o topo (LIFO)")
    p.desempilha()
    verifica(p.topo() == 1, "desempilha de novo")
    p.desempilha()
    verifica(p.vazia() and p.topo() == None, "pilha volta a ficar vazia")
    p.empilha("a")
    verifica(p.topo() == "a", "pilha funciona após esvaziar")
    # a pilha guarda qualquer coisa (inclusive nós)
    p.empilha(m.TipoNo())
    verifica(isinstance(p.topo(), m.TipoNo), "pilha guarda nós")

    # mostrarTipo e mostrarTipos
    esperado = ["Açougue", "Padaria", "Frios e Laticínios", "Higiene e Corporal", "Limpeza",
                "Hortifruti", "Grãos, Farináceos e Café", "Bebidas", "Utensílios", "Diversos"]
    for i in range(10):
        verifica(m.mostrarTipo(i + 1) == esperado[i], "mostrarTipo(" + str(i + 1) + ")")
    for invalido in [0, 11, -1, 100, -100]:
        verifica(m.mostrarTipo(invalido) == "Tipo inválido", "mostrarTipo(" + str(invalido) + ") é inválido")
    saida = executa(lambda: m.mostrarTipos())
    linhas = saida.split("\n")
    verifica(linhas[0] == "Tipos de produtos:", "mostrarTipos: título")
    for i in range(10):
        verifica(linhas[i + 1] == str(i + 1) + " - " + esperado[i], "mostrarTipos: linha " + str(i + 1))
    verifica(len(linhas) == 12 and linhas[11] == "", "mostrarTipos: 11 linhas")

    fim_secao(ini)


# ----------------------------------------------------------------------
# 2. Operações básicas das árvores
# ----------------------------------------------------------------------

def teste_arvore_nova(nome: str) -> None:
    ini = secao(nome + ": árvore nova")
    arv = cria_arvore(nome)
    verifica(arv.vazia(), nome + ": nova está vazia")
    verifica(not arv.cheia(), nome + ": nunca está cheia")
    verifica(arv.totalItens() == 0, nome + ": nova tem 0 itens")
    verifica(arv.opStatus() == m.ARVOREVAZIA, nome + ": status inicial ARVOREVAZIA")
    verifica(arv.item == None, nome + ": item removido inicial é None")
    verifica(arv._raiz == None, nome + ": raiz inicial é None")
    fim_secao(ini)


def teste_insercao(nome: str) -> None:
    ini = secao(nome + ": inserção")
    eh_avl = nome == "AVL"

    # primeiro item
    arv = cria_arvore(nome)
    verifica(arv.insere(novo("m")) == True, nome + ": insere na árvore vazia retorna True")
    verifica(arv.opStatus() == m.ITEMINSERIDO, nome + ": status ITEMINSERIDO")
    verifica(arv.totalItens() == 1 and not arv.vazia(), nome + ": 1 item após inserir")
    verifica(arv._raiz.item.nome == "m", nome + ": raiz é o primeiro item")

    # filhos esquerdo e direito
    verifica(arv.insere(novo("c")) == True, nome + ": insere menor")
    verifica(arv.insere(novo("t")) == True, nome + ": insere maior")
    verifica(estrutura_ok(arv, eh_avl, ["m", "c", "t"]), nome + ": estrutura com 3 itens")
    verifica(arv._raiz._esq.item.nome == "c" and arv._raiz._dir.item.nome == "t", nome + ": c à esquerda e t à direita")

    # repetido (mesmo nome)
    verifica(arv.insere(novo("m")) == False, nome + ": nome repetido retorna False")
    verifica(arv.opStatus() == m.ITEMEXISTENTE, nome + ": status ITEMEXISTENTE")
    verifica(arv.totalItens() == 3, nome + ": repetido não aumenta a contagem")

    # repetido com maiúsculas/minúsculas diferentes
    verifica(arv.insere(novo("M")) == False, nome + ": 'M' é igual a 'm'")
    verifica(arv.insere(novo("C")) == False, nome + ": 'C' é igual a 'c'")
    verifica(arv.insere(novo("T")) == False, nome + ": 'T' é igual a 't'")
    verifica(arv.totalItens() == 3, nome + ": contagem continua 3")

    # repetido não altera o item original
    arv2 = cria_arvore(nome)
    arv2.insere(novo("a", estoque=7))
    arv2.insere(novo("a", estoque=99))
    verifica(arv2.consulta("a").quantidade_estoque == 7, nome + ": repetido não sobrescreve")

    # o nome guardado mantém as maiúsculas originais
    arv3 = cria_arvore(nome)
    arv3.insere(novo("Arroz Integral"))
    verifica(arv3.consulta("arroz integral").nome == "Arroz Integral", nome + ": guarda o nome como foi digitado")

    # a árvore guarda uma cópia do item
    original = novo("copia", estoque=5)
    arv4 = cria_arvore(nome)
    arv4.insere(original)
    original.quantidade_estoque = 999
    original.nome = "outro"
    verifica(arv4.consulta("copia").quantidade_estoque == 5, nome + ": insere guarda cópia (estoque)")
    verifica(arv4.consulta("outro") == None, nome + ": insere guarda cópia (nome)")
    for lado in ["menor", "maior"]:
        base = cria_arvore(nome)
        base.insere(novo("m"))
        if lado == "menor":
            outro = novo("c", estoque=5)
        else:
            outro = novo("t", estoque=5)
        base.insere(outro)
        outro.quantidade_estoque = 999
        verifica(base.consulta(outro.nome).quantidade_estoque == 5, nome + ": insere guarda cópia fora da raiz (" + lado + ")")

    # ordem alfabética sem diferenciar maiúsculas
    arv5 = monta(nome, ["Banana", "abacate", "Cebola", "ABACAXI", "damasco"])
    verifica(nomes_em_ordem(arv5) == ["abacate", "abacaxi", "banana", "cebola", "damasco"], nome + ": ordem ignora maiúsculas")

    # nomes com espaços, acentos, números e símbolos
    arv6 = monta(nome, ["pão de queijo", "água", "açúcar", "7up", "café-1"])
    verifica(estrutura_ok(arv6, eh_avl, ["pão de queijo", "água", "açúcar", "7up", "café-1"]), nome + ": nomes especiais")
    verifica(arv6.consulta("PÃO DE QUEIJO") != None, nome + ": busca de acentuados ignora maiúsculas")

    # nome vazio e nome prefixo de outro
    arv7 = monta(nome, ["ab", "a", "abc", "b"])
    verifica(estrutura_ok(arv7, eh_avl, ["ab", "a", "abc", "b"]), nome + ": nomes que são prefixo de outros")
    arv8 = cria_arvore(nome)
    verifica(arv8.insere(novo("")) == True, nome + ": nome vazio é aceito pela árvore")
    verifica(arv8.insere(novo("")) == False, nome + ": nome vazio repetido")

    # muitos itens
    arv9 = cria_arvore(nome)
    ok = True
    for i in range(200):
        ok = ok and arv9.insere(novo("item" + str(i * 7 % 200).zfill(4)))
    verifica(ok and arv9.totalItens() == 200, nome + ": 200 inserções distintas")
    verifica(estrutura_ok(arv9, eh_avl, [("item" + str(i).zfill(4)) for i in range(200)]), nome + ": estrutura com 200 itens")
    fim_secao(ini)


def teste_remocao(nome: str) -> None:
    ini = secao(nome + ": remoção")
    eh_avl = nome == "AVL"

    # árvore vazia
    arv = cria_arvore(nome)
    verifica(arv.remover("x") == False, nome + ": remover de vazia retorna False")
    verifica(arv.opStatus() == m.ARVOREVAZIA, nome + ": status ARVOREVAZIA ao remover de vazia")
    verifica(arv.item == None, nome + ": item é None ao remover de vazia")

    # item inexistente
    arv = monta(nome, ["m", "c", "t"])
    arv.remover("m")  # deixa um item removido em arv.item
    verifica(arv.remover("zzz") == False, nome + ": remover inexistente retorna False")
    verifica(arv.opStatus() == m.ITEMINEXISTENTE, nome + ": status ITEMINEXISTENTE")
    verifica(arv.item == None, nome + ": item é None quando não encontra")
    verifica(arv.totalItens() == 2, nome + ": remover inexistente não muda a contagem")
    verifica(estrutura_ok(arv, eh_avl, ["c", "t"]), nome + ": estrutura intacta após falha")

    # único item
    arv = monta(nome, ["a"])
    verifica(arv.remover("a") == True, nome + ": remove o único item")
    verifica(arv.vazia() and arv._raiz == None and arv.totalItens() == 0, nome + ": árvore volta a ficar vazia")
    verifica(arv.opStatus() == m.ITEMREMOVIDO, nome + ": status ITEMREMOVIDO")
    verifica(arv.item.nome == "a", nome + ": item removido fica em .item")
    verifica(arv.insere(novo("b")) and arv.totalItens() == 1, nome + ": pode inserir após esvaziar")

    # remoção ignora maiúsculas/minúsculas e devolve o item completo
    arv = cria_arvore(nome)
    arv.insere(novo("Leite", tipo=3, estoque=8, custo=1.5, venda=4.0))
    verifica(arv.remover("LEITE") == True, nome + ": remover ignora maiúsculas")
    verifica(arv.item.nome == "Leite" and arv.item.tipo == 3 and arv.item.quantidade_estoque == 8, nome + ": .item tem os dados completos")
    verifica(aprox(arv.item.valor_custo, 1.5) and aprox(arv.item.valor_venda, 4.0), nome + ": .item tem os valores")

    # remover duas vezes o mesmo
    arv = monta(nome, ["a", "b", "c"])
    verifica(arv.remover("b") == True and arv.remover("b") == False, nome + ": remover o mesmo item duas vezes")

    # --- os casos de remoção, a partir de uma árvore conhecida ---
    # insere h, d, l, b, f, j, n, a, c, e, g, i, k, m, o (árvore completa de 15)
    base = ["h", "d", "l", "b", "f", "j", "n", "a", "c", "e", "g", "i", "k", "m", "o"]
    todas = sorted(base)

    for k in base:
        arv = monta(nome, base)
        r = arv.remover(k)
        esperado = [x for x in todas if x != k]
        verifica(r and arv.item.nome == k, nome + ": remove '" + k + "' da árvore completa")
        verifica(estrutura_ok(arv, eh_avl, esperado), nome + ": estrutura após remover '" + k + "' da árvore completa")

    # --- casos específicos (ABB e AVL) ---
    # folha esquerda e folha direita
    arv = monta(nome, ["m", "c", "t"])
    arv.remover("c")
    verifica(estrutura_ok(arv, eh_avl, ["m", "t"]), nome + ": remove folha esquerda")
    arv = monta(nome, ["m", "c", "t"])
    arv.remover("t")
    verifica(estrutura_ok(arv, eh_avl, ["c", "m"]), nome + ": remove folha direita")

    # raiz com um filho só (esquerdo e direito)
    arv = monta(nome, ["m", "c"])
    verifica(arv.remover("m") and arv._raiz.item.nome == "c", nome + ": raiz com só filho esquerdo")
    arv = monta(nome, ["m", "t"])
    verifica(arv.remover("m") and arv._raiz.item.nome == "t", nome + ": raiz com só filho direito")

    # nó interno (não raiz) com um filho esquerdo e com um filho direito, em ambos os lados
    arv = monta(nome, ["m", "f", "t", "c"])
    arv.remover("f")
    verifica(estrutura_ok(arv, eh_avl, ["m", "t", "c"]), nome + ": filho esquerdo da raiz com filho esquerdo")
    arv = monta(nome, ["m", "f", "t", "h"])
    arv.remover("f")
    verifica(estrutura_ok(arv, eh_avl, ["m", "t", "h"]), nome + ": filho esquerdo da raiz com filho direito")
    arv = monta(nome, ["m", "f", "t", "w"])
    arv.remover("t")
    verifica(estrutura_ok(arv, eh_avl, ["m", "f", "w"]), nome + ": filho direito da raiz com filho direito")
    arv = monta(nome, ["m", "f", "t", "p"])
    arv.remover("t")
    verifica(estrutura_ok(arv, eh_avl, ["m", "f", "p"]), nome + ": filho direito da raiz com filho esquerdo")

    # nó com dois filhos: raiz e não raiz, esquerdo e direito
    arv = monta(nome, ["m", "f", "t"])
    arv.remover("m")
    verifica(estrutura_ok(arv, eh_avl, ["f", "t"]), nome + ": raiz com dois filhos")
    arv = monta(nome, ["m", "f", "t", "c", "h", "p", "w"])
    arv.remover("f")
    verifica(estrutura_ok(arv, eh_avl, ["m", "t", "c", "h", "p", "w"]), nome + ": filho esquerdo com dois filhos")
    arv = monta(nome, ["m", "f", "t", "c", "h", "p", "w"])
    arv.remover("t")
    verifica(estrutura_ok(arv, eh_avl, ["m", "f", "c", "h", "p", "w"]), nome + ": filho direito com dois filhos")

    # substituto com subárvore própria (o maior da esquerda tem filho esquerdo)
    arv = monta(nome, ["m", "f", "t", "c", "j", "i"])
    arv.remover("m")
    verifica(estrutura_ok(arv, eh_avl, ["f", "t", "c", "j", "i"]), nome + ": substituto com subárvore própria")

    # remover todos, em ordem crescente, decrescente e do meio
    for ordem in ["asc", "desc", "meio"]:
        chaves = [chr(97 + i) for i in range(15)]
        arv = monta(nome, ["h", "d", "l", "b", "f", "j", "n", "a", "c", "e", "g", "i", "k", "m", "o"])
        if ordem == "desc":
            chaves.reverse()
        if ordem == "meio":
            chaves = ["h", "d", "l", "f", "j", "b", "n", "a", "c", "e", "g", "i", "k", "m", "o"]
        ok = True
        restantes = sorted(chaves)
        for k in chaves:
            ok = ok and arv.remover(k)
            restantes.remove(k)
            ok = ok and estrutura_ok(arv, eh_avl, restantes)
        verifica(ok and arv.vazia(), nome + ": remover tudo em ordem '" + ordem + "'")
    fim_secao(ini)


def teste_consulta(nome: str) -> None:
    ini = secao(nome + ": consulta")
    arv = cria_arvore(nome)
    verifica(arv.consulta("a") == None, nome + ": consulta em árvore vazia retorna None")
    verifica(arv.opStatus() == m.ARVOREVAZIA, nome + ": status ARVOREVAZIA na consulta")

    arv = monta(nome, ["m", "c", "t"])
    verifica(arv.consulta("zzz") == None, nome + ": consulta de inexistente retorna None")
    verifica(arv.opStatus() == m.ITEMINEXISTENTE, nome + ": status ITEMINEXISTENTE na consulta")
    verifica(arv.consulta("a") == None and arv.consulta("n") == None, nome + ": inexistentes em vários pontos")

    for k in ["m", "c", "t"]:
        item = arv.consulta(k)
        verifica(item != None and item.nome == k, nome + ": consulta de '" + k + "'")
    verifica(arv.consulta("M").nome == "m", nome + ": consulta ignora maiúsculas")
    verifica(arv.consulta("T").nome == "t", nome + ": consulta ignora maiúsculas (t)")

    # devolve cópia: alterar o resultado não altera a árvore
    item = arv.consulta("m")
    item.quantidade_estoque = 12345
    item.nome = "xxx"
    verifica(arv.consulta("m").quantidade_estoque == 10, nome + ": consulta devolve cópia (estoque)")
    verifica(arv.consulta("m").nome == "m", nome + ": consulta devolve cópia (nome)")
    verifica(arv.consulta("xxx") == None, nome + ": alteração da cópia não cria item")

    # consulta não altera contagem nem estrutura
    verifica(arv.totalItens() == 3, nome + ": consulta não altera a contagem")
    fim_secao(ini)


def teste_atualiza(nome: str) -> None:
    ini = secao(nome + ": atualiza")
    arv = cria_arvore(nome)
    verifica(arv.atualiza(novo("a")) == False, nome + ": atualiza em vazia retorna False")
    verifica(arv.opStatus() == m.ARVOREVAZIA, nome + ": status ARVOREVAZIA ao atualizar vazia")

    arv = monta(nome, ["m", "c", "t"])
    verifica(arv.atualiza(novo("zzz")) == False, nome + ": atualiza inexistente retorna False")
    verifica(arv.opStatus() == m.ITEMINEXISTENTE, nome + ": status ITEMINEXISTENTE ao atualizar")

    # atualiza todos os campos permitidos
    arv = monta(nome, ["m", "c", "t"])
    arv.registraVenda("m", 4)
    atualizado = m.TipoItem(nome="m", tipo=8, quantidade_estoque=77, valor_custo=3.25, valor_venda=9.5)
    verifica(arv.atualiza(atualizado) == True, nome + ": atualiza existente retorna True")
    verifica(arv.opStatus() == m.ITEMATUALIZADO, nome + ": status ITEMATUALIZADO")
    item = arv.consulta("m")
    verifica(item.tipo == 8 and item.quantidade_estoque == 77, nome + ": tipo e estoque atualizados")
    verifica(aprox(item.valor_custo, 3.25) and aprox(item.valor_venda, 9.5), nome + ": custo e venda atualizados")
    # dados de venda não são alterados pela atualização
    verifica(item.quantidade_vendida == 4, nome + ": quantidade vendida preservada")
    verifica(aprox(item.total_bruto, 20.0) and aprox(item.total_liquido, 12.0), nome + ": totais preservados")
    verifica(item.nome == "m", nome + ": nome preservado")

    # atualizar por nome com outra caixa não muda o nome guardado
    arv = cria_arvore(nome)
    arv.insere(novo("Leite"))
    arv.atualiza(m.TipoItem(nome="LEITE", tipo=2, quantidade_estoque=1, valor_custo=1.0, valor_venda=2.0))
    verifica(arv.consulta("leite").nome == "Leite" and arv.consulta("leite").tipo == 2, nome + ": atualiza ignora maiúsculas e mantém o nome")

    # não altera outros itens nem a estrutura
    arv = monta(nome, ["m", "c", "t"])
    arv.atualiza(m.TipoItem(nome="c", tipo=5, quantidade_estoque=0, valor_custo=0.0, valor_venda=0.0))
    verifica(arv.consulta("m").quantidade_estoque == 10 and arv.consulta("t").quantidade_estoque == 10, nome + ": outros itens não mudam")
    verifica(arv.consulta("c").quantidade_estoque == 0, nome + ": estoque pode ir a zero")
    verifica(estrutura_ok(arv, nome == "AVL", ["m", "c", "t"]), nome + ": estrutura intacta após atualizar")

    # a árvore não guarda referência ao objeto passado
    objeto = m.TipoItem(nome="m", tipo=2, quantidade_estoque=3, valor_custo=1.0, valor_venda=2.0)
    arv.atualiza(objeto)
    objeto.quantidade_estoque = 500
    verifica(arv.consulta("m").quantidade_estoque == 3, nome + ": atualiza copia os valores")
    fim_secao(ini)


# ----------------------------------------------------------------------
# 3. Todas as sequências (exaustivo)
# ----------------------------------------------------------------------

def teste_exaustivo(nome: str) -> None:
    ini = secao(nome + ": todas as ordens de inserção x remoção de 5 chaves (14400 sequências)")
    eh_avl = nome == "AVL"
    chaves = ["a", "b", "c", "d", "e"]
    perms = permutacoes(chaves)

    ok_geral = True
    for p in perms:
        for q in perms:
            arv = cria_arvore(nome)
            ref = []
            ok = True
            for k in p:
                ok = ok and arv.insere(novo(k))
                ref.append(k)
                ok = ok and estrutura_ok(arv, eh_avl, ref)
            for k in q:
                ok = ok and arv.remover(k) and arv.item.nome == k
                ref.remove(k)
                ok = ok and estrutura_ok(arv, eh_avl, ref)
            ok = ok and arv.vazia()
            verifica(ok, nome + ": falha com inserção " + str(p) + " e remoção " + str(q))
    verifica(True, nome + ": 14400 sequências de 5 chaves verificadas")
    verifica(len(perms) == 120, nome + ": foram geradas 120 permutações")
    fim_secao(ini)

    ini = secao(nome + ": 6 chaves, todas as ordens de inserção, remoção de cada chave (4320 casos)")
    chaves = ["a", "b", "c", "d", "e", "f"]
    perms = permutacoes(chaves)
    ok_geral = True
    for p in perms:
        for k in chaves:
            arv = monta(nome, p)
            ok = estrutura_ok(arv, eh_avl, chaves)
            ok = ok and arv.remover(k) and arv.item.nome == k
            ok = ok and estrutura_ok(arv, eh_avl, [x for x in chaves if x != k])
            ok = ok and not arv.remover(k)
            verifica(ok, nome + ": falha com inserção " + str(p) + " removendo " + k)
    fim_secao(ini)


def teste_aleatorio(nome: str) -> None:
    ini = secao(nome + ": testes aleatórios contra um modelo (lista)")
    eh_avl = nome == "AVL"
    ok_geral = True

    for semente in range(60):
        rnd = random.Random(semente)
        arv = cria_arvore(nome)
        modelo = []  # nomes em minúsculas
        ok = True
        for passo in range(500):
            k = "n" + str(rnd.randint(0, 90))
            if rnd.random() < 0.5:
                variante = k.upper() if rnd.random() < 0.5 else k
                esperado = k not in modelo
                ok = ok and (arv.insere(novo(variante)) == esperado)
                if esperado:
                    modelo.append(k)
            else:
                esperado = k in modelo
                ok = ok and (arv.remover(k) == esperado)
                if esperado:
                    modelo.remove(k)
            ok = ok and (arv.totalItens() == len(modelo))
            ok = ok and ((arv.consulta(k) != None) == (k in modelo))
            if passo % 25 == 0:
                ok = ok and estrutura_ok(arv, eh_avl, modelo)
        ok = ok and estrutura_ok(arv, eh_avl, modelo)
        verifica(ok, nome + ": falha na semente " + str(semente) + " (500 operações aleatórias)")
    fim_secao(ini)


# ----------------------------------------------------------------------
# 4. Específico da ABB e da AVL
# ----------------------------------------------------------------------

def teste_abb_especifico() -> None:
    ini = secao("ABB: comportamento específico")

    # a ABB não se balanceia: inserção em ordem vira uma "lista"
    arv = m.ArvoreBinariaDeBuscaIterativa()
    for i in range(300):
        arv.insere(novo("k" + str(i).zfill(4)))
    verifica(altura(arv) == 300, "ABB: inserção em ordem gera altura igual ao número de itens")
    verifica(estrutura_ok(arv, False, [("k" + str(i).zfill(4)) for i in range(300)]), "ABB: continua uma ABB válida")

    # a forma depende da ordem de inserção
    arv = monta("ABB", ["m", "c", "t"])
    verifica(arv._raiz.item.nome == "m", "ABB: raiz é o primeiro inserido")
    arv = monta("ABB", ["c", "m", "t"])
    verifica(arv._raiz.item.nome == "c" and arv._raiz._esq == None, "ABB: sem rotação, 'c' continua raiz")

    # remoção de nó com dois filhos usa o maior da esquerda
    arv = monta("ABB", ["m", "f", "t", "c", "j"])
    arv.remover("m")
    verifica(arv._raiz.item.nome == "j", "ABB: raiz com dois filhos é trocada pelo maior da esquerda")
    verifica(arv.item.nome == "m", "ABB: .item guarda o removido (m)")

    # itens da raiz removidos ficam disponíveis só até a próxima remoção
    arv = monta("ABB", ["m", "c"])
    arv.remover("m")
    verifica(arv.item.nome == "m", "ABB: .item após primeira remoção")
    arv.remover("c")
    verifica(arv.item.nome == "c", "ABB: .item após segunda remoção")

    # percurso iterativo usa pilha e não recursão: árvore bem profunda funciona
    arv = m.ArvoreBinariaDeBuscaIterativa()
    for i in range(1500):
        arv.insere(novo("p" + str(i).zfill(5)))
    saida = executa(lambda: arv.mostra())
    verifica(saida.count("\n") == 1500, "ABB: listagem iterativa de 1500 itens (árvore degenerada)")
    fim_secao(ini)


def teste_avl_especifico() -> None:
    ini = secao("AVL: rotações e balanceamento")

    # funções públicas com os dois nomes
    arv = m.AVLRecursiva()
    verifica(arv.insereAVL(novo("a")) == True, "AVL: insereAVL")
    verifica(arv.insere(novo("b")) == True, "AVL: insere (nome comum)")
    verifica(arv.insereAVL(novo("a")) == False, "AVL: insereAVL repetido")
    verifica(arv.removeAVL("a") == True and arv.item.nome == "a", "AVL: removeAVL")
    verifica(arv.remover("b") == True and arv.item.nome == "b", "AVL: remover (nome comum)")
    verifica(arv.removeAVL("b") == False and arv.opStatus() == m.ARVOREVAZIA, "AVL: removeAVL em vazia")

    # --- rotações na inserção ---
    def raiz_equilibrada(chaves: list, esperado: str, rotulo: str) -> None:
        a = monta("AVL", chaves)
        verifica(a._raiz.item.nome == esperado and a._raiz._bal == 0, "AVL: " + rotulo + " (raiz " + esperado + ", balanço 0)")
        verifica(a._raiz._esq._bal == 0 and a._raiz._dir._bal == 0, "AVL: " + rotulo + " (filhos com balanço 0)")
        verifica(estrutura_ok(a, True, chaves), "AVL: " + rotulo + " (estrutura)")

    raiz_equilibrada(["c", "b", "a"], "b", "inserção esquerda-esquerda (rotação simples à direita)")
    raiz_equilibrada(["a", "b", "c"], "b", "inserção direita-direita (rotação simples à esquerda)")
    raiz_equilibrada(["c", "a", "b"], "b", "inserção esquerda-direita (rotação dupla)")
    raiz_equilibrada(["a", "c", "b"], "b", "inserção direita-esquerda (rotação dupla)")

    # rotações duplas com os três valores possíveis de balanço do neto
    # (neto com filho esquerdo, com filho direito e sem filhos)
    a = monta("AVL", ["m", "f", "t", "c", "h", "g"])   # sem rotação
    verifica(estrutura_ok(a, True, ["m", "f", "t", "c", "h", "g"]), "AVL: árvore com neto à esquerda")
    a = monta("AVL", ["m", "f", "t", "c", "h", "g", "w", "x"])
    verifica(estrutura_ok(a, True, ["m", "f", "t", "c", "h", "g", "w", "x"]), "AVL: rotação em subárvore (não na raiz)")

    # balanço após cada inserção da sequência clássica
    a = cria_arvore("AVL")
    chaves = []
    ok = True
    for k in ["r", "a", "b", "e", "u", "o", "t", "w", "c", "h", "z", "q", "s"]:
        a.insere(novo(k))
        chaves.append(k)
        ok = ok and estrutura_ok(a, True, chaves)
    verifica(ok, "AVL: balanço correto a cada inserção da sequência clássica")

    # inserção ordenada fica logarítmica
    for sentido in ["crescente", "decrescente"]:
        a = cria_arvore("AVL")
        for i in range(1023):
            valor = i
            if sentido == "decrescente":
                valor = 1022 - i
            a.insere(novo("k" + str(valor).zfill(5)))
        h = altura(a)
        verifica(h == 10, "AVL: 1023 inserções " + sentido + "s dão árvore perfeita de altura 10 (altura " + str(h) + ")")
        verifica(estrutura_ok(a, True, [("k" + str(i).zfill(5)) for i in range(1023)]), "AVL: estrutura com 1023 itens " + sentido + "s")

    # a altura nunca passa do limite teórico (1,44 log2(n+2)) em testes aleatórios
    rnd = random.Random(7)
    ok = True
    for rodada in range(30):
        a = cria_arvore("AVL")
        n = 0
        for i in range(400):
            if a.insere(novo("r" + str(rnd.randint(0, 5000)))):
                n += 1
        # limite teórico: h <= 1.4405 * log2(n + 2) - 0.3277
        limite = 1.4405 * math.log2(n + 2) - 0.3277
        ok = ok and altura(a) <= limite + 1e-9
    verifica(ok, "AVL: altura sempre dentro do limite teórico")

    # --- rotações na remoção ---
    # remoção com rotação simples (filho com balanço 0): raiz d, b(a,c), e
    a = monta("AVL", ["d", "b", "e", "a", "c"])
    a.remover("e")
    verifica(a._raiz.item.nome == "b" and a._raiz._bal == 1, "AVL: remoção com rotação simples (filho balanço 0): raiz b, balanço +1")
    verifica(a._raiz._dir.item.nome == "d" and a._raiz._dir._bal == -1, "AVL: remoção rotação simples: d com balanço -1")
    verifica(estrutura_ok(a, True, ["a", "b", "c", "d"]), "AVL: remoção rotação simples: estrutura")
    verifica(altura(a) == 3, "AVL: altura não diminuiu nessa rotação")

    # remoção com rotação simples (filho com balanço do mesmo lado)
    a = monta("AVL", ["d", "b", "e", "a"])
    a.remover("e")
    verifica(a._raiz.item.nome == "b" and a._raiz._bal == 0, "AVL: remoção rotação simples à direita (filho com balanço -1)")
    verifica(estrutura_ok(a, True, ["a", "b", "d"]), "AVL: estrutura após rotação simples à direita")

    # remoção com rotação dupla: raiz d, b(,c), e -> remove e
    a = monta("AVL", ["d", "b", "e", "c"])
    a.remover("e")
    verifica(a._raiz.item.nome == "c" and a._raiz._bal == 0, "AVL: remoção com rotação dupla esquerda-direita")
    verifica(estrutura_ok(a, True, ["b", "c", "d"]), "AVL: estrutura após rotação dupla esquerda-direita")

    # espelhos
    a = monta("AVL", ["b", "a", "d", "e"])
    a.remover("a")
    verifica(a._raiz.item.nome == "d" and a._raiz._bal == 0, "AVL: remoção rotação simples à esquerda (filho com balanço +1)")
    verifica(estrutura_ok(a, True, ["b", "d", "e"]), "AVL: estrutura após rotação simples à esquerda")

    a = monta("AVL", ["b", "a", "d", "c", "e"])
    a.remover("a")
    verifica(a._raiz.item.nome == "d" and a._raiz._bal == -1, "AVL: remoção rotação simples à esquerda (filho balanço 0): raiz d, balanço -1")
    verifica(a._raiz._esq.item.nome == "b" and a._raiz._esq._bal == 1, "AVL: remoção rotação simples à esquerda: b com balanço +1")
    verifica(estrutura_ok(a, True, ["b", "c", "d", "e"]), "AVL: estrutura (espelho do balanço 0)")

    a = monta("AVL", ["b", "a", "d", "c"])
    a.remover("a")
    verifica(a._raiz.item.nome == "c" and a._raiz._bal == 0, "AVL: remoção com rotação dupla direita-esquerda")
    verifica(estrutura_ok(a, True, ["b", "c", "d"]), "AVL: estrutura após rotação dupla direita-esquerda")

    # remoção de nó com dois filhos: escolhe o lado mais alto
    a = monta("AVL", ["d", "b", "e", "a"])   # balanço -1: usa o maior dos menores
    a.remover("d")
    verifica(a._raiz.item.nome == "b" and a.item.nome == "d", "AVL: dois filhos, lado esquerdo mais alto (maior dos menores)")
    verifica(estrutura_ok(a, True, ["a", "b", "e"]), "AVL: estrutura após esse caso")

    a = monta("AVL", ["d", "b", "e", "f"])   # balanço +1: usa o menor dos maiores
    a.remover("d")
    verifica(a._raiz.item.nome == "e" and a.item.nome == "d", "AVL: dois filhos, lado direito mais alto (menor dos maiores)")
    verifica(estrutura_ok(a, True, ["b", "e", "f"]), "AVL: estrutura após esse caso (direito)")

    a = monta("AVL", ["d", "b", "e"])        # balanço 0: usa o menor dos maiores
    a.remover("d")
    verifica(a._raiz.item.nome == "e" and a.item.nome == "d", "AVL: dois filhos, balanço 0 (menor dos maiores)")
    verifica(estrutura_ok(a, True, ["b", "e"]), "AVL: estrutura após esse caso (balanço 0)")

    # a remoção reduz a altura quando deve
    a = monta("AVL", ["b", "a", "c"])
    a.remover("a")
    verifica(altura(a) == 2 and a._raiz._bal == 1, "AVL: remoção que reduz altura atualiza o balanço")
    a.remover("c")
    verifica(altura(a) == 1 and a._raiz._bal == 0, "AVL: remoção de mais um item")

    # remoções em cascata (rotações em vários níveis): árvore de Fibonacci
    fib = ["m", "f", "t", "c", "j", "p", "w", "a", "d", "h", "k", "n", "r", "u", "x", "b"]
    ok = True
    for k in fib:
        a = monta("AVL", fib)
        ok = ok and estrutura_ok(a, True, fib)
        ok = ok and a.remover(k) and estrutura_ok(a, True, [x for x in fib if x != k])
    verifica(ok, "AVL: remover cada item de uma árvore de 16 itens mantém o balanceamento")

    # esvaziar uma árvore grande removendo em ordem aleatória
    rnd = random.Random(3)
    ok = True
    for rodada in range(20):
        chaves = ["z" + str(i).zfill(3) for i in range(150)]
        a = monta("AVL", chaves)
        ordem = chaves[:]
        rnd.shuffle(ordem)
        restantes = chaves[:]
        for k in ordem:
            ok = ok and a.remover(k)
            restantes.remove(k)
            if len(restantes) % 10 == 0:
                ok = ok and estrutura_ok(a, True, restantes)
        ok = ok and a.vazia()
    verifica(ok, "AVL: esvaziar árvores de 150 itens em ordem aleatória")
    fim_secao(ini)


# ----------------------------------------------------------------------
# 5. Vendas, reajuste, reinício e relatórios
# ----------------------------------------------------------------------

def teste_vendas(nome: str) -> None:
    ini = secao(nome + ": registraVenda")
    arv = cria_arvore(nome)
    verifica(arv.registraVenda("a", 1) == False, nome + ": venda em árvore vazia")
    verifica(arv.opStatus() == m.ARVOREVAZIA, nome + ": status ARVOREVAZIA na venda")

    arv = cria_arvore(nome)
    arv.insere(novo("arroz", estoque=10, custo=2.0, venda=5.0))
    arv.insere(novo("bala", estoque=3, custo=0.5, venda=1.0))

    verifica(arv.registraVenda("zzz", 1) == False, nome + ": venda de produto inexistente")
    verifica(arv.opStatus() == m.ITEMINEXISTENTE, nome + ": status ITEMINEXISTENTE na venda")
    verifica(arv.registraVenda("arroz", 0) == False, nome + ": quantidade 0 é inválida")
    verifica(arv.registraVenda("arroz", -3) == False, nome + ": quantidade negativa é inválida")
    verifica(arv.registraVenda("arroz", 11) == False, nome + ": quantidade maior que o estoque")
    item = arv.consulta("arroz")
    verifica(item.quantidade_estoque == 10 and item.quantidade_vendida == 0, nome + ": vendas inválidas não alteram nada")
    verifica(aprox(item.total_bruto, 0) and aprox(item.total_liquido, 0), nome + ": nem os totais")

    verifica(arv.registraVenda("arroz", 4) == True, nome + ": venda válida")
    verifica(arv.opStatus() == m.ITEMATUALIZADO, nome + ": status ITEMATUALIZADO na venda")
    item = arv.consulta("arroz")
    verifica(item.quantidade_estoque == 6 and item.quantidade_vendida == 4, nome + ": estoque e vendidos após a venda")
    verifica(aprox(item.total_bruto, 20.0), nome + ": total bruto = 4 x 5,00")
    verifica(aprox(item.total_liquido, 12.0), nome + ": total líquido = 4 x (5,00 - 2,00)")

    verifica(arv.registraVenda("ARROZ", 6) == True, nome + ": vende o resto do estoque (ignora maiúsculas)")
    item = arv.consulta("arroz")
    verifica(item.quantidade_estoque == 0 and item.quantidade_vendida == 10, nome + ": estoque zerado")
    verifica(aprox(item.total_bruto, 50.0) and aprox(item.total_liquido, 30.0), nome + ": totais acumulados")
    verifica(arv.registraVenda("arroz", 1) == False, nome + ": sem estoque não vende")

    # venda exatamente igual ao estoque (de uma vez)
    verifica(arv.registraVenda("bala", 3) == True, nome + ": venda igual ao estoque")
    verifica(arv.consulta("bala").quantidade_estoque == 0, nome + ": estoque 0 depois")

    # venda com preço menor que o custo (líquido negativo)
    arv.insere(novo("promo", estoque=5, custo=4.0, venda=3.0))
    arv.registraVenda("promo", 2)
    verifica(aprox(arv.consulta("promo").total_liquido, -2.0), nome + ": líquido negativo quando vende abaixo do custo")

    # venda não afeta outros produtos
    verifica(arv.consulta("promo").quantidade_estoque == 3, nome + ": estoque de 'promo'")
    verifica(estrutura_ok(arv, nome == "AVL", ["arroz", "bala", "promo"]), nome + ": estrutura após vendas")

    # a venda altera o item no lugar (continua a ser o mesmo nó)
    arv = monta(nome, ["m", "c", "t"])
    arv.registraVenda("c", 1)
    arv.registraVenda("c", 1)
    verifica(arv.consulta("c").quantidade_vendida == 2, nome + ": vendas acumulam")
    fim_secao(ini)


def preparar_mercado(nome: str):
    """
    Cria uma árvore com produtos variados:
      arroz   tipo 7 estoque 10 custo 2.00 venda 5.00
      bala    tipo 2 estoque  0 custo 0.50 venda 1.00
      carne   tipo 1 estoque  3 custo 20.0 venda 30.0
      detergente tipo 5 estoque 7 custo 1.0 venda 2.5
      leite   tipo 3 estoque  2 custo 3.0 venda 4.5
    """
    arv = cria_arvore(nome)
    arv.insere(novo("leite", tipo=3, estoque=2, custo=3.0, venda=4.5))
    arv.insere(novo("arroz", tipo=7, estoque=10, custo=2.0, venda=5.0))
    arv.insere(novo("detergente", tipo=5, estoque=7, custo=1.0, venda=2.5))
    arv.insere(novo("bala", tipo=2, estoque=0, custo=0.5, venda=1.0))
    arv.insere(novo("carne", tipo=1, estoque=3, custo=20.0, venda=30.0))
    return arv


def teste_relatorios(nome: str) -> None:
    ini = secao(nome + ": relatórios")
    vazia = cria_arvore(nome)
    msg = "Sem produtos!\n"

    verifica(executa(lambda: vazia.relatorioEstoqueTotal()) == msg, nome + ": estoque total em árvore vazia")
    verifica(executa(lambda: vazia.relatorioEstoqueTipo(1)) == msg, nome + ": estoque por tipo em árvore vazia")
    verifica(executa(lambda: vazia.relatorioProdutosEsgotados()) == msg, nome + ": esgotados em árvore vazia")
    verifica(executa(lambda: vazia.relatorioProdutosEstoqueBaixo(5)) == msg, nome + ": estoque baixo em árvore vazia")
    verifica(executa(lambda: vazia.relatorioQuantidadeVendida()) == msg, nome + ": quantidade vendida em árvore vazia")
    verifica(executa(lambda: vazia.relatorioTotalBruto()) == msg, nome + ": total bruto em árvore vazia")
    verifica(executa(lambda: vazia.relatorioTotalLiquido()) == msg, nome + ": total líquido em árvore vazia")
    verifica(executa(lambda: vazia.reajustePercentual(10)) == msg, nome + ": reajuste em árvore vazia")
    verifica(executa(lambda: vazia.mostra()) == "", nome + ": listagem de árvore vazia não imprime nada")
    verifica(executa(lambda: vazia.reiniciaVendas()) == "", nome + ": reiniciar vendas em árvore vazia não dá erro")
    verifica(executa(lambda: vazia.relatorioProdutosEstoqueBaixo(-1)) == msg, nome + ": limite inválido com árvore vazia mostra só 'Sem produtos!'")

    arv = preparar_mercado(nome)

    # listagem
    verifica(executa(lambda: arv.mostra()) == "1 - arroz\n2 - bala\n3 - carne\n4 - detergente\n5 - leite\n",
             nome + ": listagem numerada em ordem alfabética")
    verifica(executa(lambda: arv.mostra()) == executa(lambda: arv.mostra()), nome + ": listar duas vezes dá o mesmo (contador reinicia)")

    # estoque total
    verifica(executa(lambda: arv.relatorioEstoqueTotal()) == "Relatório de produtos em estoque: \narroz, carne, detergente, leite\n",
             nome + ": estoque total (sem esgotados)")

    # por tipo
    verifica(executa(lambda: arv.relatorioEstoqueTipo(7)) == "Relatório de produtos em estoque do tipo Grãos, Farináceos e Café: \narroz\n",
             nome + ": estoque do tipo 7")
    verifica(executa(lambda: arv.relatorioEstoqueTipo(2)) == "Relatório de produtos em estoque do tipo Padaria: \nNenhum produto do tipo Padaria\n\n",
             nome + ": tipo com produto esgotado não aparece")
    verifica(executa(lambda: arv.relatorioEstoqueTipo(10)) == "Relatório de produtos em estoque do tipo Diversos: \nNenhum produto do tipo Diversos\n\n",
             nome + ": tipo sem produtos")
    # vários produtos do mesmo tipo
    arv.insere(novo("alcatra", tipo=1, estoque=4))
    verifica(executa(lambda: arv.relatorioEstoqueTipo(1)) == "Relatório de produtos em estoque do tipo Açougue: \nalcatra, carne\n",
             nome + ": dois produtos do mesmo tipo, em ordem")
    arv.remover("alcatra")

    # fronteira do estoque: 1 unidade não é esgotado, mas está em estoque
    arv.insere(novo("um", tipo=1, estoque=1))
    verifica(executa(lambda: arv.relatorioProdutosEsgotados()) == "Relatório de produtos esgotados: \nbala\n",
             nome + ": estoque 1 não é esgotado")
    verifica(executa(lambda: arv.relatorioEstoqueTotal()) == "Relatório de produtos em estoque: \narroz, carne, detergente, leite, um\n",
             nome + ": estoque 1 aparece no estoque total")
    verifica(executa(lambda: arv.relatorioProdutosEstoqueBaixo(2)) == "Relatório de produtos com estoque abaixo de 2: \nbala, um\n",
             nome + ": estoque 1 está abaixo de 2")
    verifica(executa(lambda: arv.relatorioProdutosEstoqueBaixo(1)) == "Relatório de produtos com estoque abaixo de 1: \nbala\n",
             nome + ": estoque 1 não está abaixo de 1")
    arv.remover("um")

    # esgotados
    verifica(executa(lambda: arv.relatorioProdutosEsgotados()) == "Relatório de produtos esgotados: \nbala\n",
             nome + ": esgotados")
    arv.registraVenda("leite", 2)
    verifica(executa(lambda: arv.relatorioProdutosEsgotados()) == "Relatório de produtos esgotados: \nbala, leite\n",
             nome + ": esgotados depois de vender tudo")
    verifica(executa(lambda: arv.relatorioEstoqueTotal()) == "Relatório de produtos em estoque: \narroz, carne, detergente\n",
             nome + ": estoque total sem o esgotado")

    # estoque baixo (estoques: arroz 10, bala 0, carne 3, detergente 7, leite 0)
    verifica(executa(lambda: arv.relatorioProdutosEstoqueBaixo(4)) == "Relatório de produtos com estoque abaixo de 4: \nbala, carne, leite\n",
             nome + ": estoque abaixo de 4")
    verifica(executa(lambda: arv.relatorioProdutosEstoqueBaixo(3)) == "Relatório de produtos com estoque abaixo de 3: \nbala, leite\n",
             nome + ": limite é exclusivo (3 não entra)")
    verifica(executa(lambda: arv.relatorioProdutosEstoqueBaixo(0)) == "Relatório de produtos com estoque abaixo de 0: \nNenhum produto com estoque abaixo de 0\n\n",
             nome + ": limite 0 não tem ninguém")
    verifica(executa(lambda: arv.relatorioProdutosEstoqueBaixo(1000)) == "Relatório de produtos com estoque abaixo de 1000: \narroz, bala, carne, detergente, leite\n",
             nome + ": limite alto pega todos")
    verifica(executa(lambda: arv.relatorioProdutosEstoqueBaixo(-1)) == "Limite inválido.\n",
             nome + ": limite negativo é inválido")

    # quantidade vendida
    arv = preparar_mercado(nome)
    verifica(executa(lambda: arv.relatorioQuantidadeVendida()) == "Relatório de quantidade vendida: \nNenhum produto vendido.\n\n",
             nome + ": nenhuma venda")
    arv.registraVenda("carne", 2)
    arv.registraVenda("arroz", 5)
    arv.registraVenda("arroz", 1)
    verifica(executa(lambda: arv.relatorioQuantidadeVendida()) == "Relatório de quantidade vendida: \narroz (6), carne (2)\n",
             nome + ": quantidade vendida")

    # totais: arroz 6 x 5 = 30 (líq 18); carne 2 x 30 = 60 (líq 20)
    verifica(executa(lambda: arv.relatorioTotalBruto()) == "Relatório de total bruto: R$ 90.00\n", nome + ": total bruto")
    verifica(executa(lambda: arv.relatorioTotalLiquido()) == "Relatório de total líquido: R$ 38.00\n", nome + ": total líquido")

    # totais sem vendas
    novo_mercado = preparar_mercado(nome)
    verifica(executa(lambda: novo_mercado.relatorioTotalBruto()) == "Relatório de total bruto: R$ 0.00\n", nome + ": total bruto sem vendas")
    verifica(executa(lambda: novo_mercado.relatorioTotalLiquido()) == "Relatório de total líquido: R$ 0.00\n", nome + ": total líquido sem vendas")

    # relatórios não alteram a árvore
    verifica(estrutura_ok(arv, nome == "AVL", ["arroz", "bala", "carne", "detergente", "leite"]), nome + ": relatórios não alteram a estrutura")
    verifica(arv.consulta("arroz").quantidade_vendida == 6, nome + ": relatórios não alteram os dados")

    # apenas um produto (sem vírgulas)
    unico = monta(nome, ["solo"])
    verifica(executa(lambda: unico.relatorioEstoqueTotal()) == "Relatório de produtos em estoque: \nsolo\n", nome + ": relatório com um só produto")

    # nomes com maiúsculas aparecem como foram cadastrados
    maius = cria_arvore(nome)
    maius.insere(novo("Zebra"))
    maius.insere(novo("abacate"))
    verifica(executa(lambda: maius.relatorioEstoqueTotal()) == "Relatório de produtos em estoque: \nabacate, Zebra\n", nome + ": relatório mantém a grafia e ordena ignorando maiúsculas")
    fim_secao(ini)


def teste_reajuste_e_reinicio(nome: str) -> None:
    ini = secao(nome + ": reajuste percentual e reiniciar vendas")
    arv = preparar_mercado(nome)

    arv.reajustePercentual(10)
    verifica(aprox(arv.consulta("arroz").valor_venda, 5.5), nome + ": +10% (5,00 -> 5,50)")
    verifica(aprox(arv.consulta("carne").valor_venda, 33.0), nome + ": +10% (30 -> 33)")
    verifica(aprox(arv.consulta("arroz").valor_custo, 2.0), nome + ": o custo não é reajustado")

    arv.reajustePercentual(-50)
    verifica(aprox(arv.consulta("arroz").valor_venda, 2.75), nome + ": -50% sobre o valor já reajustado")

    arv = preparar_mercado(nome)
    arv.reajustePercentual(0)
    verifica(aprox(arv.consulta("arroz").valor_venda, 5.0), nome + ": 0% não muda nada")

    arv.reajustePercentual(100)
    verifica(aprox(arv.consulta("arroz").valor_venda, 10.0), nome + ": +100% dobra")

    arv.reajustePercentual(-100)
    verifica(aprox(arv.consulta("arroz").valor_venda, 0.0), nome + ": -100% zera o preço de venda")

    arv = preparar_mercado(nome)
    arv.reajustePercentual(2.5)
    verifica(aprox(arv.consulta("arroz").valor_venda, 5.125), nome + ": percentual fracionário")

    # todos os itens são reajustados (inclusive esgotados)
    arv = preparar_mercado(nome)
    arv.reajustePercentual(20)
    verifica(aprox(arv.consulta("bala").valor_venda, 1.2), nome + ": produto esgotado também é reajustado")
    verifica(aprox(arv.consulta("leite").valor_venda, 5.4) and aprox(arv.consulta("detergente").valor_venda, 3.0), nome + ": todos os itens reajustados")

    # a venda usa o preço reajustado, mas as vendas antigas mantêm o total
    arv = preparar_mercado(nome)
    arv.registraVenda("arroz", 1)         # 5,00
    arv.reajustePercentual(100)
    arv.registraVenda("arroz", 1)         # 10,00
    verifica(aprox(arv.consulta("arroz").total_bruto, 15.0), nome + ": total bruto usa o preço de cada momento")

    # reiniciar vendas
    arv = preparar_mercado(nome)
    arv.registraVenda("arroz", 4)
    arv.registraVenda("carne", 1)
    arv.reiniciaVendas()
    for k in ["arroz", "carne", "bala", "leite", "detergente"]:
        item = arv.consulta(k)
        verifica(item.quantidade_vendida == 0 and aprox(item.total_bruto, 0) and aprox(item.total_liquido, 0), nome + ": vendas zeradas em '" + k + "'")
    verifica(arv.consulta("arroz").quantidade_estoque == 6 and arv.consulta("carne").quantidade_estoque == 2, nome + ": reiniciar vendas não devolve o estoque")
    verifica(executa(lambda: arv.relatorioTotalBruto()) == "Relatório de total bruto: R$ 0.00\n", nome + ": total bruto após reiniciar")
    arv.registraVenda("arroz", 1)
    verifica(arv.consulta("arroz").quantidade_vendida == 1, nome + ": vendas voltam a contar após reiniciar")
    fim_secao(ini)


# ----------------------------------------------------------------------
# 6. Interface (funções que usam input/print)
# ----------------------------------------------------------------------

def teste_interface(nome: str) -> None:
    ini = secao(nome + ": funções de interface (entradas simuladas)")
    eh_avl = nome == "AVL"

    # --- cadastrar ---
    arv = cria_arvore(nome)
    saida = com_entradas(["Arroz", "7", "10", "2.5", "5.0"], lambda: m.cadastrarProduto(arv))
    verifica("Produto 'Arroz' cadastrado com sucesso!" in saida and entradas_consumidas(), nome + ": cadastrar produto válido")
    item = arv.consulta("arroz")
    verifica(item.tipo == 7 and item.quantidade_estoque == 10 and aprox(item.valor_custo, 2.5) and aprox(item.valor_venda, 5.0),
             nome + ": dados cadastrados corretos")
    verifica(item.quantidade_vendida == 0, nome + ": produto novo tem 0 vendidos")
    verifica("=== CADASTRAR PRODUTO ===" in saida and "Tipos de produtos:" in saida, nome + ": cadastrar mostra título e tipos")

    saida = com_entradas(["ARROZ", "1", "1", "1", "1"], lambda: m.cadastrarProduto(arv))
    verifica("Produto 'ARROZ' já existe no sistema." in saida and entradas_consumidas(), nome + ": cadastrar repetido (ignora maiúsculas)")
    verifica(arv.totalItens() == 1, nome + ": repetido não é cadastrado")

    saida = com_entradas([""], lambda: m.cadastrarProduto(arv))
    verifica("Nome inválido. Produto não cadastrado." in saida and entradas_consumidas(), nome + ": nome vazio é inválido (para nas entradas seguintes)")

    for tipo_ruim in ["0", "11", "-5"]:
        saida = com_entradas(["X", tipo_ruim], lambda: m.cadastrarProduto(arv))
        verifica("Tipo inválido. Produto não cadastrado." in saida and entradas_consumidas(), nome + ": tipo " + tipo_ruim + " inválido")
    saida = com_entradas(["X", "1", "-1"], lambda: m.cadastrarProduto(arv))
    verifica("Quantidade inválida. Produto não cadastrado." in saida and entradas_consumidas(), nome + ": estoque negativo inválido")
    saida = com_entradas(["X", "1", "1", "-0.01"], lambda: m.cadastrarProduto(arv))
    verifica("Valor de custo inválido. Produto não cadastrado." in saida and entradas_consumidas(), nome + ": custo negativo inválido")
    saida = com_entradas(["X", "1", "1", "1", "-0.01"], lambda: m.cadastrarProduto(arv))
    verifica("Valor de venda inválido. Produto não cadastrado." in saida and entradas_consumidas(), nome + ": venda negativa inválida")
    verifica(arv.consulta("X") == None and arv.totalItens() == 1, nome + ": cadastros inválidos não entram")

    # limites válidos: tipos 1 e 10, estoque 0, custo e venda 0
    saida = com_entradas(["L1", "1", "0", "0", "0"], lambda: m.cadastrarProduto(arv))
    verifica("cadastrado com sucesso" in saida, nome + ": tipo 1, estoque 0, valores 0 são válidos")
    saida = com_entradas(["L10", "10", "0", "0", "0"], lambda: m.cadastrarProduto(arv))
    verifica("cadastrado com sucesso" in saida, nome + ": tipo 10 é válido")

    # entradas que não são números causam erro (limitação conhecida)
    for ruim in [["Y", "abc"], ["Y", "1", "abc"], ["Y", "1", "1", "abc"], ["Y", "1", "1", "1", "abc"], ["Y", "1.5"]]:
        lancou = False
        try:
            com_entradas(ruim, lambda: m.cadastrarProduto(arv))
        except ValueError:
            lancou = True
        verifica(lancou, nome + ": entrada não numérica levanta ValueError " + str(ruim))
    verifica(arv.consulta("Y") == None, nome + ": nada é cadastrado quando a entrada falha")

    # --- consultar ---
    arv = preparar_mercado(nome)
    saida = com_entradas(["ARROZ"], lambda: m.consultarProduto(arv))
    verifica("Nome: arroz" in saida and "Tipo: Grãos, Farináceos e Café" in saida, nome + ": consultar mostra nome e tipo")
    verifica("Quantidade em estoque: 10" in saida and "Quantidade vendida: 0" in saida, nome + ": consultar mostra quantidades")
    verifica("Valor de custo: 2.0" in saida and "Valor de venda: 5.00" in saida, nome + ": consultar mostra valores")
    saida = com_entradas(["nao existe"], lambda: m.consultarProduto(arv))
    verifica("Produto 'nao existe' não encontrado no sistema." in saida, nome + ": consultar inexistente")
    vazia = cria_arvore(nome)
    saida = com_entradas(["a"], lambda: m.consultarProduto(vazia))
    verifica("Produto 'a' não encontrado no sistema." in saida, nome + ": consultar em árvore vazia")

    # --- remover ---
    saida = com_entradas(["LEITE"], lambda: m.removerProduto(arv))
    verifica("Produto 'LEITE' removido com sucesso!" in saida and arv.consulta("leite") == None, nome + ": remover existente")
    saida = com_entradas(["LEITE"], lambda: m.removerProduto(arv))
    verifica("Produto 'LEITE' não encontrado no sistema." in saida, nome + ": remover de novo")
    saida = com_entradas(["a"], lambda: m.removerProduto(vazia))
    verifica("Produto 'a' não encontrado no sistema." in saida, nome + ": remover em árvore vazia")
    verifica(estrutura_ok(arv, eh_avl, ["arroz", "bala", "carne", "detergente"]), nome + ": estrutura após remover pela interface")

    # --- atualizar ---
    arv = preparar_mercado(nome)
    saida = com_entradas(["carne", "2", "15", "10.0", "20.5"], lambda: m.atualizarProduto(arv))
    verifica("Produto 'carne' atualizado com sucesso!" in saida and entradas_consumidas(), nome + ": atualizar válido")
    item = arv.consulta("carne")
    verifica(item.tipo == 2 and item.quantidade_estoque == 15 and aprox(item.valor_custo, 10.0) and aprox(item.valor_venda, 20.5), nome + ": valores atualizados")
    verifica("Nome: carne" in saida and "Quantidade em estoque: 3" in saida, nome + ": atualizar mostra os dados atuais antes")
    arv.registraVenda("carne", 2)
    com_entradas(["carne", "2", "15", "10.0", "20.5"], lambda: m.atualizarProduto(arv))
    verifica(arv.consulta("carne").quantidade_vendida == 2, nome + ": atualizar mantém a quantidade vendida")

    saida = com_entradas(["nao existe"], lambda: m.atualizarProduto(arv))
    verifica("Produto 'nao existe' não encontrado no sistema." in saida and entradas_consumidas(), nome + ": atualizar inexistente")
    for tipo_ruim in ["0", "11"]:
        saida = com_entradas(["carne", tipo_ruim], lambda: m.atualizarProduto(arv))
        verifica("Tipo inválido. Produto não atualizado." in saida and entradas_consumidas(), nome + ": atualizar com tipo " + tipo_ruim)
    saida = com_entradas(["carne", "1", "-1"], lambda: m.atualizarProduto(arv))
    verifica("Quantidade inválida. Produto não atualizado." in saida, nome + ": atualizar com estoque negativo")
    saida = com_entradas(["carne", "1", "1", "-1"], lambda: m.atualizarProduto(arv))
    verifica("Valor de custo inválido. Produto não atualizado." in saida, nome + ": atualizar com custo negativo")
    saida = com_entradas(["carne", "1", "1", "1", "-1"], lambda: m.atualizarProduto(arv))
    verifica("Valor de venda inválido. Produto não atualizado." in saida, nome + ": atualizar com venda negativa")
    verifica(arv.consulta("carne").tipo == 2 and arv.consulta("carne").quantidade_estoque == 15, nome + ": atualização inválida não muda nada")

    # --- listar ---
    saida = com_entradas([], lambda: m.listarProdutos(arv))
    verifica("=== LISTAR PRODUTOS ===" in saida and "1 - arroz" in saida and "5 - leite" in saida, nome + ": listar produtos")
    saida = com_entradas([], lambda: m.listarProdutos(vazia))
    verifica(saida.strip() == "=== LISTAR PRODUTOS ===", nome + ": listar em árvore vazia mostra só o título")

    # --- registrar venda ---
    arv = preparar_mercado(nome)
    saida = com_entradas(["ARROZ", "4"], lambda: m.registraVenda(arv))
    verifica("Venda de 4 unidade(s) do produto 'ARROZ' registrada com sucesso!" in saida and entradas_consumidas(), nome + ": venda pela interface")
    verifica(arv.consulta("arroz").quantidade_estoque == 6 and arv.consulta("arroz").quantidade_vendida == 4, nome + ": venda pela interface altera os dados")
    saida = com_entradas(["arroz", "0"], lambda: m.registraVenda(arv))
    verifica("Quantidade inválida. Venda não registrada." in saida, nome + ": venda com quantidade 0")
    saida = com_entradas(["arroz", "-2"], lambda: m.registraVenda(arv))
    verifica("Quantidade inválida. Venda não registrada." in saida, nome + ": venda com quantidade negativa")
    saida = com_entradas(["arroz", "7"], lambda: m.registraVenda(arv))
    verifica("Erro ao registrar a venda do produto 'arroz'. Verifique o estoque disponível." in saida, nome + ": venda maior que o estoque")
    saida = com_entradas(["nao existe"], lambda: m.registraVenda(arv))
    verifica("Produto 'nao existe' não encontrado no sistema." in saida and entradas_consumidas(), nome + ": venda de inexistente")
    verifica(arv.consulta("arroz").quantidade_estoque == 6, nome + ": vendas inválidas não alteram o estoque")
    saida = com_entradas(["bala", "1"], lambda: m.registraVenda(arv))
    verifica("Erro ao registrar a venda do produto 'bala'." in saida, nome + ": venda de produto esgotado")
    lancou = False
    try:
        com_entradas(["arroz", "dois"], lambda: m.registraVenda(arv))
    except ValueError:
        lancou = True
    verifica(lancou, nome + ": quantidade não numérica levanta ValueError")
    fim_secao(ini)


def teste_escolha_da_arvore() -> None:
    ini = secao("Escolha da estrutura no início do programa")
    saida = ""

    resultado = []
    saida = com_entradas(["1"], lambda: resultado.append(m.escolheArvore()))
    verifica(isinstance(resultado[0], m.ArvoreBinariaDeBuscaIterativa) and "Usando ABB Iterativa." in saida, "escolheArvore: opção 1 cria a ABB")
    verifica(resultado[0].vazia(), "escolheArvore: a árvore criada está vazia")
    verifica("1 - Árvore Binária de Busca Iterativa (ABB)" in saida and "2 - Árvore AVL Recursiva" in saida, "escolheArvore: mostra as duas opções")

    resultado = []
    saida = com_entradas(["2"], lambda: resultado.append(m.escolheArvore()))
    verifica(isinstance(resultado[0], m.AVLRecursiva) and "Usando AVL Recursiva." in saida, "escolheArvore: opção 2 cria a AVL")

    # opções inválidas, depois válida
    for invalidas in [["0", "1"], ["3", "2"], ["", "1"], ["abc", "x", "2"], [" 1", "1"], ["12", "-1", "1.0", "2"], ["ABB", "AVL", "1"]]:
        resultado = []
        saida = com_entradas(invalidas, lambda: resultado.append(m.escolheArvore()))
        esperada_abb = invalidas[len(invalidas) - 1] == "1"
        quantidade_invalidas = len(invalidas) - 1
        verifica(saida.count("Opção inválida. Tente novamente.") == quantidade_invalidas and entradas_consumidas(),
                 "escolheArvore: " + str(quantidade_invalidas) + " opção(ões) inválida(s) " + str(invalidas))
        verifica(isinstance(resultado[0], m.ArvoreBinariaDeBuscaIterativa) == esperada_abb, "escolheArvore: escolhe a estrutura certa depois das inválidas " + str(invalidas))
    fim_secao(ini)


def teste_menu_principal(escolha: str, nome: str) -> None:
    ini = secao("Menu principal (" + nome + "): percorre todas as opções")
    eh_avl = nome == "AVL"

    # Roteiro completo. Cada linha explica a opção testada.
    roteiro = [
        escolha,
        # opções com a árvore vazia
        "2", "xx",                       # remover produto inexistente
        "3", "xx",                       # consultar inexistente
        "4",                             # listar vazia
        "5", "xx",                       # atualizar inexistente
        "6",                             # relatório de estoque (vazio)
        "7", "1",                        # estoque por tipo (vazio)
        "8",                             # esgotados (vazio)
        "9", "5",                        # estoque baixo (vazio)
        "10", "11", "12",                # vendidos, bruto, líquido (vazio)
        "13", "10",                      # reajuste (vazio)
        "14", "xx",                      # venda (inexistente)
        "15",                            # reiniciar vendas (vazio)
        # cadastros
        "1", "Arroz", "7", "10", "2", "5",
        "1", "Bala", "2", "0", "0.5", "1",
        "1", "Carne", "1", "3", "20", "30",
        "1", "arroz", "1", "1", "1", "1",     # repetido
        "4",                                  # listar
        "3", "carne",                         # consultar
        "5", "carne", "1", "4", "20", "32",   # atualizar
        "14", "arroz", "4",                   # vender
        "14", "arroz", "10",                  # venda maior que estoque
        "6",                                  # relatório estoque total
        "7", "7",                             # estoque do tipo 7
        "7", "0",                             # tipo inválido no relatório
        "7", "11",                            # tipo inválido no relatório
        "8",                                  # esgotados
        "9", "5",                             # estoque baixo
        "10", "11", "12",                     # vendidos, bruto, líquido
        "13", "10",                           # reajuste +10%
        "13", "-101",                         # percentual inválido
        "13", "-100",                         # limite válido
        "13", "0",
        "15",                                 # reiniciar vendas
        "10",                                 # vendidos de novo
        "2", "Bala",                          # remover
        "99",                                 # opção inválida
        "-1",                                 # opção inválida
        "0",                                  # sair
    ]

    arvores_criadas = []
    original = m.escolheArvore

    def escolhe_e_guarda():
        a = original()
        arvores_criadas.append(a)
        return a

    m.escolheArvore = escolhe_e_guarda
    try:
        saida = com_entradas(roteiro, lambda: m.main())
    finally:
        m.escolheArvore = original

    verifica(entradas_consumidas(), "menu (" + nome + "): todas as entradas do roteiro foram usadas")
    verifica(isinstance(arvores_criadas[0], m.AVLRecursiva) == eh_avl, "menu (" + nome + "): usou a estrutura escolhida")
    verifica("========== CONTROLE DE SUPERMERCADO ==========" in saida, "menu (" + nome + "): mostra o título do menu")
    verifica("Saindo do programa..." in saida, "menu (" + nome + "): sai com 0")
    verifica(saida.count("Opção inválida. Tente novamente.") == 2, "menu (" + nome + "): duas opções inválidas (99 e -1)")
    verifica(saida.count("Sem produtos!") >= 8, "menu (" + nome + "): árvore vazia avisa 'Sem produtos!' nos relatórios")
    verifica(saida.count("não encontrado no sistema.") >= 4, "menu (" + nome + "): produtos inexistentes avisados")
    verifica("Produto 'Arroz' cadastrado com sucesso!" in saida, "menu (" + nome + "): cadastro")
    verifica("Produto 'arroz' já existe no sistema." in saida, "menu (" + nome + "): cadastro repetido")
    verifica("Produto 'carne' atualizado com sucesso!" in saida, "menu (" + nome + "): atualização")
    verifica("Venda de 4 unidade(s) do produto 'arroz' registrada com sucesso!" in saida, "menu (" + nome + "): venda")
    verifica("Erro ao registrar a venda do produto 'arroz'" in saida, "menu (" + nome + "): venda maior que o estoque")
    verifica("Relatório de produtos em estoque: \nArroz, Carne\n" in saida, "menu (" + nome + "): estoque total")
    verifica("Relatório de produtos em estoque do tipo Grãos, Farináceos e Café: \nArroz\n" in saida, "menu (" + nome + "): estoque por tipo")
    verifica(saida.count("Tipo inválido.\n") == 2, "menu (" + nome + "): tipo inválido no relatório por tipo (0 e 11)")
    verifica("Relatório de produtos esgotados: \nBala\n" in saida, "menu (" + nome + "): esgotados")
    verifica("Relatório de produtos com estoque abaixo de 5: \nBala, Carne\n" in saida, "menu (" + nome + "): estoque baixo")
    verifica("Relatório de quantidade vendida: \nArroz (4)\n" in saida, "menu (" + nome + "): quantidade vendida")
    verifica("Relatório de total bruto: R$ 20.00\n" in saida, "menu (" + nome + "): total bruto")
    verifica("Relatório de total líquido: R$ 12.00\n" in saida, "menu (" + nome + "): total líquido")
    verifica(saida.count("Valores reajustados.") == 4, "menu (" + nome + "): reajustes válidos (+10 com árvore vazia, +10, -100 e 0)")
    verifica(saida.count("Percentual inválido.") == 1, "menu (" + nome + "): percentual abaixo de -100")
    verifica("Vendas reiniciadas." in saida, "menu (" + nome + "): reiniciar vendas")
    verifica("Relatório de quantidade vendida: \nNenhum produto vendido.\n" in saida, "menu (" + nome + "): nada vendido depois de reiniciar")
    verifica("Produto 'Bala' removido com sucesso!" in saida, "menu (" + nome + "): remoção")

    # estado final da árvore
    final = arvores_criadas[0]
    verifica(estrutura_ok(final, eh_avl, ["arroz", "carne"]), "menu (" + nome + "): estado final da árvore")
    verifica(final.consulta("carne").tipo == 1 and final.consulta("carne").quantidade_estoque == 4, "menu (" + nome + "): atualização persistiu")
    # reajustes: +10% e depois -100% -> 0 (preço de venda da carne)
    verifica(aprox(final.consulta("carne").valor_venda, 0.0), "menu (" + nome + "): preços após reajustes +10% e -100%")

    # opção do menu não numérica gera ValueError (limitação conhecida)
    lancou = False
    try:
        com_entradas([escolha, "abc"], lambda: m.main())
    except ValueError:
        lancou = True
    verifica(lancou, "menu (" + nome + "): opção não numérica levanta ValueError")

    # sair imediatamente
    saida = com_entradas([escolha, "0"], lambda: m.main())
    verifica("Saindo do programa..." in saida and entradas_consumidas(), "menu (" + nome + "): sair logo de início")
    fim_secao(ini)


# ----------------------------------------------------------------------
# 7. As duas árvores devem se comportar igual
# ----------------------------------------------------------------------

def teste_equivalencia() -> None:
    ini = secao("ABB e AVL devem ter exatamente o mesmo comportamento visível")
    ok_geral = True
    for semente in range(40):
        rnd = random.Random(1000 + semente)
        abb = cria_arvore("ABB")
        avl = cria_arvore("AVL")
        ok = True
        for passo in range(300):
            k = "p" + str(rnd.randint(0, 40))
            op = rnd.randint(0, 6)
            if op <= 1:
                it = novo(k, tipo=rnd.randint(1, 10), estoque=rnd.randint(0, 9), custo=1.0, venda=2.0)
                ok = ok and (abb.insere(it) == avl.insere(it))
            elif op == 2:
                ok = ok and (abb.remover(k) == avl.remover(k))
                ok = ok and ((abb.item == None) == (avl.item == None))
                if abb.item != None:
                    ok = ok and (abb.item == avl.item)
            elif op == 3:
                q = rnd.randint(-1, 5)
                ok = ok and (abb.registraVenda(k, q) == avl.registraVenda(k, q))
            elif op == 4:
                ok = ok and (abb.consulta(k) == avl.consulta(k))
                ok = ok and (abb.opStatus() == avl.opStatus())
            elif op == 5:
                it = novo(k, tipo=rnd.randint(1, 10), estoque=rnd.randint(0, 9), custo=3.0, venda=6.0)
                ok = ok and (abb.atualiza(it) == avl.atualiza(it))
            else:
                p = rnd.choice([0, 5, 10, -20])
                executa(lambda: abb.reajustePercentual(p))
                executa(lambda: avl.reajustePercentual(p))
            ok = ok and (abb.totalItens() == avl.totalItens())
        # todos os relatórios devem ser iguais
        for f in ["relatorioEstoqueTotal", "relatorioProdutosEsgotados", "relatorioQuantidadeVendida",
                  "relatorioTotalBruto", "relatorioTotalLiquido", "mostra"]:
            ok = ok and (executa(lambda: getattr(abb, f)()) == executa(lambda: getattr(avl, f)()))
        for t in range(1, 11):
            ok = ok and (executa(lambda: abb.relatorioEstoqueTipo(t)) == executa(lambda: avl.relatorioEstoqueTipo(t)))
        for limite in [0, 1, 5, 100]:
            ok = ok and (executa(lambda: abb.relatorioProdutosEstoqueBaixo(limite)) == executa(lambda: avl.relatorioProdutosEstoqueBaixo(limite)))
        verifica(ok, "ABB e AVL diferentes na semente " + str(semente) + " (300 operações aleatórias)")
    fim_secao(ini)


# ----------------------------------------------------------------------
# Execução
# ----------------------------------------------------------------------

def main() -> None:
    teste_tipos_e_constantes()

    for nome in NOMES_ARVORES:
        teste_arvore_nova(nome)
        teste_insercao(nome)
        teste_remocao(nome)
        teste_consulta(nome)
        teste_atualiza(nome)
        teste_vendas(nome)
        teste_relatorios(nome)
        teste_reajuste_e_reinicio(nome)
        teste_interface(nome)

    teste_abb_especifico()
    teste_avl_especifico()
    teste_escolha_da_arvore()
    teste_menu_principal("1", "ABB")
    teste_menu_principal("2", "AVL")
    teste_equivalencia()

    for nome in NOMES_ARVORES:
        teste_aleatorio(nome)
    for nome in NOMES_ARVORES:
        teste_exaustivo(nome)

    print("\n" + "=" * 60)
    print("Total de testes: " + str(total))
    print("Passaram:        " + str(total - falhas))
    print("Falharam:        " + str(falhas))
    if falhas == 0:
        print("RESULTADO: TODOS OS TESTES PASSARAM")
        sys.exit(0)
    print("RESULTADO: HÁ FALHAS")
    sys.exit(1)


if __name__ == "__main__":
    main()