"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness
import ir as I

def build_interference(cfg, points, ranges):
    # Um vértice por LR encontrado. Isso inclui vértices isolados.
    graph = {lr: set() for lr in set(ranges.values())}

    def connect(left, right):
        # Adiciona uma aresta simetrica sem permitr autoarestas
        if left == right:
            return

        graph[left].add(right) # Adiciona right ao conjunto de adjacência de left
        graph[right].add(left) # Adiciona left ao conjunto de adjacência de right

    # Formar clique com todos os LRs vivos no before da entrada
    if cfg.entry is not None: # Se houver um bloco de entrada, conecta todos os LRs vivos no before da entrada
        entry = cfg.blocks[cfg.entry]
        entry_lrs = { # Cria um conjunto de LRs vivos no before da entrada
            ranges[(entry.start, "before", vreg)]
            for vreg in points.before[entry.start]
        }

        entry_lrs = list(entry_lrs) # Converte o conjunto de LRs vivos no before da entrada em uma lista para poder iterar sobre eles
        for i in range(len(entry_lrs)): # Para cada LR vivo no before da entrada, conecta-o com todos os outros LRs vivos no before da entrada
            for j in range(i + 1, len(entry_lrs)):
                connect(entry_lrs[i], entry_lrs[j])

    # adicionar interferencia produzida pelas definicoes
    for i, ins in enumerate(cfg.function.instructions): # Para cada instrução, se um vreg é definido na instrução, ele interfere com todos os vregs vivos depois da instrução.
        for destination in I.defs(ins): # Para cada vreg definido na instrução, conecta-o com todos os vregs vivos depois da instrução
            destination_lr = ranges[i, "after", destination] 

            for vreg in points.after[i]: 
                live_lr = ranges[i, "after", vreg] # associa o vreg vivo depois da instrução ao LR correspondente

                # "Move" permite que destino e fonte compartilhem local
                if isinstance(ins, I.Move) and vreg == ins.src:
                    continue

                connect(destination_lr, live_lr)

    return graph