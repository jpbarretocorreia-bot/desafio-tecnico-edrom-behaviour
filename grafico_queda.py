import matplotlib.pyplot as plt
import pandas as pd
import modelos.desafio2_queda as m2

df = pd.read_csv("dados/queda.csv")

valores_amostras = [5, 10, 15, 20, 25, 30, 40]

alarmes_falsos_lista = []
tempo_medio_lista = []

amostras_original = m2.AMOSTRAS

for a in valores_amostras:
    m2.AMOSTRAS = a
    interp = m2.InterpretadorQueda()

    alarmes_falsos = 0
    tempos_deteccao = []

    for _, ep in df.groupby("episodio"):
        ep = ep.sort_values("t").reset_index(drop=True)
        prev_rotulo = "em_pe"
        inicio_queda = None
        detectou_nesta_queda = False

        for r in ep.itertuples():
            pred = interp.processar(r.t, r.ax, r.ay, r.az, r.gx, r.gy, r.gz)

    
            if prev_rotulo == "em_pe" and r.rotulo_real != "em_pe":
                inicio_queda = r.t
                detectou_nesta_queda = False

            if inicio_queda is not None and not detectou_nesta_queda and pred != "em_pe":
                tempos_deteccao.append(r.t - inicio_queda)
                detectou_nesta_queda = True

            if r.rotulo_real == "em_pe":
                inicio_queda = None
                detectou_nesta_queda = False

            if r.rotulo_real == "em_pe" and pred != "em_pe":
                alarmes_falsos += 1

            prev_rotulo = r.rotulo_real

    alarmes_falsos_lista.append(alarmes_falsos)
    tempo_medio = sum(tempos_deteccao) / len(tempos_deteccao) if tempos_deteccao else 0.0
    tempo_medio_lista.append(tempo_medio)
    print(f"AMOSTRAS={a:2d} -> alarmes falsos (leituras): {alarmes_falsos:3d} | tempo médio: {tempo_medio:+.3f} s")

m2.AMOSTRAS = amostras_original

plt.figure(figsize=(7, 4.5))
plt.plot(alarmes_falsos_lista, tempo_medio_lista, marker="o")

for a, af, tm in zip(valores_amostras, alarmes_falsos_lista, tempo_medio_lista):
    plt.annotate(f"A={a}", (af, tm), textcoords="offset points", xytext=(5, 5))

plt.xlabel("Alarmes falsos (leituras em 'em_pe' previstas como queda)")
plt.ylabel("Tempo médio para detectar (s)")
plt.title("Tempo de detecção vs. Alarmes falsos variando AMOSTRAS")
plt.grid(True)
plt.tight_layout()
plt.savefig("graficos/queda_tradeoff.png")
print("Salvo em graficos/queda_tradeoff.png")