import os
from datetime import datetime

# =========================
# CORES
# =========================

class C:
    V = "\033[92m"
    R = "\033[91m"
    A = "\033[93m"
    B = "\033[94m"
    F = "\033[0m"

# =========================
# ARQUIVOS
# =========================

ARQ_ESTOQUE = "estoque.txt"
ARQ_HIST = "historico.txt"
ARQ_CONTADOR = "contador.txt"
PASTA_NF = "recibos"

estoque = []
recibos = {}
nf_status = {}
nf_resp = {}

# =========================
# BASE
# =========================

def limpar():
    os.system("cls" if os.name == "nt" else "clear")

def agora():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def pause():
    input("\nENTER...")

def input_cancel(msg):
    op = input(msg).strip()
    if op == "0" or op == "":
        return None
    return op

def validar_ids(raw):
    if not raw:
        return None
    ids = []
    for x in raw.split(","):
        x = x.strip()
        if x.isdigit():
            ids.append(str(int(x)))
    return ids if ids else None

# =========================
# ESTOQUE
# =========================

def carregar():
    global estoque

    if not os.path.exists(ARQ_ESTOQUE):
        return

    estoque.clear()

    with open(ARQ_ESTOQUE, "r", encoding="utf-8") as f:
        for l in f:
            p = l.strip().split(";")
            if len(p) == 7:
                estoque.append(p)

def salvar():
    with open(ARQ_ESTOQUE, "w", encoding="utf-8") as f:
        for i in estoque:
            f.write(";".join(i) + "\n")

def hist(id_, acao):
    with open(ARQ_HIST, "a", encoding="utf-8") as f:
        f.write(f"{id_};{acao};{agora()}\n")

# =========================
# NF
# =========================

def gerar_nf():
    if not os.path.exists(ARQ_CONTADOR):
        with open(ARQ_CONTADOR, "w") as f:
            f.write("1")

    with open(ARQ_CONTADOR, "r") as f:
        n = int(f.read().strip() or 1)

    with open(ARQ_CONTADOR, "w") as f:
        f.write(str(n + 1))

    return n

def salvar_nf(nf, resp, itens):
    if not os.path.exists(PASTA_NF):
        os.makedirs(PASTA_NF)

    with open(f"{PASTA_NF}/NF-{nf}.txt", "w", encoding="utf-8") as f:
        f.write(f"NF: {nf}\n")
        f.write(f"STATUS: {nf_status[nf]}\n")
        f.write(f"RESP: {resp}\n")
        f.write(f"DATA: {agora()}\n\n")

        for i in itens:
            retirada = i[5] if i[5] else "-"
            devolucao = i[6] if i[6] else "-"

            f.write(
                f"ID {i[0]} | {i[1]} | {i[2]} | {i[3]} | "
                f"STATUS: {i[4]} | RET: {retirada} | DEV: {devolucao}\n"
            )

# =========================
# ESCOLHAS
# =========================

def escolher_local():
    while True:
        limpar()
        print("1 - LAB")
        print("2 - SALA 5")
        print("0 - voltar")
        op = input("> ")
        if op == "1": return "LAB"
        if op == "2": return "SALA 5"
        if op == "0": return None

def escolher_tipo():
    while True:
        limpar()
        print("1 - TABLET")
        print("2 - NOTEBOOK")
        print("0 - voltar")
        op = input("> ")
        if op == "1": return "TABLET"
        if op == "2": return "NOTEBOOK"
        if op == "0": return None

def escolher_modelo(tipo):
    while True:
        limpar()
        if tipo == "TABLET":
            print("1 - 2040")
            print("0 - voltar")
            op = input("> ")
            if op == "1": return "2040"
            if op == "0": return None
        else:
            print("1 - 1210 (PRETO)")
            print("2 - 1110 (CINZA)")
            print("0 - voltar")
            op = input("> ")
            if op == "1": return "1210 (PRETO)"
            if op == "2": return "1110 (CINZA)"
            if op == "0": return None

# =========================
# LISTAR
# =========================

