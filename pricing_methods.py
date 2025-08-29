import numpy as np
from scipy.stats import norm

def black_scholes_price(S, K, T, r, sigma, option_type="call"):
    """
    Calculate option price using Black-Scholes formula
    """
    d1 = (np.log(S/K) + (r + sigma**2/2)*T) / (sigma*np.sqrt(T))
    d2 = d1 - sigma*np.sqrt(T)
    
    if option_type.lower() == "call":
        price = S*norm.cdf(d1) - K*np.exp(-r*T)*norm.cdf(d2)
    else:
        price = K*np.exp(-r*T)*norm.cdf(-d2) - S*norm.cdf(-d1)
    
    return price

def monte_carlo_price(S, K, T, r, sigma, option_type="call", n_sims=10000):
    """
    Calculate option price using Monte Carlo simulation
    """
    # Generate random paths
    np.random.seed(42)
    dt = T/252  # daily steps
    n_steps = int(T/dt)
    
    # Generate price paths
    paths = np.zeros((n_sims, n_steps + 1))
    paths[:, 0] = S
    
    for t in range(1, n_steps + 1):
        z = np.random.standard_normal(n_sims)
        paths[:, t] = paths[:, t-1] * np.exp((r - 0.5*sigma**2)*dt + sigma*np.sqrt(dt)*z)
    
    # Calculate option prices
    if option_type.lower() == "call":
        payoffs = np.maximum(paths[:, -1] - K, 0)
    else:
        payoffs = np.maximum(K - paths[:, -1], 0)
    
    price = np.exp(-r*T) * np.mean(payoffs)
    return price

def binomial_price(S, K, T, r, sigma, option_type="call", n_steps=100):
    """
    Calculate option price using Binomial model
    """
    dt = T/n_steps
    u = np.exp(sigma*np.sqrt(dt))
    d = 1/u
    p = (np.exp(r*dt) - d)/(u - d)
    
    # Initialize price tree
    price_tree = np.zeros((n_steps + 1, n_steps + 1))
    
    # Calculate terminal prices
    for j in range(n_steps + 1):
        price_tree[n_steps, j] = S * (u**j) * (d**(n_steps-j))
    
    # Calculate option prices
    if option_type.lower() == "call":
        price_tree[n_steps, :] = np.maximum(price_tree[n_steps, :] - K, 0)
    else:
        price_tree[n_steps, :] = np.maximum(K - price_tree[n_steps, :], 0)
    
    # Backward induction
    for i in range(n_steps-1, -1, -1):
        for j in range(i+1):
            price_tree[i, j] = np.exp(-r*dt) * (p*price_tree[i+1, j+1] + (1-p)*price_tree[i+1, j])
    
    return price_tree[0, 0]

def finite_difference_price(S, K, T, r, sigma, option_type="call", n_steps=100, n_points=100):
    """
    Calculate option price using Finite Difference method (explicit scheme)
    """
    dt = T/n_steps
    dx = sigma*np.sqrt(3*dt)  # grid spacing
    
    # Set up grid
    x = np.linspace(-4*sigma*np.sqrt(T), 4*sigma*np.sqrt(T), n_points)
    t = np.linspace(0, T, n_steps+1)
    
    # Initialize price grid
    V = np.zeros((n_steps+1, n_points))
    
    # Set terminal conditions
    if option_type.lower() == "call":
        V[-1, :] = np.maximum(S*np.exp(x) - K, 0)
    else:
        V[-1, :] = np.maximum(K - S*np.exp(x), 0)
    
    # Finite difference parameters
    alpha = dt/(2*dx)
    beta = sigma**2*dt/(2*dx**2)
    
    # Explicit scheme
    for i in range(n_steps-1, -1, -1):
        for j in range(1, n_points-1):
            V[i, j] = (1 - r*dt - 2*beta)*V[i+1, j] + \
                      (beta + alpha*(r - 0.5*sigma**2))*V[i+1, j+1] + \
                      (beta - alpha*(r - 0.5*sigma**2))*V[i+1, j-1]
    
    # Find the price at S
    idx = np.abs(x).argmin()  # index closest to 0 (log(S/S) = 0)
    return V[0, idx] 