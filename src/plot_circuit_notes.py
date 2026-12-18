"""Notes-style SVG of the Aer circuit runs (results/circuit/*.csv), all three models.

Left: overlap against the Lindblad time T. Right: against T_H,total (log).
Uses the notes' CSS colours (currentColor, --slate, --orange, --rule)."""
import math
import os

import numpy as np

R = os.path.join(os.path.dirname(__file__), '..', 'results')
MODELS = [('TFIM-4', 'stroke="currentColor"'), ('TFIM-6', 'style="stroke:var(--slate)"'),
          ('Hubbard-4', 'style="stroke:var(--orange)"')]


def main():
    data = {m: np.loadtxt(os.path.join(R, 'circuit', f'{m.lower()}.csv'), delimiter=',', skiprows=1) for m, _ in MODELS}
    x0, y0, w, h = 75, 45, 300, 220
    Y = lambda v: y0 + h - v * h
    e = []
    # left: T linear 0..200
    T_MAX = 200
    X = lambda t: x0 + t / T_MAX * w
    e.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="none" stroke="currentColor" stroke-width="1"/>')
    for t in range(0, T_MAX + 1, 50):
        e.append(f'<line x1="{X(t):.1f}" y1="{y0+h}" x2="{X(t):.1f}" y2="{y0+h+5}" stroke="currentColor"/>'
                 f'<text x="{X(t):.1f}" y="{y0+h+20}" text-anchor="middle" font-size="12">{t}</text>')
    for v in (0, 0.25, 0.5, 0.75, 1):
        e.append(f'<line x1="{x0}" y1="{Y(v):.1f}" x2="{x0+w}" y2="{Y(v):.1f}" style="stroke:var(--rule)" stroke-width=".6"/>'
                 f'<text x="{x0-8}" y="{Y(v)+4:.1f}" text-anchor="end" font-size="12">{v:g}</text>')
    for m, st in MODELS:
        d = data[m]
        pts = ' '.join(f'{X(t):.1f},{Y(p):.1f}' for t, p in zip(d[:, 0], d[:, 2]))
        e.append(f'<polyline points="{pts}" fill="none" stroke-width="1.7" {st}/>')
    e.append(f'<text x="{x0+w/2}" y="{y0+h+40}" text-anchor="middle" font-size="13">Lindblad time T</text>'
             f'<text x="25" y="{y0+h/2}" text-anchor="middle" font-size="13" transform="rotate(-90 25 {y0+h/2})">overlap p₀</text>')
    # right: T_H log 10..1e4
    X0, lo, hi = 495, 1, 4
    XL = lambda v: X0 + (math.log10(v) - lo) / (hi - lo) * w
    e.append(f'<rect x="{X0}" y="{y0}" width="{w}" height="{h}" fill="none" stroke="currentColor" stroke-width="1"/>')
    for p in range(lo, hi + 1):
        e.append(f'<line x1="{XL(10**p):.1f}" y1="{y0+h}" x2="{XL(10**p):.1f}" y2="{y0+h+5}" stroke="currentColor"/>'
                 f'<text x="{XL(10**p):.1f}" y="{y0+h+20}" text-anchor="middle" font-size="12">10<tspan baseline-shift="super" font-size="9">{p}</tspan></text>')
    for v in (0, 0.25, 0.5, 0.75, 1):
        e.append(f'<line x1="{X0}" y1="{Y(v):.1f}" x2="{X0+w}" y2="{Y(v):.1f}" style="stroke:var(--rule)" stroke-width=".6"/>'
                 f'<text x="{X0-8}" y="{Y(v)+4:.1f}" text-anchor="end" font-size="12">{v:g}</text>')
    for m, st in MODELS:
        d = data[m]
        pts = ' '.join(f'{XL(t):.1f},{Y(p):.1f}' for t, p in zip(d[:, 1], d[:, 2]) if t >= 10 ** lo)
        e.append(f'<polyline points="{pts}" fill="none" stroke-width="1.7" {st}/>')
    e.append(f'<text x="{X0+w/2}" y="{y0+h+40}" text-anchor="middle" font-size="13">Hamiltonian simulation time T<tspan baseline-shift="sub" font-size="9">H,total</tspan></text>')
    for i, (m, st) in enumerate(MODELS):
        lx = 200 + i * 160
        e.append(f'<line x1="{lx}" y1="335" x2="{lx+26}" y2="335" stroke-width="2" {st}/>'
                 f'<text x="{lx+32}" y="339" font-size="12">{m}</text>')
    svg = ('<svg viewBox="0 20 820 330" role="img" aria-label="Aer circuit runs: overlap against Lindblad time and '
           'Hamiltonian simulation time for TFIM-4, TFIM-6 and Hubbard-4" font-family="Inter,system-ui,sans-serif" '
           'fill="currentColor">\n' + '\n'.join(e) + '\n</svg>')
    open(os.path.join(R, 'circuit', 'all_circuit_notes.svg'), 'w', encoding='utf-8').write(svg)
    for m, _ in MODELS:
        d = data[m]
        print(m, 'steps', len(d) - 1, 'T', d[-1, 0], 'T_H', round(d[-1, 1]), 'p0', round(d[-1, 2], 4))


if __name__ == '__main__':
    main()
