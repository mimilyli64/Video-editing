<?php

namespace App\Livewire\Talent;

use Livewire\Attributes\Layout;
use Livewire\Component;

#[Layout('components.layouts.dashboard')]
class Applications extends Component
{
    public function withdraw(int $id): void
    {
        auth()->user()->talentProfile->applications()->where('status', 'received')->findOrFail($id)->delete();
        $this->dispatch('toast', type: 'success', text: __('Candidature retirée'));
    }

    public function render()
    {
        return view('livewire.talent.applications', [
            'applications' => auth()->user()->talentProfile->applications()->with(['casting.category', 'casting.company'])->latest()->get(),
        ])->title(__('Mes candidatures'));
    }
}
