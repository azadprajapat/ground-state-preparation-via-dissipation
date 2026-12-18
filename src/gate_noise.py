"""Gate-level noise test of the noise bound (notes 16.5), TFIM-4.

1. Gate counts of one step: our circuit in {cx, rz, rx, h}, and an IBM-style
   compile in {cz, rz, sx, x} on a line of qubits.
2. Exact step channel S (Aer superoperator, with Pauli noise on every gate and an
   X error after the reset), iterated on the density matrix: no shot noise.
3. gamma = 1 - |lambda_2| of the noiseless channel, eps_sys from its end point,
   threshold p_c from eps_sys + (N1 + N2 + Nm) p < eps_c = gamma eta / (1 - eta).
4. Runs at p = k p_c; overlap p0(m) against the plateau gamma/(gamma+eps) (notes 15).

Usage:  .venv/Scripts/python src/gate_noise.py
"""
import json
import os
import sys

import numpy as np
from qiskit import transpile
from qiskit.transpiler import CouplingMap
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, pauli_error

sys.path.insert(0, os.path.dirname(__file__))
from lindblad import paper_parameters          # noqa: E402
from qiskit_circuit import tfim_pauli, step_circuit   # noqa: E402

L, TAU, R, N_H, TROT_S = 4, 1.0, 1, 4, 1
ETA = 0.005
BASIS = ['cx', 'rz', 'rx', 'h', 'reset']
ONE_Q = ['rz', 'rx', 'h']
OUT = os.path.join(os.path.dirname(__file__), '..', 'results', 'gate_noise')


def formula_counts(L, M_s, r, n_H):
    """Counts before any merging (worst case), notes 16.3."""
    g = 2 * M_s + 1
    N2 = r * 2 * g * (2 + 4 * (L - 1)) + n_H * 4 * (L - 1)
    N1 = r * 2 * g * (5 + 3 * L - 2) + n_H * (3 * L - 2)
    return N1, N2, 1


def counts(qc):
    ops = dict(qc.count_ops())
    n2 = sum(v for k, v in ops.items() if k in ('cx', 'cz'))
    n1 = sum(v for k, v in ops.items() if k in ('rz', 'rx', 'h', 'sx', 'x'))
    return n1, n2, ops.get('reset', 0), ops


def noise_model(p):
    nm = NoiseModel(basis_gates=BASIS)
    if p > 0:
        e1 = pauli_error([('I', 1 - p)] + [(P, p / 3) for P in 'XYZ'])
        P2 = [a + b for a in 'IXYZ' for b in 'IXYZ'][1:]
        e2 = pauli_error([('II', 1 - p)] + [(P, p / 15) for P in P2])
        nm.add_all_qubit_quantum_error(e1, ONE_Q)
        nm.add_all_qubit_quantum_error(e2, ['cx'])
        nm.add_all_qubit_quantum_error(pauli_error([('I', 1 - p), ('X', p)]), ['reset'])
    return nm


def step_superop(qc, p):
    sim = AerSimulator(method='superop', noise_model=noise_model(p))
    c = qc.copy()
    c.save_superop()
    return np.asarray(sim.run(c).result().data()['superop'])


def run(S, rho0, psi0, n_steps, n):
    """Iterate the step channel; S acts on column-stacked vec(rho)."""
    d = 2 ** (n + 1)
    v = rho0.reshape(-1, order='F')
    out = []
    P0 = np.kron(np.eye(2), np.outer(psi0, psi0.conj()))   # qiskit: ancilla = top qubit
    for _ in range(n_steps + 1):
        rho = v.reshape(d, d, order='F')
        out.append(np.real(np.trace(P0 @ rho)))
        v = S @ v
    return np.array(out)


def main():
    os.makedirs(OUT, exist_ok=True)
    H, A = tfim_pauli(L)
    Hm = H.to_matrix()
    p = paper_parameters(Hm)
    M_s = p['M_s']
    E, V = np.linalg.eigh(Hm)
    psi0 = V[:, 0]

    qc = transpile(step_circuit(H, A, p, TAU, R, N_H, TROT_S), basis_gates=BASIS, optimization_level=1)
    N1, N2, Nm, ops = counts(qc)
    F1, F2, Fm = formula_counts(L, M_s, R, N_H)
    ibm = {}
    for lvl in (1, 3):
        t = transpile(step_circuit(H, A, p, TAU, R, N_H, TROT_S), basis_gates=['cz', 'rz', 'sx', 'x', 'reset'],
                      coupling_map=CouplingMap.from_line(L + 1), optimization_level=lvl, seed_transpiler=1)
        ibm[lvl] = counts(t)[:3]
    print('M_s', M_s, '| formula N1,N2,Nm', (F1, F2, Fm), '| ours', (N1, N2, Nm), ops)
    print('IBM line compile', ibm)

    # initial state: uniform over the complement of psi0, ancilla |0>
    n = L
    Pc = np.eye(2 ** n) - np.outer(psi0, psi0.conj())
    rho0 = np.kron(np.diag([1, 0]), Pc / np.trace(Pc))

    S0 = step_superop(qc, 0.0)
    lam = np.sort(np.abs(np.linalg.eigvals(S0)))[::-1]
    gamma = 1 - lam[1]
    p_free = run(S0, rho0, psi0, 600, n)
    x_inf = 1 - p_free[-1]
    eps_sys = gamma * x_inf / (1 - x_inf)          # from x_inf = eps/(gamma+eps)
    eps_c = gamma * ETA / (1 - ETA)
    Ntot = N1 + N2 + Nm
    p_c = (eps_c - eps_sys) / Ntot
    print(f'gamma={gamma:.4f} lam={lam[:4]} p0_inf(noiseless)={p_free[-1]:.5f} eps_sys={eps_sys:.2e} '
          f'eps_c={eps_c:.2e} p_c={p_c:.2e}')

    ks = [0.25, 0.5, 1, 2, 4]
    runs = {}
    for k in ks:
        S = step_superop(qc, k * p_c)
        runs[k] = run(S, rho0, psi0, 600, n)
        eps = eps_sys + Ntot * k * p_c
        print(f'k={k}: p0(600)={runs[k][-1]:.5f}  bound end={gamma/(gamma+eps):.5f}  target={1-ETA}')
    json.dump(dict(M_s=M_s, formula=[F1, F2, Fm], ours=[N1, N2, Nm], ops=ops,
                   ibm={str(k): v for k, v in ibm.items()}, gamma=gamma, eps_sys=eps_sys, eps_c=eps_c,
                   p_c=p_c, eta=ETA, p0_free=p_free.tolist(), runs={str(k): v.tolist() for k, v in runs.items()}),
              open(os.path.join(OUT, 'tfim-4.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
