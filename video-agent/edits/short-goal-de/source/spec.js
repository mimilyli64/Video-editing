// Lougha Online - « un objectif clair pour l'allemand ». Darija voice, French captions (phrase by phrase); exam cost confirmed by the creator: 42 000 DA, retake > 80 000 DA.
// Image from the creator's SDR export (takes/v9sdr, same timing as the HDR take). No colour grade, no denoise, no sharpening: the creator wants her lighting untouched (01/12).
// Retake removed (9.67-14.75, the sentence was said twice; the 2nd take kept). Natural wide framing with slow camera zooms in/out (max 1.12, source/camera-zoom-expr.txt).
// Requested effects: GLASS (real frosted glass: the video is blurred behind each panel in assets/source.mp4, see source/panels.json)
// used for the goal CHECKLIST (boxes ticked on each word) and a glass bar CHART (cost of a failed exam, ×2).
window.SPEC = {
  title: 'Lougha Online - objectif Allemagne',
  media: { mg: { src: 'assets/mg.mov', width: 1080, alpha: true } },
  cam: { crop: [0, 0, 1080, 1920], eyes: [540, 600], q: 1, wb: false },   // no automatic white balance: colours exactly as filmed
  cut: [],
  tighten: { gap: 99, lead: 5, tail: 5 },
  layout: { keys: [[0, 0]] },
  zoom: { keys: [[0, 1]] },
  actors: [],
  scenes: [{ type: 'overlay', media: 'mg', from: 0, to: 70, layer: 'over' }],
  music: { src: 'assets/music/fasttrack-bed.wav', offset: 0, breaks: [] },
  mix: { music: -27, duck: .5, ceil: -2.2 },
  grade: false,
  sfx: { swish: 0, accents: 0, extra: [[0.75, 'thud', 0.35], [4.35, 'tap', 0.06], [5.8, 'tap', 0.06], [7.2, 'tap', 0.06], [7.6, 'bell', 0.1], [10.52, 'thud', 0.35], [14.37, 'pop', 0.08], [16.79, 'pop', 0.08], [19.1, 'thud', 0.4], [23.8, 'pop', 0.06], [24.8, 'pop', 0.06], [26.31, 'bell', 0.1], [28.28, 'pop', 0.1], [32.18, 'pop', 0.08], [39.48, 'thud', 0.35], [43.18, 'pop', 0.1], [44.58, 'tap', 0.12]] },   // short times
  captions: { hide: [[0, 99]] },
};
