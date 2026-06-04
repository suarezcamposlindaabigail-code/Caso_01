"""
solver.py  –  Resolución del problema de Cross-Docking
Implementa:
  1. Enumeración completa  (óptimo, viable para R!*S! ≤ ~40320)
  2. Heurística RS1-SS1    (buena solución para instancias grandes)
"""

from itertools import permutations


# ────────────────────────────────────────────────────────────
#  Helpers
# ────────────────────────────────────────────────────────────

def _rik(r_data, i, k):
    return r_data.get(i, {}).get(k, 0)


def _sjk(s_data, j, k):
    return s_data.get(j, {}).get(k, 0)


def _assign_products(r_seq, s_seq, r_data, s_data, R, S, N):
    """
    Asigna productos x[i][j][k] dado un orden de camiones.
    Estrategia greedy: para cada camión de salida (en orden),
    asignar desde los camiones de entrada (en orden) lo que se pueda.
    """
    remaining_r = {i: {k: _rik(r_data, i, k) for k in range(1, N + 1)}
                   for i in range(1, R + 1)}
    remaining_s = {j: {k: _sjk(s_data, j, k) for k in range(1, N + 1)}
                   for j in range(1, S + 1)}
    x = {}

    for j in s_seq:
        for i in r_seq:
            for k in range(1, N + 1):
                amt = min(remaining_r[i][k], remaining_s[j][k])
                if amt > 0:
                    x[(i, j, k)] = x.get((i, j, k), 0) + amt
                    remaining_r[i][k] -= amt
                    remaining_s[j][k] -= amt
    return x


def _compute_makespan(r_seq, s_seq, r_data, s_data, R, S, N, D, V):
    """
    Calcula el makespan para una secuencia dada.
    Retorna (makespan, c, F, d, L)
    """
    x = _assign_products(r_seq, s_seq, r_data, s_data, R, S, N)

    # ── Tiempos de camiones de entrada ──
    c = {}   # tiempo de entrada al muelle de recepción
    F_in = {}   # tiempo de salida del muelle de recepción

    t = 0
    for i in r_seq:
        c[i] = t
        unload = sum(_rik(r_data, i, k) for k in range(1, N + 1))
        F_in[i] = c[i] + unload
        t = F_in[i] + D

    # ── Tiempos de camiones de salida ──
    d = {}   # tiempo de entrada al muelle de despacho
    L = {}   # tiempo de salida del muelle de despacho

    t2 = 0
    for j in s_seq:
        # Los productos llegan al muelle de despacho V minutos después de que
        # el camión de entrada termina de descargar
        latest = 0
        for i in range(1, R + 1):
            if any(x.get((i, j, k), 0) > 0 for k in range(1, N + 1)):
                latest = max(latest, F_in[i] + V)

        start = max(t2, latest)
        d[j] = start
        load = sum(_sjk(s_data, j, k) for k in range(1, N + 1))
        L[j] = d[j] + load
        t2 = L[j] + D

    makespan = max(L[j] for j in range(1, S + 1))
    return makespan, c, F_in, d, L


# ────────────────────────────────────────────────────────────
#  1. Enumeración completa
# ────────────────────────────────────────────────────────────

def solve_enumeration(parsed: dict, D: int = 10, V: int = 5):
    """
    Encuentra la secuencia óptima por enumeración completa.
    Devuelve dict con resultados.
    """
    R, S, N = parsed['R'], parsed['S'], parsed['N']
    r_data, s_data = parsed['r'], parsed['s']

    best_ms = float('inf')
    best_r = best_s = None
    best_c = best_F = best_d = best_L = None

    evaluations = 0
    for r_seq in permutations(range(1, R + 1)):
        for s_seq in permutations(range(1, S + 1)):
            ms, c, F, d, L = _compute_makespan(
                r_seq, s_seq, r_data, s_data, R, S, N, D, V
            )
            evaluations += 1
            if ms < best_ms:
                best_ms = ms
                best_r, best_s = list(r_seq), list(s_seq)
                best_c, best_F, best_d, best_L = c, F, d, L

    return {
        'method': 'Enumeración Completa',
        'makespan': best_ms,
        'r_sequence': best_r,
        's_sequence': best_s,
        'c': best_c,
        'F': best_F,
        'd': best_d,
        'L': best_L,
        'evaluations': evaluations,
    }


# ────────────────────────────────────────────────────────────
#  2. Heurística RS1-SS1
# ────────────────────────────────────────────────────────────

def _pRS(r_data, i, k_remaining, N):
    """Productos que van directamente de camión i al camión de salida."""
    return sum(
        min(r_data.get(i, {}).get(k, 0), k_remaining.get(k, 0))
        for k in range(1, N + 1)
    )