def listar():
    while True:
        limpar()
        print("1 - LAB")
        print("2 - SALA 5")
        print("3 - TODOS")
        print("0 - voltar")

        op = input("> ")
        if op == "0":
            return

        if op == "1":
            locais = ["LAB"]
        elif op == "2":
            locais = ["SALA 5"]
        elif op == "3":
            locais = ["LAB", "SALA 5"]
        else:
            continue

        limpar()

        for loc in locais:
            print(f"\n=== {loc} ===")

            for i in sorted(estoque, key=lambda x: int(x[0])):
                if i[1] != loc:
                    continue

                cor = C.V if i[4] == "DISPONIVEL" else C.R
                print(f"ID {i[0]} | {i[2]} | {i[3]} | {cor}{i[4]}{C.F}")

        pause()

# =========================
# ADICIONAR
# =========================

def adicionar():
    loc = escolher_local()
    if not loc: return

    tipo = escolher_tipo()
    if not tipo: return

    modelo = escolher_modelo(tipo)
    if not modelo: return

    raw = input_cancel("IDs (0 cancela): ")
    if raw is None:
        return

    ids = validar_ids(raw)
    if not ids:
        return

    for id_ in ids:
        if any(i[0] == id_ for i in estoque):
            continue

        estoque.append([id_, loc, tipo, modelo, "DISPONIVEL", "", ""])
        hist(id_, "ADICIONADO")

    salvar()
    pause()

# =========================
# EXCLUIR
# =========================

def excluir():
    listar()

    id_ = input_cancel("ID (0 cancela): ")
    if id_ is None:
        return

    item = next((i for i in estoque if i[0] == id_), None)
    if not item:
        return

    estoque.remove(item)
    hist(id_, "EXCLUIDO")
    salvar()
    pause()

# =========================
# RETIRAR (CARRINHO)
# =========================

def retirar():
    loc = escolher_local()
    if not loc: return

    resp = input("Responsável: ")

    retirados = []

    while True:
        tipo = escolher_tipo()
        if not tipo: return

        modelo = escolher_modelo(tipo)
        if not modelo: return

        filtrados = [
            i for i in estoque
            if i[1]==loc and i[2]==tipo and i[3]==modelo and i[4]=="DISPONIVEL"
        ]

        if not filtrados:
            print("Nenhum disponível")
            pause()
            continue

        for i in filtrados:
            print(f"ID {i[0]} | {i[3]}")

        raw = input_cancel("IDs (0 cancela etapa): ")
        if raw is None:
            return

        ids = validar_ids(raw)
        if not ids:
            continue

        for id_ in ids:
            item = next((x for x in filtrados if x[0]==id_), None)
            if not item:
                continue

            item[4] = "RETIRADO"
            item[5] = agora()
            item[6] = ""

            hist(id_, "RETIRADA")
            retirados.append(item.copy())

        op = input("Adicionar mais? (s/n): ")
        if op != "s":
            break

    if not retirados:
        print("Nada retirado")
        pause()
        return

    nf = gerar_nf()

    recibos[nf] = [i.copy() for i in retirados]
    nf_status[nf] = "ABERTA"
    nf_resp[nf] = resp

    salvar_nf(nf, resp, retirados)

    print("NF GERADA:", nf)
    pause()

# =========================
# DEVOLVER (CORRIGIDO + MOSTRA ITENS)
# =========================

def devolver():
    limpar()

    abertas = [n for n in recibos if nf_status.get(n) == "ABERTA"]

    if not abertas:
        print("Nenhuma NF aberta")
        pause()
        return

    print("NFs abertas:")
    for n in abertas:
        print("NF", n)

    nf_raw = input_cancel("\nNF: ")
    if nf_raw is None:
        return

    nf = int(nf_raw)

    if nf not in recibos:
        print("NF inválida")
        pause()
        return

    itens = recibos[nf]

    devolvidos = []

    for i in itens:
        item = next((x for x in estoque if x[0] == i[0]), None)

        if item:
            item[4] = "DISPONIVEL"
            item[6] = agora()

            # 🔥 sincroniza NF também
            i[4] = "DISPONIVEL"
            i[6] = item[6]

            hist(item[0], "DEVOLVIDO")
            devolvidos.append(item)

    nf_status[nf] = "FECHADA"

    salvar()
    salvar_nf(nf, nf_resp[nf], itens)

    limpar()
    print(f"NF {nf} FECHADA COM SUCESSO\n")
    print("ITENS DEVOLVIDOS:\n")

    for d in devolvidos:
        print(f"ID {d[0]} | {d[2]} | {d[3]} | {d[1]}")

    pause()

