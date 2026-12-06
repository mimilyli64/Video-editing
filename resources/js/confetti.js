/**
 * Confettis discrets aux couleurs de la marque (canvas, ~1 Ko, sans dépendance).
 */
export function confetti({ count = 90, duration = 2600 } = {}) {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const styles = getComputedStyle(document.documentElement);
    const colors = ['--u1', '--u2', '--u3'].map((v) => styles.getPropertyValue(v).trim() || '#EC4899').concat('#ffffff');
    const canvas = document.createElement('canvas');
    canvas.style.cssText = 'position:fixed;inset:0;pointer-events:none;z-index:10000';
    canvas.width = innerWidth * devicePixelRatio;
    canvas.height = innerHeight * devicePixelRatio;
    document.body.appendChild(canvas);
    const ctx = canvas.getContext('2d');
    ctx.scale(devicePixelRatio, devicePixelRatio);
    const parts = Array.from({ length: count }, () => ({
        x: innerWidth / 2 + (Math.random() - 0.5) * 200,
        y: innerHeight * 0.35,
        vx: (Math.random() - 0.5) * 12,
        vy: -Math.random() * 12 - 4,
        r: Math.random() * 360,
        vr: (Math.random() - 0.5) * 14,
        w: 6 + Math.random() * 6,
        h: 3 + Math.random() * 4,
        c: colors[Math.floor(Math.random() * colors.length)],
    }));
    const start = performance.now();
    const tick = (now) => {
        const t = now - start;
        ctx.clearRect(0, 0, innerWidth, innerHeight);
        parts.forEach((p) => {
            p.vy += 0.32; p.vx *= 0.99; p.x += p.vx; p.y += p.vy; p.r += p.vr;
            ctx.save();
            ctx.globalAlpha = Math.max(0, 1 - t / duration);
            ctx.translate(p.x, p.y);
            ctx.rotate((p.r * Math.PI) / 180);
            ctx.fillStyle = p.c;
            ctx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h);
            ctx.restore();
        });
        t < duration ? requestAnimationFrame(tick) : canvas.remove();
    };
    requestAnimationFrame(tick);
}