def _pRT_simple(r_data, s_data, i, j, s_remaining, N):
    """
    Estimación de productos que van a almacenamiento temporal.
    (versión simplificada de strategy 1)
    """
    total = 0
    for k in range(1, N + 1):
        r_left = r_data.get(i, {}).get(k, 0)
        s_need = s_remaining.get(k, 0)
        excess = max(r_left - s_need, 0)
        total += excess
    return total


def solve_heuristic(parsed: dict, D: int = 10, V: int = 5):
    """
    Heurística RS1-SS1 (minimizar productos a almacenamiento temporal).
    """
    R, S, N = parsed['R'], parsed['S'], parsed['N']
    r_data, s_data = parsed['r'], parsed['s']

    scheduled_r = []  # Tr
    scheduled_s = []  # Ts
    unscheduled_r = list(range(1, R + 1))
    unscheduled_s = list(range(1, S + 1))

    while unscheduled_s:
        best_ms_j = float('inf')
        best_j = None
        best_assoc = None

        for j in unscheduled_s:
            # Encontrar camiones asociados para j (RS1: min productos a temp storage)
            s_remaining = {k: _sjk(s_data, j, k) for k in range(1, N + 1)}
            assoc = []
            avail_r = [i for i in unscheduled_r if i not in assoc]

            while sum(s_remaining.values()) > 0 and avail_r:
                best_pRT = float('inf')
                best_i = None
                for i in avail_r:
                    pRT = _pRT_simple(r_data, s_data, i, j, s_remaining, N)
                    pRS = _pRS(r_data, i, s_remaining, N)
                    score = (pRT, -pRS)
                    if score < (best_pRT, float('inf')):
                        best_pRT = pRT
                        best_i = i
                if best_i is None:
                    break
                assoc.append(best_i)
                avail_r.remove(best_i)
                for k in range(1, N + 1):
                    s_remaining[k] = max(s_remaining[k] - r_data.get(best_i, {}).get(k, 0), 0)

            # Calcular makespan tentativo con esta asignación
            trial_r = scheduled_r + assoc
            trial_s = scheduled_s + [j]
            # Rellenar con restantes
            remaining_r_fill = [i for i in unscheduled_r if i not in trial_r]
            remaining_s_fill = [jj for jj in unscheduled_s if jj != j and jj not in trial_s]
            full_r = trial_r + remaining_r_fill
            full_s = trial_s + remaining_s_fill

            ms, _, _, _, _ = _compute_makespan(full_r, full_s, r_data, s_data, R, S, N, D, V)
            if ms < best_ms_j:
                best_ms_j = ms
                best_j = j
                best_assoc = assoc

        scheduled_s.append(best_j)
        for i in best_assoc:
            if i in unscheduled_r:
                scheduled_r.append(i)
                unscheduled_r.remove(i)
        unscheduled_s.remove(best_j)

    # Agregar camiones de entrada no usados
    scheduled_r += unscheduled_r

    ms, c, F, d, L = _compute_makespan(
        scheduled_r, scheduled_s, r_data, s_data, R, S, N, D, V
    )

    return {
        'method': 'Heurística RS1-SS1',
        'makespan': ms,
        'r_sequence': scheduled_r,
        's_sequence': scheduled_s,
        'c': c,
        'F': F,
        'd': d,
        'L': L,
        'evaluations': None,
    }


# ────────────────────────────────────────────────────────────
#  Selector automático
# ────────────────────────────────────────────────────────────

def solve(parsed: dict, D: int = 10, V: int = 5):
    """
    Usa enumeración completa si R!*S! ≤ 40320, heurística si no.
    Siempre retorna el mejor resultado encontrado.
    """
    from math import factorial
    R, S = parsed['R'], parsed['S']
    combos = factorial(R) * factorial(S)

    if combos <= 40320:
        result = solve_enumeration(parsed, D, V)
        result['optimal'] = True
    else:
        result = solve_heuristic(parsed, D, V)
        result['optimal'] = False

    return result


def get_gantt_data(result: dict, parsed: dict, D: int = 10, V: int = 5):
    """
    Genera datos para el diagrama de Gantt.
    Retorna lista de dicts: {name, start, finish, type}
    """
    R, S, N = parsed['R'], parsed['S'], parsed['N']
    r_data, s_data = parsed['r'], parsed['s']
    c, F, d, L = result['c'], result['F'], result['d'], result['L']

    bars = []
    for i in range(1, R + 1):
        bars.append({
            'name': f'Entrada {i}',
            'start': c[i],
            'finish': F[i],
            'type': 'Inbound',
            'units': sum(_rik(r_data, i, k) for k in range(1, N + 1)),
        })
    for j in range(1, S + 1):
        bars.append({
            'name': f'Salida {j}',
            'start': d[j],
            'finish': L[j],
            'type': 'Outbound',
            'units': sum(_sjk(s_data, j, k) for k in range(1, N + 1)),
        })
    return bars
