# Requested: bright ceiling / wall at the top darkened (version 2 the client chose). Skin protected; tiny dither so the wall gradient does not band.
import numpy as np, cv2
def _ss(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def make(H, W):
    wy = (1 - _ss(0.10, 0.50, np.arange(H)[:, None] / H)).astype(np.float32)
    top = int(H * 0.50) + 1
    def tame(img):
        f = img[:top].astype(np.float32) / 255; w = wy[:top]
        L = f @ np.float32([.2126, .7152, .0722]); hl = _ss(0.45, 0.92, L)
        ycc = cv2.cvtColor(img[:top], cv2.COLOR_RGB2YCrCb).astype(np.float32)
        skin = _ss(136, 146, ycc[..., 1]) * (1 - _ss(128, 138, ycc[..., 2]))      # warm skin tones: protected
        skin = cv2.GaussianBlur(skin, (0, 0), 6)
        k = w * (0.22 + 0.40 * hl) * (1 - 0.9 * skin)
        out = img.copy(); out[:top] = np.clip(f * (1 - k[..., None]) * 255 + np.random.default_rng().uniform(0, 1, f.shape).astype(np.float32), 0, 255).astype(np.uint8); return out
    return tame
