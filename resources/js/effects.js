/**
 * Effets visuels « waouh » — tous désactivés si prefers-reduced-motion.
 */
const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const finePointer = () => window.matchMedia('(hover: hover) and (pointer: fine)').matches;
const lowPower = () => (navigator.hardwareConcurrency || 4) <= 4 || (navigator.deviceMemory || 4) <= 2;

export function registerEffects(Alpine) {
    // x-reveal : apparition au scroll (fade + slide)
    Alpine.directive('reveal', (el, { expression }, { cleanup }) => {
        el.classList.add('fade-up');
        if (expression) el.style.transitionDelay = `${parseInt(expression, 10)}ms`;
        if (reduced()) { el.classList.add('is-visible'); return; }
        const io = new IntersectionObserver((entries) => {
            entries.forEach((e) => { if (e.isIntersecting) { el.classList.add('is-visible'); io.disconnect(); } });
        }, { threshold: 0.12 });
        io.observe(el);
        cleanup(() => io.disconnect());
    });

    // x-split : titre dont les mots apparaissent avec un effet de masque
    Alpine.directive('split', (el) => {
        const words = el.textContent.trim().split(/\s+/);
        const keepClasses = el.dataset.gradientWords ? el.dataset.gradientWords.split(',').map(Number) : [];
        el.innerHTML = words.map((w, i) =>
            `<span class="reveal-mask"><span class="${keepClasses.includes(i) ? 'text-gradient' : ''}" style="transition-delay:${i * 70}ms">${w}</span></span>`
        ).join(' ');
        requestAnimationFrame(() => setTimeout(() => el.classList.add('is-revealed'), 60));
    });

    // Carte qui s'incline en 3D avec reflet lumineux
    Alpine.data('tilt', (max = 8) => ({
        init() {
            if (reduced() || !finePointer()) return;
            this.$el.classList.add('tilt');
            this.$el.addEventListener('pointermove', (e) => {
                const r = this.$el.getBoundingClientRect();
                const x = (e.clientX - r.left) / r.width;
                const y = (e.clientY - r.top) / r.height;
                this.$el.style.setProperty('--ry', `${(x - 0.5) * max * 2}deg`);
                this.$el.style.setProperty('--rx', `${(0.5 - y) * max * 2}deg`);
                this.$el.style.setProperty('--gx', `${x * 100}%`);
                this.$el.style.setProperty('--gy', `${y * 100}%`);
            });
            this.$el.addEventListener('pointerleave', () => {
                this.$el.style.setProperty('--rx', '0deg');
                this.$el.style.setProperty('--ry', '0deg');
            });
        },
    }));

    // Compteur animé
    Alpine.data('counter', (target = 0, duration = 1600) => ({
        value: 0,
        init() {
            if (reduced()) { this.value = target; return; }
            const io = new IntersectionObserver((entries) => {
                if (!entries[0].isIntersecting) return;
                io.disconnect();
                const start = performance.now();
                const step = (now) => {
                    const p = Math.min((now - start) / duration, 1);
                    this.value = Math.round(target * (1 - Math.pow(1 - p, 4)));
                    if (p < 1) requestAnimationFrame(step);
                };
                requestAnimationFrame(step);
            });
            io.observe(this.$el);
        },
        get display() { return this.value.toLocaleString(document.documentElement.lang || 'fr'); },
    }));

    // Anneau de score qui se remplit
    Alpine.data('ring', (score = 0) => ({
        init() {
            const set = () => this.$el.style.setProperty('--p', score);
            if (reduced()) return set();
            const io = new IntersectionObserver((e) => { if (e[0].isIntersecting) { setTimeout(set, 150); io.disconnect(); } });
            io.observe(this.$el);
        },
    }));

    // Curseur personnalisé (ordinateur uniquement)
    Alpine.data('cursor', () => ({
        init() {
            if (reduced() || !finePointer()) { this.$el.remove(); return; }
            let x = -100, y = -100, cx = x, cy = y;
            window.addEventListener('pointermove', (e) => { x = e.clientX; y = e.clientY; this.$el.classList.add('is-active'); }, { passive: true });
            const loop = () => {
                cx += (x - cx) * 0.22; cy += (y - cy) * 0.22;
                this.$el.style.setProperty('--cx', `${cx}px`);
                this.$el.style.setProperty('--cy', `${cy}px`);
                requestAnimationFrame(loop);
            };
            loop();
            document.addEventListener('pointerover', (e) => {
                const video = e.target.closest('[data-cursor="video"]');
                const link = e.target.closest('a, button, [role="button"]');
                this.$el.classList.toggle('is-video', !!video);
                this.$el.classList.toggle('is-link', !video && !!link);
                this.$el.dataset.label = video?.dataset.cursorLabel || '▶ Voir';
            });
        },
    }));

    // Aperçu vidéo : lecture au survol (desktop) ou quand visible (mobile)
    Alpine.data('preview', () => ({
        init() {
            const v = this.$el.querySelector('video');
            if (!v || reduced()) return;
            if (finePointer()) {
                this.$el.addEventListener('mouseenter', () => { v.play().catch(() => {}); });
                this.$el.addEventListener('mouseleave', () => { v.pause(); });
            } else {
                const io = new IntersectionObserver((e) => { e[0].isIntersecting ? v.play().catch(() => {}) : v.pause(); }, { threshold: 0.6 });
                io.observe(this.$el);
            }
        },
    }));

    // Mur vivant du hero : parallaxe 3D souris + inclinaison du téléphone, dépliage au scroll (GSAP chargé à la demande)
    Alpine.data('liveWall', () => ({
        lite: false,
        init() {
            this.lite = reduced() || lowPower();
            const wall = this.$refs.wall;
            if (!wall || reduced()) return;
            let tx = 0, ty = 0, cx = 0, cy = 0;
            const onMove = (nx, ny) => { tx = nx; ty = ny; };
            window.addEventListener('pointermove', (e) => onMove(e.clientX / innerWidth - 0.5, e.clientY / innerHeight - 0.5), { passive: true });
            // Inclinaison du téléphone (alternative : aucune, le mur dérive seul)
            window.addEventListener('deviceorientation', (e) => {
                if (e.gamma == null) return;
                onMove(Math.max(-1, Math.min(1, e.gamma / 30)) / 2, Math.max(-1, Math.min(1, (e.beta - 40) / 30)) / 2);
            }, { passive: true });
            const loop = () => {
                cx += (tx - cx) * 0.06; cy += (ty - cy) * 0.06;
                wall.style.transform = `rotateX(${18 - cy * 10}deg) rotateY(${cx * 14}deg) rotateZ(-8deg)`;
                requestAnimationFrame(loop);
            };
            loop();
            if (!this.lite) {
                import('gsap').then(async ({ gsap }) => {
                    const { ScrollTrigger } = await import('gsap/ScrollTrigger');
                    gsap.registerPlugin(ScrollTrigger);
                    gsap.to(this.$refs.unfold, {
                        scrollTrigger: { trigger: this.$el, start: 'top top', end: 'bottom top', scrub: 0.6 },
                        scale: 1.25, opacity: 0.15, ease: 'none',
                    });
                });
            }
        },
    }));

    // Carrousel 3D des Univers (glisser au doigt ou à la souris)
    Alpine.data('universeCarousel', (count = 1) => ({
        index: 0,
        startX: null,
        get angle() { return 360 / Math.max(count, 1); },
        go(i) { this.index = (i + count) % count; this.$dispatch('universe-focus', { index: this.index }); },
        next() { this.go(this.index + 1); },
        prev() { this.go(this.index - 1); },
        down(e) { this.startX = e.clientX ?? e.touches?.[0]?.clientX; },
        up(e) {
            if (this.startX == null) return;
            const x = e.clientX ?? e.changedTouches?.[0]?.clientX;
            const dx = x - this.startX;
            if (Math.abs(dx) > 40) dx < 0 ? this.next() : this.prev();
            this.startX = null;
        },
        cardStyle(i) {
            const offset = ((i - this.index + count + Math.floor(count / 2)) % count) - Math.floor(count / 2);
            const abs = Math.abs(offset);
            return `transform: translateX(${offset * 62}%) translateZ(${-abs * 180}px) rotateY(${-offset * 28}deg); z-index:${50 - abs}; opacity:${abs > 2 ? 0 : 1 - abs * 0.25};`;
        },
    }));
}
