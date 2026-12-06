<?php

namespace App\Models\Concerns;

/**
 * Traductions simples stockées en JSON : {"fr": "...", "en": "...", "ar": "..."}.
 * Déclarer `protected array $translatable = ['name'];` dans le modèle,
 * puis utiliser $model->t('name') pour obtenir la valeur dans la langue courante.
 */
trait HasTranslations
{
    public function initializeHasTranslations(): void
    {
        $this->mergeCasts(array_fill_keys($this->translatable ?? [], 'array'));
    }

    public function t(string $field, ?string $locale = null): string
    {
        $value = $this->getAttribute($field);
        if (! is_array($value)) {
            return (string) $value;
        }
        $locale ??= app()->getLocale();

        return (string) ($value[$locale] ?? $value[config('app.fallback_locale')] ?? $value['fr'] ?? reset($value) ?: '');
    }
}
