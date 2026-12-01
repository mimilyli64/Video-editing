// Lougha Online - Super Fast Track (v2 take). Darija voice, French captions only where understood. SDR take, colours untouched
// (no grade, no white balance). Natural wide framing + slow camera zooms (max 1.10, source/camera-zoom-expr.txt). The sit-down
// at the start is kept as the visual hook. Glass checklist (programme) + glass chart (A1 A2 -> B1 B2 en Allemagne), real frosted glass
// baked into assets/source.mp4 (source/panels.json). Final assembly done with ffmpeg (source + mg.mov + mix.wav) to keep colours exact.
window.SPEC = {
  title: 'Lougha Online - Super Fast Track v2',
  media: { mg: { src: 'assets/mg.mov', width: 1080, alpha: true } },
  cam: { crop: [0, 0, 1080, 1920], eyes: [540, 700], q: 1, wb: false },
  cut: [],
  tighten: { gap: 99, lead: 5, tail: 5 },
  layout: { keys: [[0, 0]] },
  zoom: { keys: [[0, 1]] },
  actors: [],
  scenes: [{ type: 'overlay', media: 'mg', from: 0, to: 70, layer: 'over' }],
  music: { src: 'assets/music/fasttrack-bed.wav', offset: 0, breaks: [] },
  mix: { music: -27, duck: .5, ceil: -2.2 },
  grade: false,
  sfx: { swish: 0, accents: 0, extra: [[1.4, 'thud', 0.35], [6.5, 'pop', 0.08], [8.6, 'thud', 0.4], [9.75, 'pop', 0.08], [13.65, 'tap', 0.06], [18.42, 'thud', 0.4], [22.22, 'pop', 0.06], [22.82, 'pop', 0.06], [23.42, 'pop', 0.08], [25.31, 'tap', 0.06], [27.61, 'tap', 0.06], [30.23, 'tap', 0.06], [33.63, 'tap', 0.06], [35.5, 'pop', 0.08], [37.1, 'bell', 0.1], [40.17, 'pop', 0.06], [40.57, 'pop', 0.06], [43.77, 'pop', 0.06], [44.27, 'pop', 0.08], [45.37, 'bell', 0.1], [47.24, 'pop', 0.1], [51.14, 'tap', 0.12]] },   // short times
  captions: { hide: [[0, 99]] },
};
