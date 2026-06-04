"""
data_parser.py  –  Parser para archivos TS en formato cross-docking
Formato esperado (tabs o espacios como separadores, \r o \n como fin de línea):
  i  <num_inbound>
  o  <num_outbound>
  n  <num_products>
  r  <truck>  <product>  <qty>
  s  <truck>  <product>  <qty>
"""


def parse_ts_file(content: str) -> dict:
    """
    Parsea el contenido de un archivo TS y retorna un diccionario con los datos.
    Retorna:
        {
          'R': int,          # número de camiones de entrada
          'S': int,          # número de camiones de salida
          'N': int,          # número de tipos de producto
          'r': dict,         # {truck_i: {product_k: qty}}
          's': dict,         # {truck_j: {product_k: qty}}
        }
    """
    # Normalizar: reemplazar \r y \t por espacios, luego dividir
    normalized = content.replace('\r', '\n').replace('\t', ' ')
    tokens = normalized.split()

    R = S = N = None
    r_data = {}
    s_data = {}

    pos = 0
    while pos < len(tokens):
        token = tokens[pos]

        if token == 'i':
            R = int(tokens[pos + 1])
            pos += 2

        elif token == 'o':
            S = int(tokens[pos + 1])
            pos += 2

        elif token == 'n':
            N = int(tokens[pos + 1])
            pos += 2

        elif token == 'r':
            truck = int(tokens[pos + 1])
            product = int(tokens[pos + 2])
            qty = int(tokens[pos + 3])
            r_data.setdefault(truck, {})[product] = qty
            pos += 4

        elif token == 's':
            truck = int(tokens[pos + 1])
            product = int(tokens[pos + 2])
            qty = int(tokens[pos + 3])
            s_data.setdefault(truck, {})[product] = qty
            pos += 4

        else:
            pos += 1

    if R is None or S is None or N is None:
        raise ValueError("El archivo no contiene los campos i, o, n requeridos.")

    return {'R': R, 'S': S, 'N': N, 'r': r_data, 's': s_data}


def validate_balance(parsed: dict) -> list:
    """
    Verifica que las cantidades de entrada y salida estén balanceadas por producto.
    Retorna lista de mensajes de advertencia (vacía si todo está bien).
    """
    R, S, N = parsed['R'], parsed['S'], parsed['N']
    r_data, s_data = parsed['r'], parsed['s']
    warnings = []

    for k in range(1, N + 1):
        total_in = sum(r_data.get(i, {}).get(k, 0) for i in range(1, R + 1))
        total_out = sum(s_data.get(j, {}).get(k, 0) for j in range(1, S + 1))
        if total_in != total_out:
            warnings.append(
                f"Producto {k}: entrada={total_in}, salida={total_out} (DESBALANCEADO)"
            )

    return warnings
