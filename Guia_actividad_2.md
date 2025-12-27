Hola Miguel Ángel. Es un placer saludarte nuevamente.

Entiendo perfectamente el enfoque que quieres dar a esta actividad. Como profesional con un perfil que combina Ingeniería Industrial, Estadística y Ciencia de Datos, migrar este ejercicio de Excel a **Python** es el paso natural y lógico. Excel es excelente para prototipar y entender la mecánica fila por fila, pero Python te ofrece escalabilidad, reproducibilidad y potencia de cálculo para optimizaciones complejas, alineándose con tu identidad de "racionalista imaginativo" que busca herramientas robustas.

A continuación, presento el informe guía paso a paso para resolver el "Ejercicio Práctico Frontera Eficiente" utilizando Python. He estructurado el código para que siga exactamente la secuencia de 10 puntos solicitada en la actividad, citando los fundamentos teóricos de tus notas de clase.

-----

# Informe Técnico: Construcción de la Frontera Eficiente en Python

[cite\_start]**Objetivo:** Implementar el modelo de optimización de portafolios de Markowitz utilizando Python (Librerías `pandas`, `numpy`, `scipy` y `matplotlib`), replicando y automatizando la lógica tradicionalmente aplicada en Excel[cite: 11].

**Requisitos Previos:**
Asegúrate de tener instaladas las siguientes librerías:

```bash
pip install pandas numpy matplotlib scipy yfinance
```

-----

### 1\. Carga y Preparación de Datos

**Instrucción:** Descargar y organizar la información de las acciones (AAPL, BAC, INTC, GME, BA, BABA, UA, KO, NVDA, FB).

**Implementación en Python:**
[cite\_start]Dado que el archivo CSV proporcionado tiene un formato irregular (encabezados mezclados con datos), primero realizamos una limpieza para obtener un DataFrame estructurado con el `Periodo` como índice y las acciones como columnas[cite: 58, 61, 62].

```python
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import scipy.optimize as optimize

# Cargar datos (asumiendo que has limpiado el CSV para tener solo fechas y precios)
# Si usas el archivo crudo, es necesario saltar las primeras filas innecesarias
# Para este ejemplo, simulamos la carga limpia:
df = pd.read_csv('Ejercicio.csv', header=4) # Ajusta 'header' según la fila real de títulos

# Seleccionar solo las columnas de interés y la fecha
cols = ['Periodo', 'AAPL', 'BAC', 'INTC ', 'GME', 'BA', 'BABA', 'UA', 'KO', 'NVDA', 'FB']
df = df[cols].dropna()

# Convertir Periodo a datetime y establecer como índice
df['Periodo'] = pd.to_datetime(df['Periodo'])
df.set_index('Periodo', inplace=True)

# Asegurar que los datos son numéricos
df = df.apply(pd.to_numeric)

print("Datos cargados correctamente. Dimensiones:", df.shape)
```

### 2\. Cálculo de Retornos Aritméticos Diarios

**Instrucción:** Calcular $R_{t}=\frac{P_{t}}{P_{t-1}}-1$.

[cite\_start]**Teoría:** Se calculan los cambios porcentuales diarios para normalizar el comportamiento de los activos[cite: 64].

```python
# pct_change() realiza exactamente la operación Pt / Pt-1 - 1
retornos_diarios = df.pct_change().dropna()
print(retornos_diarios.head())
```

### 3\. Retornos Esperados y Volatilidad Diaria

**Instrucción:** Calcular la media aritmética (retorno esperado) y la desviación estándar (volatilidad) de los datos diarios.

```python
media_diaria = retornos_diarios.mean()
volatilidad_diaria = retornos_diarios.std()
```

### 4\. Anualización de Métricas

[cite\_start]**Instrucción:** Proyectar las métricas a términos anuales usando el factor de 252 días bursátiles[cite: 68].

**Teoría:**

  * [cite\_start]**Retorno Anual:** $(1+Retorno\ Diario)^{252}-1$[cite: 66, 67].
  * [cite\_start]**Volatilidad Anual:** $\sqrt{252} \cdot Volatilidad\ Diaria$[cite: 69, 70, 117].

