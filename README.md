# Ground-State Preparation via Dissipation with a Single Ancilla

Study notes and numerics for Z. Ding, C.-F. Chen, L. Lin, *Single-ancilla ground state preparation
via Lindbladians*, Phys. Rev. Research **6**, 033147 (2024), [arXiv:2308.15676](https://arxiv.org/abs/2308.15676).

The notes derive the algorithm step by step, from the Lindblad equation to a gate-level circuit
with one ancilla, count its cost, bound the gate error it tolerates, and test all of it on the
paper's three models (TFIM-4, TFIM-6, Hubbard-4). The full notes are reproduced
[below](#notes); the typeset version is [`docs/notes.html`](docs/notes.html).

## Contents

- [Results at a glance](#results-at-a-glance)
  - [Exact algorithm](#exact-algorithm)
  - [As a quantum circuit](#as-a-quantum-circuit)
  - [With gate noise](#with-gate-noise)
- [Repository layout](#repository-layout)
- [Reproducing the notes](#reproducing-the-notes)
- [Notes: Simulating Lindblad dynamics with one ancilla qubit](#notes)

  | part | sections |
  |---|---|
  | From the Lindblad equation to one ancilla | [1. Master equation](#notes-1) · [2. Short-time solution](#notes-2) · [3. Trotter splitting](#notes-3) · [4. Hamiltonian step](#notes-4) · [5. Dissipative step](#notes-5) · [6. Ancilla dilation](#notes-6) · [7. Tracing out](#notes-7) |
  | The jump operator | [8. Jump operator $`K`$](#notes-8) · [9. Discretizing](#notes-9) · [10. Sum of $`\tilde H_l`$](#notes-10) |
  | The circuit | [11. Circuit](#notes-11) · [12. Blocks to gates](#notes-12) · [13. Final circuit](#notes-13) |
  | Cost and noise | [14. Cost](#notes-14) · [15. Noise](#notes-15) |
  | Results | [16. Examples](#notes-16) · [17. Open questions](#notes-17) |

## Results at a glance

### Exact algorithm

Overlap with the ground state, $`p_0 = \langle\psi_0|\rho|\psi_0\rangle`$, for the discrete-time
algorithm on the paper's three models, starting from a state with $`p_0 = 0`$.

![TFIM-4](results/tfim-4_overlap.svg)

![TFIM-6](results/tfim-6_overlap.svg)

![Hubbard-4](results/hubbard-4_overlap.svg)

| model | $`\tau`$ | $`r`$ | final $`p_0`$ | total H-time |
|---|---|---|---|---|
| TFIM-4 | 1 | 1 | 0.995 | 858 |
| TFIM-6 | 1 | 2 | 0.994 | 5166 |
| Hubbard-4 | 0.5 | 2 | 0.997 | 7504 |

All three models reach $`p_0 > 0.99`$ with one ancilla and one coupling operator $`A`$. The left
panels show that a large step $`\tau`$ (1 or 0.5) works: the ground state is a fixed point of every
step up to a small leak (about $`8\times10^{-5}`$ per step for TFIM-4, from the filter tail and the
discretisation of $`K`$), so a large step mainly changes the speed of convergence. The right
panels show the cost: each step is counted as $`\tau + 2rS_s`$ of Hamiltonian simulation (one sweep
of $`W`$; the circuit's two sweeps simulate $`H`$ for about $`4rS_s`$), so preparing the ground
state takes about $`10^3`$ to $`10^4`$ units of total Hamiltonian time.

### As a quantum circuit

The whole algorithm as one Qiskit circuit of gates, mid-circuit measurement and reset, ready for
hardware (`build_circuit` in `src/run_circuit.py`): state preparation, then every step
$`e^{-iH\tau}`$ and $`W`$ as second-order Trotter gates, `measure` + `reset` of the ancilla
(notes sections [12](#notes-12)–[13](#notes-13)). Simulated in Qiskit Aer with 100 shots, as in
the paper (notes [16.4](#notes-16)):

| model | qubits | CNOT / step, compiled | CNOT / step, qubits on a line | exact $`p_0`$ | circuit $`p_0`$ |
|---|---|---|---|---|---|
| TFIM-4 | 5 | 2,390 | 2,410 | 0.995 | 0.996 |
| TFIM-6 | 7 | 14,332 | 14,411 | 0.994 | 0.992 |
| Hubbard-4 | 9 | 89,024 | 149,515 | 0.997 | 0.998 |

![TFIM-4 circuit](results/circuit/tfim-4_circuit.svg)

![TFIM-6 circuit](results/circuit/tfim-6_circuit.svg)

![Hubbard-4 circuit](results/circuit/hubbard-4_circuit.svg)

The gate count per step is derived in notes section [14](#notes-14) and checked against the
compiled TFIM-4 circuit in [16.3](#notes-16).

### With gate noise

The same gate-level circuit with a random Pauli error of probability $`p`$ after every gate
($`X`$, $`Y`$, $`Z`$ after a one-qubit gate, one of the 15 two-qubit Paulis after a CNOT) and an
$`X`$ on the ancilla after a faulty reset (`src/noise_sim.py`, quantum trajectories). The step is
compiled to CNOTs and one-qubit gates; black is the noiseless circuit. The theory behind the
threshold $`p_c`$ is notes section [15](#notes-15).

![Overlap with gate noise](results/noise/overlap_with_noise.png)

Overlap the run settles at:

| gate error $`p`$ | TFIM-4 | TFIM-6 | Hubbard-4 |
|---|---|---|---|
| 0 | 0.9966 | 0.992 | 0.9966 |
| $`10^{-7}`$ | 0.995 | 0.948 | 0.07, still falling |
| $`10^{-6}`$ | 0.953 | 0.72 | 0.02 |
| $`10^{-5}`$ | 0.70 | 0.18 | 0.005 |
| $`10^{-4}`$ | 0.20 | | |
| $`10^{-3}`$ | 0.07 | | |

- **TFIM-4 and TFIM-6** settle on a plateau: an error knocks the state out of $`\psi_0`$ and the
  following steps cool it back. TFIM-6 is about ten times more sensitive than TFIM-4, with about
  26,000 gates per step against 4,400 and slower cooling.
- **Hubbard-4** has no plateau. $`H`$ and $`A`$ conserve $`N_\uparrow`$ and $`N_\downarrow`$, so
  an error that changes them is never cooled back. The dashed lines show the weight left in the
  half-filled sector: it only decreases, towards the sector's share of all states (36 of 256).

Around the bound $`p_c`$ of the first-order noise analysis ($`1.1\times10^{-8}`$ for TFIM-4 with
target $`p_0 \ge 0.995`$, $`1.2\times10^{-9}`$ for TFIM-6 with target $`p_0 \ge 0.99`$):

![Overlap near the threshold](results/noise/overlap_near_threshold.png)

Below $`p_c`$ both TFIM runs settle above their target. The plateau meets the target at
$`3.5\,p_c`$ for TFIM-4 and $`4.4\,p_c`$ for TFIM-6, so the bound holds and is pessimistic by
that factor. These curves are the exact first-order response to the noise (`src/noise_pert.py`),
since sampling cannot resolve a change of $`10^{-3}`$; they agree with the sampled runs at
$`10^{-6}`$ (TFIM-4: 0.955 against 0.953) and $`10^{-7}`$ (TFIM-6: 0.951 against 0.948).
For Hubbard-4 the overlap keeps falling even at $`10^{-9}`$, so a bound exists only for a run of
fixed length. The $`10^{-10}`$ curve is the $`10^{-9}`$ run scaled by ten, not a run.

On TFIM-4 the noisy step is also iterated exactly, as an Aer superoperator (no sampling), to
measure $`\gamma = 1-|\lambda_2| = 0.031`$ and $`\varepsilon_{\rm sys} = 1.05\times10^{-4}`$ of the
noiseless step, the bound $`p_c = 1.1\times10^{-8}`$ for $`\eta = 0.005`$, and the overlap at
$`p = k\,p_c`$ for $`k = 0.25`$ to $`10^4`$ (notes [16.5](#notes-16)):

![TFIM-4 exact noisy channel](results/gate_noise/tfim-4.svg)

## Repository layout

| path | what |
|---|---|
| `src/models.py` | the three Hamiltonians (TFIM-4, TFIM-6, Hubbard-4), coupling operators $`A`$ and initial states |
| `src/lindblad.py` | exact discrete-time step: filter, jump operator $`K_s`$, Kraus step |
| `src/run_all.py` | exact overlap curves for all three models |
| `src/qiskit_circuit.py`, `src/run_circuit.py` | the gate-level Qiskit circuit and its Aer simulation |
| `src/plot_circuit.py`, `src/plot_circuit_notes.py` | circuit-run figures |
| `src/gate_noise.py`, `src/gate_noise_more.py`, `src/gate_noise_plot.py` | exact noisy step channel on TFIM-4: $`\gamma`$, $`\varepsilon_{\rm sys}`$, $`p_c`$ |
| `src/noise_sim.py`, `src/noise_pert.py`, `src/plot_noise.py` | trajectory noise runs, first-order response, noise figures |
| `src/svgplot.py` | small SVG plotting helper |
| `results/` | all data and figures; plot scripts only read it |
| `docs/notes.html` | the typeset notes (KaTeX) |
| `docs/notes.md`, `docs/figures/` | the notes as GitHub markdown, generated by `python tools/notes_to_markdown.py` |

## Reproducing the notes

Every figure and table of the notes' results (sections 16.1 to 16.6) comes from one command below.
Data is stored in `results/`; the plot scripts only read it. Requirements: `requirements.txt`
(numpy, scipy, qiskit, qiskit-aer, matplotlib for `plot_noise.py`).

| notes | what | command | output |
|---|---|---|---|
| 16.1, 16.4 | exact step, overlap curves | `python src/run_all.py` | `results/*.csv`, `results/*_overlap.svg`, `results/summary.json` |
| 16.4, table (64) | full circuit in Aer, 100 shots | `python src/run_circuit.py` then `python src/plot_circuit.py` | `results/circuit/` |
| 16.4 | three models in one figure | `python src/plot_circuit_notes.py` | `results/circuit/all_circuit_notes.svg` |
| 16.3, 16.5 | gate counts, $`\gamma`$, $`\varepsilon_{\rm sys}`$, $`p_c`$, runs $`k = 0.25 \dots 4`$ | `python src/gate_noise.py` | `results/gate_noise/tfim-4.json` |
| 16.5 | runs $`k = 10 \dots 10^4`$ | `python src/gate_noise_more.py 10 30 100 300 1000 3000 10000` | same file |
| 16.5 | figure | `python src/gate_noise_plot.py` | `results/gate_noise/tfim-4.svg` |
| 16.6 | trajectories, TFIM-4 | `python src/noise_sim.py TFIM-4 300 2000 results/noise/tfim4.json 1e-7 1e-6 1e-5 1e-4 1e-3` | `results/noise/tfim4.json` |
| 16.6 | trajectories, TFIM-6 | `python src/noise_sim.py TFIM-6 300 400 results/noise/tfim6.json 1e-7 1e-6 1e-5` | `results/noise/tfim6.json` |
| 16.6 | trajectories, Hubbard-4 | `python src/noise_sim.py Hubbard-4 200 96 results/noise/hubbard4.json 1e-7 1e-6 1e-5` | `results/noise/hubbard4.json` |
| 16.6 | Hubbard-4, low noise | `python src/noise_sim.py Hubbard-4 200 2000 results/noise/hubbard4_low.json 1e-9 1e-8` | `results/noise/hubbard4_low.json` |
| 16.6 | first-order response near $`p_c`$ | `python src/noise_pert.py TFIM-4 300 results/noise/pert_tfim4.json` (and `TFIM-6`) | `results/noise/pert_tfim*.json` |
| 16.6 | figures and plateau table | `python src/plot_noise.py` | `results/noise/*.png` |

`noise_sim.py` and `noise_pert.py` use `NPROC` worker processes (default 4); they run on Linux,
macOS, Colab and Windows. The large Hubbard-4 runs take hours on a laptop.

---

<a id="notes"></a>

## Notes: Simulating Lindblad dynamics with one ancilla qubit


<a id="notes-1"></a>

### 1. The Lindblad master equation

For one jump operator $`K`$, the state evolves as

```math
\frac{d\rho}{dt} \;=\; \underbrace{-i[H,\rho]}_{\mathcal{L}_H[\rho]} \;+\; \underbrace{K\rho K^\dagger - \tfrac12\{K^\dagger K,\rho\}}_{\mathcal{L}_K[\rho]} . \qquad (1)
```

Both $`\mathcal{L}_H`$ and $`\mathcal{L}_K`$ are *superoperators*: linear maps that take an operator $`\rho`$ to another operator. So (1) is simply

```math
\dot\rho = (\mathcal{L}_H + \mathcal{L}_K)[\rho]. \qquad (2)
```

<a id="notes-2"></a>

### 2. Formal solution and short-time expansion

Solving (2):

```math
\rho(t) = e^{(\mathcal{L}_H+\mathcal{L}_K)t}[\rho]. \qquad (3)
```

Expanding the exponential in (3),

```math
\rho(t) = \Big[\,\mathbb{1} + (\mathcal{L}_H+\mathcal{L}_K)\,t + \tfrac{1}{2}(\mathcal{L}_H+\mathcal{L}_K)^2 t^2 + \dots\Big][\rho] = \rho + (\mathcal{L}_H+\mathcal{L}_K)[\rho]\,t + O(t^2). \qquad (4)
```

To first order (4) reproduces the master equation (2), $`\rho'(t) = (\mathcal{L}_H+\mathcal{L}_K)[\rho]`$, as it should.

> **Do we need $`\mathcal{L}_H`$ and $`\mathcal{L}_K`$ as explicit matrices?**
>
> No. We never build the superoperators explicitly. We only need to know how to *apply* $`e^{\mathcal{L}_H\tau}`$ and $`e^{\mathcal{L}_K\tau}`$ to a state, which the next sections do with a unitary and a pair of Kraus operators.

<a id="notes-3"></a>

### 3. First-order Trotter splitting

We split the evolution (3) into $`n = t/\tau`$ short steps and alternate them:

```math
\rho(t) = \Big(e^{\mathcal{L}_H\tau}\, e^{\mathcal{L}_K\tau}\Big)^{t/\tau}[\rho] \;+\; O(t\,\tau). \qquad (5)
```

That is, in (5) apply $`e^{\mathcal{L}_H\tau}e^{\mathcal{L}_K\tau}`$ to $`\rho`$, then again to the result, $`t/\tau`$ times in total.

> **Error bookkeeping**
>
> Each step is wrong by $`O(\tau^2)`$ (from the commutator $`[\mathcal{L}_H,\mathcal{L}_K]`$). Over $`t/\tau`$ steps these add up to a total error of $`O(t\,\tau)`$, so halving $`\tau`$ halves the error.

The remaining task: find how to apply the two factors of (5), $`e^{\mathcal{L}_H\tau}[\rho]`$ and $`e^{\mathcal{L}_K\tau}[\rho]`$.

<a id="notes-4"></a>

### 4. The Hamiltonian step is exact

```math
e^{\mathcal{L}_H\tau}[\rho] = U\rho\, U^\dagger, \qquad U = e^{-iH\tau}. \qquad (6)
```

Exact; verify by Taylor-expanding both sides in $`\tau`$.

<a id="notes-5"></a>

### 5. The dissipative step as two Kraus operators

Expand the second factor of (5) to first order in $`\tau`$:

```math
e^{\mathcal{L}_K\tau}[\rho] = \rho + \tau\,\mathcal{L}_K[\rho] + \tfrac{\tau^2}{2}\mathcal{L}_K^2[\rho] + \dots = \rho + \tau\Big(K\rho K^\dagger - \tfrac12\{K^\dagger K,\rho\}\Big) + O(\tau^2). \qquad (7)
```

Write (7) in Kraus form with

```math
M_0 = \mathbb{1} - \tfrac{\tau}{2}K^\dagger K, \qquad M_1 = \sqrt{\tau}\,K . \qquad (8)
```

Indeed, from (8), $`M_0\rho M_0^\dagger = \rho - \tfrac{\tau}{2}\{K^\dagger K,\rho\} + O(\tau^2)`$ and $`M_1\rho M_1^\dagger = \tau K\rho K^\dagger`$, so (7) becomes

> **Dissipative step**
>
> ```math
> e^{\mathcal{L}_K\tau}[\rho] = M_0\rho M_0^\dagger + M_1\rho M_1^\dagger + O(\tau^2). \qquad (9)
> ```

- **It is a physical channel.** A Kraus form exists, and $`M_0^\dagger M_0 + M_1^\dagger M_1 = \mathbb{1} + O(\tau^2)`$, so it is trace-preserving to the order we work at.
- **It is not unitary.** A unitary channel has a single Kraus operator. Here there are two, so we cannot apply it with a gate on the system alone.

<a id="notes-6"></a>

### 6. Implementing the channel with an ancilla

Any channel with $`r`$ Kraus operators can be applied by a unitary on the system together with $`\lceil\log_2 r\rceil`$ ancilla qubits, followed by discarding the ancilla (Stinespring dilation). Channel (9) has $`r=2`$, so **one ancilla qubit** is enough. We want a unitary $`V`$ with

```math
V\big(|0\rangle\otimes|\psi\rangle\big) = \sum_k |k\rangle\otimes M_k|\psi\rangle = |0\rangle\otimes M_0|\psi\rangle + |1\rangle\otimes M_1|\psi\rangle . \qquad (10)
```

The paper chooses

```math
V = e^{-i\sqrt{\tau}\,\tilde K}, \qquad \tilde K = \begin{pmatrix} 0 & K^\dagger \\ K & 0 \end{pmatrix} = |0\rangle\langle 1|\otimes K^\dagger + |1\rangle\langle 0|\otimes K . \qquad (11)
```

$`K`$ itself need not be Hermitian, but $`\tilde K`$ always is, so $`V`$ in (11) is unitary.

> **Check that $`V`$ gives the right Kraus operators**
>
> Expanding (11), since $`\tilde K^2 = \begin{pmatrix} K^\dagger K & 0 \\ 0 & KK^\dagger\end{pmatrix}`$,
>
> ```math
> V = \mathbb{1} - i\sqrt{\tau}\,\tilde K - \tfrac{\tau}{2}\tilde K^2 + O(\tau^{3/2}). \qquad (12)
> ```
>
> Acting with (12) on $`|0\rangle\otimes|\psi\rangle`$ (the first block column):
>
> ```math
> V|0\rangle|\psi\rangle = |0\rangle\otimes\Big(\mathbb{1} - \tfrac{\tau}{2}K^\dagger K\Big)|\psi\rangle \;+\; |1\rangle\otimes\big(-i\sqrt{\tau}\,K\big)|\psi\rangle + \dots \qquad (13)
> ```
>
> Comparing (13) with (10) and (8): the ancilla-$`0`$ branch carries $`M_0`$ and the ancilla-$`1`$ branch carries $`-i M_1`$. The phase $`-i`$ cancels in $`M_1\rho M_1^\dagger`$, so it does not matter. With the sign convention $`e^{+i\sqrt\tau\tilde K}`$ written in the handwritten notes you get $`+iM_1`$ instead; same channel.

<a id="notes-7"></a>

### 7. Recovering the channel by tracing out the ancilla

Prepare the ancilla in $`|0\rangle`$, apply $`V`$ from (11), then discard (trace out) the ancilla:

```math
\mathrm{Tr}_a\!\Big[V\big(|0\rangle\langle 0|\otimes\rho\big)V^\dagger\Big] = \sum_k M_k\,\rho\, M_k^\dagger . \qquad (14)
```

By (9), the right side of (14) is $`e^{\mathcal{L}_K\tau}[\rho]+O(\tau^2)`$. This is Lemma 3 of the paper; prove it by expanding $`V`$ as in (12) to order $`\tau`$ (second order in $`\sqrt{\tau}`$) and taking the partial trace.

![Figure 1](docs/figures/notes_fig1.svg)

Figure 1. Circuit for one Trotter step of (5). Run it $`t/\tau`$ times, resetting the ancilla to $`|0\rangle`$ before each step.

<a id="notes-8"></a>

### 8. The jump operator $`K`$

#### 8.1 Definition

```math
K = \int_{-\infty}^{\infty} f(s)\,A(s)\,ds, \qquad A(s) = e^{iHs}Ae^{-iHs} \qquad (15)
```

In the eigenbasis of $`H = \sum_i \lambda_i|\psi_i\rangle\langle\psi_i|`$, (15) becomes

```math
K = \sum_{i,j} \hat f(\lambda_i-\lambda_j)\,A_{ij}\,|\psi_i\rangle\langle\psi_j|, \qquad A_{ij} = \langle\psi_i|A|\psi_j\rangle \qquad (16)
```

Grouping terms with the same $`\omega = \lambda_i-\lambda_j`$:

```math
K = \sum_{\omega} \hat f(\omega)\,A_\omega, \qquad A_\omega = \sum_{\lambda_i-\lambda_j=\omega} A_{ij}\,|\psi_i\rangle\langle\psi_j| \qquad (17)
```

Each term is a jump $`\psi_j\to\psi_i`$ with energy change $`\omega`$. Two parts:

- Filter $`\hat f`$: removes the terms with $`\omega \ge 0`$ (upward jumps) and keeps $`\omega < 0`$.
- Coupling $`A`$: $`A_{ij}\neq 0`$ provides the jump $`\psi_j\to\psi_i`$. $`A`$ must connect the energy levels so every state has a downhill path to $`\psi_0`$.

#### 8.2 $`A(s)`$: a chord of jumps

Insert $`H = \sum_i \lambda_i|\psi_i\rangle\langle\psi_i|`$ into $`A(s) = e^{iHs}Ae^{-iHs}`$ from (15), and group by $`\omega`$ as in (17):

```math
A(s) = \sum_{i,j} e^{i(\lambda_i-\lambda_j)s}A_{ij}\,|\psi_i\rangle\langle\psi_j| = \sum_\omega e^{i\omega s}A_\omega \qquad (18)
```

Each $`A_\omega`$ oscillates at its own frequency $`\omega`$. So $`A(s)`$ is a sum of pure oscillations: a chord made of notes.

![Figure 2](docs/figures/notes_fig2.svg)

Figure 2. Time domain: each jump is a pure oscillation (a note); $`A(s)`$ is their sum (a chord).

The Fourier transform takes a chord apart into its notes:

```math
\int A(s)\,e^{-i\nu s}\,ds = 2\pi\sum_\omega A_\omega\,\delta(\nu-\omega) \qquad (19)
```

since $`\int e^{i(\omega-\nu)s}\,ds = 2\pi\,\delta(\nu-\omega)`$. In the energy domain $`A(s)`$ is a set of peaks, one at each energy change $`\omega = \lambda_i-\lambda_j`$:

![Figure 3](docs/figures/notes_fig3.svg)

Figure 3. Energy domain: one peak at each $`\omega = \lambda_i-\lambda_j`$, with height $`\|A_\omega\|`$. Ideally each peak is a $`\delta`$; drawn with small width. Peaks come in pairs $`\pm\omega`$, since $`A_{-\omega} = A_\omega^\dagger`$.

We want $`K`$ to keep only the peaks with $`\omega < 0`$ and remove those with $`\omega \ge 0`$. That is the job of the filter.

#### 8.3 The filter

Put the eigenvalues of $`H`$ on a line:

![Figure 4](docs/figures/notes_fig4.svg)

Figure 4. Eigenvalues of $`H`$ on the energy axis.

```math
\Delta = \lambda_1-\lambda_0, \qquad S_\omega \ge \lambda_{\max}-\lambda_0+\Delta \qquad (20)
```

$`\Delta`$ is the smallest drop into $`\psi_0`$. $`S_\omega`$ is the width of the filter: $`\hat f = 0`$ outside $`[-S_\omega, 0]`$ (paper Eq. B2). Since $`\lambda_{\max}-\lambda_0 \le 2\|H\|`$, $`S_\omega = 2\|H\|+\Delta`$ works.

A drop $`\psi_j\to\psi_0`$ has $`\omega = \lambda_0-\lambda_j`$, so every drop into $`\psi_0`$ has $`-S_\omega+\Delta \le \omega \le -\Delta`$. This splits the $`\omega`$ axis into four ranges:

|  |  |  |
|---|---|---|
| $`\omega \ge 0`$ | upward jumps (or no change) | mute |
| $`-\Delta < \omega < 0`$ | small drops between excited states only | edge |
| $`-S_\omega+\Delta \le \omega \le -\Delta`$ | all drops into $`\psi_0`$ | keep |
| $`\omega < -S_\omega+\Delta`$ | no jumps exist | edge, then 0 |

So the filter should satisfy

```math
\hat f(\omega) = 0 \;\;(\omega \notin [-S_\omega, 0]), \qquad \hat f(\omega) \approx 1 \;\;(-S_\omega+\Delta \le \omega \le -\Delta) \qquad (21)
```

with a smooth edge of width $`\Delta`$ at each end:

![Figure 5](docs/figures/notes_fig5.svg)

Figure 5. The ranges of $`\omega`$ and the shape the filter should have.

#### 8.4 Putting $`A`$ and the filter together

The filter in time and energy are related by

```math
\int f(s)\,e^{i\omega s}\,ds = \hat f(\omega) \qquad (22)
```

Put (18) into $`K`$ from (15) and use (22) on each note:

```math
K = \int f(s)\,A(s)\,ds = \sum_\omega \Big[\int f(s)\,e^{i\omega s}\,ds\Big] A_\omega = \sum_\omega \hat f(\omega)\,A_\omega \qquad (23)
```

This is (17). The integral over $`s`$ in time is a multiplication in energy: each peak of $`A(s)`$ is scaled by the filter at its own $`\omega`$.

![Figure 6](docs/figures/notes_fig6.svg)

Figure 6. Multiplying each peak by $`\hat f(\omega)`$: the $`\omega \ge 0`$ peaks are removed, the $`\omega < 0`$ peaks stay. Peaks inside the edge range $`(-\Delta,0)`$ are only partly kept.

Acting on an eigenstate, $`K`$ only moves it down:

```math
K|\psi_j\rangle = \sum_{i:\,\lambda_i < \lambda_j} \hat f(\lambda_i-\lambda_j)\,A_{ij}\,|\psi_i\rangle \qquad (24)
```

For the ground state every $`\omega = \lambda_i-\lambda_0 \ge 0`$, so

```math
K|\psi_0\rangle = 0 \qquad (25)
```

$`\psi_0`$ has nowhere to go: it is the fixed point. Every other state is pushed down, along the jumps $`A`$ provides, until it reaches $`\psi_0`$.

#### 8.5 Choosing $`A`$

The peaks of $`A(s)`$ in (18) are set by $`A_\omega`$: there is a peak at $`\omega`$ only if $`A_{ij}\neq 0`$ for some pair with $`\lambda_i-\lambda_j=\omega`$.

- If $`[A,H]=0`$, then $`A(s)=A`$ and (18) has only $`\omega=0`$. All jump peaks are gone:

![Figure 7](docs/figures/notes_fig7.svg)

- Otherwise, some $`A_{ij}`$ can still be zero and remove peaks. The peaks that remain must give every state a downhill path to $`\psi_0`$.

The $`\psi_i`$ are unknown, so we cannot check which $`A_{ij}`$ vanish. The paper instead draws $`A`$ at random, independently at each step (Assumption 6).

<a id="notes-9"></a>

### 9. Discretizing the integral

Cut to $`[-S_s,S_s]`$, grid $`s_l = l\,\tau_s`$, $`l=-M_s,\dots,M_s`$, $`\tau_s = S_s/M_s`$, trapezoidal weights $`w_l`$:

```math
K \approx K_s = \sum_{l=-M_s}^{M_s} f(s_l)\,A(s_l)\,w_l \qquad (26)
```

> **Lemma 4 (paper, informal)**
>
> If $`S_s = \Omega\!\big(\tfrac{1}{\Delta}\,\mathrm{polylog}\tfrac{1}{\epsilon'}\big)`$ and $`\tau_s = O\!\big(\tfrac{1}{\|H\|}\big)`$, then $`\|K - K_s\| = O(\epsilon')`$.
>
> So a small number of points $`M_s`$ is enough.

<a id="notes-10"></a>

### 10. Writing $`\tilde K_s`$ as one sum $`\sum_l \tilde H_l`$

Put (15) into $`\tilde K`$ from (11). Since $`A(s)^\dagger = A(s)`$, $`K^\dagger = \int \overline{f(s)}\,A(s)\,ds`$:

```math
\tilde K = \begin{pmatrix} 0 & \int \overline{f(s)}\,A(s)\,ds \\[4pt] \int f(s)\,A(s)\,ds & 0 \end{pmatrix} \qquad (27)
```

Replace $`K`$ by $`K_s`$ from (26) in (27):

```math
\tilde K_s = \begin{pmatrix} 0 & \sum_l \overline{f(s_l)}\,A(s_l)\,w_l \\[4pt] \sum_l f(s_l)\,A(s_l)\,w_l & 0 \end{pmatrix} \qquad (28)
```

Both blocks sum over the same $`l`$, so the sum comes out of the matrix:

```math
\tilde K_s = \sum_l \begin{pmatrix} 0 & \overline{f(s_l)}\,w_l \\ f(s_l)\,w_l & 0 \end{pmatrix} \otimes A(s_l) = \sum_{l=-M_s}^{M_s} \tilde H_l \qquad (29)
```

The $`2\times 2`$ ancilla part is a combination of Paulis:

```math
\begin{pmatrix} 0 & \overline{f} \\ f & 0 \end{pmatrix} = \mathrm{Re}\,f\;\sigma_x + \mathrm{Im}\,f\;\sigma_y \qquad (30)
```

> **Result (paper Eq. 12)**
>
> ```math
> \tilde H_l = \sigma_l \otimes A(s_l), \qquad \sigma_l = w_l\big(\sigma_x\,\mathrm{Re}\,f(s_l) + \sigma_y\,\mathrm{Im}\,f(s_l)\big) \qquad (31)
> ```

Write $`f(s_l) = |f(s_l)|\,e^{i\theta_l}`$ with $`\theta_l = \arg f(s_l)`$. The rotation $`R_z(\theta) = e^{-i\theta\sigma_z/2}`$ turns $`\sigma_x`$ into $`R_z(\theta)\,\sigma_x\,R_z(-\theta) = \cos\theta\,\sigma_x + \sin\theta\,\sigma_y`$, so $`\sigma_l`$ of (31) is also

```math
\sigma_l = w_l\,|f(s_l)|\,\big(\cos\theta_l\,\sigma_x + \sin\theta_l\,\sigma_y\big) = |w_lf(s_l)|\;R_z(\theta_l)\,\sigma_x\,R_z(-\theta_l) \qquad (32)
```

<a id="notes-11"></a>

### 11. The circuit for one step

```math
U = e^{-i\tau H} = e^{-i\tau\sum_j h_j P_j} \qquad (33)
```

```math
V_s = e^{-i\sqrt{\tau}\,\tilde K_s} = e^{-i\sqrt{\tau}\sum_l \tilde H_l} \qquad (34)
```

Both have the same form: exponential of a sum of terms. In (33) each term $`h_jP_j`$ is a Pauli string; in (34) each term is $`\tilde H_l = \sigma_l\otimes A(s_l)`$ from (31).

![Figure 8](docs/figures/notes_fig8.svg)

Figure 8. One step. Repeat $`t/\tau`$ times.

<a id="notes-12"></a>

### 12. From blocks to gates

Both blocks of section 11 are exponentials of a sum. Both are split with second-order Trotter.

#### 12.1 Splitting $`V_s`$

(34) is split over the quadrature points $`l`$: one sweep forward, one sweep back.

```math
V_s = e^{-i\sqrt{\tau}\sum_l \tilde H_l} \approx \overrightarrow{\prod_l}\, e^{-i\frac{\sqrt{\tau}}{2}\tilde H_l}\;\overleftarrow{\prod_l}\, e^{-i\frac{\sqrt{\tau}}{2}\tilde H_l} \qquad (35)
```

#### 12.2 Simplifying with Proposition 5

A single term of (35), using (31), looks like:

```math
e^{-i\frac{\sqrt{\tau}}{2}\tilde H_l} = \big(I\otimes e^{iHs_l}\big)\,\underbrace{e^{-i\frac{\sqrt{\tau}}{2}\sigma_l\otimes A}}_{=:\,\tilde A_l(\sqrt{\tau})}\,\big(I\otimes e^{-iHs_l}\big) \qquad (36)
```

Putting all these single terms together, the inner Hamiltonian evolutions cancel by Proposition 5:

```math
V_s \approx \big(I\otimes e^{-iHS_s}\big)\,\underbrace{\Big(\overrightarrow{\prod_l}\,\tilde A_l(\sqrt{\tau})\big(I\otimes e^{iH\tau_s}\big)\Big)\Big(\overleftarrow{\prod_l}\big(I\otimes e^{-iH\tau_s}\big)\tilde A_l(\sqrt{\tau})\Big)}_{=:\,W(\sqrt{\tau})}\,\big(I\otimes e^{iHS_s}\big) \qquad (37)
```

The outer $`e^{\mp iHS_s}`$ act only on the system and commute with the Hamiltonian part $`e^{-i\tau H}`$ (all are functions of $`H`$), so each one slides past it and cancels with the next repetition of $`V_s`$. Only the first $`e^{iHS_s}`$ (start of the algorithm) and the last $`e^{-iHS_s}`$ (end) remain; for ground-state preparation they can be dropped too, since $`e^{\pm iHS_s}`$ leaves the ground state unchanged:

```math
\mathcal{W}(\tau)[\rho] = \mathrm{Tr}_a\!\Big(W(\sqrt{\tau})\big[|0\rangle\langle 0|\otimes\rho\big]W^\dagger(\sqrt{\tau})\Big) \qquad (38)
```

```math
\rho_{m+1} = e^{\mathcal{L}_H\tau}\,\mathcal{W}(\tau)[\rho_m] \qquad (39)
```

The Trotter error of (35) can be lowered without changing $`\tau`$ by splitting $`W`$ into $`r`$ shorter pieces (paper, Eqs. C4–C5):

```math
W(\sqrt\tau) \;\to\; W(\sqrt\tau/r)^r
```

The ancilla is still measured and reset once per step, after all $`r`$ pieces. $`r = 1`$ is (38).

#### 12.3 The coupling as a gate

Put (32) into the coupling of (36), $`\tilde A_l(\sqrt\tau/r) = e^{-i\frac{\sqrt\tau}{2r}\,\sigma_l\otimes A}`$, and use $`e^{UBU^\dagger} = U e^{B} U^\dagger`$ with $`U = R_z(\theta_l)\otimes I`$:

```math
\tilde A_l = \big(R_z(\theta_l)\otimes I\big)\,e^{-ic_l\,X\otimes A}\,\big(R_z(-\theta_l)\otimes I\big), \qquad c_l = \tfrac12\tfrac{\sqrt\tau}{r}\,|w_lf(s_l)| \qquad (40)
```

(40) is exact. Every coupling is the same gate $`e^{-ic\,X\otimes A}`$ with its own angle $`c_l`$, between two $`R_z`$ on the ancilla.

#### 12.4 The Hamiltonian blocks

Group the Pauli strings of (33) into sets of commuting strings, $`H = H_1 + \dots + H_G`$. Inside a group the terms commute, so its exponential is one exact layer of gates. The groups are split like the points $`l`$ in (35), one sweep forward and one sweep back, with $`n`$ slices:

```math
e^{-iHt} \approx \Big(\overrightarrow{\prod_g}\, e^{-iH_g\delta/2}\;\overleftarrow{\prod_g}\, e^{-iH_g\delta/2}\Big)^n, \qquad \delta = t/n \qquad (41)
```

The two middle factors are the same group $`H_G`$ and merge into $`e^{-iH_G\delta}`$. For two groups this is $`e^{-iH_1\delta/2}\,e^{-iH_2\delta}\,e^{-iH_1\delta/2}`$.

This is used for $`e^{-iH\tau}`$ and for every $`e^{\mp iH\tau_s}`$ of 12.2.

<a id="notes-13"></a>

### 13. The final circuit

The whole algorithm is now one circuit: only gates, mid-circuit measurement and reset, so it runs on hardware as is.

![Figure 9](docs/figures/notes_fig9.svg)

Figure 9. Combined circuit for one step, Eq. (39). Repeat $`t/\tau`$ times.

- prepare the initial state (zero overlap with $`\psi_0`$);
- each step: $`e^{-iH\tau}`$ ($`n_H`$ slices of (41)), then $`r`$ copies of $`W`$ (couplings (40) and blocks $`e^{\mp iH\tau_s}`$), then `measure` the ancilla and `reset` it (repeated, this is the order of (39) shifted by one block);
- repeat $`T/\tau`$ times.

<a id="notes-14"></a>

### 14. Cost

#### 14.1 Steps and time

One step (39) is $`r`$ copies of $`W(\sqrt\tau/r)`$, a measurement and reset of the ancilla, then $`e^{-iH\tau}`$. So $`M_t`$ steps contain:

- $`M_t`$ blocks $`e^{-iH\tau}`$, each simulating $`H`$ for time $`\tau`$;
- $`r M_t`$ blocks $`W`$, each simulating $`H`$ for time $`\Theta(S_s)`$ (paper, Eq. 17) and using $`\Theta(S_s/\tau_s)`$ coupling gates $`\tilde A_l`$;
- $`M_t`$ measurements.

Adding these up (paper, Theorems 18–19):

```math
T = M_t\,\tau, \qquad T_{H,\rm total} = M_t\,\big(\tau + r\,\Theta(S_s)\big), \qquad N_{A,\rm gate} = M_t\,r\,\Theta(S_s/\tau_s) \qquad (42)
```

$`T`$ is the Lindblad time, $`T_{H,\rm total}`$ the total Hamiltonian simulation time (the main cost) and $`N_{A,\rm gate}`$ the number of coupling gates. The cost per step is known in advance; the number of steps $`M_t`$ is not, since $`T`$ must reach the mixing time.

The mixing time $`t_{\rm mix}`$ is the Lindblad time after which any two states are at least twice as close (paper, Definition 8):

```math
\big\|e^{\mathcal L t_{\rm mix}}[\rho - \rho']\big\|_1 \le \tfrac12\,\|\rho - \rho'\|_1 \quad \text{for all states } \rho, \rho' \qquad (43)
```

With $`\rho' = \rho_g`$, which is fixed, the distance to the ground state halves every $`t_{\rm mix}`$. Reaching distance $`\epsilon`$ therefore takes $`T = t_{\rm mix}\log_2(2/\epsilon)`$. For the steps, $`t'_{\rm mix} = M_{\rm mix}\tau`$, where $`M_{\rm mix}`$ is the number of steps that halves the distance, and $`M_t = M_{\rm mix}\log_2(2/\epsilon)`$.

#### 14.2 Gates per step

A Pauli string on $`k`$ qubits with $`x`$ letters $`X`$ or $`Y`$ costs $`2(k-1)`$ CNOTs and $`1+2x`$ one-qubit gates.

| part | number per step | CNOT each | one-qubit each |
|---|---|---|---|
| coupling (40), $`A`$ on $`k_A`$ qubits | $`2r(2M_s+1)`$ | $`n_2^A = 2k_A`$ | $`n_1^A = 5+2x_A`$ |
| block $`e^{\mp iH\tau_s}`$, one slice of (41) | $`2r(2M_s+1)`$ | $`n_2^H = \sum_j 2(k_j-1)`$ | $`n_1^H = \sum_j (1+2x_j)`$ |
| $`e^{-iH\tau}`$, $`n_H`$ slices of (41) | $`n_H`$ | $`n_2^H`$ | $`n_1^H`$ |
| reset | $`1`$ | – | – |

The sums run over the strings $`P_j`$ of one slice; those of $`H_1,\dots,H_{G-1}`$ count twice. $`n_1^A`$ includes the two $`R_z(\pm\theta_l)`$.

```math
\begin{aligned} N_2 &= 2r(2M_s+1)\,\big(n_2^A + n_2^H\big) + n_H\,n_2^H \\ N_1 &= 2r(2M_s+1)\,\big(n_1^A + n_1^H\big) + n_H\,n_1^H \\ N_m &= 1 \end{aligned} \qquad (44)
```

$`N_2`$ counts CNOTs, $`N_1`$ one-qubit gates, $`N_m`$ resets. No gates are merged, so (44) is the worst case.

<a id="notes-15"></a>

### 15. Noise

$`p_0(m) = \langle\psi_0|\rho_m|\psi_0\rangle`$ is the overlap after $`m`$ steps of (39), starting from $`p_0(0) = 0`$. The target is $`p_0 \ge 1-\eta`$. A tilde marks the noisy case.

#### 15.1 Without noise

Weight already in $`\psi_0`$ stays there: by (25) $`K|\psi_0\rangle = 0`$ (for the ideal filter (21); the real one leaves a small leak, $`\varepsilon_{\rm sys}`$ in 15.5), so $`\mathcal W`$ leaves $`\psi_0`$ alone, and $`e^{-iH\tau}`$ only adds a phase. Of the weight outside, $`1 - p_0(m)`$, a fraction $`\gamma`$ cools into $`\psi_0`$ in each step. This defines $`\gamma`$, the cooling rate per step; we take one rate for all excited levels.

```math
p_0(m+1) = p_0(m) + \gamma\,\big(1 - p_0(m)\big) \qquad (45)
```

Starting from $`p_0(0) = 0`$,

```math
p_0(m) = 1 - (1-\gamma)^m \qquad (46)
```

#### 15.2 With noise

Let $`\varepsilon`$ be the probability of an error in one step, and assume each error knocks the state out of $`\psi_0`$. To first order in $`\gamma`$ and $`\varepsilon`$, this removes $`\varepsilon\,\tilde p_0(m)`$:

```math
\tilde p_0(m+1) = \tilde p_0(m) + \gamma\,\big(1 - \tilde p_0(m)\big) - \varepsilon\,\tilde p_0(m) \qquad (47)
```

If the error comes after the cooling, there is an extra term $`-\varepsilon\gamma\,\big(1-\tilde p_0(m)\big)`$; it is second order and dropped here.

With $`\tilde x_m := 1 - \tilde p_0(m)`$,

```math
\tilde x_{m+1} = (1-\gamma-\varepsilon)\,\tilde x_m + \varepsilon \qquad (48)
```

The end point does not change under (48):

```math
\begin{aligned} \tilde x_\infty &= (1-\gamma-\varepsilon)\,\tilde x_\infty + \varepsilon \\ \Rightarrow\quad \tilde x_\infty &= \frac{\varepsilon}{\gamma+\varepsilon} \end{aligned} \qquad (49)
```

Subtracting (49) from (48), each step multiplies the distance to the end point by $`(1-\gamma-\varepsilon)`$. After $`m`$ steps:

```math
\tilde x_m - \tilde x_\infty = (1-\gamma-\varepsilon)^m\,\big(\tilde x_0 - \tilde x_\infty\big)
```

Since $`p_0(0) = 0`$, $`\tilde x_0 = 1`$. Putting in (49) and $`\tilde p_0(m) = 1 - \tilde x_m`$:

```math
\tilde p_0(m) = \frac{\gamma}{\gamma+\varepsilon}\Big[1 - (1-\gamma-\varepsilon)^m\Big] \qquad (50)
```

#### 15.3 Steps and time

$`M_t`$, $`T`$ and $`T_{H,\rm total}`$ are as in (42).

Without noise, setting $`p_0(M_t) = 1-\eta`$ in (46) gives $`(1-\gamma)^{M_t} = \eta`$. The distance halves after $`M_{\rm mix}`$ steps, $`(1-\gamma)^{M_{\rm mix}} = \tfrac12`$, so

```math
M_t = M_{\rm mix}\,\log_2\frac{1}{\eta} \qquad (51)
```

This is $`M_t = M_{\rm mix}\log_2(2/\epsilon)`$ from 14.1, with the overlap in place of the trace distance.

With noise, the end point $`\tilde p_0(\infty) = \gamma/(\gamma+\varepsilon)`$ must lie above the target, $`\gamma/(\gamma+\varepsilon) > 1-\eta`$:

```math
\varepsilon < \varepsilon_c := \frac{\gamma\,\eta}{1-\eta} \qquad (52)
```

Setting $`\tilde p_0(\tilde M_t) = 1-\eta`$ in (50):

```math
(1-\gamma-\varepsilon)^{\tilde M_t} = 1 - \frac{(1-\eta)(\gamma+\varepsilon)}{\gamma} = \eta\,\Big(1 - \frac{\varepsilon}{\varepsilon_c}\Big) \qquad (53)
```

#### 15.4 Side by side

|  | without noise | with noise |
|---|---|---|
| one step | $`p_0(m{+}1) = p_0(m) + \gamma\,(1-p_0(m))`$ | $`\tilde p_0(m{+}1) = \tilde p_0(m) + \gamma\,(1-\tilde p_0(m)) - \varepsilon\,\tilde p_0(m)`$ |
| after $`m`$ steps | $`p_0(m) = 1 - (1-\gamma)^m`$ | $`\tilde p_0(m) = \dfrac{\gamma}{\gamma+\varepsilon}\big[1 - (1-\gamma-\varepsilon)^m\big]`$ |
| end point | $`p_0(\infty) = 1`$ | $`\tilde p_0(\infty) = \dfrac{\gamma}{\gamma+\varepsilon}`$ |
| converges if | always | $`\varepsilon < \varepsilon_c = \dfrac{\gamma\,\eta}{1-\eta}`$ |
| steps to target | $`M_t = \dfrac{\ln(1/\eta)}{\ln\frac{1}{1-\gamma}} = M_{\rm mix}\log_2\dfrac1\eta`$ | $`\tilde M_t = \dfrac{\ln(1/\eta) + \ln\frac{1}{1-\varepsilon/\varepsilon_c}}{\ln\frac{1}{1-\gamma-\varepsilon}}`$ |
| Lindblad time (42) | $`T = \tau M_t`$ | $`\tilde T = \tau \tilde M_t`$ |
| Hamiltonian simulation time (42) | $`T_{H,\rm total} = \big(\tau + r\,\Theta(S_s)\big)\,M_t`$ | $`\tilde T_{H,\rm total} = \big(\tau + r\,\Theta(S_s)\big)\,\tilde M_t`$ |

#### 15.5 Allowed gate error

A one-qubit gate fails with probability $`p_1`$, a CNOT with $`p_2`$, the reset (ancilla left in $`|1\rangle`$) with $`p_m`$. As in 15.2, count every failure as a knock out of $`\psi_0`$. With $`\varepsilon_{\rm sys}`$ the leak per step of the perfect circuit (filter tail, Trotter), to first order

```math
\varepsilon = \varepsilon_{\rm sys} + N_1p_1 + N_2p_2 + N_mp_m \qquad (54)
```

Convergence (52), $`\varepsilon < \varepsilon_c`$, then needs

```math
N_1p_1 + N_2p_2 + N_mp_m < \varepsilon_c - \varepsilon_{\rm sys} \qquad (55)
```

With the same $`p`$ for every gate:

```math
p < p_c := \frac{\varepsilon_c - \varepsilon_{\rm sys}}{N_1 + N_2 + N_m} \qquad (56)
```

<a id="notes-16"></a>

### 16. Examples

#### 16.1 $`H`$ and the filter

```math
H = -\sum_{i=1}^{3} Z_iZ_{i+1} - g\sum_{i=1}^{4} X_i, \qquad g = 1.2, \qquad A = Z_1 \qquad (57)
```

$`\|H\|`$ and $`\Delta`$ are not known, so we use estimates:

```math
\|H\| \le \sum_j |h_j| = 3 + 4g = 7.8, \qquad \Delta \approx 2(g-1) = 0.4 \;\;\text{(TFIM gap at large } L) \qquad (58)
```

Filter (paper Eqs. 21–22):

```math
\hat f(\omega) = \tfrac12\Big[\mathrm{erf}\Big(\frac{\omega+a}{\delta_a}\Big) - \mathrm{erf}\Big(\frac{\omega+b}{\delta_b}\Big)\Big], \qquad f(s) = \frac{e^{-\delta_a^2 s^2/4}\,e^{ias} - e^{-\delta_b^2 s^2/4}\,e^{ibs}}{2\pi i s} \qquad (59)
```

```math
a = 2.5\|H\|,\quad \delta_a = 0.5\|H\|,\quad b = \delta_b = \Delta,\quad S_s = 5/\delta_b,\quad M_s = \lfloor 2aS_s/\pi \rfloor,\quad \tau_s = S_s/M_s \approx \pi/(2a) \qquad (60)
```

![Figure 10](docs/figures/notes_fig10.svg)

Figure 10. $`-S_\omega = -(a+2\delta_a)`$: beyond it $`\hat f \approx 0`$. Dots: $`\hat f(-S_\omega) = 0.002`$, $`\hat f(-\Delta) = 0.50`$, $`\hat f(0) = 0.08`$.

#### 16.2 The TFIM-4 circuit

Section 12 applied to (57), with these choices:

| choice | value |
|---|---|
| groups of $`H`$ | $`H_1`$: the $`ZZ`$ terms, $`H_2`$: the $`X`$ terms |
| filter (60) | exact $`\Vert H\Vert  = 5.43`$, $`\Delta = 1.028`$ from diagonalising (57), as the paper's code does |
| slices | $`n_H = 4`$ for $`e^{-iH\tau}`$, one for each $`e^{\mp iH\tau_s}`$ |

The coupling (40) for $`A = Z_1`$ ($`H_a`$: Hadamard on the ancilla):

```math
\tilde A_l = R_z^a(\theta_l)\,H_a\;\mathrm{CX}_{1\to a}\,R_z^a(2c_l)\,\mathrm{CX}_{1\to a}\;H_a\,R_z^a(-\theta_l) \qquad (61)
```

One slice of (41): half $`ZZ`$ layer, $`X`$ layer, half $`ZZ`$ layer.

```math
e^{-iH\tau_s} \approx \prod_{i=1}^{L-1} e^{i\frac{\tau_s}{2}Z_iZ_{i+1}}\;\prod_{i=1}^{L} R_x^i(-2g\tau_s)\;\prod_{i=1}^{L-1} e^{i\frac{\tau_s}{2}Z_iZ_{i+1}} \qquad (62)
```

Each $`e^{i\frac{\tau_s}{2}Z_iZ_{i+1}}`$ is $`\mathrm{CX}_{i\to i+1}\,R_z^{i+1}(-\tau_s)\,\mathrm{CX}_{i\to i+1}`$. For $`e^{+iH\tau_s}`$ negate the angles; for $`e^{-iH\tau}`$ use $`n_H`$ slices with $`\tau_s \to \tau/n_H`$.

#### 16.3 Gate counts for TFIM-4

Gates per part. Read off (61) and (62), or use 14.2 with $`k_A = 1`$, $`x_A = 0`$:

```math
n_2^A = 2, \qquad n_1^A = 5, \qquad n_2^H = 4(L-1), \qquad n_1^H = 3L-2
```

Gates per step. With these, (44) becomes

```math
\begin{aligned} N_2 &= 2r(2M_s+1)\,(4L-2) + 4n_H(L-1) \\ N_1 &= 2r(2M_s+1)\,(3L+3) + n_H(3L-2) \\ N_m &= 1 \end{aligned} \qquad (63)
```

For $`L = 4`$, $`M_s = 42`$, $`r = 1`$, $`n_H = 4`$:

|  | formula (63) | our circuit, compiled | IBM (CZ, line), level 1 | IBM (CZ, line), level 3 |
|---|---|---|---|---|
| two-qubit $`N_2`$ | 2428 | 2390 | 2396 | 1798 |
| one-qubit $`N_1`$ | 2590 | 2052 | 10614 | 9863 |
| reset $`N_m`$ | 1 | 1 | 1 | 1 |

(63) is the worst case; compiling merges a few gates. IBM's level 3 rebuilds two-qubit blocks and saves 26% of $`N_2`$. Its $`N_1`$ is larger because each rotation becomes $`R_z\sqrt X R_z\sqrt X R_z`$.

#### 16.4 Running without noise

The circuit runs on Qiskit's Aer simulator (statevector, no noise, 100 shots) for TFIM-4 and the paper's other two models. Times count $`\Theta(S_s)`$ in (42) as $`2S_s`$ (the two sweeps of $`W`$ actually simulate $`H`$ for about $`4S_s`$):

```math
p_0 = \langle\psi_0|\rho_m|\psi_0\rangle, \qquad T = M_t\tau, \qquad T_{H,\rm total} = M_t\,(\tau + 2rS_s) \qquad (64)
```

| model | $`A`$ | qubits | $`\tau`$ | $`r`$ | steps | CNOT / step (compiled) | final $`p_0`$ | $`T_{H,\rm total}`$ |
|---|---|---|---|---|---|---|---|---|
| TFIM-4 | $`Z_1`$ | 5 | 1 | 1 | 80 | 2,390 | 0.996 | 858 |
| TFIM-6 | $`Z_1`$ | 7 | 1 | 2 | 200 | 14,332 | 0.992 | 5166 |
| Hubbard-4 ($`U = 4`$) | $`\sum_\sigma c^\dagger_{1\sigma}c_{2\sigma} + \text{h.c.}`$ | 9 | 0.5 | 2 | 200 | 89,024 | 0.998 | 7504 |

All three reach $`p_0 > 0.99`$. A large $`\tau`$ works because $`\psi_0`$ is (up to the filter tail) a fixed point of every step; the price is $`T_{H,\rm total} \sim 10^3`$–$`10^4`$. The ancilla reads 1 in only 1–2.5% of steps.

#### 16.5 Threshold and test with noise for TFIM-4

(56) needs $`\gamma`$, $`\varepsilon_{\rm sys}`$ and $`\eta`$. The first two come from the perfect circuit:

- $`\gamma = 1 - |\lambda_2| = 0.031`$, with $`\lambda_2`$ the second-largest eigenvalue of the step channel: the slowest cooling rate, the safe choice;
- $`\varepsilon_{\rm sys} = 1.05\times10^{-4}`$, from its end point $`p_0(\infty) = 0.9966`$ and (49);
- $`\eta = 0.005`$, so $`\varepsilon_c = 1.55\times10^{-4}`$ by (52).

With the compiled counts, $`N_1 + N_2 + N_m = 4443`$:

```math
p_c = \frac{\varepsilon_c - \varepsilon_{\rm sys}}{N_1+N_2+N_m} = \frac{5.0\times10^{-5}}{4443} = 1.1\times10^{-8} \qquad (65)
```

Every gate gets a random Pauli error with probability $`p`$: $`X`$, $`Y`$, $`Z`$ each $`p/3`$ after a one-qubit gate, each of the 15 two-qubit Paulis $`p/15`$ after a CNOT, $`X`$ after the reset. The step channel with this noise is computed exactly (as a superoperator) and repeated, starting from $`\rho_0`$ spread evenly over all states orthogonal to $`\psi_0`$. No shots.

![Figure 11](docs/figures/notes_fig11.svg)

Figure 11. TFIM-4 with gate noise $`p = k\,p_c`$. Left: overlap per step. Right: the overlap it settles at, simulated (dots) and the bound (dashed).

Every run settles on a plateau within about 100 steps: above the target below $`p_c`$, below it from $`4p_c`$ on. It falls slowly with $`p`$: still 0.95 at $`100p_c`$, 0.5 near $`2000p_c`$ ($`p \approx 2\times10^{-5}`$).

The plateau is always above the bound, so the bound holds. It is pessimistic: only about a third of the gate errors knock the state out of $`\psi_0`$, and the plateau meets the target at $`3.5\,p_c`$ (16.6).

#### 16.6 TFIM-6 and Hubbard-4 with noise

The exact channel of 16.5 is too slow beyond TFIM-4 (about 15 s per step for TFIM-6, 45–150 s for Hubbard-4), so the noisy circuit is sampled by quantum trajectories, with the same noise. TFIM-4 and TFIM-6: 300 steps, 2000 and 400 trajectories. Hubbard-4: 200 steps, 96 trajectories (2000 for $`p \le 10^{-8}`$).

![Figure 12](docs/figures/notes_fig12.svg)

Figure 12. Overlap per step with gate error $`p`$ on every gate. TFIM-4 and TFIM-6 settle on a plateau that falls with $`p`$. Hubbard-4 has no plateau: the weight in the $`N`$, $`S_z`$ sector of $`\psi_0`$ (dashed) only falls, and the overlap follows it.

![Figure 13](docs/figures/notes_fig13.svg)

Figure 13. Zoom on the target. TFIM-4 ($`\eta = 0.005`$, $`p_c = 1.1\times10^{-8}`$) and TFIM-6 ($`\eta = 0.01`$, $`p_c = 1.2\times10^{-9}`$): curves at $`p = k\,p_c`$, computed to first order in $`p`$. Hubbard-4: trajectories at $`10^{-9}`$ and $`10^{-8}`$ against the target 0.995.

| plateau at | $`p = 0`$ | $`0.5\,p_c`$ | $`p_c`$ | $`2\,p_c`$ | $`4\,p_c`$ | $`8\,p_c`$ | meets the target at |
|---|---|---|---|---|---|---|---|
| TFIM-4 (target 0.995) | 0.9966 | 0.9964 | 0.9962 | 0.9957 | 0.9948 | 0.9929 | $`3.5\,p_c = 3.9\times10^{-8}`$ |
| TFIM-6 (target 0.99) | 0.9922 | 0.9919 | 0.9917 | 0.9912 | 0.9902 | 0.9882 | $`4.4\,p_c = 5.3\times10^{-9}`$ |

Below $`p_c`$ both models converge above their target, as (56) says. The plateau falls linearly in $`p`$ and meets the target at $`3.5\,p_c`$ and $`4.4\,p_c`$, so the bound holds and is pessimistic by a factor of about 4.

<a id="notes-17"></a>

### 17. Open questions

What the runs above leave open.

1. Hubbard-4 sectors. A gate error that changes $`N`$ or $`S_z`$ is never cooled back, so there is no plateau (16.6). Discard the wrong sectors by measuring $`N`$ and $`S_z`$ at the end, or choose an $`A`$ that connects them?
1. Finding $`\gamma`$. $`1 - |\lambda_2|`$ needs the step channel as a matrix, already too big for 9 qubits. How do we get $`\gamma`$ for larger systems?
1. A sharper bound. The plateau meets the target at $`3.5`$–$`4.4\,p_c`$, not at $`p_c`$ (16.6). Can this factor be predicted without simulating?
