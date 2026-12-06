import { defineConfig } from 'vite';
import laravel from 'laravel-vite-plugin';
import { fontsource } from 'laravel-vite-plugin/fonts';
import tailwindcss from '@tailwindcss/vite';

// Les polices viennent des paquets npm @fontsource et sont copiées AU MOMENT DU BUILD puis servies depuis public/build
// (aucune requête vers un service externe en production, bon pour le RGPD).
export default defineConfig({
    plugins: [
        laravel({
            input: ['resources/css/app.css', 'resources/js/app.js'],
            refresh: true,
            fonts: [
                fontsource('Space Grotesk', { weights: [500, 600, 700] }),
                fontsource('Inter', { weights: [400, 500, 600, 700] }),
                fontsource('IBM Plex Sans Arabic', { weights: [400, 500, 700] }),
            ],
        }),
        tailwindcss(),
    ],
    server: { watch: { ignored: ['**/storage/framework/views/**'] } },
});
