<?php

/*
| Attributs filtrables par groupe de catégorie (voir categories.attribute_group).
| type : multi (choix multiples) | bool | select | text
| Les libellés sont en français et passent par __() à l'affichage.
*/

return [
    'ugc' => [
        'formats' => ['type' => 'multi', 'label' => 'Formats maîtrisés', 'options' => [
            'unboxing' => 'Unboxing', 'temoignage' => 'Témoignage', 'tutoriel' => 'Tutoriel', 'avant_apres' => 'Avant / après',
            'voix_off' => 'Voix off', 'hook' => 'Hook publicitaire', 'face_camera' => 'Face caméra', 'sans_visage' => 'Sans visage',
        ]],
        'raw_files' => ['type' => 'bool', 'label' => 'Peut livrer les fichiers bruts'],
    ],
    'live' => [
        'live_platforms' => ['type' => 'multi', 'label' => 'Plateformes maîtrisées', 'options' => [
            'tiktok_shop' => 'TikTok Shop', 'instagram_live' => 'Instagram Live', 'facebook_live' => 'Facebook Live', 'whatnot' => 'Whatnot', 'youtube_live' => 'YouTube Live',
        ]],
        'live_languages' => ['type' => 'multi', 'label' => 'Langues de live', 'options' => 'languages'],
        'sales_experience' => ['type' => 'select', 'label' => 'Expérience en vente (CA généré, facultatif)', 'options' => [
            '' => 'Non communiqué', 'lt1k' => 'Moins de 1 000 €', '1k-10k' => '1 000 – 10 000 €', '10k-50k' => '10 000 – 50 000 €', 'gt50k' => 'Plus de 50 000 €',
        ]],
        'equipment' => ['type' => 'multi', 'label' => 'Équipement', 'options' => [
            'ring_light' => 'Ring light', 'micro' => 'Micro', 'fibre' => 'Connexion fibre / 5G', 'trepied' => 'Trépied', 'fond' => 'Fond / décor',
        ]],
    ],
    'videaste' => [
        'equipment' => ['type' => 'multi', 'label' => 'Matériel', 'options' => [
            'camera' => 'Caméra / hybride', 'drone' => 'Drone', 'stabilisateur' => 'Stabilisateur / gimbal', 'eclairage' => 'Éclairage', 'micro' => 'Micro HF', 'smartphone' => 'Smartphone pro',
        ]],
        'shoot_types' => ['type' => 'multi', 'label' => 'Types de tournage', 'options' => [
            'pub' => 'Publicité', 'corporate' => 'Corporate', 'evenementiel' => 'Événementiel', 'immobilier' => 'Immobilier', 'mariage' => 'Mariage', 'clip' => 'Clip musical',
        ]],
    ],
    'monteur' => [
        'software' => ['type' => 'multi', 'label' => 'Logiciels', 'options' => [
            'premiere' => 'Premiere Pro', 'final_cut' => 'Final Cut', 'davinci' => 'DaVinci Resolve', 'capcut' => 'CapCut', 'after_effects' => 'After Effects',
        ]],
        'edit_formats' => ['type' => 'multi', 'label' => 'Formats', 'options' => [
            'vertical' => 'Vertical court (Reels, TikTok)', 'youtube' => 'YouTube long', 'pub' => 'Publicité', 'motion' => 'Motion design',
        ]],
        'delivery_days' => ['type' => 'select', 'label' => 'Délai de livraison moyen', 'options' => [
            '1' => '24 h', '2' => '48 h', '3' => '3 jours', '7' => '1 semaine', '14' => '2 semaines',
        ]],
    ],
    'scenariste' => [
        'writing_types' => ['type' => 'multi', 'label' => 'Types d’écriture', 'options' => [
            'spot_pub' => 'Spot publicitaire', 'script_ugc' => 'Script UGC', 'hooks' => 'Hooks TikTok', 'court' => 'Court-métrage', 'serie' => 'Série', 'long' => 'Long-métrage',
        ]],
        'writing_languages' => ['type' => 'multi', 'label' => 'Langues d’écriture', 'options' => 'languages'],
    ],
    'influenceur' => [
        'formats' => ['type' => 'multi', 'label' => 'Formats', 'options' => [
            'post' => 'Post', 'story' => 'Story', 'reel' => 'Reel / TikTok', 'live' => 'Live', 'youtube' => 'Vidéo YouTube', 'ugc' => 'UGC sans publication',
        ]],
    ],
    'polyvalent' => [],
];
