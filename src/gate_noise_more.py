"""Add stronger noise levels k p_c to results/gate_noise/tfim-4.json (notes 16.5).

The stored file holds k = 10 ... 10000, run as
  python src/gate_noise_more.py 10 30 100 300 1000 3000 10000
"""
import json
import os
import sys

import numpy as np
from qiskit import transpile

sys.path.insert(0, os.path.dirname(__file__))
from gate_noise import L, TAU, R, N_H, TROT_S, BASIS, OUT, step_superop, run   # noqa: E402
from lindblad import paper_parameters                                            # noqa: E402
from qiskit_circuit import tfim_pauli, step_circuit                              # noqa: E402

KS = [float(k) for k in sys.argv[1:]] or [10, 30, 100]
path = os.path.join(OUT, 'tfim-4.json')
D = json.load(open(path))
H, A = tfim_pauli(L)
Hm = H.to_matrix()
p = paper_parameters(Hm)
psi0 = np.linalg.eigh(Hm)[1][:, 0]
qc = transpile(step_circuit(H, A, p, TAU, R, N_H, TROT_S), basis_gates=BASIS, optimization_level=1)
Pc = np.eye(2 ** L) - np.outer(psi0, psi0.conj())
rho0 = np.kron(np.diag([1, 0]), Pc / np.trace(Pc))
for k in KS:
    D['runs'][f'{k:g}'] = run(step_superop(qc, k * D['p_c']), rho0, psi0, 600, L).tolist()
    print(f'k={k:g}: p0(600)={D["runs"][f"{k:g}"][-1]:.5f}', flush=True)
json.dump(D, open(path, 'w'), indent=1)
