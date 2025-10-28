#!/usr/bin/env python3
import argparse
import os
import sys
import numpy as np
import matplotlib.pyplot as plt

def load_xyz(path):
    try:
        data = np.loadtxt(path, dtype=float)
    except Exception as e:
        sys.exit(f"Erro ao ler '{path}': {e}")
    if data.ndim != 2 or data.shape[1] < 3:
        sys.exit("Arquivo deve ter pelo menos 3 colunas: x y z")
    x, y, z = data[:, 0], data[:, 1], data[:, 2]
    return x, y, z

def is_rectangular_grid(x, y):
    ux = np.unique(x)
    uy = np.unique(y)
    return ux.size * uy.size == x.size

def heatmap_rectangular(x, y, z, title, out_pdf):
    ux = np.unique(x)
    uy = np.unique(y)
    # Ordena e cria mapa (y rows, x cols)
    ux.sort(); uy.sort()
    xi = {val: i for i, val in enumerate(ux)}
    yi = {val: i for i, val in enumerate(uy)}
    Z = np.full((uy.size, ux.size), np.nan, dtype=float)
    for xv, yv, zv in zip(x, y, z):
        Z[yi[yv], xi[xv]] = zv

    if np.isnan(Z).any():
        # grade não está completa → cai para o método irregular
        return False

    fig = plt.figure(dpi=150)
    ax = plt.gca()

    # Usa pcolormesh para respeitar valores reais de x/y no eixo
    # Construímos “bordas” a partir de pontos centrais:
    # Se houver espaçamentos desiguais, estimamos bordas por médias entre vizinhos.
    def edges(vals):
        vals = np.asarray(vals)
        if vals.size == 1:
            step = 1.0
            return np.array([vals[0] - step/2, vals[0] + step/2])
        mids = (vals[1:] + vals[:-1]) / 2.0
        first = vals[0] - (mids[0] - vals[0])
        last  = vals[-1] + (vals[-1] - mids[-1])
        return np.concatenate([[first], mids, [last]])

    Xb = edges(ux)
    Yb = edges(uy)

    m = ax.pcolormesh(Xb, Yb, Z, shading="auto")
    cbar = plt.colorbar(m, ax=ax)
    cbar.set_label("z")

    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title(title)
    ax.set_aspect("auto")
    fig.tight_layout()
    fig.savefig(out_pdf)
    plt.close(fig)
    return True

def heatmap_irregular(x, y, z, title, out_pdf):
    fig = plt.figure(dpi=150)
    ax = plt.gca()
    # Contorno preenchido para pontos espalhados
    # níveis automáticos (50) para dar suavidade
    tcf = ax.tricontourf(x, y, z, levels=50)
    cbar = plt.colorbar(tcf, ax=ax)
    cbar.set_label("z")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title(title)
    ax.set_aspect("auto")
    fig.tight_layout()
    fig.savefig(out_pdf)
    plt.close(fig)

def main():
    p = argparse.ArgumentParser(
        description="Gera um heatmap (PDF) a partir de arquivo com colunas x y z."
    )
    p.add_argument("arquivo", help="caminho para o arquivo de dados (x y z)")
    args = p.parse_args()

    in_path = args.arquivo
    if not os.path.isfile(in_path):
        sys.exit(f"Arquivo não encontrado: {in_path}")

    stem, _ = os.path.splitext(in_path)
    out_pdf = stem + ".pdf"
    title = os.path.basename(stem)

    x, y, z = load_xyz(in_path)

    # Tenta grade retangular; se falhar, usa método irregular
    ok = False
    if is_rectangular_grid(x, y):
        ok = heatmap_rectangular(x, y, z, title, out_pdf)
    if not ok:
        heatmap_irregular(x, y, z, title, out_pdf)

    print(f"Heatmap salvo em: {out_pdf}")

if __name__ == "__main__":
    main()

