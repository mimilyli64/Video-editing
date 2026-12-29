# Requested: less glare at the top. Done like a graduated ND filter: a smooth exposure gradient (strongest at the very top, gone by ~38 % of
# the height), the same factor across each row - contrast, texture and colours keep their relationships, nothing is flattened or masked.
import numpy as np
def make(H, W, top_stop=0.38, amount=0.32):
    y = np.arange(H) / H; u = np.clip(y / top_stop, 0, 1); s = u * u * (3 - 2 * u)
    g = (1 - amount * (1 - s)).astype(np.float32)          # 0.68 at the top row -> 1.0
    top = int(H * top_stop) + 1
    lut = [np.clip(np.arange(256) * g[r] + .5, 0, 255).astype(np.uint8) for r in range(top)]
    def tame(img):
        out = img.copy()
        for r in range(top): out[r] = lut[r][img[r]]
        return out
    return tame
