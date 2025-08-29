import dash
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
import numpy as np
import plotly.graph_objects as go
from pricing_methods import (
    black_scholes_price,
    monte_carlo_price,
    binomial_price,
    finite_difference_price
)

# Initialize the Dash app
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP], suppress_callback_exceptions=True)

# Layout
app.layout = dbc.Container([
    html.H1("Option Pricing Calculator", className="text-center my-4"),
    
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("Input Parameters", className="card-title"),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Stock Price (S)"),
                            dbc.Input(id="stock-price", type="number", value=100),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Strike Price (K)"),
                            dbc.Input(id="strike-price", type="number", value=100),
                        ], width=6),
                    ], className="mb-3"),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Time to Maturity (T)"),
                            dbc.Input(id="time-to-maturity", type="number", value=1),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Risk-free Rate (r)"),
                            dbc.Input(id="risk-free-rate", type="number", value=0.05),
                        ], width=6),
                    ], className="mb-3"),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Volatility (σ)"),
                            dbc.Input(id="volatility", type="number", value=0.2),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Option Type"),
                            dbc.Select(
                                id="option-type",
                                options=[
                                    {"label": "Call", "value": "call"},
                                    {"label": "Put", "value": "put"}
                                ],
                                value="call"
                            ),
                        ], width=6),
                    ], className="mb-3"),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Parameter to Vary"),
                            dbc.Select(
                                id="vary-parameter",
                                options=[
                                    {"label": "Stock Price (S)", "value": "S"},
                                    {"label": "Strike Price (K)", "value": "K"},
                                    {"label": "Time to Maturity (T)", "value": "T"},
                                    {"label": "Risk-free Rate (r)", "value": "r"},
                                    {"label": "Volatility (σ)", "value": "sigma"}
                                ],
                                value="S"
                            ),
                        ], width=12),
                    ], className="mb-3"),
                    dbc.Button("Calculate", id="calculate-button", color="primary", className="w-100", n_clicks=0),
                ])
            ])
        ], width=4),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("Results", className="card-title"),
                    html.Div(id="results-table"),
                    dcc.Graph(id="price-comparison-plot"),
                    html.H4("Parameter Analysis", className="mt-4"),
                    dcc.Graph(id="parameter-analysis-plot")
                ])
            ])
        ], width=8),
    ]),
], fluid=True)

@app.callback(
    [Output("results-table", "children"),
     Output("price-comparison-plot", "figure"),
     Output("parameter-analysis-plot", "figure")],
    [Input("calculate-button", "n_clicks")],
    [State("stock-price", "value"),
     State("strike-price", "value"),
     State("time-to-maturity", "value"),
     State("risk-free-rate", "value"),
     State("volatility", "value"),
     State("option-type", "value"),
     State("vary-parameter", "value")]
)
def update_results(n_clicks, S, K, T, r, sigma, option_type, vary_param):
    print(f"Callback triggered with n_clicks: {n_clicks}")
    
    # Ensure we have default values if any inputs are None
    if S is None: S = 100
    if K is None: K = 100
    if T is None: T = 1
    if r is None: r = 0.05
    if sigma is None: sigma = 0.2
    if option_type is None: option_type = "call"
    if vary_param is None: vary_param = "S"
    
    print(f"Parameters: S={S}, K={K}, T={T}, r={r}, sigma={sigma}, option_type={option_type}, vary_param={vary_param}")
    
    try:
        # Calculate prices using different methods for current values
        bs_price = black_scholes_price(S, K, T, r, sigma, option_type)
        mc_price = monte_carlo_price(S, K, T, r, sigma, option_type)
        bin_price = binomial_price(S, K, T, r, sigma, option_type)
        fd_price = finite_difference_price(S, K, T, r, sigma, option_type)
        
        print(f"Prices calculated: BS={bs_price}, MC={mc_price}, Bin={bin_price}, FD={fd_price}")
        
        # Create results table
        results_table = dbc.Table([
            html.Thead(html.Tr([
                html.Th("Method"),
                html.Th("Price")
            ])),
            html.Tbody([
                html.Tr([html.Td("Black-Scholes"), html.Td(f"{bs_price:.4f}")]),
                html.Tr([html.Td("Monte Carlo"), html.Td(f"{mc_price:.4f}")]),
                html.Tr([html.Td("Binomial"), html.Td(f"{bin_price:.4f}")]),
                html.Tr([html.Td("Finite Difference"), html.Td(f"{fd_price:.4f}")])
            ])
        ], bordered=True, hover=True)
        
        # Create comparison plot - simplified
        fig1 = go.Figure()
        fig1.add_trace(go.Bar(
            x=["Black-Scholes", "Monte Carlo", "Binomial", "Finite Difference"],
            y=[bs_price, mc_price, bin_price, fd_price],
            text=[f"{p:.4f}" for p in [bs_price, mc_price, bin_price, fd_price]],
            textposition='auto'
        ))
        
        fig1.update_layout(
            title="Option Price Comparison",
            xaxis_title="Pricing Method",
            yaxis_title="Option Price",
            showlegend=False
        )
        
        # Create parameter analysis plot - simplified
        param_ranges = {
            "S": np.linspace(max(0.1, S*0.5), S*1.5, 20),
            "K": np.linspace(max(0.1, K*0.5), K*1.5, 20),
            "T": np.linspace(0.1, T*2, 20),
            "r": np.linspace(0, r*3, 20),
            "sigma": np.linspace(0.1, sigma*2, 20)
        }
        
        param_values = param_ranges[vary_param]
        bs_prices = []
        mc_prices = []
        bin_prices = []
        fd_prices = []
        
        # Calculate fewer points to speed up processing
        for val in param_values:
            params = {"S": S, "K": K, "T": T, "r": r, "sigma": sigma}
            params[vary_param] = val
            
            bs_prices.append(black_scholes_price(**params, option_type=option_type))
            mc_prices.append(monte_carlo_price(**params, option_type=option_type))
            bin_prices.append(binomial_price(**params, option_type=option_type))
            fd_prices.append(finite_difference_price(**params, option_type=option_type))
        
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(x=param_values, y=bs_prices, name="Black-Scholes", line=dict(color='blue')))
        fig2.add_trace(go.Scatter(x=param_values, y=mc_prices, name="Monte Carlo", line=dict(color='red')))
        fig2.add_trace(go.Scatter(x=param_values, y=bin_prices, name="Binomial", line=dict(color='green')))
        fig2.add_trace(go.Scatter(x=param_values, y=fd_prices, name="Finite Difference", line=dict(color='purple')))
        
        param_labels = {
            "S": "Stock Price",
            "K": "Strike Price",
            "T": "Time to Maturity",
            "r": "Risk-free Rate",
            "sigma": "Volatility"
        }
        
        fig2.update_layout(
            title=f"Option Price vs {param_labels[vary_param]}",
            xaxis_title=param_labels[vary_param],
            yaxis_title="Option Price",
            showlegend=True,
            legend=dict(
                yanchor="top",
                y=0.99,
                xanchor="left",
                x=0.01
            )
        )
        
        print("Plots created successfully")
        return results_table, fig1, fig2
    
    except Exception as e:
        print(f"Error in callback: {str(e)}")
        # Return empty figures in case of error
        empty_fig = go.Figure()
        empty_fig.update_layout(title="Error occurred during calculation")
        return html.Div("Error occurred during calculation"), empty_fig, empty_fig

if __name__ == "__main__":
    app.run(debug=True, dev_tools_hot_reload=True) 