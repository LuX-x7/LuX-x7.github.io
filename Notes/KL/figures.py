"""Recompute the two fits used by the TikZ plots in KL.tex.

Run 'python3 figures.py' with NumPy. The TeX file can be compiled on its own.
Both components have unit variance, means -3 and +3, and weight 1/2.
The integration variable is Z ~ N(0,1), with X = mu + sigma * Z.
"""
from math import log, pi, sqrt

import numpy as np


A = 3.0
Z = np.arange(-1000, 1001) / 100
W = np.exp(-0.5 * Z**2) / (100 * sqrt(2*pi))


def reverse_kl(mu, sigma):
    """Compute E_Q[log q(X) - log p(X)] in nats by quadrature."""
    x = mu + sigma * Z
    # The two log densities have a common -log(2*pi)/2 term.
    log_q = -log(sigma) - Z**2 / 2
    log_p = np.logaddexp(-0.5*(x+A)**2, -0.5*(x-A)**2) - log(2)
    return W @ (log_q - log_p)


def fit(mu, sigma):
    """Iterate the two stationarity equations of the reverse objective.

    log p(x) = const - (x^2 + A^2)/2 + log cosh(A*x).
    Linearizing the convex log cosh term gives an upper bound on KL
    whose exact minimizer supplies the next mean and standard deviation.
    """
    for _ in range(1000):
        u = A * W * np.tanh(A*(mu + sigma*Z))
        v = u @ Z
        m = float(u.sum())
        s = float((v + sqrt(v*v + 4)) / 2)
        if abs(mu-m) + abs(sigma-s) < 1e-12:
            return m, s
        mu, sigma = m, s
    raise RuntimeError("Reverse KL fit did not converge")


if __name__ == "__main__":
    # Forward KL matches the first two moments, giving variance 1 + A^2.
    print(f"Forward  mu = 0, sigma = {sqrt(1 + A*A):.6f}")
    # Compare the central and off-center optima. Show the left one by symmetry.
    candidates = [fit(m, s) for m in np.linspace(-A, 0, 13) for s in (1, 2, 3)]
    mu, sigma = min(candidates, key=lambda pair: reverse_kl(*pair))
    print(f"Backward mu = {mu:.6f}, sigma = {sigma:.6f}")
    print(f"Reverse KL = {reverse_kl(mu,sigma):.6f} nat, "
          f"{reverse_kl(mu,sigma)/log(2):.6f} bit")
