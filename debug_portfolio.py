import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import scipy.optimize as optimize

# 1. Load Data
file_path = 'c:/Users/mikia/Downloads/Portafolios de inversion/tNEAETBnSYSRABEwZwmEUA_d9cc1da9cdb8473cb18a5946deb4dcf1_Ejercicio-Practico-Frontera-Eficiciente.xlsx'
# Based on previous inspection, header is at row 3 (0-indexed)
df = pd.read_excel(file_path, header=3)

# Inspect loaded data
print("Columns:", df.columns)
print("First few rows:\n", df.head())

# Clean column names (remove whitespace)
df.columns = df.columns.str.strip()

# Filter relevant columns (Date and Tickers)
tickers = ['AAPL', 'BAC', 'INTC', 'GME', 'BA', 'BABA', 'UA', 'KO', 'NVDA', 'FB']
# Check if 'Periodo' or similar exists for date
date_col = [c for c in df.columns if 'Periodo' in str(c) or 'Date' in str(c)]
if date_col:
    df = df.set_index(date_col[0])
else:
    print("WARNING: No date column found, using index as date")

# Keep only ticker columns
df = df[tickers]
print("\nCleaned Data:\n", df.head())

# 2. Calculate Daily Arithmetic Returns
# R_t = P_t / P_{t-1} - 1
returns = df.pct_change().dropna()
print("\nDaily Returns:\n", returns.head())

# 3. Calculate Expected Returns and Volatility
# Mean return
mean_daily_returns = returns.mean()
# Volatility (Std Dev)
std_daily_returns = returns.std()

# Annualize
# E(R)_annual = (1 + E(R)_daily)^252 - 1
mean_annual_returns = (1 + mean_daily_returns)**252 - 1
# Vol_annual = Vol_daily * sqrt(252)
std_annual_returns = std_daily_returns * np.sqrt(252)

print("\nAnnual Expected Returns:\n", mean_annual_returns)
print("\nAnnual Volatility:\n", std_annual_returns)

# 4. Covariance Matrix (Annualized)
# Cov_annual = Cov_daily * 252
cov_matrix_annual = returns.cov() * 252
print("\nAnnual Covariance Matrix:\n", cov_matrix_annual)

# 5. Portfolio Performance Functions
def portfolio_performance(weights, mean_returns, cov_matrix):
    returns = np.sum(mean_returns * weights)
    std = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
    return std, returns

# 6. Minimize Volatility (MVP)
def minimize_volatility(weights, mean_returns, cov_matrix):
    return portfolio_performance(weights, mean_returns, cov_matrix)[0]

num_assets = len(tickers)
args = (mean_annual_returns, cov_matrix_annual)
constraints = ({'type': 'eq', 'fun': lambda x: np.sum(x) - 1})
bounds = tuple((0, 1) for asset in range(num_assets))
init_guess = num_assets * [1. / num_assets,]

mvp_result = optimize.minimize(minimize_volatility, init_guess, args=args,
                               method='SLSQP', bounds=bounds, constraints=constraints)

print("\nMVP Volatility:", mvp_result.fun)
print("MVP Weights:", mvp_result.x)

# 7. Efficient Frontier
target_returns = np.linspace(mean_annual_returns.min(), mean_annual_returns.max(), 50)
efficient_portfolios = []

for target in target_returns:
    constraints_eff = (
        {'type': 'eq', 'fun': lambda x: np.sum(x) - 1},
        {'type': 'eq', 'fun': lambda x: portfolio_performance(x, mean_annual_returns, cov_matrix_annual)[1] - target}
    )
    result = optimize.minimize(minimize_volatility, init_guess, args=args,
                               method='SLSQP', bounds=bounds, constraints=constraints_eff)
    efficient_portfolios.append(result)

eff_vols = [p.fun for p in efficient_portfolios]
eff_rets = target_returns

print("\nEfficient Frontier calculated.")