<!-- end list -->

```python
retornos_anuales = (1 + media_diaria)**252 - 1
volatilidad_anual = volatilidad_diaria * np.sqrt(252)

# Crear un DataFrame resumen para visualizar
resumen_activos = pd.DataFrame({
    'Retorno Anual': retornos_anuales,
    'Volatilidad Anual': volatilidad_anual
})
print(resumen_activos)
```

### 5\. Gráfico de Relación Riesgo-Retorno (Activos Individuales)

**Instrucción:** Graficar volatilidad anual (Eje X) vs. retorno esperado anual (Eje Y).

[cite\_start]**Teoría:** Visualizar activos individuales ayuda a identificar cuáles son ineficientes por sí solos (alto riesgo, bajo retorno)[cite: 18].

```python
plt.figure(figsize=(10, 6))
plt.scatter(volatilidad_anual, retornos_anuales, marker='o', s=100)

# Etiquetas para cada punto
for i, txt in enumerate(resumen_activos.index):
    plt.annotate(txt, (volatilidad_anual[i], retornos_anuales[i]), xytext=(10,0), textcoords='offset points')

plt.title('Relación Riesgo-Retorno (Activos Individuales)')
[cite_start]plt.xlabel('Volatilidad Anual (Riesgo) [cite: 18]')
[cite_start]plt.ylabel('Retorno Esperado Anual [cite: 18]')
plt.grid(True)
plt.show()
```

### 6\. Matriz VarCov Anual

**Instrucción:** Calcular la matriz de varianzas y covarianzas anualizada.

[cite\_start]**Teoría:** Esta matriz es el "corazón" del cálculo de riesgo, capturando cómo interactúan los activos (correlación)[cite: 25, 72]. [cite\_start]Se debe anualizar multiplicando la matriz diaria por 252[cite: 89].

```python
cov_matrix_diaria = retornos_diarios.cov()
cov_matrix_anual = cov_matrix_diaria * 252
print("Matriz VarCov Anualizada calculada.")
```

### 7\. Vector de Pesos Inicial

**Instrucción:** Generar un vector de porcentajes invertidos ($W$) arbitrario que sume 100%.

```python
num_activos = len(df.columns)
pesos = np.random.random(num_activos)
pesos /= np.sum(pesos) # Normalizar para que sume 1
print("Pesos iniciales:", pesos)
```

### 8\. Cálculo Matricial del Portafolio

**Instrucción:** Calcular retorno y riesgo usando álgebra lineal.

**Teoría:**

  * [cite\_start]**Retorno Portafolio:** $E(R_p) = W \cdot E(R_i)$[cite: 79, 80, 114].
  * [cite\_start]**Varianza Portafolio:** $\sigma_p^2 = W^T \cdot \Sigma \cdot W$[cite: 83, 87, 116].

<!-- end list -->

```python
def metricas_portafolio(weights, mean_returns, cov_matrix):
    # Retorno: Producto punto de pesos y retornos anuales
    retorno_p = np.sum(mean_returns * weights)
    
    # Riesgo: Raíz de (Pesos Transpuesto * Matriz Cov * Pesos)
    riesgo_p = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
    
    return retorno_p, riesgo_p

retorno_actual, riesgo_actual = metricas_portafolio(pesos, retornos_anuales, cov_matrix_anual)
print(f"Portafolio Aleatorio -> Retorno: {retorno_actual:.2%}, Riesgo: {riesgo_actual:.2%}")
```

### 9\. Portafolio de Mínima Varianza Global

**Instrucción:** Optimizar para encontrar el riesgo mínimo posible ($\sigma_p$) sujeto a $\sum W_i = 1$ y $W_i \geq 0$.

[cite\_start]**Teoría:** Buscamos el punto más a la izquierda de la frontera ("la nariz" de la curva)[cite: 104, 111]. [cite\_start]Usamos `scipy.optimize.minimize` como sustituto del Solver de Excel[cite: 93].

