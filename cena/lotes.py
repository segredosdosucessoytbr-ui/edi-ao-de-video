"""Divide os quadros 3D em lotes de peso parecido. Imprime a matriz do GitHub Actions, ou renderiza um lote.

lotes.py matriz N        -> lista JSON com os números dos lotes
lotes.py faz N i pasta   -> renderiza o lote i de N em pasta/
"""
import json
import os
import subprocess
import sys

# (modo, largura, amostras, letra do arquivo, quadros, luz vermelha)
GRUPOS = [
    ("trava", 1080, 14, "l", [99, 0, -5], 0),
    ("conta", 1080, 14, "k", [5, 15, 25, 8, 18, 28], 0),
    ("trava", 1080, 14, "v", [0, -5], 1),
    ("vazia", 1080, 12, "z", [99], 0),
    ("solto", 1080, 14, "s", [99], 0),
    ("folha", 1080, 16, "i", [99], 0),
    ("conta", 720, 10, "k", [1, 2, 3, 4, 11, 12, 13, 14, 21, 22, 23, 24], 0),
    ("trava", 720, 10, "l", list(range(1, 19)), 0),
    ("folha", 720, 10, "i", list(range(0, 7)), 0),
    ("gira", 720, 10, "g", list(range(0, 36)), 0),
]


def lotes(n):
    """Do quadro mais pesado ao mais leve, cada um vai para o lote mais vazio."""
    itens = [(w * w * s, g, q) for g, (_, w, s, _, qs, _) in enumerate(GRUPOS) for q in qs]
    itens.sort(key=lambda x: -x[0])
    saida = [[0, []] for _ in range(n)]
    for peso, g, q in itens:
        alvo = min(saida, key=lambda x: x[0])
        alvo[0] += peso
        alvo[1].append((g, q))
    return [x[1] for x in saida]


if __name__ == "__main__":
    n = int(sys.argv[2])
    if sys.argv[1] == "matriz":
        print(json.dumps(list(range(n))))
    else:
        i, pasta = int(sys.argv[3]), sys.argv[4]
        os.makedirs(pasta, exist_ok=True)
        cena = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cena.py")
        lote = lotes(n)[i]
        for g in sorted({g for g, _ in lote}):
            modo, larg, amostras, letra, _, verm = GRUPOS[g]
            quadros = [str(q) for h, q in lote if h == g]
            env = dict(os.environ)
            if verm:
                env["VERM"] = "1"
            subprocess.run([sys.executable, cena, modo, str(larg), str(amostras), f"{pasta}/{letra}%04d.png", *quadros], check=True, env=env)
