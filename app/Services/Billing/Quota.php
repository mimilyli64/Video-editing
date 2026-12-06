<?php

namespace App\Services\Billing;

use App\Models\Company;
use App\Models\Plan;
use App\Models\TalentRequest;
use App\Support\Settings;

/**
 * Quotas liés aux abonnements entreprises (Découverte / Pro / Premium).
 * Si les abonnements sont désactivés par l'admin, tout est illimité.
 */
class Quota
{
    public function plan(Company $company): ?Plan
    {
        if (! Settings::enabled('subscriptions')) {
            return null;
        }

        return $company->user->activeSubscription?->plan
            ?? Plan::where('audience', 'company')->where('price', 0)->where('is_active', true)->orderBy('sort')->first();
    }

    public function limit(Company $company, string $key): ?int
    {
        $plan = $this->plan($company);
        if (! $plan) {
            return null; // illimité
        }
        $v = $plan->quota($key);

        return $v === null || $v === -1 ? null : (int) $v;
    }

    public function allows(Company $company, string $feature): bool
    {
        $plan = $this->plan($company);

        return ! $plan || (bool) $plan->quota($feature, false);
    }

    public function requestsUsed(Company $company): int
    {
        return TalentRequest::where('company_id', $company->id)->whereIn('type', ['talent', 'squad', 'assisted'])
            ->where('created_at', '>=', now()->startOfMonth())->count();
    }

    public function requestsRemaining(Company $company): ?int
    {
        $limit = $this->limit($company, 'requests_per_month');

        return $limit === null ? null : max(0, $limit - $this->requestsUsed($company));
    }

    public function canRequest(Company $company): bool
    {
        $r = $this->requestsRemaining($company);

        return $r === null || $r > 0;
    }

    public function castingsRemaining(Company $company): ?int
    {
        $limit = $this->limit($company, 'castings_per_month');
        if ($limit === null) {
            return null;
        }

        return max(0, $limit - $company->castings()->where('created_at', '>=', now()->startOfMonth())->count());
    }
}
