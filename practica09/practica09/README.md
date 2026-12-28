# Práctica 09 – Generación de variables aleatorias mediante el método de aceptación-rechazo de Von Neumann

| | |
|---|---|
| **Asignatura** | Simulación – Ciclo 5 |
| **Carrera** | Computación – FEIRNNR, Universidad Nacional de Loja |
| **Unidad** | U2: Generación de números pseudoaleatorios y generación de variables aleatorias |
| **Docente** | José O. Guamán Q. |
| **Práctica** | Nro. 09 (no calificada, necesaria para la siguiente práctica) |

---

## 1. Objetivo

Implementar y analizar el método de aceptación-rechazo de Von Neumann para generar variables aleatorias que sigan una distribución objetivo, usando una distribución propuesta y Python. Metas específicas de la guía:

1. Comprender los fundamentos matemáticos del método y sus condiciones de aplicación.
2. Implementar el algoritmo en Python.
3. Generar muestras de una distribución objetivo a partir de una distribución propuesta.
4. Visualizar los valores aceptados y rechazados.
5. Calcular e interpretar la eficiencia del algoritmo.
6. Analizar cómo influye la distribución propuesta en el rendimiento.

## 2. Contenido del paquete

```
practica09/
├── README.md                          <- este documento (desarrollo, resultados y preguntas de control)
├── python/
│   └── practica09.py                  <- implementación completa (NumPy, Pandas, SciPy, Matplotlib)
├── java/
│   └── Practica09.java                <- implementación equivalente en Java (sin librerías externas)
└── resultados/
    ├── 01_histograma_curva_2x.png            <- histogramas + curva f(x)=2x (N = 1 000, 5 000, 10 000)
    ├── 02_aceptados_rechazados_2x.png        <- puntos aceptados/rechazados, f(x)=2x
    ├── 03_histograma_curva_3x2.png           <- actividad complementaria f(x)=3x²
    ├── 04_aceptados_rechazados_3x2.png
    ├── 05_comparacion_propuestas.png         <- extra: influencia de la propuesta g(x)
    ├── tabla_f2x.csv, tabla_f3x2.csv         (Python)
    ├── variabilidad_2x.csv, variabilidad_3x2.csv
    ├── comparacion_propuestas.csv
    ├── java_tabla_f2x.csv, java_tabla_f3x2.csv, java_aceptados_*.csv
    └── salida_python.txt, salida_java.txt    (salida de consola)
```

## 3. Cómo ejecutar

**Python** (requiere `numpy`, `pandas`, `scipy`, `matplotlib`):

```bash
cd python
pip install numpy pandas scipy matplotlib
python practica09.py
```

**Java** (JDK 11 o superior):

```bash
cd java
javac Practica09.java
java Practica09
# alternativa con JDK 11+: java Practica09.java
```

Ambos programas usan semilla fija (`42`) y se ejecutan desde su propia carpeta porque escriben en `../resultados/`.
(En Windows: desde la carpeta `python`, `cd ..\java` para ir a la de Java.)

---

## 4. Fundamento teórico

Se quiere generar `X` con densidad objetivo `f(x)`, pero no se sabe invertir su FDA (o hacerlo es costoso). Se elige una densidad propuesta `g(x)` fácil de muestrear y una constante `M` tal que

```
f(x) ≤ M · g(x)   para todo x          →   M = máx f(x)/g(x)
```

**Algoritmo:**

1. Generar `X ~ g`.
2. Generar `U ~ U(0,1)`, independiente de `X`.
3. Si `U ≤ f(X) / (M·g(X))` → **aceptar** `X`; si no → **rechazar** y repetir.

Los valores aceptados tienen exactamente densidad `f`, porque `P(aceptar | X = x) = f(x)/(M·g(x))`, y por tanto la densidad de `X` aceptado es proporcional a `g(x)·f(x)/(M·g(x)) = f(x)/M`, que integra `1/M`. Al normalizar queda `f(x)`.

Geométricamente: se lanzan puntos `(X, U·M·g(X))` uniformes bajo la curva `M·g(x)` y se aceptan los que caen bajo `f(x)`.

**Eficiencia:** la probabilidad de aceptar es `∫f/(M·g) = 1/M`, es decir

```
E = (NA / NG) · 100        ET = (1/M) · 100
```

### Casos de la práctica

