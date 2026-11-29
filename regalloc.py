"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness
from collections import deque

def allocate(graph, registers=REGISTERS, *, trace=None):
    """Colore o grafo de interferência com os registradores do pool."""

    # K = número de cores disponíveis (tamanho do pool de registradores)
    k = len(registers)

    # Fazemos uma copia da adjacência para não perdermos o grafo original
    # Descartamos autoarestas e vizinos não vértices
    adjacency = {
        node: {other for other in neighbors if other != node and other in graph}
        for node, neighbors in graph.items()
    }

    # Quantidade de vizinhos que ainda não foram removidos
    # Começa igual ao grau original e diminui a cada remoção
    degree = {node: len(neighbors) for node, neighbors in adjacency.items()}

# simplify
    # Objetivo: descobrir uma ordem de remoção e empilhá-la
    # Regra: se existe um nó de grau residual < K, ele é removido
    # Só quando nenhum nó satisfaz isso é que removemos um "candidato potencial a spill", para a simplificação poder continuar

    removed = set()
    stack = []  # pilha de remoção: o último removido é o primeiro a ser colorido

    # Fila de nós de grau baixo (< K). Evita varrer o grafo inteiro a cada passo
    low = deque(node for node in adjacency if degree[node] < k)
    queued = set(low)  # impede enfileirar o mesmo nó duas vezes

    while len(removed) < len(adjacency):
        if low:
            # Caso normal: há um nó de grau < K. Remoção "segura"
            node = low.popleft()
            potential = False
        else:
            # Todos os nós restantes têm grau >= K: nenhum tem cor garantida. Escolhe-se um candidato potencial a spill
            # Heurística simples:
            # O de maior grau residual (remover ele alivia mais os vizinhos)
            # Isso ainda não decide o spill; só permite continuar simplificando
            node = max(
                (n for n in adjacency if n not in removed),
                key=degree.__getitem__,
            )
            potential = True

        # "Remove" o nó do grafo e o empilha para a fase select
        removed.add(node)
        stack.append(node)

        if trace is not None:
            # registra a ordem de remoção e se o nó foi removido como candidato potencial
            trace.append((node, potential))

        # Remover o nó reduz em 1 o grau residual dos vizinhos que ainda estão no grafo
        # Se algum cair abaixo de K, passa a ser removível e entra na fila
        for neighbor in adjacency[node]:
            if neighbor in removed:
                continue
            degree[neighbor] -= 1
            if degree[neighbor] < k and neighbor not in queued:
                queued.add(neighbor)
                low.append(neighbor)

# select
    # Objetivo: atribuir cores desempilhando
    # Vizinhos removidos depois do nó já foram recolocados e têm decisão
    # Eles são os que contaram no grau residual do nó (< K), então sobra cor livre
    # Vizinhos removidos antes serão coloridos depois e levarão este nó em conta
    colors = {}
    for node in reversed(stack):
        # Cores indisponíveis: as usadas pelos vizinhos já reintroduzidos
        # Vizinhos marcados para spill (None) não ocupam cor nenhuma
        used = {
            colors[neighbor]
            for neighbor in adjacency[node]
            if colors.get(neighbor) is not None
        }

        # Atribui a primeira cor livre para todos os nós
        # O spill só é decidido aqui, se nenhuma cor está disponível, vira None
        # (o LR fica em memória; load/store ficam por conta do emissor)
        colors[node] = next((reg for reg in registers if reg not in used), None)

    return {node: colors[node] for node in graph}