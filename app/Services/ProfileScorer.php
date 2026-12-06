<?php

namespace App\Services;

use App\Models\TalentProfile;

/**
 * Calculs automatiques d'un profil talent :
 * - jauge de complétion (avec conseils pour atteindre 100 %) ;
 * - palier d'abonnés (Nano / Micro / Macro / Méga) ;
 * - prix « à partir de » ;
 * - score de fiabilité (taux de réponse, délai de réponse, missions terminées).
 */
class ProfileScorer
{
    /** @return array{score:int, tips: array<int,string>} */
    public function completion(TalentProfile $p): array
    {
        $p->loadMissing(['niches', 'languages', 'packs', 'videos', 'socialAccounts']);
        $checks = [
            [10, (bool) $p->primary_category_id, __('Choisissez votre catégorie principale')],
            [10, $p->niches->count() >= 1, __('Ajoutez au moins une niche')],
            [10, mb_strlen((string) $p->bio) >= 80, __('Écrivez une bio d’au moins 80 caractères')],
            [5, (bool) $p->city_id, __('Indiquez votre ville')],
            [5, $p->languages->count() >= 1, __('Ajoutez les langues que vous parlez')],
            [15, $p->videos->where('kind', 'showreel')->isNotEmpty(), __('Ajoutez votre showreel vertical de 30 secondes')],
            [15, $p->videos->where('kind', 'portfolio')->count() >= 3, __('Ajoutez au moins 3 vidéos à votre portfolio')],
            [15, $p->packs->count() >= 1, __('Créez au moins un pack avec un prix')],
            [5, $p->packs->count() >= 2, __('Proposez au moins 2 packs')],
            [5, ! empty($p->details), __('Renseignez vos compétences (formats, matériel, logiciels…)')],
            [5, $p->years_experience > 0, __('Indiquez vos années d’expérience')],
        ];
        if ($p->primaryCategory?->attribute_group === 'influenceur') {
            $checks[] = [10, $p->socialAccounts->isNotEmpty(), __('Ajoutez vos réseaux sociaux et vos statistiques')];
        }

        $total = array_sum(array_column($checks, 0));
        $got = array_sum(array_map(fn ($c) => $c[1] ? $c[0] : 0, $checks));
        $tips = array_values(array_map(fn ($c) => $c[2], array_filter($checks, fn ($c) => ! $c[1])));

        return ['score' => (int) round($got / $total * 100), 'tips' => $tips];
    }

    public function reliability(TalentProfile $p): int
    {
        $response = $p->response_rate;                        // 0-100
        $delay = $p->avg_response_minutes === null ? 70      // neutre
            : max(0, 100 - (int) ($p->avg_response_minutes / 30)); // -1 pt / 30 min
        $missions = min(100, $p->missions_completed * 20);   // 5 missions = 100

        return (int) round($response * 0.45 + $delay * 0.25 + $missions * 0.30);
    }

    /** Recalcule et enregistre tous les champs dérivés. */
    public function refresh(TalentProfile $p): TalentProfile
    {
        $p->loadMissing('socialAccounts', 'packs');
        $followers = (int) $p->socialAccounts->sum('followers');
        $p->total_followers = $followers;
        $p->follower_tier = TalentProfile::tierFor($followers);
        $p->min_price = $p->packs->min('price');
        $p->completion = $this->completion($p)['score'];
        $p->reliability = $this->reliability($p);
        $p->saveQuietly();

        return $p;
    }
}
