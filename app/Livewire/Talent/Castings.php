<?php

namespace App\Livewire\Talent;

use App\Models\Casting;
use App\Services\MatchingService;
use Livewire\Attributes\Layout;
use Livewire\Attributes\Url;
use Livewire\Component;

/** Castings ouverts, triés par compatibilité avec le profil du talent. */
#[Layout('components.layouts.dashboard')]
class Castings extends Component
{
    #[Url] public string $scope = 'match'; // match | all

    public function render(MatchingService $matching)
    {
        $profile = auth()->user()->talentProfile;
        $applied = $profile->applications()->pluck('casting_id')->all();
        $rows = $matching->castingsFor($profile, 100);
        if ($this->scope === 'match') {
            $rows = $rows->filter(fn ($r) => $r['score'] >= 50)->values();
        }
        $rows->each(fn ($r) => $r['casting']->loadMissing(['category', 'niche', 'company']));

        return view('livewire.talent.castings', [
            'rows' => $rows,
            'applied' => $applied,
            'published' => $profile->status === 'published',
        ])->title(__('Castings'));
    }
}
