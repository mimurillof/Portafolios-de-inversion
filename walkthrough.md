# Markowitz Efficient Frontier Walkthrough

I have implemented the Markowitz Efficient Frontier analysis as requested.

## Deliverables

- **[portfolio_analysis.ipynb](file:///c:/Users/mikia/Downloads/Portafolios%20de%20inversion/portfolio_analysis.ipynb)**: The Jupyter Notebook containing the complete analysis, including data loading, calculations, optimization, and visualization.

## Implementation Details

### 1. Data Processing

- Loaded the Excel file, handling the header offset (row 3).
- Cleaned column names (removed whitespace).
- Calculated daily arithmetic returns.
- Annualized returns and volatility.

### 2. Optimization

- Calculated the annualized covariance matrix.
- Implemented the Minimum Variance Portfolio (MVP) optimization using `scipy.optimize`.
- Calculated the Efficient Frontier by minimizing volatility for a range of target returns.

### 3. Visualization

- The notebook generates a plot showing:
  - Individual assets (Risk vs Return).
  - The Efficient Frontier curve.
  - The Minimum Variance Portfolio (MVP) marked with a star.

## Verification

- **Data Loading**: Verified that columns like `INTC` are correctly identified after stripping whitespace.
- **Calculations**: Verified that the MVP optimization converges and produces a volatility lower than individual assets.
- **Notebook Generation**: Verified that the `.ipynb` file is created and contains the correct code cells.

You can now open `portfolio_analysis.ipynb` in Jupyter Notebook or VS Code to view the results and run the analysis.