| | Distribución objetivo | Propuesta | M | Criterio `U ≤ f/(M g)` | ET | Media teórica | Varianza teórica |
|---|---|---|---|---|---|---|---|
| **Principal** | `f(x) = 2x`, 0 ≤ x ≤ 1 | `g(x) = 1` | 2 | `U ≤ X` | 50 % | 2/3 ≈ 0.6667 | 1/18 ≈ 0.0556 |
| **Complementaria** | `f(x) = 3x²`, 0 ≤ x ≤ 1 | `g(x) = 1` | 3 | `U ≤ X²` | 33.33 % | 3/4 = 0.75 | 3/80 ≈ 0.0375 |

El algoritmo está en `aceptacion_rechazo()` (Python) y `simular()` (Java), con el mismo bucle y los mismos pasos que el pseudocódigo de la guía (contadores de aceptados y rechazados, cálculo de `R = f(X)/(M·g(X))`, comparación `U ≤ R` y `E = aceptados/N·100`).

---

## 5. Resultados

### 5.1 Parte principal: f(x) = 2x, M = 2 (tabla de la guía completada)

**Python** (semilla 42):

| Número de candidatos | Aceptados | Rechazados | Eficiencia |
|---|---|---|---|
| 1 000 | **482** | **518** | **48.20 %** |
| 5 000 | **2 515** | **2 485** | **50.30 %** |
| 10 000 | **5 008** | **4 992** | **50.08 %** |

Eficiencia teórica: **50 %**. Diferencias: −1.80, +0.30 y +0.08 puntos porcentuales.

**Java** (semilla 42):

| Número de candidatos | Aceptados | Rechazados | Eficiencia |
|---|---|---|---|
| 1 000 | 504 | 496 | 50.40 % |
| 5 000 | 2 454 | 2 546 | 49.08 % |
| 10 000 | 5 001 | 4 999 | 50.01 % |

**Calidad de la muestra aceptada (Python):**

| N | Media (teórica 0.6667) | Varianza (teórica 0.0556) | p-valor KS |
|---|---|---|---|
| 1 000 | 0.6739 | 0.0580 | 0.2814 |
| 5 000 | 0.6559 | 0.0553 | 0.0034 |
| 10 000 | 0.6714 | 0.0532 | 0.1127 |

> **Sobre el p-valor 0.0034 (N = 5 000):** la prueba de Kolmogorov-Smirnov compara los aceptados con la FDA teórica `F(x) = x²`. Para verificar que no era un error del algoritmo, repetí la simulación con N = 5 000 en 150 semillas distintas: el 5.3 % dio p < 0.05 y el 1.3 % dio p < 0.01, que es justo lo esperado si el generador es correcto. Por tanto, ese valor fue una muestra poco común y no un fallo del método.

### 5.2 Gráficas: curva e histograma

Histogramas de los valores aceptados frente a la curva teórica `f(x) = 2x` (rojo):

![Histogramas y curva 2x](resultados/01_histograma_curva_2x.png)

Candidatos aceptados (verde, bajo la curva) y rechazados (rojo, sobre la curva) para N = 1 000:

![Aceptados y rechazados 2x](resultados/02_aceptados_rechazados_2x.png)

El histograma se aproxima cada vez mejor a la recta `2x` al aumentar N, y la nube de puntos muestra por qué la eficiencia es 50 %: la curva `f(x)=2x` divide el rectángulo de altura `M·g = 2` en dos triángulos de igual área.

### 5.3 Actividad complementaria: f(x) = 3x², M = 3

**Python:**

| Número de candidatos | Aceptados | Rechazados | Eficiencia | Eficiencia teórica |
|---|---|---|---|---|
| 1 000 | 305 | 695 | 30.50 % | 33.33 % |
| 5 000 | 1 694 | 3 306 | 33.88 % | 33.33 % |
| 10 000 | 3 277 | 6 723 | 32.77 % | 33.33 % |

**Java:**

| Número de candidatos | Aceptados | Rechazados | Eficiencia |
|---|---|---|---|
| 1 000 | 321 | 679 | 32.10 % |
| 5 000 | 1 673 | 3 327 | 33.46 % |
| 10 000 | 3 385 | 6 615 | 33.85 % |

Medias de los aceptados en Python: 0.7472, 0.7411 y 0.7524 (teórica 0.75). Todos los p-valores KS fueron mayores que 0.05 (0.4268, 0.1221 y 0.2892).

![Histogramas y curva 3x²](resultados/03_histograma_curva_3x2.png)

![Aceptados y rechazados 3x²](resultados/04_aceptados_rechazados_3x2.png)

### 5.4 Variabilidad de la eficiencia (500 repeticiones por N)

Una sola corrida puede alejarse un poco de 50 %. Para medir cuánto, repetí cada simulación 500 veces:

| N | f(x)=2x: eficiencia media | Desv. estándar observada | Teórica `√(p(1−p)/N)` | f(x)=3x²: eficiencia media | Desv. observada | Teórica |
|---|---|---|---|---|---|---|
| 1 000 | 49.93 % | 1.61 pp | 1.58 pp | 33.32 % | 1.55 pp | 1.49 pp |
| 5 000 | 49.96 % | 0.70 pp | 0.71 pp | 33.34 % | 0.67 pp | 0.67 pp |
| 10 000 | 49.96 % | 0.47 pp | 0.50 pp | 33.31 % | 0.46 pp | 0.47 pp |

La eficiencia media converge a la teórica (50 % y 33.33 %) y su dispersión coincide con la fórmula binomial y decrece como `1/√N`. Esto explica que con N = 1 000 la desviación de −1.80 pp (Python) o −2.83 pp (3x²) sea normal.

### 5.5 Extra: influencia de la distribución propuesta (objetivo f(x) = 3x², N = 10 000)

Se comparan dos propuestas para el mismo objetivo. La segunda, `g(x) = 2x`, se muestrea con la Transformada Inversa de la práctica 8 (`X = √U`), y `M = máx 3x²/2x = 1.5`:

| Propuesta g(x) | M | Aceptados | Rechazados | Eficiencia | Teórica |
|---|---|---|---|---|---|
| `g(x) = 1` (uniforme) | 3.0 | 3 377 | 6 623 | 33.77 % | 33.33 % |
| `g(x) = 2x` (Transf. Inversa) | 1.5 | 6 680 | 3 320 | 66.80 % | 66.67 % |

![Comparación de propuestas](resultados/05_comparacion_propuestas.png)

Una propuesta más parecida al objetivo (`2x` se parece más a `3x²` que una constante) deja menos área desperdiciada entre `M·g(x)` y `f(x)` y **duplica la eficiencia** con la misma cantidad de candidatos.

---

## 6. Preguntas de control

**1. ¿Cuál es el fundamento matemático del método de aceptación-rechazo de Von Neumann?**

Se busca una densidad `g(x)` fácil de muestrear y una constante `M` tal que `f(x) ≤ M·g(x)` para todo `x`. Se genera `X ~ g` y `U ~ U(0,1)` y se acepta `X` con probabilidad `f(X)/(M·g(X))`, es decir, cuando `U ≤ f(X)/(M·g(X))`. La densidad de los valores aceptados resulta `g(x)·[f(x)/(M·g(x))] / (1/M) = f(x)`, así que la muestra aceptada tiene exactamente la distribución objetivo. Geométricamente, se generan puntos uniformes bajo la curva `M·g(x)` y se conservan los que quedan bajo `f(x)`. La probabilidad global de aceptar es `1/M`, de donde sale la eficiencia teórica.

**2. ¿Por qué es necesario utilizar una constante M para aplicar este método?**

Porque la razón `f(x)/g(x)` puede ser mayor que 1, y una probabilidad de aceptación no puede superar 1. `M` es una cota superior de `f/g` que garantiza `f(x)/(M·g(x)) ≤ 1` para todo `x`, de modo que la comparación con `U` sea una probabilidad válida y la envolvente `M·g(x)` cubra completamente a `f(x)`. Si `M` fuera menor que `máx f/g`, la envolvente quedaría por debajo de `f` en algún punto y el método subrepresentaría esa zona (la muestra no tendría la distribución correcta). Aquí: `máx 2x/1 = 2` y `máx 3x²/1 = 3`. Se debe usar el menor `M` posible, porque `M` más grande funciona igual pero desperdicia más candidatos.

**3. ¿Qué representa la variable aleatoria uniforme U en el algoritmo?**

Es el "sorteo" que decide si un candidato se acepta o no. Compara el número aleatorio con la probabilidad de aceptación `R = f(X)/(M·g(X))`: como `P(U ≤ R) = R`, el candidato `X` se acepta con probabilidad exactamente `R`. En la interpretación geométrica, `U·M·g(X)` es la altura aleatoria del punto bajo la envolvente (eje vertical de las gráficas); si cae bajo `f(X)` se acepta. Debe ser independiente de `X`.

**4. ¿Por qué algunos candidatos generados son rechazados?**

Porque `g` no es igual a `f`: la propuesta genera candidatos con la densidad `g`, pero el objetivo quiere más valores donde `f` es alta y menos donde es baja. El rechazo "corrige" esa diferencia eliminando candidatos de las zonas donde `g` sobrerrepresenta a `f`. Con `f(x)=2x` y `g=1`, un candidato cerca de `x=0.1` solo se acepta con probabilidad `0.1`, mientras que uno cerca de `x=0.9` se acepta con probabilidad `0.9`. Por eso en la gráfica los puntos rojos se acumulan arriba a la izquierda, donde la curva `f` es baja.

