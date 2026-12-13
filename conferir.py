"""Roda a sua solução nos dados e mostra como ela se saiu.

Uso:
    python3 conferir.py 1      # desafio 1 (bola)
    python3 conferir.py 2      # desafio 2 (queda)
    python3 conferir.py 3      # desafio 3 (máquina de estados)
    python3 conferir.py 4      # desafio 4 (dois robôs)
    python3 conferir.py 5      # desafio 5 (quatro robôs)

Opções: --dados PASTA (padrão: ./dados)  --modelos PASTA (padrão: ./modelos)
"""
import argparse
import importlib
import math
import sys
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).parent


def nan_para_none(v):
    return None if v is None or (isinstance(v, float) and math.isnan(v)) else v


def desafio1(dados, mod):
    df = pd.read_csv(dados / 'bola.csv')
    saidas = []
    for _, ep in df.groupby('episodio'):
        interp = mod.InterpretadorBola()
        for r in ep.itertuples():
            saidas.append(interp.processar(r.t, r.deteccao, r.x_min, r.y_min, r.x_max, r.y_max))
    s = pd.DataFrame(saidas, index=df.index)
    vista = df.bola_vista_real == 1
    m = dict(vista=(s.bola_vista.astype(int) == df.bola_vista_real).mean(),
             lado=(s.lado[vista] == df.lado_real[vista]).mean(),
             perto=(s.perto[vista].astype(int) == df.perto_real[vista]).mean(), erro=None, cobertura=0.0)
    print(f"bola_vista correta:          {100 * m['vista']:.1f}% dos quadros")
    print(f"lado correto (bola visível):  {100 * m['lado']:.1f}%")
    print(f"perto correto (bola visível): {100 * m['perto']:.1f}%")
    dist = pd.to_numeric(s.distancia_m[vista], errors='coerce')
    if dist.notna().any():
        erro = (dist - df.distancia_real[vista]).abs()
        m.update(erro=erro.mean(), cobertura=dist.notna().mean())
        print(f"erro médio da distância:      {erro.mean():.2f} m (em {dist.notna().mean() * 100:.0f}% dos quadros visíveis)")
    else:
        print("distância: não implementada")
    return m


def desafio2(dados, mod):
    df = pd.read_csv(dados / 'queda.csv')
    saidas = []
    for _, ep in df.groupby('episodio'):
        interp = mod.InterpretadorQueda()
        for r in ep.itertuples():
            saidas.append(interp.processar(r.t, r.ax, r.ay, r.az, r.gx, r.gy, r.gz))
    df['saida'] = saidas
    acerto = (df.saida == df.rotulo_real).mean()
    print(f"acerto por leitura: {100 * acerto:.1f}%")
    # Uma queda começa quando o rótulo deixa de ser em_pe. Detectar até 1 s antes
    # (durante o tombo) conta como detecção antecipada, não como alarme falso.
    atrasos, alarmes, quedas, lado_errado = [], 0, 0, 0
    for _, ep in df.groupby('episodio'):
        real, saida, t = ep.rotulo_real.tolist(), ep.saida.tolist(), ep.t.tolist()
        inicios = [i for i in range(1, len(ep)) if real[i] != 'em_pe' and real[i - 1] == 'em_pe']
        for i in inicios:
            quedas += 1
            j = next((k for k in range(len(ep)) if t[k] >= t[i] - 1.0 and saida[k] != 'em_pe'), None)
            if j is not None and t[j] <= t[i] + 2.0:
                atrasos.append(t[j] - t[i])
                lado_errado += saida[j] != real[i]
        for k in range(1, len(ep)):
            if saida[k] != 'em_pe' and saida[k - 1] == 'em_pe' and real[k] == 'em_pe':
                if not any(0 <= t[i] - t[k] <= 1.0 for i in inicios):
                    alarmes += 1
    print(f"quedas detectadas: {len(atrasos)} de {quedas}  (lado errado em {lado_errado})")
    if atrasos:
        print(f"tempo para detectar: média {sum(atrasos) / len(atrasos):+.2f} s, pior {max(atrasos):+.2f} s"
              "  (negativo = detectou durante o tombo, antes de o robô estar no chão)")
    print(f"alarmes falsos (disse caído com o robô em pé): {alarmes}")
    return dict(acerto=acerto, detectadas=len(atrasos), quedas=quedas, lado_errado=lado_errado, alarmes=alarmes,
                atraso=sum(atrasos) / len(atrasos) if atrasos else None)


