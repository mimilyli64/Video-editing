<?php

namespace App\Http\Middleware;

use Closure;
use Illuminate\Http\Request;
use Symfony\Component\HttpFoundation\Response;

/** role:talent | role:entreprise | role:staff (admin + modérateur) | role:admin */
class EnsureRole
{
    public function handle(Request $request, Closure $next, string ...$roles): Response
    {
        $user = $request->user();
        abort_unless($user, 403);
        abort_if($user->isSuspended() && ! $user->isStaff(), 403, __('Compte suspendu.'));

        $ok = collect($roles)->contains(fn ($r) => match ($r) {
            'staff' => $user->isStaff(),
            default => $user->role === $r,
        });
        abort_unless($ok, 403);

        return $next($request);
    }
}
