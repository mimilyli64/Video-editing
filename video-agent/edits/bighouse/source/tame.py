# Requested: the bright top of the frame (white wall / curtain with vertical light streaks). Background pixels only (bright, non-skin):
# streaks smoothed with a mask-weighted horizontal blur, then darkened; fades out toward the middle. Face, hair and hands untouched.
import numpy as np, cv2
def _ss(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def make(H, W, strength=1.0):
    wy = (1 - _ss(0.14, 0.55, np.arange(H)[:, None] / H)).astype(np.float32)
    top = int(H * 0.55) + 1
    def tame(img):
        f = img[:top].astype(np.float32) / 255; w = wy[:top]
        L = f @ np.float32([.2126, .7152, .0722])
        ycc = cv2.cvtColor(img[:top], cv2.COLOR_RGB2YCrCb).astype(np.float32)
        skin = _ss(136, 146, ycc[..., 1]) * (1 - _ss(128, 138, ycc[..., 2]))
        bg = _ss(0.40, 0.58, L) * (1 - skin)
        bg = cv2.erode(bg, np.ones((5, 5), np.uint8)); bg = cv2.GaussianBlur(bg, (0, 0), 4)
        # mask-weighted horizontal smoothing (wall only, no bleeding from hair / face)
        k = (1, 121)
        num = cv2.blur(f * bg[..., None], k[::-1]); den = cv2.blur(bg, k[::-1])[..., None] + 1e-4
        sm = num / den
        m = (bg * w)[..., None]
        f2 = f * (1 - m * .85) + sm * (m * .85)
        hl = _ss(0.45, 0.92, L)[..., None]
        ns = cv2.GaussianBlur(1 - skin, (0, 0), 3)[..., None]          # darken everything but skin: no bright rim around the hair
        d = (w[..., None] * ns) * (0.30 + 0.30 * hl) * strength
        out = img.copy(); out[:top] = np.clip(f2 * (1 - d) * 255 + .5, 0, 255).astype(np.uint8); return out
    return tame