**5. ¿Qué relación existe entre la constante M y la eficiencia del algoritmo?**

Son inversamente proporcionales: `E = 1/M` (en %, `ET = 100/M`). Con `M = 2` se acepta 1 de cada 2 candidatos (50 %); con `M = 3`, 1 de cada 3 (33.33 %); con `M = 1.5` (propuesta `g = 2x`), 2 de cada 3 (66.67 %). En los resultados: 50.08 % para `M=2` y 32.77 % para `M=3` (N = 10 000), y en el experimento extra, 33.77 % frente a 66.80 % para el mismo objetivo. Además, el número promedio de candidatos que se necesitan para obtener una muestra válida es `M`. El caso ideal es `M = 1` (`g = f`, sin rechazos).

**6. ¿Qué consecuencias tiene seleccionar una distribución propuesta muy diferente de la distribución objetivo?**

Aumenta `M` y baja la eficiencia: se desperdician muchos candidatos y se requiere más cómputo y más números aleatorios (dos por candidato) para obtener la misma cantidad de valores aceptados. Si `g` se parece poco a `f`, la envolvente queda lejos de la curva y la mayoría de los puntos se rechazan. En el caso extremo, si `g` tiene colas más livianas que `f` (por ejemplo, `f/g` no está acotada), no existe un `M` finito y el método no se puede aplicar. La muestra aceptada sigue siendo correcta, pero obtenerla es más caro. Lo comprobamos en la sección 5.5: cambiar `g=1` por `g=2x` para el objetivo `3x²` duplicó la eficiencia (de 33.8 % a 66.8 %).

**7. ¿Qué sucede con la precisión de los resultados cuando se incrementa el número de muestras?**

Mejora. Por la ley de los grandes números, la eficiencia observada, la media y la varianza de los aceptados convergen a sus valores teóricos, y el histograma se ajusta mejor a la curva `f(x)`. El error típico de la eficiencia es `√(p(1−p)/N)` con `p = 1/M`: para `M = 2` baja de 1.58 pp (N = 1 000) a 0.71 pp (N = 5 000) y 0.50 pp (N = 10 000), lo que se confirmó con 500 repeticiones (sección 5.4). Esto decrece como `1/√N`: para dividir el error por 2 hay que cuadruplicar N. Aun así, una corrida individual puede desviarse (por ejemplo, 48.20 % con N = 1 000); la mejora es en promedio, no garantizada en cada corrida.

**8. ¿En qué situaciones resulta conveniente utilizar aceptación-rechazo en lugar del método de la transformada inversa?**

Cuando la FDA no se puede invertir de forma cerrada o su cálculo es costoso (por ejemplo, la normal, la gamma o la beta con ciertos parámetros), cuando solo se conoce la densidad salvo una constante de normalización (basta con `f` proporcional), cuando la densidad es muy irregular, multimodal o está definida por tramos, y en dominios con restricciones o de varias dimensiones, donde invertir la FDA conjunta es inviable. La Transformada Inversa sigue siendo preferible cuando `F⁻¹` existe en forma cerrada (como la exponencial), porque usa un solo número uniforme por valor y no rechaza nada. Ambos métodos se pueden combinar, como en la sección 5.5, donde se muestrea la propuesta `g=2x` por Transformada Inversa dentro de un esquema de aceptación-rechazo.

---

## 7. Conclusiones

- El método generó muestras con la distribución objetivo en ambos casos: los histogramas siguen las curvas `2x` y `3x²`, y las medias y varianzas de los aceptados se acercan a los valores teóricos (2/3 y 1/18; 3/4 y 3/80).
- La eficiencia experimental se aproximó a la teórica: 48.20 %, 50.30 % y 50.08 % frente a 50 % para `f=2x`; y 30.50 %, 33.88 % y 32.77 % frente a 33.33 % para `f=3x²`.
- La desviación respecto a la eficiencia teórica es estadística y decrece como `1/√N`.
- `M` determina el costo del método (`E = 1/M`) y elegir una propuesta cercana al objetivo reduce `M` y mejora el rendimiento sin alterar la correctitud.
- Python y Java dan resultados estadísticamente equivalentes. Las diferencias numéricas se deben a que usan generadores pseudoaleatorios distintos.

## 8. Bibliografía

- Diapositivas de la semana 9, asignatura Simulación, UNL.
- Documentación de NumPy, SciPy, Pandas y Matplotlib.
