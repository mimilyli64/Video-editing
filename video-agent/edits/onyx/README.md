# ONYX Bar Lounge - montage « After Work » (style à part, ni Lougha ni KidStudio)

- Rushes : 11 vidéos iPhone 4K **HDR (HLG / BT.2020 / Dolby Vision 8.4)** + 3 photos (dossier Drive « Onyx »).
- **Couleurs et qualité intactes** : les images ne sont jamais converties ni étalonnées. `source/comp.py` décode en RGB 16 bits
  avec la matrice BT.2020 du fichier, compose, et ré-encode en HEVC 10 bits avec les mêmes balises HLG / BT.2020.
  Les graphismes (sRGB) sont placés au blanc de référence HLG (75 %, BT.2408). Vérifié : écart moyen 1,5 / 1023 (compression).
- DA ONYX : noir profond + or lumineux, serif type Trajan (Cinzel) + Cormorant Garamond italique, cercle doré, étincelle.
- Effets demandés : **serpentine** (une ligne d'or en S révèle le plan suivant, 2×), **split** (3 panneaux cocktails),
  **collage** (5 mini-vidéos en cadres or qui arrivent sur le temps).
- Musique : `assets/onyx-lounge.wav`, deep house / lounge composé pour la vidéo, 118 BPM ; toutes les coupes tombent sur la mesure.
- Infos de fin reprises de leur propre vidéo : 7 Rue Glesener · 1631 Gare, Luxembourg · +352 621 777 643 · @onyxbarlounge.lu ·
  privatisation gratuite.
- Rendu : `node short.mjs capture` de `source/gfx.html` (couche graphique alpha) puis `python3 -I source/comp.py .`

## v2 (voice-led) — after client feedback "keep her voice, the concept, more clips"
- Story = her own words: phone call outside (PT → FR captions) → walks in → under the ONYX sign announces Friday's *soirée latine*
  ("brésilienne ? non… latine !" with a gold strike-through) → cocktails split (serpentine) → lit wall glint → table: "Waouh… Bonne santé… Cheers"
  → service → collage (videos + the 3 iPhone photos, P3 → HLG) → "C'est très bon" → bar "Voilà ma belle ! Merci ma belle ! Parfait." → ring → end card.
- `source/comp2.py` (HDR, colours untouched), `source/gfx2.tpl.html` (gold inset frame, captions, titles), `source/music.py` (latin lounge, 112 BPM).
- Audio: real clip sound, voice segments levelled to ~-20 LUFS each, music ducked ~-11 dB under voices, master -14 LUFS / -1.5 dBTP.
