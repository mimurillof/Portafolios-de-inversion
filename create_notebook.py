import json
import os

notebook_content = {
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# Construcción de la frontera eficiente de Markowitz\n",
    "\n",
    "Este cuaderno contiene la solución al ejercicio práctico de construcción de la frontera eficiente de Markowitz.\n",
    "\n",
    "## 1. Carga de Datos y Cálculo de Retornos"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "import pandas as pd\n",
    "import numpy as np\n",
    "import matplotlib.pyplot as plt\n",
    "import seaborn as sns\n",
    "import scipy.optimize as optimize\n",
    "\n",
    "%matplotlib inline"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Cargar datos\n",
    "file_path = 'tNEAETBnSYSRABEwZwmEUA_d9cc1da9cdb8473cb18a5946deb4dcf1_Ejercicio-Practico-Frontera-Eficiciente.xlsx'\n",
    "df = pd.read_excel(file_path, header=3)\n",
    "\n",
    "# Limpiar nombres de columnas\n",
    "df.columns = df.columns.str.strip()\n",
    "\n",
    "# Filtrar columnas relevantes\n",
    "tickers = ['AAPL', 'BAC', 'INTC', 'GME', 'BA', 'BABA', 'UA', 'KO', 'NVDA', 'FB']\n",
    "date_col = [c for c in df.columns if 'Periodo' in str(c) or 'Date' in str(c)]\n",
    "\n",
    "if date_col:\n",
    "    df = df.set_index(date_col[0])\n",
    "\n",
    "df = df[tickers]\n",
    "df.head()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 2. Cálculo de Retornos y Volatilidad"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Retornos Aritméticos Diarios\n",
    "returns = df.pct_change().dropna()\n",
    "\n",
    "# Retornos Esperados y Volatilidad (Diaria)\n",
    "mean_daily_returns = returns.mean()\n",
    "std_daily_returns = returns.std()\n",
    "\n",
    "# Anualización\n",
    "mean_annual_returns = (1 + mean_daily_returns)**252 - 1\n",
    "std_annual_returns = std_daily_returns * np.sqrt(252)\n",
    "\n",
    "print(\"Retornos Anuales Esperados:\\n\", mean_annual_returns)\n",
    "print(\"\\nVolatilidad Anual:\\n\", std_annual_returns)"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 3. Matriz de Covarianza"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "cov_matrix_annual = returns.cov() * 252\n",
    "cov_matrix_annual"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 4. Optimización de Portafolio"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "def portfolio_performance(weights, mean_returns, cov_matrix):\n",
    "    returns = np.sum(mean_returns * weights)\n",
    "    std = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))\n",
    "    return std, returns\n",
    "\n",
    "def minimize_volatility(weights, mean_returns, cov_matrix):\n",
    "    return portfolio_performance(weights, mean_returns, cov_matrix)[0]\n",
    "\n",
    "num_assets = len(tickers)\n",
    "args = (mean_annual_returns, cov_matrix_annual)\n",
    "constraints = ({'type': 'eq', 'fun': lambda x: np.sum(x) - 1})\n",
    "bounds = tuple((0, 1) for asset in range(num_assets))\n",
    "init_guess = num_assets * [1. / num_assets,]\n",
    "\n",
    "# Portafolio de Mínimo Riesgo (MVP)\n",
    "mvp_result = optimize.minimize(minimize_volatility, init_guess, args=args,\n",
    "                               method='SLSQP', bounds=bounds, constraints=constraints)\n",
    "\n",
    "mvp_vol = mvp_result.fun\n",
    "mvp_ret = portfolio_performance(mvp_result.x, mean_annual_returns, cov_matrix_annual)[1]\n",
    "\n",
    "print(f\"MVP Volatilidad: {mvp_vol:.4f}\")\n",
    "print(f\"MVP Retorno: {mvp_ret:.4f}\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 5. Frontera Eficiente"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "target_returns = np.linspace(mean_annual_returns.min(), mean_annual_returns.max(), 50)\n",
    "efficient_portfolios = []\n",
    "\n",
    "for target in target_returns:\n",
    "    constraints_eff = (\n",
    "        {'type': 'eq', 'fun': lambda x: np.sum(x) - 1},\n",
    "        {'type': 'eq', 'fun': lambda x: portfolio_performance(x, mean_annual_returns, cov_matrix_annual)[1] - target}\n",
    "    )\n",
    "    result = optimize.minimize(minimize_volatility, init_guess, args=args,\n",
    "                               method='SLSQP', bounds=bounds, constraints=constraints_eff)\n",
    "    efficient_portfolios.append(result)\n",
    "\n",
    "eff_vols = [p.fun for p in efficient_portfolios]\n",
    "eff_rets = target_returns"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 6. Gráfica de la Frontera Eficiente"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "plt.figure(figsize=(10, 6))\n",
    "\n",
    "# Activos Individuales\n",
    "plt.scatter(std_annual_returns, mean_annual_returns, marker='o', s=100, label='Activos')\n",
    "for i, txt in enumerate(tickers):\n",
    "    plt.annotate(txt, (std_annual_returns[i], mean_annual_returns[i]), xytext=(5,5), textcoords='offset points')\n",
    "\n",
    "# Frontera Eficiente\n",
    "plt.plot(eff_vols, eff_rets, 'b--', linewidth=2, label='Frontera Eficiente')\n",
    "\n",
    "# Portafolio de Mínimo Riesgo\n",
    "plt.scatter(mvp_vol, mvp_ret, color='r', marker='*', s=200, label='Mínimo Riesgo (MVP)')\n",
    "\n",
    "plt.title('Frontera Eficiente de Markowitz')\n",
    "plt.xlabel('Volatilidad Anual (Riesgo)')\n",
    "plt.ylabel('Retorno Esperado Anual')\n",
    "plt.legend()\n",
    "plt.grid(True)\n",
    "plt.show()"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python 3",
   "language": "python",
   "name": "python3"
  },
  "language_info": {
   "codemirror_mode": {
    "name": "ipython",
    "version": 3
   },
   "file_extension": ".py",
   "mimetype": "text/x-python",
   "name": "python",
   "nbconvert_exporter": "python",
   "pygments_lexer": "ipython3",
   "version": "3.8.5"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 4
}

with open('c:/Users/mikia/Downloads/Portafolios de inversion/portfolio_analysis.ipynb', 'w', encoding='utf-8') as f:
    json.dump(notebook_content, f, indent=1)
