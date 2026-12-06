<?php

namespace App\Livewire\Company;

use App\Http\Resources\TalentPublicResource;
use App\Livewire\Concerns\GuardsTalentAccess;
use App\Models\Casting;
use App\Models\CastingApplication;
use App\Models\TalentRequest;
use App\Notifications\StatusChanged;
use App\Support\AgencyNotifier;
use Livewire\Attributes\Layout;
use Livewire\Attributes\Url;
use Livewire\Component;

/**
 * Candidatures d'un casting : vue Kanban (Reçues → Présélectionnées → Retenues → Refusées) ou liste.
 * Les talents restent anonymes (TalentPublicResource) ; « Retenue » crée une demande traitée par l'agence.
 */
#[Layout('components.layouts.dashboard')]
class CastingBoard extends Component
{
    use GuardsTalentAccess;

    public Casting $casting;
    #[Url] public string $view = 'kanban';

    public function mount(Casting $casting): void
    {
        abort_unless($casting->company_id === auth()->user()->company?->id, 404);
        $this->casting = $casting;
    }

    public function move(int $id, string $status, int $position = 0): void
    {
        abort_unless(in_array($status, CastingApplication::STATUSES, true), 422);
        $app = $this->casting->applications()->with('talentProfile.user')->findOrFail($id);
        $old = $app->status;
        $app->update(['status' => $status, 'position' => $position]);
        if ($old === $status) {
            return;
        }

        $talent = $app->talentProfile;
        $messages = [
            'shortlisted' => __('Bonne nouvelle : votre candidature au casting « :t » est présélectionnée !', ['t' => $this->casting->title]),
            'selected' => __('Félicitations : vous êtes retenu(e) pour le casting « :t ». L’agence vous contacte pour la suite.', ['t' => $this->casting->title]),
            'rejected' => __('Votre candidature au casting « :t » n’a pas été retenue cette fois. D’autres castings vous attendent !', ['t' => $this->casting->title]),
        ];
        if (isset($messages[$status]) && $talent?->user) {
            notify_safely($talent->user, new StatusChanged(__('Mise à jour de votre candidature'), [$messages[$status]], __('Voir mes candidatures'), route('talent.applications'), $status !== 'rejected'));
        }

        if ($status === 'selected') {
            $company = auth()->user()->company;
            $req = TalentRequest::firstOrCreate(
                ['company_id' => $company->id, 'talent_profile_id' => $talent->id, 'type' => 'talent', 'status' => 'new'],
                ['message' => __('Talent retenu via le casting « :t ».', ['t' => $this->casting->title]), 'budget' => $this->casting->budget_max],
            );
            AgencyNotifier::notify(new StatusChanged(
                __('Talent retenu sur un casting : :c', ['c' => $company->name]),
                [__(':c a retenu :t pour « :casting ».', ['c' => $company->name, 't' => $talent->publicName(), 'casting' => $this->casting->title])],
                __('Ouvrir la demande'), route('admin.requests.show', $req),
            ));
            $this->dispatch('toast', type: 'success', text: __('Talent retenu ! L’agence prend le relais pour le devis et la mission.'));
        }
    }

    public function render()
    {
        $apps = $this->casting->applications()
            ->with(['talentProfile' => fn ($q) => $q->with(TalentPublicResource::cardRelations()), 'video'])
            ->get();

        $cards = $apps->filter(fn ($a) => $a->talentProfile)->map(fn (CastingApplication $a) => [
            'id' => $a->id,
            'status' => $a->status,
            'message' => $a->message,
            'date' => $a->created_at,
            'video' => $a->video && $a->video->status === 'approved' ? $a->video : null,
            'video_pending' => $a->video && $a->video->status !== 'approved',
            't' => (new TalentPublicResource($a->talentProfile))->resolve(),
        ])->groupBy('status');

        return view('livewire.company.casting-board', [
            'columns' => collect(CastingApplication::STATUSES)->mapWithKeys(fn ($s) => [$s => $cards->get($s, collect())->values()]),
            'total' => $apps->count(),
        ])->title($this->casting->title);
    }
}
