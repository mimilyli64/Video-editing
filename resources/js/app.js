/**
 * Talent X — JavaScript principal.
 * Livewire 4 embarque Alpine.js : on l'importe depuis Livewire pour enregistrer
 * nos composants, puis on démarre Livewire. Aucun framework lourd.
 */
import { Livewire, Alpine } from '../../vendor/livewire/livewire/dist/livewire.esm';
import { registerEffects } from './effects';
import { registerPlayer } from './player';
import { registerUploader } from './uploader';
import { confetti } from './confetti';

window.confetti = confetti;

registerEffects(Alpine);
registerPlayer(Alpine);
registerUploader(Alpine);

// Thème clair / sombre mémorisé
Alpine.store('theme', {
    light: localStorage.getItem('theme') === 'light',
    toggle() {
        this.light = !this.light;
        localStorage.setItem('theme', this.light ? 'light' : 'dark');
        document.documentElement.classList.toggle('light', this.light);
    },
});

// Couleurs d'Univers : toute l'interface change de teinte en transition fluide.
Alpine.store('universe', {
    current: null,
    set(colors, slug = null) {
        const root = document.documentElement;
        if (!colors) {
            ['--u1', '--u2', '--u3'].forEach((v) => root.style.removeProperty(v));
            this.current = null;
            return;
        }
        root.style.setProperty('--u1', colors[0]);
        root.style.setProperty('--u2', colors[1]);
        root.style.setProperty('--u3', colors[2]);
        this.current = slug;
    },
});

// Moments de célébration déclenchés par Livewire : $this->dispatch('celebrate')
document.addEventListener('celebrate', () => confetti());

Livewire.start();
