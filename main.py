from _pyrepl import readline
import math
import random

#CALCULOS
def distancia_ponto(c1, c2):
    x = c1.x - c2.x
    y = c1.y - c2.y
    a = x**2 + y**2
    return math.sqrt(a)

def calcular_custo_total(solucao, lista_clientes):
    # Cria um dicionário para busca rápida do objeto Cliente pelo ID
    clientes_dict = {c.id: c for c in lista_clientes}
    distancia_total = 0

    for rota in solucao:
        # Percorre a rota par a par (origem e destino)
        for i in range(len(rota) - 1):
            origem = clientes_dict[rota[i]]
            destino = clientes_dict[rota[i + 1]]
            # Soma a distância Euclidiana entre os pontos
            distancia_total += distancia_ponto(origem, destino)

    return distancia_total
#___________________________________________________________________________________________________________________________________________
#VALIDACOES

#para as instancias Solomon Benchmark uma unidade de distância é igual a uma unidade de tempo, por isso a conta da chegada
def verificacao_tempo_valido( cliente , proximo_cliente, tempo_atual):
    #calcula se com o tempo que está a entrega, se eu vou conseguir fazer a entrega para o proximo cliente
    chegada_cliente = tempo_atual + distancia_ponto(cliente, proximo_cliente)

    #max entre chegada cliente e ready time do proximo cliente
    inicio_entrega = max(chegada_cliente, proximo_cliente.ready_time)

    #não consegue entregar
    if inicio_entrega > proximo_cliente.due_date: return False, None

    #consegue entregar
    tempo_fim = inicio_entrega + proximo_cliente.service_time
    return True, tempo_fim

def validar_solucao(solucao):
    todos_clientes = []
    for rota in solucao:
        # Remove o depósito (1) para contar apenas os clientes
        clientes_na_rota = [c for c in rota if c != 1]
        todos_clientes.extend(clientes_na_rota)

    total = len(todos_clientes)
    unicos = len(set(todos_clientes))
    return total, unicos


def validar_rota(rota_ids, lista_clientes, capacidade):
    # Transforma a lista em dicionário para busca segura por ID
    c_dict = {c.id: c for c in lista_clientes}

    carga = 0
    tempo_atual = 0
    # O primeiro ID da lista é o ponto de partida (Depósito)
    local_atual = c_dict[rota_ids[0]]

    for i in range(1, len(rota_ids)):
        # Busca o objeto cliente usando o ID que está na lista rota_ids
        cliente = c_dict[rota_ids[i]]

        # 1. Checa Capacidade
        if cliente.id != deposito.id:
            carga += cliente.demanda
            if carga > capacidade:
                return False, 0

        # 2. Checa Janela de Tempo
        dist = distancia_ponto(local_atual, cliente)
        chegada = tempo_atual + dist
        inicio_entrega = max(chegada, cliente.ready_time)

        if inicio_entrega > cliente.due_date:
            return False, 0

        tempo_atual = inicio_entrega + cliente.service_time
        local_atual = cliente

    return True, tempo_atual

#___________________________________________________________________________________________________________________________________________
#CONSTRUCAO ROTA

#construindo rotas
def construindo_rotas(clientes, capacidade, frota):
    clientes_nao_atendidos = sorted(clientes[1:], key=lambda cliente: cliente.due_date )
    rotas = []
    while clientes_nao_atendidos and len(rotas) < frota:
        rota = [clientes[0].id]
        carga = 0
        tempo = 0
        local_atual = clientes[0]

        while True:
            candidatos = []

            for cliente in clientes_nao_atendidos:
                if carga + cliente.demanda > capacidade:
                    continue #passa para o proximo cliente
                viavel, tempo_usado = verificacao_tempo_valido(local_atual, cliente, tempo)
                if not viavel:
                    continue

                dist = distancia_ponto(local_atual, cliente)
                espera = max(0, cliente.ready_time - (tempo + dist))
                alfa = 0.7 * dist + 0.3 * espera + random.uniform(0, 0.5)

                candidatos.append((alfa, cliente, tempo_usado))

                if not candidatos:
                    break

                candidatos.sort(key=lambda x: x[0])
                k = min(3, len(candidatos))
                top_k = candidatos[:k]

                score_alfa, cliente_escolhido, tempo = random.choice(top_k)

                candidatos.append((alfa, cliente, tempo_usado))

            if not candidatos:
                break

            score_alfa, cliente_escolhido, tempo = min(candidatos, key=lambda x: x[0])
            #rota armazena o id do cliente escolhido
            rota.append(cliente_escolhido.id)
            carga += cliente_escolhido.demanda
            local_atual = cliente_escolhido
            clientes_nao_atendidos.remove(cliente_escolhido)

        rota.append(deposito.id)
        rotas.append(rota)
    return rotas

