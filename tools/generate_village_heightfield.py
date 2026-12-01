"""Generate the deterministic periodic height field embedded in V0.33.
Run with Python 3 and NumPy. Browser vnTexture expands it into eight 512px maps.
"""
import numpy as np

def generate(seed=321, size=32):
    rng = np.random.default_rng(seed)
    freq = np.fft.fftfreq(size)
    k = np.hypot(freq[:, None], freq[None, :])
    k[0, 0] = 1
    field = np.fft.ifft2(np.fft.fft2(rng.normal(size=(size, size))) / k**1.2).real
    field = (field - field.min()) / (field.max() - field.min())
    return ''.join(format(x, 'x') for x in np.rint(field * 15).astype(int).ravel())

if __name__ == '__main__':
    print(generate())
