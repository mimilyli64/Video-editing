# Person masks (BiRefNet-lite, MIT) for the "text behind her" effect. Saves uint8 1080x1920 PNGs per (clip, src time).
#   python3 -I masks.py <out dir> <clip> <t0> <t1> <step>
import onnxruntime as o, numpy as np, cv2, subprocess, sys, os
out, clip, t0, t1, step = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../takes/onyx/raw/')
s = o.InferenceSession('/root/.cache/birefnet/model.onnx', providers=['CPUExecutionProvider'])
t = t0
while t <= t1 + 1e-6:
    f = os.path.join(out, f'{clip}_{t:06.2f}.png')
    if not os.path.exists(f):
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', RAW + clip + '.mov', '-frames:v', '1', '-vf', 'scale=1080:1920,format=rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
        im = np.frombuffer(b, np.uint8).reshape(1920, 1080, 3).astype(np.float32) / 255
        x = (cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA) - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
        y = s.run(None, {'input_image': x.transpose(2, 0, 1)[None].astype(np.float32)})[0][0, 0]
        m = cv2.resize(1 / (1 + np.exp(-y)), (1080, 1920), interpolation=cv2.INTER_CUBIC)
        cv2.imwrite(f, (np.clip(m, 0, 1) * 255).astype(np.uint8)); print(f, flush=True)
    t = round(t + step, 3)
