<?php

namespace App\Http\Middleware;

use Closure;
use Illuminate\Http\Request;
use Symfony\Component\HttpFoundation\Response;

/**
 * ⚠️ RÈGLE N°1 — Accès aux talents réservé aux entreprises VALIDÉES (et au staff).
 *
 * Appliqué à toutes les routes qui exposent un profil, une vidéo, une miniature nette,
 * une demande de contact ou une réservation. Les talents passent aussi (pour leur propre contenu,
 * la vérification fine est faite par les policies / VideoStorage::canWatch()).
 */
class EnsureCompanyIsApproved
{
    public function handle(Request $request, Closure $next, string $allowTalents = 'no'): Response
    {
        $user = $request->user();

        if (! $user) {
            return $this->deny($request, route('login'));
        }

        if ($user->isSuspended()) {
            abort(403, __('Compte suspendu.'));
        }

        if ($user->isStaff() || $user->isApprovedCompany() || ($allowTalents === 'talents' && $user->isTalent())) {
            return $next($request);
        }

        if ($user->isCompany()) {
            // Entreprise en attente : jamais d'écran vide, on la renvoie vers l'espace d'attente actif.
            return $this->deny($request, route('company.home'));
        }

        abort(403);
    }

    protected function deny(Request $request, string $redirect): Response
    {
        if ($request->expectsJson() || $request->header('X-Livewire')) {
            abort(403);
        }

        return redirect()->guest($redirect);
    }
}