def desafio3(dados, mod):
    df = pd.read_csv(dados / 'cenarios_maquina.csv')
    total_ok, por_cenario = 0, {}
    for n, cen in df.groupby('cenario'):
        maq = mod.MaquinaEstados()
        acoes = [maq.passo(r.t, bool(r.bola_vista), r.lado, bool(r.perto), r.queda) for r in cen.itertuples()]
        esperado = cen.acao_esperada.tolist()
        # aceita um passo de atraso nas trocas de ação
        ok = [a == e or (i > 0 and a == esperado[i - 1]) for i, (a, e) in enumerate(zip(acoes, esperado))]
        total_ok += sum(ok)
        por_cenario[int(n)] = all(ok)
        print(f"cenário {n} ({cen.descricao.iloc[0]}): {'OK' if all(ok) else 'FALHOU'}")
        for i, bom in enumerate(ok):
            if not bom:
                print(f"    t={cen.t.iloc[i]:.1f}s  esperado={esperado[i]}  sua ação={acoes[i]}")
                break
    print(f"passos corretos: {100 * total_ok / len(df):.1f}%")
    return dict(cenarios=por_cenario, passos=total_ok / len(df))


def _jogo(df, papeis, saidas_bola, ps):
    """Métricas comuns aos desafios 4 e 5. papeis: lista de listas de papéis (uma por robô)."""
    papeis = pd.DataFrame(papeis, index=df.index, columns=ps)
    df['bx'], df['by'] = zip(*saidas_bola)
    eh_atac = papeis == 'atacante'
    um = eh_atac.sum(axis=1) == 1
    atacante = eh_atac.idxmax(axis=1)
    certo = ((atacante == df.mais_perto_real) & um).mean()
    trocas = sum((atacante[ep.index] != atacante[ep.index].shift()).iloc[1:].sum() for _, ep in df.groupby('episodio'))
    minutos = len(df) / 10 / 60
    m = dict(um_atacante=um.mean(), certo=certo, trocas_min=trocas / minutos, erro=None, erro_visto=None, cobertura=0.0)
    print(f"exatamente um atacante: {100 * m['um_atacante']:.1f}% do tempo")
    print(f"atacante é o robô mais perto da bola: {100 * certo:.1f}% do tempo")
    print(f"trocas de papel: {m['trocas_min']:.1f} por minuto")
    bx, by = pd.to_numeric(df.bx, errors='coerce'), pd.to_numeric(df.by, errors='coerce')
    tem = bx.notna() & by.notna()
    if tem.any():
        erro = ((bx[tem] - df.bola_x_real[tem]) ** 2 + (by[tem] - df.bola_y_real[tem]) ** 2) ** 0.5
        vista = df[[f'{p}_bola_dist' for p in ps]].notna().any(axis=1)[tem]
        m.update(erro=erro.mean(), cobertura=tem.mean(), erro_visto=erro[vista].mean())
        print(f"erro da posição estimada da bola: média {erro.mean():.2f} m  (estimativa em {100 * tem.mean():.0f}% do tempo)")
        print(f"  só quando algum robô vê a bola: {erro[vista].mean():.2f} m ({100 * vista.mean():.0f}% do tempo)")
    else:
        print("posição da bola: não estimada")
    return m


def _leituras(r, ps):
    return [{k: nan_para_none(getattr(r, f'{p}_{k}')) for k in ('x', 'y', 'theta', 'bola_dist', 'bola_ang')} for p in ps]


def desafio4(dados, mod):
    df = pd.read_csv(dados / 'dois_robos.csv')
    saidas = []
    for _, ep in df.groupby('episodio'):
        dec = mod.DecisorPapeis()
        for r in ep.itertuples():
            saidas.append(dec.passo(r.t, *_leituras(r, ('r1', 'r2'))))
    return _jogo(df, [s[:2] for s in saidas], [s[2:] for s in saidas], ['r1', 'r2'])


def desafio5(dados, mod):
    ps = ['r1', 'r2', 'r3', 'r4']
    df = pd.read_csv(dados / 'quatro_robos.csv')
    saidas = []
    for _, ep in df.groupby('episodio'):
        dec = mod.DecisorQuatro()
        for r in ep.itertuples():
            saidas.append(dec.passo(r.t, _leituras(r, ps)))
    return _jogo(df, [s[0] for s in saidas], [s[1:] for s in saidas], ps)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('desafio', type=int, choices=[1, 2, 3, 4, 5])
    ap.add_argument('--dados', default=AQUI / 'dados', type=Path)
    ap.add_argument('--modelos', default=AQUI / 'modelos', type=Path)
    a = ap.parse_args()
    sys.path.insert(0, str(a.modelos))
    nomes = {1: 'desafio1_bola', 2: 'desafio2_queda', 3: 'desafio3_maquina', 4: 'desafio4_papeis', 5: 'desafio5_quatro'}
    modulo = importlib.import_module(nomes[a.desafio])
    {1: desafio1, 2: desafio2, 3: desafio3, 4: desafio4, 5: desafio5}[a.desafio](a.dados, modulo)