#___________________________________________________________________________________________________________________________________________
#Variable Neighborhood Search

def random_swap(solucao, clientes_dict, capacidade):
    s_nova = [list(r) for r in solucao]

    # Tentativas para encontrar uma troca viável
    for _ in range(50):
        idx_r1, idx_r2 = random.sample(range(len(s_nova)), 2)
        r1, r2 = s_nova[idx_r1], s_nova[idx_r2]

        if len(r1) <= 2 or len(r2) <= 2: continue

        # Escolhe um cliente aleatório de cada (evitando o depósito nas pontas)
        i = random.randint(1, len(r1) - 2)
        j = random.randint(1, len(r2) - 2)

        # Troca temporária
        r1[i], r2[j] = r2[j], r1[i]

        # Validação
        v1, _ = validar_rota(r1, clientes_dict, capacidade)
        v2, _ = validar_rota(r2, clientes_dict, capacidade)

        if v1 and v2:
            return s_nova  # Troca bem sucedida
        else:
            # Desfaz se for inviável
            r1[i], r2[j] = r2[j], r1[i]

    return solucao  # Retorna original se não achar troca viável


def random_relocate(solucao, clientes_dict, capacidade):
    s_nova = [list(r) for r in solucao]

    for _ in range(50):
        # Sorteia rota de origem e cliente
        idx_r_origem = random.randint(0, len(s_nova) - 1)
        r_origem = s_nova[idx_r_origem]
        if len(r_origem) <= 2: continue

        idx_c = random.randint(1, len(r_origem) - 2)
        cliente_id = r_origem.pop(idx_c)

        # Sorteia rota de destino e posição de inserção
        idx_r_destino = random.randint(0, len(s_nova) - 1)
        r_destino = s_nova[idx_r_destino]
        pos_ins = random.randint(1, len(r_destino) - 1)

        r_destino.insert(pos_ins, cliente_id)

        # Validação de ambas as rotas afetadas
        v1, _ = validar_rota(r_origem, clientes_dict, capacidade)
        v2, _ = validar_rota(r_destino, clientes_dict, capacidade)

        if v1 and v2:
            return [r for r in s_nova if len(r) > 2]  # Remove rotas vazias
        else:
            # Desfaz a operação
            r_destino.pop(pos_ins)
            r_origem.insert(idx_c, cliente_id)

    return solucao


def random_2opt(solucao, clientes_dict, capacidade):
    s_nova = [list(r) for r in solucao]

    for _ in range(50):
        idx_r = random.randint(0, len(s_nova) - 1)
        rota = s_nova[idx_r]
        if len(rota) < 4: continue  # Precisa de pelo menos 2 clientes + depósitos

        # Seleciona dois índices para inverter o trecho entre eles
        i, j = sorted(random.sample(range(1, len(rota) - 1), 2))

        # Inverte o segmento rota[i:j+1]
        rota[i:j + 1] = rota[i:j + 1][::-1]

        # Validação (a capacidade não muda no 2-opt, mas o tempo sim)
        viavel, _ = validar_rota(rota, clientes_dict, capacidade)

        if viavel:
            return s_nova
        else:
            # Desfaz a inversão
            rota[i:j + 1] = rota[i:j + 1][::-1]

    return solucao

def shake(solucao, k, clientes, capacidade):
    s_nova = [rota[:] for rota in solucao]  # Copia a solução atual

    if k == 1:
        # Vizinhança 1: Relocate Aleatório (Move um cliente)
        s_nova = random_relocate(s_nova, clientes, capacidade)
    elif k == 2:
        # Vizinhança 2: Swap Aleatório (Troca dois clientes)
        s_nova = random_swap(s_nova, clientes, capacidade)
    elif k == 3:
        # Vizinhança 3: 2-Opt Aleatório (Inverte um segmento)
        s_nova = random_2opt(s_nova, clientes, capacidade)

    return s_nova

def busca_local(solucao, k, clientes_dict, capacidade):
    # Simplificação: Tenta o melhor Relocate na vizinhança k
    if k == 1:
        for r_origem in solucao:
            if len(r_origem) <= 3: continue
            for i in range(1, len(r_origem)-1):
                c_id = r_origem.pop(i)
                for r_dest in solucao:
                    for pos in range(1, len(r_dest)):
                        r_dest.insert(pos, c_id)
                        v_o, _ = validar_rota(r_origem, clientes_dict, capacidade)
                        v_d, _ = validar_rota(r_dest, clientes_dict, capacidade)
                        if v_o and v_d: return solucao # Retorna a primeira melhoria (First Fit)
                        r_dest.pop(pos)
                r_origem.insert(i, c_id)
    return solucao


