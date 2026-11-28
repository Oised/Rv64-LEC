import ir as ir
from backend_api import REGISTERS, CFG, BasicBlock

CONDITIONAL_BRANCHES = (ir.Beq, ir.Bne, ir.Blt, ir.Bge, ir.Beqz, ir.Bnez)
TERMINATORS = (ir.Jump, ir.Return)

def build_cfg(function):
    # Construir o grafo de fluxo de controle (CFG) a partir da função fornecida.
    instructions = function.instructions
    
    # Se não houver instruções, retorna a CFG vazia.
    if not instructions:
        return CFG(function=function, blocks={}, entry=None)

    # Identificar os índices de início dos blocos básicos.
    label_starts = {
        instruction.label: index 
        for index, instruction in enumerate(instructions)
        if isinstance(instruction, ir.LabelInstr)
    }
    
    # Início de cada bloco: entrada, labels e instruções após controle.
    start_indices = {0}
    start_indices.update(label_starts.values())

    # Identificar os blocos básicos e seus sucessores.
    for index, instruction in enumerate(instructions):
        if isinstance(instruction, CONDITIONAL_BRANCHES):

            # Verificar se o rótulo de destino existe.
            if instruction.target not in label_starts:
                raise ValueError("branch aponta para um label inexistente")

            # Adicionar o índice do bloco de destino e o próximo índice como possíveis inícios de blocos.
            start_indices.add(label_starts[instruction.target])

            # Adicionar o próximo índice como possível início de bloco, se houver instruções restantes.
            if index + 1 < len(instructions):
                start_indices.add(index + 1)

        # Verificar se a instrução é um salto incondicional.
        elif isinstance(instruction, ir.Jump):

            # Verificar se o rótulo de destino existe.
            if instruction.target not in label_starts:
                raise ValueError("jump aponta para um label inexistente")

            # Adicionar o índice do bloco de destino como possível início de bloco.
            start_indices.add(label_starts[instruction.target])

            # Adicionar o próximo índice como possível início de bloco, se houver instruções restantes.
            if index + 1 < len(instructions):
                start_indices.add(index + 1)

        # Verificar se a instrução é um retorno.
        elif isinstance(instruction, ir.Return):

            # Adicionar o próximo índice como possível início de bloco, se houver instruções restantes.
            if index + 1 < len(instructions):
                start_indices.add(index + 1)

    # Ordenar os índices de início dos blocos básicos.  
    start_indices = sorted(start_indices)


    # Criar os blocos básicos com base nos índices de início identificados.
    blocks = {
        start: BasicBlock(
        start = start, 
        stop = next_start
        )
        # Iterar sobre os pares de índices de início e próximo índice para criar os blocos básicos.
        for start, next_start in zip(start_indices, start_indices[1:] + [len(instructions)])
    }

    # Identificar os sucessores e predecessores de cada bloco básico.
    for start, block in blocks.items():
        last_index = block.stop - 1
        last_instruction = instructions[last_index]

        # Verificar o tipo da última instrução do bloco básico e determinar os sucessores.
        if isinstance(last_instruction, ir.Return):
            continue
        
        # Se a última instrução for um salto incondicional, adicionar o bloco de destino como sucessor.
        if isinstance(last_instruction, ir.Jump):
            block.successors.add(label_starts[last_instruction.target])
        
        # Se a última instrução for uma instrução de ramificação condicional, adicionar o bloco de destino e o próximo bloco como sucessores.
        elif isinstance(last_instruction, CONDITIONAL_BRANCHES):
            block.successors.add(label_starts[last_instruction.target])

            # Adicionar o próximo bloco como sucessor, se houver instruções restantes.
            if block.stop < len(instructions):
                block.successors.add(block.stop)

        # Se a última instrução não for um salto ou ramificação, adicionar o próximo bloco como sucessor, se houver instruções restantes.
        elif block.stop < len(instructions):
            block.successors.add(block.stop)

    # Identificar os predecessores de cada bloco básico com base nos sucessores.
    for block in blocks.values():
        for successor in block.successors:
            blocks[successor].predecessors.add(block.start)
    
    return CFG(
        function = function,
        blocks = blocks,
        entry = 0,
    )