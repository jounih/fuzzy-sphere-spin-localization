"""Finite identities for the random-pole spin localization argument."""

import numpy as np
from .memory_ground import spin
from .record_law import frame


def flux(U, cut):
    n = len(U)
    j = (n - 1) / 2
    J = U.conj().T @ spin(n) @ U
    s = np.diagonal(J, axis1=1, axis2=2).real
    D = j - s.T @ s / j
    # Row minus column of the squared matrix elements of J_+ / sqrt(2j).
    F = np.array(
        [(2 / j) * (J[a] * J[b].conj()).imag for a, b in ((1, 2), (2, 0), (0, 1))]
    )
    # |x+iy|^2-|x-iy|^2 = 4 Im(x conjugate(y)).
    C = j + 1 - np.sum(s * s) / (n * j)
    mask = (D <= cut) & ~np.eye(n, dtype=bool)
    v = np.einsum("ai,aij->ij", s, F)
    avg = np.sum(v * mask) / (n * (j + 1))
    return C, s, F, mask, avg, C * np.sqrt(2 * j * cut) / (2 * (j + 1))


def quadrature(U, cut):
    n = len(U)
    j = (n - 1) / 2
    C, s, F, mask, avg, bound = flux(U, cut)
    V, weights, axis = frame(n)
    axis = axis.T
    prob = abs(V.conj().T @ U) ** 2
    m = j - axis @ s
    haar = (weights / n) @ ((prob * (axis @ (F * mask).sum(axis=2))).sum(axis=1))
    m0 = (weights / n) @ ((m * prob).sum(axis=1))
    return haar, avg, m0, j * C / (j + 1), bound


def three():
    P = np.ones((3, 3)) / 3
    U = np.eye(3) + (1j - 1) * P
    return 1 + np.mean(abs(np.diag(U.T @ U)) ** 2)


if __name__ == "__main__":
    from .probe_controls import load

    fib = load(1658)["lowdin_fibonacci_coherent_basis"]
    for n in (8, 16, 32, 64):
        print(n, quadrature(fib(n), 4))