def eliminar_rota_menor(solucao, clientes, capacidade):
    if len(solucao) <= 1: return solucao

    s_nova = [list(r) for r in solucao]
    # 1. Encontra a rota com menos clientes para tentar eliminar
    idx_alvo = min(range(len(s_nova)), key=lambda i: len(s_nova[i]))
    rota_removida = s_nova.pop(idx_alvo)

    # 2. Clientes que ficaram "sem teto"
    id_deposito = clientes[0].id
    clientes_para_reindexar = [c_id for c_id in rota_removida if c_id != id_deposito]

    # 3. Tenta reinserir esses clientes nas rotas que sobraram
    # Se a restauração conseguir alocar todos sem criar novas rotas, o custo cai muito
    sol_tentativa = restaurar_viabilidade(s_nova, clientes, capacidade)

    # Se o número de rotas realmente diminuiu, aceitamos
    if len(sol_tentativa) < len(solucao):
        return sol_tentativa
    return solucao


def vns_improvement(solucao, clientes, capacidade, max_k=4):
    s = [list(r) for r in solucao]
    k = 1

    while k <= max_k:
        # 1. Shake (Perturbação)
        if k == 4:
            # Tenta eliminar uma rota inteira
            s_linha = eliminar_rota_menor(s, clientes, capacidade)
        else:
            s_linha = shake(s, k, clientes, capacidade)

        # 2. Local Search (Refinamento)
        s_duas_linhas = busca_local(s_linha, k, clientes, capacidade)

        # 3. Decisão baseada em custo
        custo_novo = calcular_custo_total(s_duas_linhas, clientes)
        custo_atual = calcular_custo_total(s, clientes)

        if custo_novo < custo_atual - 0.01:
            s = s_duas_linhas

        else:
            k += 1

    return s

#___________________________________________________________________________________________________________________________________________
#SCATTER SEARCH

def build_reference_set(populacao, b2, clientes):
    # Calcula o custo de todas e ordena
    populacao_custo = []
    for sol in populacao:
        populacao_custo.append((calcular_custo_total(sol, clientes), sol))

    populacao_custo.sort(key=lambda x: x[0])
    # Retorna apenas as b2 melhores soluções (sem o valor do custo)
    return [sol for custo, sol in populacao_custo[:b2]]


def restaurar_viabilidade(solucao_parcial, clientes, capacidade):
    # Cria a lista de IDs que já estão nas rotas
    ids_na_solucao = set()
    for rota in solucao_parcial:
        ids_na_solucao.update(rota)

    # Filtra os clientes que não estão na solução (excluindo o depósito)
    # Aqui é onde a variável 'clientes_faltantes' é definida
    clientes_faltantes = [c for c in clientes[1:] if c.id not in ids_na_solucao]

    # Opcional: Ordenar por due_date ajuda a inserir os mais urgentes primeiro
    clientes_faltantes.sort(key=lambda c: c.due_date)

    # Para evitar o erro de IndexError que resolvemos antes
    c_dict = {c.id: c for c in clientes}

    # LOOP DE INSERÇÃO:
    for cliente in clientes_faltantes:
        melhor_pos = None
        melhor_custo_insercao = float('inf')

        for r_idx, rota in enumerate(solucao_parcial):
            # Tenta inserir em cada posição possível da rota existente
            for i in range(1, len(rota)):
                rota_teste = rota[:i] + [cliente.id] + rota[i:]

                # Valida se a inserção é viável (Tempo e Carga)
                viavel, _ = validar_rota(rota_teste, clientes, capacidade)

                if viavel:
                    # Calcula o aumento de custo (Distância)
                    d1 = distancia_ponto(c_dict[rota[i - 1]], c_dict[cliente.id])
                    d2 = distancia_ponto(c_dict[cliente.id], c_dict[rota[i]])
                    d_original = distancia_ponto(c_dict[rota[i - 1]], c_dict[rota[i]])
                    aumento = d1 + d2 - d_original

                    if aumento < melhor_custo_insercao:
                        melhor_custo_insercao = aumento
                        melhor_pos = (r_idx, i)

        # Insere na melhor posição ou abre nova rota se necessário
        if melhor_pos:
            solucao_parcial[melhor_pos[0]].insert(melhor_pos[1], cliente.id)
        else:
            # Caso não caiba em nenhuma rota existente, cria uma nova: [Depósito, Cliente, Depósito]
            id_deposito = clientes[0].id
            solucao_parcial.append([id_deposito, cliente.id, id_deposito])

    return solucao_parcial


