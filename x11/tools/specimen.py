"""Fixed HD's specimens, in specimen/: compare-fixed.png (every character over its bitmap) and line-fixed.png (the
alphabets and figures on one line, in the bitmap and in Fixed HD); and its ink against the bitmap's.

    python3 x11/tools/specimen.py
"""
import fixed
import specimen, weight

specimen.ROOT = weight.ROOT = fixed.ROOT

if __name__ == '__main__':
    specimen.compare('fixed'); specimen.line('fixed')
    r, d = weight.weight('fixed')
    print(f'Fixed HD: ink {r:.1%} of the bitmap\'s, {d:+.1f} units a side to match')
