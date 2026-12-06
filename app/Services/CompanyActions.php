<?php

namespace App\Services;

use App\Models\Company;
use App\Models\FavoriteList;
use App\Models\Squad;
use App\Models\TalentProfile;
use App\Models\TalentRequest;
use App\Notifications\StatusChanged;
use App\Services\Billing\Quota;
use App\Support\AgencyNotifier;
use Illuminate\Validation\ValidationException;

/**
 * Actions d'une entreprise sur un talent — toujours VIA L'AGENCE :
 * favori, ajout à la squad, demande « Je veux ce créateur ».
 */
class CompanyActions
{
    public function __construct(protected Quota $quota) {}

    public function defaultList(Company $company): FavoriteList
    {
        return $company->favoriteLists()->firstOrCreate(['name' => __('Mes favoris')]);
    }

    public function isFavorite(Company $company, TalentProfile $talent): bool
    {
        return $talent->newQuery()->whereKey($talent->id)
            ->whereIn('id', fn ($q) => $q->select('talent_profile_id')->from('favorite_list_items')
                ->whereIn('favorite_list_id', $company->favoriteLists()->select('id')))->exists();
    }

    public function toggleFavorite(Company $company, TalentProfile $talent, ?int $listId = null): bool
    {
        $list = $listId ? $company->favoriteLists()->findOrFail($listId) : $this->defaultList($company);
        if ($list->talents()->whereKey($talent->id)->exists()) {
            $list->talents()->detach($talent->id);
            $talent->decrement('favorites_count');

            return false;
        }
        $list->talents()->attach($talent->id);
        $talent->increment('favorites_count');

        return true;
    }

    public function currentSquad(Company $company): Squad
    {
        return $company->squads()->where('status', 'draft')->latest()->first()
            ?? $company->squads()->create(['objective' => 'custom', 'status' => 'draft']);
    }

    public function addToSquad(Company $company, TalentProfile $talent): Squad
    {
        $squad = $this->currentSquad($company);
        $role = $talent->primaryCategory?->squad_role ?? 'ugc';
        $squad->members()->updateOrCreate(['talent_profile_id' => $talent->id], ['role' => $role, 'pack_id' => $talent->packs()->orderBy('price')->value('id')]);
        $squad->update(['estimated_total' => $squad->members()->with('pack')->get()->sum(fn ($m) => (float) $m->pack?->price)]);

        return $squad;
    }

    /** « Je veux ce créateur » : la demande part à l'agence, jamais au talent. */
    public function requestTalent(Company $company, TalentProfile $talent, ?string $message = null, ?int $packId = null): TalentRequest
    {
        if (! $this->quota->canRequest($company)) {
            throw ValidationException::withMessages(['request' => __('Vous avez atteint le nombre de demandes inclus dans votre abonnement ce mois-ci.')]);
        }
        $clean = app(ContactFilter::class)->filterAndReport($message, $company->user_id, $company, 'request_message')['text'];
        $pack = $packId ? $talent->packs()->find($packId) : null;

        $req = TalentRequest::create([
            'company_id' => $company->id,
            'type' => 'talent',
            'talent_profile_id' => $talent->id,
            'message' => trim(($pack ? __('Pack souhaité : :pack (:price)', ['pack' => $pack->title, 'price' => money($pack->price, $pack->currency)])."\n" : '').$clean),
            'budget' => $pack?->price,
            'status' => 'new',
        ]);
        AgencyNotifier::notify(new StatusChanged(
            __('Nouvelle demande de créateur : :company', ['company' => $company->name]),
            [__(':company souhaite travailler avec :talent.', ['company' => $company->name, 'talent' => $talent->publicName()])],
            __('Ouvrir la demande'), route('admin.requests.show', $req),
        ));
        \App\Models\AnalyticsEvent::record('talent_request', $company->user_id, ['type' => 'talent']);

        return $req;
    }
}
