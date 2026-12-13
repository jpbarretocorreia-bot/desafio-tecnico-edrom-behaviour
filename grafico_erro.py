import matplotlib.pyplot as plt
import pandas as pd
from modelos.desafio1_bola import InterpretadorBola

df = pd.read_csv("dados/bola.csv")
interp = InterpretadorBola()

real = []
erro = []

for r in df.itertuples():
    out = interp.processar(r.t, r.deteccao, r.x_min, r.y_min, r.x_max, r.y_max)
    if out["bola_vista"] and out["distancia_m"] is not None:
        real.append(r.distancia_real)
        erro.append(out["distancia_m"] - r.distancia_real)

plt.scatter(real, erro)
plt.xlabel("Distancia real (m)")
plt.ylabel("Erro (m)")
plt.savefig("graficos/erro.png")