def recombine_set_covering(pool_de_solucoes, clientes, capacidade):

    # Coleta todas as rotas únicas de todas as soluções no pool
    todas_as_rotas = []
    vistas = set()
    for sol in pool_de_solucoes:
        for rota in sol:
            # Transforma em tupla para ser 'hashable' e evitar duplicatas
            rota_tuple = tuple(rota)
            if rota_tuple not in vistas:
                todas_as_rotas.append(rota)
                vistas.add(rota_tuple)

    # Ordena as rotas pelo custo (distância) - as mais curtas primeiro
    # Usamos uma função lambda para calcular o custo individual de cada rota
    todas_as_rotas.sort(key=lambda r: calcular_custo_total([r], clientes))

    solucao_recombinada = []
    clientes_atendidos = set()
    id_deposito = clientes[0].id

    # Seleção Gulosa: Pega as melhores rotas que não conflitam entre si
    for rota in todas_as_rotas:
        clientes_na_rota = set(c for c in rota if c != id_deposito)

        # Se nenhum cliente desta rota já foi atendido por outra rota selecionada
        if not (clientes_na_rota & clientes_atendidos):
            solucao_recombinada.append(list(rota))
            clientes_atendidos.update(clientes_na_rota)

    # Restauração: Se algum cliente ficou de fora, insere ele usando a lógica gulosa
    if len(clientes_atendidos) < len(clientes) - 1:
        solucao_recombinada = restaurar_viabilidade(solucao_recombinada, clientes, capacidade)

    # Melhoria Final: aplica a busca vns
    solucao_final = vns_improvement(solucao_recombinada, clientes, capacidade)

    return solucao_final




def scatter_search(clientes, b2, max_iter, capacidade, frota):
    # Gerar b2 soluções iniciais e melhorar com VNS
    populacao_inicial = []
    for _ in range(100):  # Gera candidatos
        sol = construindo_rotas(clientes, capacidade, frota)
        populacao_inicial.append(vns_improvement(sol, clientes, capacidade))

    # Build RefSet
    refset = build_reference_set(populacao_inicial, b2, clientes)
    best_sol = refset[0]

    i = 0
    while i < max_iter:
        novas_solucoes = []
        # Combina todos os pares do RefSet
        for idx1 in range(len(refset)):
            for idx2 in range(idx1 + 1, len(refset)):

                # Cria parciais a partir dos comuns
                sol_parcial = [list(rota) for rota in refset[idx1]]
                sol_completa = restaurar_viabilidade(sol_parcial, clientes, capacidade)

                # Melhorar com VNS
                sol_melhorada = vns_improvement(sol_completa, clientes, capacidade)
                novas_solucoes.append(sol_melhorada)

                pool_atual = refset + novas_solucoes
                sol_unica_recombinada = recombine_set_covering(pool_atual, clientes, capacidade)



        # Update RefSet (Escolhe as b2 melhores entre atuais e novas)
        pool_para_update = pool_atual + [sol_unica_recombinada]
        refset = build_reference_set(pool_para_update, b2, clientes)


        # Update Best
        if calcular_custo_total(refset[0], clientes) < calcular_custo_total(best_sol, clientes):
            best_sol = refset[0]
            print(f"Iteração {i}: Novo Melhor Custo = {calcular_custo_total(best_sol, clientes):.2f}")

        i += 1
    return best_sol

#________________________________________________________________________________________
#LENDO INSTANCIAS
#construindo instancias a partir do arquivo
from cliente import Cliente
with open("c101.txt", "r", encoding="utf-8") as instancia:
    linhas = [linha.strip() for linha in instancia.readlines()]
    (frota, capacidade) = linhas[4].split()
    frota = int(frota)
    capacidade = int(capacidade)
    clientes = []
    for linha in linhas[9 + 1:]:
        dados = list((map(int,linha.split())))
        cliente = Cliente( dados[0], dados[1], dados[2], dados[3], dados[4], dados[5], dados[6])
        clientes.append(cliente)


#________________________________________________________________________________________

deposito = clientes[0]
rotas = [ ]
refset = []
for i in range(100):
    rota = construindo_rotas(clientes, capacidade, frota)
    refset.append(rota)

print(refset)

TAMANHO_REFSET = 10  # b2 no seu algoritmo
MAX_ITERACOES = 5

print(f"--- Iniciando Scatter Search para VRPTW ---")
print(f"Instância: C101 | Clientes: {len(clientes) - 1} | Capacidade: {capacidade}")

# Esta função agora engloba a geração inicial, o VNS e as combinações
melhor_solucao = scatter_search(
    clientes=clientes,
    b2=TAMANHO_REFSET,
    max_iter=MAX_ITERACOES,
    capacidade=capacidade,
    frota=frota
)

# 3. Exibição dos Resultados Finais
print("\n" + "=" * 30)
print("RESULTADO FINAL DA META-HEURÍSTICA")
print(f"Custo Total (Distância): {calcular_custo_total(melhor_solucao, clientes):.2f}")

total, unicos = validar_solucao(melhor_solucao)
print(f"Clientes Atendidos: {total} (Únicos: {unicos})")

print("\nEstrutura das Rotas:")
for idx, rota in enumerate(melhor_solucao):
    print(f"Veículo {idx + 1}: {rota}")
print("=" * 30)