# =========================
# ADICIONAR NA NF
# =========================

def adicionar_nf():
    nf = input_cancel("NF: ")
    if nf is None:
        return

    nf = int(nf)

    tipo = escolher_tipo()
    if not tipo: return

    modelo = escolher_modelo(tipo)
    if not modelo: return

    candidatos = [i for i in estoque if i[2]==tipo and i[3]==modelo and i[4]=="DISPONIVEL"]

    for i in candidatos:
        print(f"ID {i[0]} | {i[3]}")

    id_ = input("ID: ")

    item = next((x for x in candidatos if x[0]==id_), None)
    if not item:
        return

    item[4] = "RETIRADO"
    item[5] = agora()

    recibos[nf].append(item.copy())

    salvar()
    salvar_nf(nf, nf_resp[nf], recibos[nf])
    pause()

# =========================
# REMOVER DA NF
# =========================

def remover_nf():
    nf = input_cancel("NF: ")
    if nf is None:
        return

    nf = int(nf)

    itens = recibos[nf]

    for i in itens:
        print(f"ID {i[0]} | {i[3]}")

    id_ = input("ID: ")

    item_nf = next((x for x in itens if x[0]==id_), None)
    if not item_nf:
        return

    item = next((x for x in estoque if x[0]==id_), None)
    if item:
        item[4] = "DISPONIVEL"
        item[6] = agora()

    itens.remove(item_nf)

    salvar()
    salvar_nf(nf, nf_resp[nf], itens)
    pause()

# =========================
# TROCAR NF
# =========================

def trocar_nf():
    nf = input_cancel("NF: ")
    if nf is None:
        return

    nf = int(nf)

    itens = recibos[nf]

    for i in itens:
        print(f"ID {i[0]} | {i[3]}")

    old = input("ID antigo: ")

    item_old = next((x for x in itens if x[0]==old), None)
    if not item_old:
        return

    for e in estoque:
        if e[0] == old:
            e[4] = "DISPONIVEL"
            e[6] = agora()

    tipo = escolher_tipo()
    if not tipo: return

    modelo = escolher_modelo(tipo)
    if not modelo: return

    novos = [i for i in estoque if i[1]==item_old[1] and i[2]==tipo and i[3]==modelo and i[4]=="DISPONIVEL"]

    for i in novos:
        print(f"ID {i[0]} | {i[3]}")

    new = input("Novo ID: ")

    item_new = next((x for x in novos if x[0]==new), None)
    if not item_new:
        return

    item_new[4] = "RETIRADO"
    item_new[5] = agora()

    for idx, x in enumerate(itens):
        if x[0] == old:
            itens[idx] = item_new.copy()
            break

    salvar()
    salvar_nf(nf, nf_resp[nf], itens)
    pause()

# =========================
# MENU (COMPLETO)
# =========================

def menu():
    while True:
        limpar()
        print(C.B + "1 - LISTAR" + C.F)
        print("2 - ADICIONAR")
        print("3 - EXCLUIR")
        print("4 - RETIRAR")
        print("5 - DEVOLVER")
        print("6 - TROCAR NF")
        print("7 - ADICIONAR NA NF")
        print("8 - REMOVER DA NF")
        print(C.R + "0 - SAIR" + C.F)

        op = input("> ")

        if op == "1": listar()
        if op == "2": adicionar()
        if op == "3": excluir()
        if op == "4": retirar()
        if op == "5": devolver()
        if op == "6": trocar_nf()
        if op == "7": adicionar_nf()
        if op == "8": remover_nf()
        if op == "0": break

carregar()
menu()