<?php

namespace App\Livewire\Concerns;

/**
 * ⚠️ RÈGLE N°1 — À utiliser dans TOUT composant Livewire qui manipule des talents.
 * Vérifie l'accès au montage ET à chaque requête Livewire (actions, mises à jour),
 * car une requête Livewire ne repasse pas par les middlewares de la route d'origine.
 */
trait GuardsTalentAccess
{
    public function bootGuardsTalentAccess(): void
    {
        abort_unless(auth()->user()?->canViewTalents(), 403);
    }
}
