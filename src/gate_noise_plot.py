"""SVG for notes 16.5 from results/gate_noise/tfim-4.json.

Left: overlap p0(m) against steps m for gate noise p = k p_c.
Right: end overlap against k (log), simulated (dots) and bound gamma/(gamma+eps).
Colours: grey no noise, slate below p_c, ink at p_c, orange above (darker = more noise)."""
import json
import math
import os

HERE = os.path.dirname(__file__)
D = json.load(open(os.path.join(HERE, '..', 'results', 'gate_noise', 'tfim-4.json')))
M_MAX = 200
SUB = '<tspan baseline-shift="sub" font-size="9">c</tspan>'


def colour(k):
    if k is None:
        return 'currentColor', .4
    if k < 1:
        return 'var(--slate)', (0.55 if k < 0.5 else 1)
    if k == 1:
        return 'currentColor', 1
    return 'var(--orange)', round(0.25 + 0.75 * math.log10(k) / 4, 2)


def stroke(k):
    c, o = colour(k)
    return f'style="stroke:{c}" stroke-opacity="{o}"'


def main():
    eta, g, es, ec = D['eta'], D['gamma'], D['eps_sys'], D['eps_c']
    ks = sorted(float(k) for k in D['runs'])
    series = [(None, D['p0_free'])] + [(k, D['runs'][f'{k:g}']) for k in ks]
    x0, y0, w, h = 75, 45, 290, 220
    X = lambda m: x0 + m / M_MAX * w
    Y = lambda v: y0 + h - v * h
    e = [f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="none" stroke="currentColor" stroke-width="1"/>']
    for m in range(0, M_MAX + 1, 50):
        e.append(f'<line x1="{X(m):.1f}" y1="{y0+h}" x2="{X(m):.1f}" y2="{y0+h+5}" stroke="currentColor"/>'
                 f'<text x="{X(m):.1f}" y="{y0+h+20}" text-anchor="middle" font-size="12">{m}</text>')
    for v in (0, 0.25, 0.5, 0.75, 1):
        e.append(f'<line x1="{x0}" y1="{Y(v):.1f}" x2="{x0+w}" y2="{Y(v):.1f}" style="stroke:var(--rule)" stroke-width=".6"/>'
                 f'<text x="{x0-8}" y="{Y(v)+4:.1f}" text-anchor="end" font-size="12">{v:g}</text>')
    for k, y in series:
        pts = ' '.join(f'{X(m):.1f},{Y(v):.1f}' for m, v in enumerate(y[:M_MAX + 1]))
        e.append(f'<polyline points="{pts}" fill="none" stroke-width="1.6" {stroke(k)}/>')
    for k, y in series:
        if k is not None and k >= 300:
            e.append(f'<text x="{x0+w+6}" y="{Y(y[M_MAX])+4:.1f}" font-size="11">{k:g} p_c</text>')
    e.append(f'<text x="{x0+w/2}" y="{y0+h+40}" text-anchor="middle" font-size="13">steps m</text>'
             f'<text x="25" y="{y0+h/2}" text-anchor="middle" font-size="13" transform="rotate(-90 25 {y0+h/2})">overlap p̃₀(m)</text>')

    # right: end overlap vs k
    X0, klo, khi = 500, 0.1, 1e4
    XK = lambda k: X0 + (math.log10(k) - math.log10(klo)) / (math.log10(khi) - math.log10(klo)) * w
    e.append(f'<rect x="{X0}" y="{y0}" width="{w}" height="{h}" fill="none" stroke="currentColor" stroke-width="1"/>')
    for p in range(-1, 5):
        e.append(f'<line x1="{XK(10**p):.1f}" y1="{y0+h}" x2="{XK(10**p):.1f}" y2="{y0+h+5}" stroke="currentColor"/>'
                 f'<text x="{XK(10**p):.1f}" y="{y0+h+20}" text-anchor="middle" font-size="12">10<tspan baseline-shift="super" font-size="9">{p}</tspan></text>')
    for v in (0, 0.25, 0.5, 0.75, 1):
        e.append(f'<line x1="{X0}" y1="{Y(v):.1f}" x2="{X0+w}" y2="{Y(v):.1f}" style="stroke:var(--rule)" stroke-width=".6"/>'
                 f'<text x="{X0-8}" y="{Y(v)+4:.1f}" text-anchor="end" font-size="12">{v:g}</text>')
    e.append(f'<line x1="{XK(1):.1f}" y1="{y0}" x2="{XK(1):.1f}" y2="{y0+h}" stroke="currentColor" stroke-opacity=".4" stroke-dasharray="2 3"/>'
             f'<text x="{XK(1)+4:.1f}" y="{y0+h-8}" font-size="11">p_c</text>')
    pts = []
    for i in range(201):
        k = 10 ** (-1 + 5 * i / 200)
        eps = es + k * (ec - es)
        pts.append(f'{XK(k):.1f},{Y(g / (g + eps)):.1f}')
    e.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="currentColor" stroke-width="1.4" stroke-dasharray="5 4"/>')
    sim = [(k, y[-1]) for k, y in series[1:]]
    e.append(f'<polyline points="{" ".join(f"{XK(k):.1f},{Y(v):.1f}" for k, v in sim)}" fill="none" stroke="currentColor" stroke-opacity=".35" stroke-width="1"/>')
    for k, v in sim:
        c, o = colour(k)
        e.append(f'<circle cx="{XK(k):.1f}" cy="{Y(v):.1f}" r="4" style="fill:{c}" fill-opacity="{max(o, .45)}"/>')
    e.append(f'<text x="{X0+w/2}" y="{y0+h+40}" text-anchor="middle" font-size="13">gate error p / p_c</text>'
             f'<text x="{X0-45}" y="{y0+h/2}" text-anchor="middle" font-size="13" transform="rotate(-90 {X0-45} {y0+h/2})">end overlap p̃₀(∞)</text>')
    # legend
    e.append('<circle cx="88" cy="335" r="4" style="fill:var(--orange)"/><text x="98" y="339" font-size="12">simulated</text>'
             '<line x1="185" y1="335" x2="211" y2="335" stroke="currentColor" stroke-width="1.4" stroke-dasharray="5 4"/>'
             '<text x="217" y="339" font-size="12">bound γ/(γ+ε)</text>'
             '<line x1="420" y1="335" x2="446" y2="335" style="stroke:var(--slate)" stroke-width="1.8"/><text x="452" y="339" font-size="12">below p_c</text>'
             '<line x1="530" y1="335" x2="556" y2="335" stroke="currentColor" stroke-width="1.8"/><text x="562" y="339" font-size="12">p_c</text>'
             '<line x1="600" y1="335" x2="626" y2="335" style="stroke:var(--orange)" stroke-width="1.8"/><text x="632" y="339" font-size="12">above p_c (darker = more)</text>')
    svg = ('<svg viewBox="0 20 840 330" role="img" aria-label="TFIM-4 with gate noise: overlap against steps, '
           'and end overlap against gate error" font-family="Inter,system-ui,sans-serif" fill="currentColor">\n'
           + '\n'.join(e) + '\n</svg>').replace('p_c', 'p' + SUB)
    open(os.path.join(HERE, '..', 'results', 'gate_noise', 'tfim-4.svg'), 'w', encoding='utf-8').write(svg)
    print('ok')


if __name__ == '__main__':
    main()
