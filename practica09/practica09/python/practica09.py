"""
Práctica 09 - Simulación (UNL, Carrera de Computación)
Generación de variables aleatorias mediante aceptación-rechazo de Von Neumann.

Ejecutar:  python practica09.py
Salida:    gráficas y tablas en ../resultados/
"""
import os
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

SEMILLA = 42
TAMANOS = [1000, 5000, 10000]
SALIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "resultados")
os.makedirs(SALIDA, exist_ok=True)

# ---------------------------------------------------------------------------
# Distribuciones objetivo (f) y propuestas (g)
# ---------------------------------------------------------------------------
# Parte principal:  f(x) = 2x      g(x) = 1       M = 2
# Complementaria:   f(x) = 3x^2    g(x) = 1       M = 3
# Extra (propuesta distinta): f(x) = 3x^2   g(x) = 2x   M = 1.5   (X ~ g por Transformada Inversa)
CASOS = {
    "f(x)=2x": dict(f=lambda x: 2 * x, g=lambda x: np.ones_like(x), M=2.0,
                    cdf=lambda x: x ** 2, media=2 / 3, var=1 / 18),
    "f(x)=3x²": dict(f=lambda x: 3 * x ** 2, g=lambda x: np.ones_like(x), M=3.0,
                     cdf=lambda x: x ** 3, media=3 / 4, var=3 / 80),
}


# ---------------------------------------------------------------------------
# Algoritmo ACEPTACION_RECHAZO (tal como en la guía, con bucle explícito)
# ---------------------------------------------------------------------------
def aceptacion_rechazo(N, f, g, M, rng, muestreo_g=None):
    """Genera N candidatos. Devuelve aceptados, rechazados, lista de X
    aceptados y los arrays (X, U*M*g(X), aceptado?) para graficar."""
    aceptados, rechazados = 0, 0
    X_acept = []
    X_todos = np.empty(N)
    Y_todos = np.empty(N)          # altura aleatoria U*M*g(X)
    flag = np.empty(N, dtype=bool)
    for i in range(N):
        X = rng.random() if muestreo_g is None else muestreo_g(rng)   # X ~ g
        U = rng.random()                                              # U ~ U(0,1)
        fx = f(np.array(X))
        gx = g(np.array(X))
        R = fx / (M * gx)                                             # razón de aceptación
        X_todos[i], Y_todos[i] = X, U * M * gx
        if U <= R:
            X_acept.append(X)
            aceptados += 1
            flag[i] = True
        else:
            rechazados += 1
            flag[i] = False
    eficiencia = aceptados / N * 100
    return aceptados, rechazados, eficiencia, np.array(X_acept), X_todos, Y_todos, flag


def simular_caso(nombre, caso, rng):
    print("=" * 66)
    print(f"CASO: {nombre}   (M = {caso['M']},  eficiencia teórica = {100/caso['M']:.2f} %)")
    print("=" * 66)
    filas, muestras = [], {}
    for N in TAMANOS:
        A, R, E, Xa, Xt, Yt, fl = aceptacion_rechazo(N, caso["f"], caso["g"], caso["M"], rng)
        ks = stats.kstest(Xa, caso["cdf"])
        filas.append({
            "Número de candidatos": N, "Aceptados": A, "Rechazados": R,
            "Eficiencia (%)": round(E, 2),
            "Eficiencia teórica (%)": round(100 / caso["M"], 2),
            "Diferencia (pp)": round(E - 100 / caso["M"], 2),
            "Media de X aceptados": round(Xa.mean(), 4),
            "Media teórica": round(caso["media"], 4),
            "Varianza de X aceptados": round(Xa.var(ddof=1), 4),
            "Varianza teórica": round(caso["var"], 4),
            "p-valor KS": round(ks.pvalue, 4),
        })
        muestras[N] = (Xa, Xt, Yt, fl)
    tabla = pd.DataFrame(filas)
    print(tabla.to_string(index=False))
    print()
    return tabla, muestras


# ---------------------------------------------------------------------------
# Gráficas
# ---------------------------------------------------------------------------
def graficar_histogramas(nombre, caso, muestras, archivo):
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.4), sharey=True)
    x = np.linspace(0, 1, 300)
    for a, N in zip(ax, TAMANOS):
        Xa = muestras[N][0]
        a.hist(Xa, bins=20, density=True, edgecolor="black", alpha=0.7,
               label=f"Aceptados (n={len(Xa)})")
        a.plot(x, caso["f"](x), "r-", lw=2.3, label=f"Curva teórica {nombre}")
        a.set_title(f"N = {N:,} candidatos".replace(",", " "))
        a.set_xlabel("x")
        a.grid(alpha=0.3)
        a.legend(loc="upper left", fontsize=8)
    ax[0].set_ylabel("Densidad")
    fig.suptitle(f"Aceptación-rechazo: histograma vs. curva teórica de {nombre}")
    plt.tight_layout()
    plt.savefig(os.path.join(SALIDA, archivo), dpi=150)
    plt.close()


def graficar_dispersion(nombre, caso, muestras, archivo, N=1000):
    Xa, Xt, Yt, fl = muestras[N]
    x = np.linspace(0, 1, 300)
    plt.figure(figsize=(7.5, 5))
    plt.scatter(Xt[fl], Yt[fl], s=9, c="tab:green", alpha=0.7, label=f"Aceptados ({fl.sum()})")
    plt.scatter(Xt[~fl], Yt[~fl], s=9, c="tab:red", alpha=0.55, label=f"Rechazados ({(~fl).sum()})")
    plt.plot(x, caso["f"](x), "k-", lw=2.2, label=f"f(x) = {nombre.split('=')[1]}")
    plt.axhline(caso["M"], color="gray", ls="--", label=f"M·g(x) = {caso['M']:g}")
    plt.title(f"Candidatos aceptados y rechazados ({nombre}, N = {N:,})".replace(",", " "))
    plt.xlabel("x (candidato)")
    plt.ylabel("U · M · g(x)")
    plt.legend(loc="upper left")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(SALIDA, archivo), dpi=150)
    plt.close()


