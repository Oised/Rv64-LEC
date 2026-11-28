import ir as ir
from backend_api import REGISTERS, CFG, InstructionLiveness, Liveness

def solve_liveness(cfg):
    block_use = {}
    block_def = {}
    live_in = {start: set() for start in cfg.blocks}
    live_out = {start: set() for start in cfg.blocks}

    # Calcular os conjuntos de uso e definição para cada bloco básico.
    for start, block in cfg.blocks.items():
        use = set()
        defs = set()
        
        # Iterar sobre as instruções do bloco básico para identificar os vregs usados e definidos.
        for index in range(block.start, block.stop):
            instruction = cfg.function.instructions[index]
            use.update(ir.uses(instruction) - defs)
            defs.update(ir.defs(instruction))

        # Armazenar os conjuntos de uso e definição para o bloco básico.
        block_use[start] = use
        block_def[start] = defs

    changed = True

    # Calcula use[B] e def[B] para cada bloco.
    # Resolve as equações de liveness até atingir ponto fixo.
    while changed:
        # Iterar sobre os blocos básicos em ordem reversa para propagar a informação de liveness.
        changed = False

        # Faz uma passagem reversa pelos blocos para propagar os conjuntos.
        for start, block in reversed(list(cfg.blocks.items())):
            old_live_in = live_in[start].copy()
            old_live_out = live_out[start].copy()

            # out[B] = união de in[S] para cada sucessor S.
            live_out[start] = set()
            for succ in block.successors:
                live_out[start].update(live_in[succ])

            # in[B] = use[B] ∪ (out[B] - def[B]).
            live_in[start] = block_use[start].union(live_out[start] - block_def[start])

            # Verificar se houve mudanças nos conjuntos de liveness para determinar se é necessário continuar iterando.
            if old_live_in != live_in[start] or old_live_out != live_out[start]:
                changed = True
    
    return Liveness(
        live_in=live_in,
        live_out=live_out,
    )

def solve_instruction_liveness(cfg, liveness):
    # Calcular a liveness para cada instrução com base na liveness dos blocos básicos.
    instruction_live_in = {}
    instruction_live_out = {}

    # Iterar sobre os blocos básicos para propagar a informação de liveness para cada instrução.
    for start, block in cfg.blocks.items():
        live_out_block = liveness.live_out[start].copy()

        # Iterar sobre as instruções do bloco básico em ordem reversa para calcular live_in e live_out para cada instrução.
        for index in reversed(range(block.start, block.stop)):
            instruction = cfg.function.instructions[index]
            instruction_live_out[index] = live_out_block.copy()
            instruction_live_in[index] = ir.uses(instruction).union(live_out_block - ir.defs(instruction))
            live_out_block = instruction_live_in[index]

    return InstructionLiveness(
        before=instruction_live_in,
        after=instruction_live_out
    )