```python
def minimizar_volatilidad(weights):
    return metricas_portafolio(weights, retornos_anuales, cov_matrix_anual)[1]

# Restricciones y Límites
[cite_start]constraints = ({'type': 'eq', 'fun': lambda x: np.sum(x) - 1}) # Suma de pesos = 1 [cite: 99]
[cite_start]bounds = tuple((0, 1) for asset in range(num_activos)) # Pesos entre 0 y 1 (No short selling) [cite: 100]
init_guess = [1/num_activos] * num_activos # Pesos iguales para empezar

# Optimización
opt_min_var = optimize.minimize(minimizar_volatilidad, init_guess, 
                                method='SLSQP', bounds=bounds, constraints=constraints)

min_var_retorno, min_var_riesgo = metricas_portafolio(opt_min_var.x, retornos_anuales, cov_matrix_anual)

print(f"Portafolio Mínima Varianza -> Retorno: {min_var_retorno:.2%}, Riesgo: {min_var_riesgo:.2%}")
```

### 10\. Construcción y Gráfico de la Frontera Eficiente

[cite\_start]**Instrucción:** Realizar el "barrido" desde el retorno de mínima varianza hasta el retorno máximo, optimizando el riesgo para cada nivel de retorno objetivo[cite: 102, 103].

**Implementación:**

1.  Definir un rango de retornos objetivos (`target_returns`).
2.  [cite\_start]Para cada `target`, minimizar la volatilidad con una restricción extra: el retorno del portafolio debe ser igual al `target`[cite: 101].

<!-- end list -->

```python
# Rango de retornos: Desde el Min Var hasta el máximo retorno individual de un activo
target_returns = np.linspace(min_var_retorno, retornos_anuales.max(), 50)
frontier_volatility = []

for target in target_returns:
    # Restricción adicional: Retorno = Target
    constraints_frontier = (
        {'type': 'eq', 'fun': lambda x: np.sum(x) - 1},
        {'type': 'eq', 'fun': lambda x: metricas_portafolio(x, retornos_anuales, cov_matrix_anual)[0] - target}
    )
    
    result = optimize.minimize(minimizar_volatilidad, init_guess, 
                               method='SLSQP', bounds=bounds, constraints=constraints_frontier)
    frontier_volatility.append(result.fun)

# [cite_start]--- GRÁFICO FINAL --- [cite: 108]
plt.figure(figsize=(12, 8))

# 1. Frontera Eficiente
[cite_start]plt.plot(frontier_volatility, target_returns, 'b--', linewidth=2, label='Frontera Eficiente [cite: 19]')

# 2. Activos Individuales
plt.scatter(volatilidad_anual, retornos_anuales, marker='o', color='red', s=50, label='Activos Individuales')
for i, txt in enumerate(resumen_activos.index):
    plt.annotate(txt, (volatilidad_anual[i], retornos_anuales[i]), xytext=(5,5), textcoords='offset points')

# 3. Portafolio de Mínima Varianza
[cite_start]plt.scatter(min_var_riesgo, min_var_retorno, marker='*', color='green', s=300, label='Mínima Varianza Global [cite: 104]')

plt.title('Frontera Eficiente de Markowitz (Python)')
[cite_start]plt.xlabel('Volatilidad Anual (Riesgo) [cite: 18]')
[cite_start]plt.ylabel('Retorno Esperado Anual [cite: 18]')
plt.legend()
plt.grid(True)
plt.show()
```

-----

### Próximo Paso para el Usuario

Miguel, este código reemplaza completamente el flujo de trabajo manual en Excel. [cite\_start]Dado tu interés en las finanzas cuantitativas y algoritmos, **¿te gustaría que agreguemos el cálculo del Ratio de Sharpe para encontrar el "Portafolio Tangente" óptimo y graficar la Línea de Mercado de Capitales (CML), tal como se menciona en la sección teórica de tus notas?**[cite: 167, 170].