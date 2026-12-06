/**
 * Upload vidéo fractionné (chunked) depuis le téléphone :
 * - envoi par morceaux de 2 Mo (configurable) avec barre de progression ;
 * - reprise automatique en cas de coupure réseau (le serveur indique où reprendre) ;
 * - nouvelle tentative avec délai croissant.
 */
const csrf = () => document.querySelector('meta[name="csrf-token"]')?.content;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export function registerUploader(Alpine) {
    Alpine.data('chunkUploader', ({ initUrl, maxMb = 100, maxDuration = 180, chunkMb = 2, onDone = 'video-uploaded', kind = 'portfolio' } = {}) => ({
        thumbnail: null,
        file: null,
        progress: 0,
        status: 'idle', // idle | checking | uploading | paused | processing | done | error
        message: '',
        meta: { title: '', kind, niche_id: '', format: '', promo_consent: false },

        pick(e) {
            const f = e.target.files[0];
            if (!f) return;
            if (!/^video\/(mp4|quicktime|webm|x-m4v)$/.test(f.type) && !/\.(mp4|mov|webm|m4v)$/i.test(f.name)) {
                return this.fail('Format non accepté. Utilisez une vidéo MP4, MOV ou WEBM.');
            }
            if (f.size > maxMb * 1024 * 1024) return this.fail(`Vidéo trop lourde (max ${maxMb} Mo).`);
            this.file = f;
            this.status = 'checking';
            // Vérification de la durée côté navigateur (le serveur revérifie si FFmpeg est disponible)
            const probe = document.createElement('video');
            probe.preload = 'metadata';
            probe.muted = true;
            probe.playsInline = true;
            probe.onloadedmetadata = () => {
                this.duration = Math.round(probe.duration || 0);
                const limit = ['showreel', 'casting'].includes(this.meta.kind) ? 31 : maxDuration + 1;
                if (this.duration > limit) { URL.revokeObjectURL(probe.src); return this.fail(`Vidéo trop longue (max ${limit > 60 ? Math.round(maxDuration / 60 * 10) / 10 + ' min' : '30 s'}).`); }
                this.status = 'idle';
                this.message = '';
                // Capture d'une image pour la miniature (le serveur la floute ensuite côté serveur)
                probe.currentTime = Math.min(1, (probe.duration || 2) / 2);
            };
            probe.onseeked = () => {
                try {
                    const c = document.createElement('canvas');
                    const ratio = 540 / (probe.videoWidth || 540);
                    c.width = 540; c.height = Math.round((probe.videoHeight || 960) * ratio);
                    c.getContext('2d').drawImage(probe, 0, 0, c.width, c.height);
                    this.thumbnail = c.toDataURL('image/jpeg', 0.8);
                } catch (_) {}
                URL.revokeObjectURL(probe.src);
            };
            probe.onerror = () => { this.status = 'idle'; };
            probe.src = URL.createObjectURL(f);
        },

        reset() { this.file = null; this.progress = 0; this.status = 'idle'; this.thumbnail = null; if (this.$refs.input) this.$refs.input.value = ''; },

        fail(msg) { this.status = 'error'; this.message = msg; this.file = null; },

        async start() {
            if (!this.file) return;
            this.status = 'uploading';
            this.message = '';
            try {
                const key = `upload:${this.file.name}:${this.file.size}`;
                let session = JSON.parse(localStorage.getItem(key) || 'null');
                if (!session) {
                    const res = await this.post(initUrl, { name: this.file.name, size: this.file.size, duration: this.duration || null, ...this.meta });
                    session = await res.json();
                    if (!res.ok) throw new Error(session.message || 'init');
                    localStorage.setItem(key, JSON.stringify(session));
                }
                // Où reprendre ?
                let offset = 0;
                const st = await fetch(session.status_url, { headers: { Accept: 'application/json' }, credentials: 'same-origin' });
                if (st.ok) offset = (await st.json()).received || 0;
                else { localStorage.removeItem(key); return this.start(); }

                const size = chunkMb * 1024 * 1024;
                while (offset < this.file.size) {
                    const blob = this.file.slice(offset, offset + size);
                    let tries = 0;
                    while (true) {
                        try {
                            const r = await this.sendChunk(session.chunk_url, blob, offset);
                            offset = r.received;
                            break;
                        } catch (e) {
                            if (e.fatal || ++tries > 8) throw e;
                            this.status = 'paused';
                            this.message = 'Connexion interrompue, reprise automatique…';
                            await sleep(Math.min(1500 * tries, 10000));
                            this.status = 'uploading';
                            this.message = '';
                        }
                    }
                    this.progress = Math.round((offset / this.file.size) * 100);
                }
                this.status = 'processing';
                const done = await this.post(session.complete_url, { thumbnail: this.thumbnail });
                const body = await done.json();
                if (!done.ok) throw Object.assign(new Error(body.message || 'complete'), { fatal: true });
                localStorage.removeItem(key);
                this.status = 'done';
                this.message = body.message || 'Vidéo envoyée ! Elle sera visible après validation par l’agence.';
                this.$dispatch(onDone, body);
                if (window.Livewire) window.Livewire.dispatch(onDone);
                setTimeout(() => { if (this.status === 'done') this.reset(); }, 4000);
            } catch (e) {
                this.status = 'error';
                this.message = e.message && e.message.length > 6 ? e.message : 'L’envoi a échoué. Réessayez : il reprendra là où il s’est arrêté.';
            }
        },

        post(url, data) {
            return fetch(url, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', Accept: 'application/json', 'X-CSRF-TOKEN': csrf() },
                credentials: 'same-origin',
                body: JSON.stringify(data),
            });
        },

        sendChunk(url, blob, offset) {
            return new Promise((resolve, reject) => {
                const xhr = new XMLHttpRequest();
                xhr.open('POST', url);
                xhr.setRequestHeader('X-CSRF-TOKEN', csrf());
                xhr.setRequestHeader('Accept', 'application/json');
                xhr.setRequestHeader('X-Chunk-Offset', String(offset));
                xhr.setRequestHeader('Content-Type', 'application/octet-stream');
                xhr.upload.onprogress = (e) => {
                    if (e.lengthComputable) this.progress = Math.round(((offset + e.loaded) / this.file.size) * 100);
                };
                xhr.onload = () => {
                    let body = {};
                    try { body = JSON.parse(xhr.responseText); } catch (_) {}
                    if (xhr.status >= 200 && xhr.status < 300) resolve(body);
                    else if (xhr.status === 409 && body.received != null) resolve(body); // décalage : reprendre au bon endroit
                    else reject(Object.assign(new Error(body.message || 'chunk'), { fatal: xhr.status >= 400 && xhr.status < 500 && xhr.status !== 408 && xhr.status !== 429 }));
                };
                xhr.onerror = () => reject(new Error('network'));
                xhr.send(blob);
            });
        },
    }));
}
