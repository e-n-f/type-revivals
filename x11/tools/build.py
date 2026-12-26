"""Fixed HD's fonts, in fonts/otf and fonts/ttf (tools/fixed.py says how they are made).

    python3 x11/tools/build.py
"""
import fixed
from fixed import B, bitmap, PIXELS, pixels, ROUND, round_dots


if __name__ == '__main__':
    f = 'fixed'
    G = B.glyphs(f)
    strike, metrics = bitmap.strike(f)
    G.pop('<00>', None)
    for c in ROUND:
        G[c] = (round_dots(G[c][0], strike[c]), G[c][1])
    for k in PIXELS:
        G[k] = (pixels(strike[chr(int(k[1:3], 16))]), G[k][1])
    kept = {chr(cp) for cp in B.CODES[f].values()}
    missing = sorted(c for c in strike if c not in G and c not in ' \xa0\x00' + B.MOVED[f] and c not in kept)
    print(f'{f}: {len(G)} characters; in the bitmap but not on the sheet: '
          f'{" ".join(f"{ord(c):02X}" for c in missing) or "none"}')
    data = (G, strike, metrics)
    B.font(f, True, data); B.font(f, False, data)
