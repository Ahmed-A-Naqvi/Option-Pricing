# Option Pricing Calculator

This application provides a modern web interface for calculating option prices using multiple methods:
- Black-Scholes (analytical)
- Monte Carlo simulation
- Binomial model
- Finite Difference method

## Features

- Interactive web interface built with Dash
- Real-time calculations
- Visual comparison of different pricing methods
- Support for both call and put options
- Customizable parameters

## Installation

1. Clone this repository
2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the application:
```bash
python app.py
```

2. Open your web browser and navigate to `http://127.0.0.1:8050`

3. Input the following parameters:
   - Stock Price (S)
   - Strike Price (K)
   - Time to Maturity (T)
   - Risk-free Rate (r)
   - Volatility (σ)
   - Option Type (Call/Put)

4. Click "Calculate" to see the results

## Implementation Details

The application uses the following methods for option pricing:

1. **Black-Scholes**: Analytical solution for European options
2. **Monte Carlo**: Simulation-based approach with 10,000 paths
3. **Binomial**: Cox-Ross-Rubinstein model with 100 steps
4. **Finite Difference**: Explicit scheme with 100x100 grid

## Dependencies

- dash
- dash-bootstrap-components
- numpy
- pandas
- plotly
- scipy

## License

MIT License 