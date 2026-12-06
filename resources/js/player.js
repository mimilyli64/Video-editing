/**
 * Lecteur vidéo protégé.
 * - aucune URL de fichier dans le HTML : l'URL signée (valable quelques minutes)
 *   est demandée au serveur au moment de la lecture, uniquement si la session est valide ;
 * - pas de bouton de téléchargement, pas de clic droit, pas de Picture-in-Picture ;
 * - la vue est comptabilisée après 3 secondes de lecture.
 */
const csrf = () => document.querySelector('meta[name="csrf-token"]')?.content;

export function registerPlayer(Alpine) {
    Alpine.data('protectedPlayer', ({ src = null, autoplay = false, muted = true, loop = false } = {}) => ({
        loading: false,
        error: false,
        playing: false,
        counted: false,
        init() {
            const v = this.$refs.video;
            v.setAttribute('controlsList', 'nodownload noplaybackrate noremoteplayback');
            v.disablePictureInPicture = true;
            v.muted = muted;
            v.loop = loop;
            v.addEventListener('contextmenu', (e) => e.preventDefault());
            this.$el.addEventListener('contextmenu', (e) => e.preventDefault());
            v.addEventListener('play', () => { this.playing = true; });
            v.addEventListener('pause', () => { this.playing = false; });
            v.addEventListener('timeupdate', () => {
                if (!this.counted && v.currentTime > 3) { this.counted = true; this.view(); }
            });
            if (autoplay) {
                const io = new IntersectionObserver((e) => {
                    if (e[0].isIntersecting) this.play(true); else v.pause();
                }, { threshold: 0.65 });
                io.observe(this.$el);
            }
        },
        async load() {
            if (this.$refs.video.dataset.loaded) return true;
            if (!src) return false;
            this.loading = true;
            try {
                const res = await fetch(src, { headers: { Accept: 'application/json', 'X-Requested-With': 'XMLHttpRequest' }, credentials: 'same-origin' });
                if (!res.ok) throw new Error(res.status);
                const data = await res.json();
                this.viewUrl = data.view;
                this.$refs.video.src = data.url;
                this.$refs.video.dataset.loaded = '1';
                return true;
            } catch (e) {
                this.error = true;
                return false;
            } finally {
                this.loading = false;
            }
        },
        async play(silent = false) {
            if (!(await this.load())) return;
            this.$refs.video.play().catch(() => { if (!silent) this.$refs.video.controls = true; });
        },
        toggle() { this.playing ? this.$refs.video.pause() : this.play(); },
        toggleSound() { this.$refs.video.muted = !this.$refs.video.muted; },
        view() {
            if (!this.viewUrl) return;
            fetch(this.viewUrl, { method: 'POST', headers: { 'X-CSRF-TOKEN': csrf(), Accept: 'application/json' }, credentials: 'same-origin' }).catch(() => {});
        },
    }));
}
