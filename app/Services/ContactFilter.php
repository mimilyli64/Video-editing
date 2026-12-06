<?php

namespace App\Services;

use App\Models\ContactAlert;
use Illuminate\Database\Eloquent\Model;

/**
 * Filtre anti-coordonnées (Règle n°1).
 * Détecte et masque : e-mails, numéros de téléphone, @pseudos, liens et noms de domaines,
 * réseaux sociaux et messageries (instagram, tiktok, wa.me, t.me, snapchat…),
 * y compris les tentatives d'obfuscation courantes (« arobase », « point com », chiffres espacés).
 */
class ContactFilter
{
    public const MASK = '[🔒 masqué]';

    /** @return array{text: string, detected: array<string, array<int,string>>, flagged: bool} */
    public function scan(?string $text): array
    {
        $text = (string) $text;
        $detected = [];

        $patterns = [
            // E-mails, y compris « nom (at) gmail (dot) com »
            'email' => '/[A-Z0-9._%+\-]+\s*(?:@|\(at\)|\[at\]|\s(?:at|arobase)\s)\s*[A-Z0-9.\-]+\s*(?:\.|\(dot\)|\[dot\]|\s(?:dot|point)\s)\s*[A-Z]{2,}/iu',
            // Liens et domaines (http, www, domaine.tld)
            'link' => '/\b(?:https?:\/\/|www\.)\S+|\b[a-z0-9\-]{2,}\s?(?:\.|\(dot\)|\s(?:point|dot)\s)\s?(?:com|fr|net|org|io|me|co|dz|ma|tn|be|ch|ca|link|bio|ly|gg|tv|app|shop|store|site|online|info)\b(?:\/\S*)?/iu',
            // Réseaux et messageries mentionnés explicitement avec un identifiant
            'social' => '/\b(?:insta(?:gram)?|ig|tik\s?tok|tt|snap(?:chat)?|sc|whats?\s?app|wa\.me|watsap|telegram|t\.me|signal|messenger|facebook|fb|linkedin|youtube|yt|twitter|x\.com|discord|threads|onlyfans)\b\s*[:\-=>@\/]*\s*[@A-Z0-9._\-]{3,}/iu',
            // @pseudo
            'handle' => '/(?<![A-Z0-9._%+\-])@[A-Z0-9._]{3,30}/iu',
            // Téléphones : 8 chiffres ou plus, éventuellement séparés (espaces, points, tirets), préfixe + ou 00
            'phone' => '/(?:\+|00)?\d(?:[\s.\-\/()]*\d){7,14}/u',
            // Chiffres écrits en toutes lettres (ex. « zéro six douze… ») : 6 nombres d'affilée
            'phone_words' => '/\b(?:(?:z[ée]ro|un|deux|trois|quatre|cinq|six|sept|huit|neuf|dix|onze|douze|treize|quatorze|quinze|seize|vingt|trente|quarante|cinquante|soixante)[\s\-]+){6,}/iu',
        ];

        foreach ($patterns as $type => $regex) {
            $text = preg_replace_callback($regex, function ($m) use ($type, &$detected) {
                // Un prix ou une année isolés ne sont pas des téléphones
                if ($type === 'phone' && strlen(preg_replace('/\D/', '', $m[0])) < 8) {
                    return $m[0];
                }
                $detected[$type][] = trim($m[0]);

                return self::MASK;
            }, $text) ?? $text;
        }

        return ['text' => $text, 'detected' => $detected, 'flagged' => ! empty($detected)];
    }

    /** Masque seulement (sans alerte). */
    public function clean(?string $text): string
    {
        return $this->scan($text)['text'];
    }

    /**
     * Masque et, si quelque chose est détecté, crée une alerte de contournement pour l'admin.
     */
    public function filterAndReport(?string $text, ?int $userId, ?Model $source = null, ?string $field = null): array
    {
        $result = $this->scan($text);
        if ($result['flagged']) {
            ContactAlert::create([
                'user_id' => $userId,
                'source_type' => $source?->getMorphClass(),
                'source_id' => $source?->getKey(),
                'field' => $field,
                'excerpt' => mb_substr((string) $text, 0, 1000),
                'detected' => $result['detected'],
                'status' => 'open',
            ]);
        }

        return $result;
    }
}
