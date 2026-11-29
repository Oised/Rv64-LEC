"""Construa os LRs globais da função. Consulte ENUNCIADO.pdf."""
import ir as I

def build_live_ranges(cfg, points):
    # Uso de Union-Find para construir os LRs globais da função.
    # Cada ponto de programa é representado por um nó na estrutura Union-Find.\
    parent = {}

    def find(point): # Encontra o representante do ponto de programa na estrutura Union-Find.
        if point not in parent:
            parent[point] = point

        if parent[point] != point:
            parent[point] = find(parent[point])

        return parent[point]

    def union(point_a, point_b): # Une os conjuntos de pontos de programa representados por point_a e point_b na estrutura Union-Find.
        root_a = find(point_a)
        root_b = find(point_b)

        if root_a != root_b:
            parent[root_b] = root_a

    point_set = set()

    for i, ins in enumerate(cfg.function.instructions): # Adiciona todos os pontos de programa (antes e depois de cada instrução) ao conjunto de pontos de programa.
        for vreg in points.before[i]: # Adiciona os vregs vivos antes da instrução ao conjunto de pontos de programa.
            point_set.add((i, "before", vreg))

        for vreg in points.after[i]: # Adiciona os vregs vivos depois da instrução ao conjunto de pontos de programa.
            point_set.add((i, "after", vreg))

        for vreg in I.defs(ins): # Presenca de definicoes mortas
            point_set.add((i, "after", vreg))

    for point in point_set: # Inicializa todos os pontos de programa no Union-Find
        find(point)

    for i, ins in enumerate(cfg.function.instructions): # Para cada instrução, se um vreg é usado antes e depois da instrução, ele é vivo. 
        defined = I.defs(ins)                           # Se ele não for definido na instrução, então ele é adicionado ao conjunto de pontos de programa vivos antes e depois da instrução.

        for vreg in points.before[i] & points.after[i]: # Se um vreg é usado antes e depois da instrução, ele é vivo
            if vreg not in defined:
                union((i, "before", vreg), (i, "after", vreg))

    for block in cfg.blocks.values(): # Para cada bloco básico, se um vreg é vivo no final do bloco e no início do próximo bloco, ele é vivo.
        for i in range(block.start, block.stop - 1):
            common = points.after[i] & points.before[i + 1]

            for vreg in common: # Se estiver vivo no final do bloco e no início do próximo bloco, ele é vivo
                union((i, "after", vreg), (i + 1, "before", vreg))

    for block in cfg.blocks.values(): # Para cada bloco básico, se um vreg é vivo no final do bloco e no início do próximo bloco, ele é vivo.
        last_index = block.stop - 1

        for successor_id in block.successors: # Para cada bloco sucessor, se um vreg é vivo no final do bloco e no início do próximo bloco, ele é vivo.
            successor = cfg.blocks[successor_id]
            common = (
                points.after[last_index] 
                & points.before[successor.start]
            )

            for vreg in common: # Ele é vivo
                union((last_index, "after", vreg), (successor.start, "before", vreg))


    # Cada componente conexo vira um LR distinto.
    lr_by_component = {}
    lr_by_point = {}
    next_lr_id = 0

    for point in point_set: # Para cada ponto de programa, encontra o representante do ponto de programa na estrutura Union-Find.
        root = find(point)  # Se o representante ainda não estiver no dicionário lr_by_component, cria um novo LR para ele. Em seguida, associa o ponto de programa ao LR correspondente no dicionário lr_by_point.

        if root not in lr_by_component: # Cria um novo LR para o representante do ponto de programa na estrutura Union-Find.
            lr_by_component[root] = I.VReg(
                cfg.function.function,
                next_lr_id,
            )
            next_lr_id += 1

        lr_by_point[point] = lr_by_component[root] # Associa o ponto de programa ao LR correspondente no dicionário lr_by_point.

    return lr_by_point  # retorna o dicionário que associa cada ponto de programa ao LR correspondente.  
    
