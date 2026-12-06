<?php

namespace App\Livewire\Company;

use Livewire\Attributes\Layout;
use Livewire\Component;

/** Suivi des demandes envoyées à l'agence (créateur, accompagnée, squad, offre, rappel). */
#[Layout('components.layouts.dashboard')]
class Requests extends Component
{
    public function cancel(int $id): void
    {
        $r = auth()->user()->company->requests()->where('status', 'new')->findOrFail($id);
        $r->update(['status' => 'cancelled']);
        $r->activities()->create(['user_id' => auth()->id(), 'type' => 'status', 'body' => __('Annulée par l’entreprise')]);
    }

    public function render()
    {
        $company = auth()->user()->company;
        $requests = $company->requests()->with(['talentProfile.primaryCategory', 'proposals.primaryCategory'])->paginate(15);

        return view('livewire.company.requests', [
            'requests' => $requests,
            'approved' => $company->isApproved(),
        ])->title(__('Mes demandes'));
    }
}
