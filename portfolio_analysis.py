import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Configuration
FILE_PATH = 'c:/Users/mikia/Downloads/Portafolios de inversion/Rz5Ro6efSue-UaOnn2rnbg_d9afded38cb0434cb108f0a96206dcf1_Ejercicio-practico.xlsx'
OUTPUT_METRICS = 'portfolio_metrics.xlsx'
OUTPUT_PLOT = 'risk_return_plot.png'
OUTPUT_REPORT = 'portfolio_report.txt'

# Set style
sns.set(style='whitegrid')
plt.rcParams['figure.figsize'] = (10, 6)

def main():
    print("Loading data...")
    # Load data - Header is at row 3 (0-indexed), so header=3
    # Columns: Periodo, NFLX, TSLA, BRK-B
    try:
        df = pd.read_excel(FILE_PATH, header=3)
        # Select relevant columns (assuming they are the first 4 based on inspection)
        # The inspection showed: Periodo (Col 1), NFLX (Col 2), TSLA (Col 3), BRK-B (Col 4)
        # Pandas uses 0-based indexing for columns in iloc, but read_excel with header=3 should give us names.
        # Let's filter by name to be safe, or by index if names are messy.
        
        # Clean column names (strip whitespace)
        df.columns = df.columns.str.strip()
        
        # Identify columns
        cols = ['Periodo', 'NFLX', 'TSLA', 'BRK-B']
        # Check if they exist
        if not all(col in df.columns for col in cols):
            # Fallback to index if names don't match exactly
            print("Warning: Exact column names not found, attempting by index...")
            df = df.iloc[:, 1:5] # Cols 1, 2, 3, 4 (Periodo, NFLX, TSLA, BRK-B)
            df.columns = cols
        else:
            df = df[cols]

        # Drop rows with missing dates or data
        df = df.dropna(subset=['Periodo'])
        df['Periodo'] = pd.to_datetime(df['Periodo'])
        df.set_index('Periodo', inplace=True)
        
        # Ensure numeric data
        for col in ['NFLX', 'TSLA', 'BRK-B']:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        df = df.dropna()
        print(f"Data loaded. Shape: {df.shape}")
        print(df.head())

    except Exception as e:
        print(f"Error loading data: {e}")
        return

    # 2. Calculate Daily Arithmetic Returns
    # Rt = Pt / Pt-1 - 1
    daily_returns = df.pct_change().dropna()
    
    # 3. Calculate Expected Return (Mean) and Risk (Std Dev) Daily
    expected_return_daily = daily_returns.mean()
    risk_daily = daily_returns.std()

    # 4. Annualized Metrics
    # Return: (1 + R_daily)^252 - 1
    expected_return_annual = (1 + expected_return_daily)**252 - 1
    # Volatility: sigma_daily * sqrt(252)
    risk_annual = risk_daily * np.sqrt(252)

    summary_stats = pd.DataFrame({
        'Daily Return': expected_return_daily,
        'Daily Risk': risk_daily,
        'Annual Return': expected_return_annual,
        'Annual Risk': risk_annual
    })
    print("\nSummary Statistics:")
    print(summary_stats)

    # 5. Plot Risk vs Return
    plt.figure(figsize=(10, 6))
    x = summary_stats['Annual Risk']
    y = summary_stats['Annual Return']
    
    plt.scatter(x, y, s=100, c='blue', alpha=0.5)
    
    for i, txt in enumerate(summary_stats.index):
        plt.annotate(txt, (x[i], y[i]), xytext=(10,10), textcoords='offset points')
        
    plt.title('Risk vs Return (Annualized)')
    plt.xlabel('Annual Risk (Volatility)')
    plt.ylabel('Annual Expected Return')
    plt.grid(True)
    plt.savefig(OUTPUT_PLOT)
    print(f"Plot saved to {OUTPUT_PLOT}")

    # 6. Portfolio Weights
    # 2 NFLX, 2 TSLA, 3 BRK-B
    # Price: Most recent
    latest_prices = df.iloc[-1]
    quantities = np.array([2, 2, 3]) # NFLX, TSLA, BRK-B (Order must match df columns)
    # Ensure order matches
    # df columns are NFLX, TSLA, BRK-B
    
    position_values = latest_prices * quantities
    total_portfolio_value = position_values.sum()
    weights = position_values / total_portfolio_value
    
    print("\nPortfolio Weights:")
    print(weights)

    # 7. Portfolio Expected Return
    # E(Rp) = sum(E(Ri) * wi)
    # Use Annual Expected Returns
    portfolio_return_annual = np.sum(weights * expected_return_annual)
    print(f"Portfolio Expected Return (Annual): {portfolio_return_annual:.4f}")

    # 8. Covariances
    # Calculate Annual Covariance Matrix
    cov_matrix_daily = daily_returns.cov()
    cov_matrix_annual = cov_matrix_daily * 252
    
    print("\nAnnual Covariance Matrix:")
    print(cov_matrix_annual)
    
    # Specific Covariances requested
    cov_nflx_tsla = cov_matrix_annual.loc['NFLX', 'TSLA']
    cov_nflx_brk = cov_matrix_annual.loc['NFLX', 'BRK-B']
    cov_tsla_brk = cov_matrix_annual.loc['TSLA', 'BRK-B']

    # 9. Portfolio Risk
    # Formula: sigma^2 = sum(wi^2 * sigma_i^2) + sum(2 * wi * wj * cov_ij)
    
    w_nflx = weights['NFLX']
    w_tsla = weights['TSLA']
    w_brk = weights['BRK-B']
    
    var_nflx = cov_matrix_annual.loc['NFLX', 'NFLX']
    var_tsla = cov_matrix_annual.loc['TSLA', 'TSLA']
    var_brk = cov_matrix_annual.loc['BRK-B', 'BRK-B']
    
    part1 = (w_nflx**2 * var_nflx) + (w_tsla**2 * var_tsla) + (w_brk**2 * var_brk)
    part2 = (2 * cov_nflx_tsla * w_nflx * w_tsla) + \
            (2 * cov_nflx_brk * w_nflx * w_brk) + \
            (2 * cov_tsla_brk * w_tsla * w_brk)
            
    portfolio_variance = part1 + part2
    portfolio_risk = np.sqrt(portfolio_variance)
    
    print(f"Portfolio Variance: {portfolio_variance:.6f}")
    print(f"Portfolio Risk (Std Dev): {portfolio_risk:.4f}")

    # 10. Save Results
    with pd.ExcelWriter(OUTPUT_METRICS) as writer:
        summary_stats.to_excel(writer, sheet_name='Asset Metrics')
        weights.to_frame('Weights').to_excel(writer, sheet_name='Portfolio Weights')
        cov_matrix_annual.to_excel(writer, sheet_name='Covariance Matrix')
        
        # Summary sheet
        summary_data = {
            'Metric': ['Portfolio Return (Annual)', 'Portfolio Risk (Annual)', 'Portfolio Variance'],
            'Value': [portfolio_return_annual, portfolio_risk, portfolio_variance]
        }
        pd.DataFrame(summary_data).to_excel(writer, sheet_name='Portfolio Summary', index=False)
        
    print(f"Results saved to {OUTPUT_METRICS}")

if __name__ == "__main__":
    main()
