#!/usr/bin/env python3
import sys
import numpy as np
from scipy.stats import norm, t
import glob

def ci(files, conf_level, sample_dist=1):
    alpha = 1 - conf_level / 100.0

    # carrega todos os arquivos em uma matriz
    rows = []
    for infile in files:
        row = np.loadtxt(infile, delimiter=None, ndmin=2)  # força 2D
        rows.append(row[0])  # pega a linha única

    data = np.vstack(rows)  # empilha em matriz
    n, m = data.shape

    means = data.mean(axis=0)
    stds = data.std(axis=0, ddof=1)

    if sample_dist == 0 and n < 30:
        print(f"Amostra pequena ({n}) para Normal", file=sys.stderr)
        sys.exit(1)

    if sample_dist == 1 or n < 30:
        crit = t.ppf(1 - alpha/2, df=n-1)
    else:
        crit = norm.ppf(1 - alpha/2)

    cis = crit * stds / np.sqrt(n)

    # imprime resultado no formato média\tIC para cada coluna
    for i in range(m):
        print(f"{means[i]:.10f}\t{cis[i]:.10f}", end="\t")
    print()

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: ci.py '<Input glob>' <Conf level> [Sample dist]")
        print("Exemplo: ci.py 'dados/*.dat' 95 1")
        sys.exit(1)

    infiles = glob.glob(sys.argv[1])  # expande o glob
    conf_level = float(sys.argv[2])
    sample_dist = int(sys.argv[3]) if len(sys.argv) > 3 else 1

    if not infiles:
        print("Nenhum arquivo encontrado!", file=sys.stderr)
        sys.exit(1)

    ci(infiles, conf_level, sample_dist)