# ---------------------------------------------------------------------------
# Estudio de variabilidad de la eficiencia (repeticiones)
# ---------------------------------------------------------------------------
def estudio_variabilidad(rng, M, repeticiones=500):
    filas = []
    for N in TAMANOS:
        X = rng.random((repeticiones, N))
        U = rng.random((repeticiones, N))
        R = X if M == 2 else X ** 2            # R = f(X)/(M g(X))
        efic = (U <= R).mean(axis=1) * 100
        filas.append({"N": N, "Eficiencia media (%)": round(efic.mean(), 3),
                      "Desv. estándar (pp)": round(efic.std(ddof=1), 3),
                      "Mín (%)": round(efic.min(), 2), "Máx (%)": round(efic.max(), 2),
                      "Desv. teórica sqrt(p(1-p)/N)": round(
                          np.sqrt((1 / M) * (1 - 1 / M) / N) * 100, 3)})
    return pd.DataFrame(filas)


# ---------------------------------------------------------------------------
# Extra: influencia de la distribución propuesta (objetivo f(x)=3x²)
# ---------------------------------------------------------------------------
def comparar_propuestas(rng, N=10000):
    f = lambda x: 3 * x ** 2
    res = []
    # a) propuesta uniforme, M = 3
    A, R, E, Xa, *_ = aceptacion_rechazo(N, f, lambda x: np.ones_like(x), 3.0, rng)
    res.append(("g(x)=1 (uniforme)", 3.0, A, R, E, 100 / 3))
    # b) propuesta g(x)=2x, X = sqrt(U) por Transformada Inversa, M = 1.5
    A, R, E, Xb, *_ = aceptacion_rechazo(N, f, lambda x: 2 * x, 1.5, rng,
                                         muestreo_g=lambda r: np.sqrt(r.random()))
    res.append(("g(x)=2x (Transf. Inversa)", 1.5, A, R, E, 100 / 1.5))
    tabla = pd.DataFrame(res, columns=["Propuesta g(x)", "M", "Aceptados", "Rechazados",
                                       "Eficiencia (%)", "Eficiencia teórica (%)"]).round(2)

    x = np.linspace(0.001, 1, 300)
    plt.figure(figsize=(7.5, 4.8))
    plt.plot(x, f(x), "k-", lw=2.4, label="Objetivo f(x)=3x²")
    plt.plot(x, 3 * np.ones_like(x), "b--", lw=2, label="M·g(x) = 3·1  (M=3, E=33.3 %)")
    plt.plot(x, 1.5 * 2 * x, "g--", lw=2, label="M·g(x) = 1.5·2x  (M=1.5, E=66.7 %)")
    plt.fill_between(x, f(x), 3, color="blue", alpha=0.08)
    plt.fill_between(x, f(x), 3 * x, color="green", alpha=0.15)
    plt.title("Una propuesta más parecida a f desperdicia menos candidatos")
    plt.xlabel("x")
    plt.ylabel("Altura")
    plt.legend(loc="upper left")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(SALIDA, "05_comparacion_propuestas.png"), dpi=150)
    plt.close()
    return tabla


def main():
    rng = np.random.default_rng(SEMILLA)
    tablas = {}

    # ---- Parte principal y complementaria ----
    t1, m1 = simular_caso("f(x)=2x", CASOS["f(x)=2x"], rng)
    t2, m2 = simular_caso("f(x)=3x²", CASOS["f(x)=3x²"], rng)
    t1.to_csv(os.path.join(SALIDA, "tabla_f2x.csv"), index=False)
    t2.to_csv(os.path.join(SALIDA, "tabla_f3x2.csv"), index=False)

    graficar_histogramas("f(x)=2x", CASOS["f(x)=2x"], m1, "01_histograma_curva_2x.png")
    graficar_dispersion("f(x)=2x", CASOS["f(x)=2x"], m1, "02_aceptados_rechazados_2x.png")
    graficar_histogramas("f(x)=3x²", CASOS["f(x)=3x²"], m2, "03_histograma_curva_3x2.png")
    graficar_dispersion("f(x)=3x²", CASOS["f(x)=3x²"], m2, "04_aceptados_rechazados_3x2.png")

    # ---- Variabilidad de la eficiencia ----
    print("=" * 66)
    print("VARIABILIDAD DE LA EFICIENCIA (500 repeticiones por N)")
    print("=" * 66)
    v1 = estudio_variabilidad(rng, 2.0)
    v2 = estudio_variabilidad(rng, 3.0)
    print("f(x)=2x:\n", v1.to_string(index=False))
    print("\nf(x)=3x²:\n", v2.to_string(index=False))
    v1.to_csv(os.path.join(SALIDA, "variabilidad_2x.csv"), index=False)
    v2.to_csv(os.path.join(SALIDA, "variabilidad_3x2.csv"), index=False)

    # ---- Influencia de la propuesta ----
    print("\n" + "=" * 66)
    print("INFLUENCIA DE LA DISTRIBUCIÓN PROPUESTA (objetivo 3x², N=10 000)")
    print("=" * 66)
    t3 = comparar_propuestas(rng)
    print(t3.to_string(index=False))
    t3.to_csv(os.path.join(SALIDA, "comparacion_propuestas.csv"), index=False)


if __name__ == "__main__":
    main()
