<?php

namespace App\Livewire\Talent;

use Carbon\CarbonImmutable;
use Livewire\Attributes\Layout;
use Livewire\Component;

/** Statut rapide + calendrier simple des jours indisponibles. */
#[Layout('components.layouts.dashboard')]
class Availability extends Component
{
    public string $status = 'available';
    public ?string $from = null;
    public string $month;

    public function mount(): void
    {
        $p = auth()->user()->talentProfile;
        $this->status = $p->availability;
        $this->from = $p->available_from?->toDateString();
        $this->month = now()->startOfMonth()->toDateString();
    }

    public function saveStatus(): void
    {
        $this->validate(['status' => 'required|in:available,busy,from', 'from' => 'nullable|required_if:status,from|date|after_or_equal:today']);
        auth()->user()->talentProfile->update(['availability' => $this->status, 'available_from' => $this->status === 'from' ? $this->from : null]);
        $this->dispatch('toast', type: 'success', text: __('Disponibilité mise à jour.'));
    }

    public function toggleDay(string $date): void
    {
        $d = CarbonImmutable::parse($date);
        if ($d->isBefore(today())) {
            return;
        }
        $p = auth()->user()->talentProfile;
        $existing = $p->unavailabilities()->whereDate('date', $d)->first();
        $existing ? $existing->delete() : $p->unavailabilities()->create(['date' => $d->toDateString()]);
    }

    public function shift(int $dir): void
    {
        $this->month = CarbonImmutable::parse($this->month)->addMonths($dir)->startOfMonth()->toDateString();
    }

    public function render()
    {
        $m = CarbonImmutable::parse($this->month);
        $blocked = auth()->user()->talentProfile->unavailabilities()
            ->whereBetween('date', [$m->startOfMonth(), $m->endOfMonth()])->pluck('date')->map->toDateString()->all();

        return view('livewire.talent.availability', [
            'm' => $m,
            'blocked' => $blocked,
            'offset' => ($m->startOfMonth()->dayOfWeekIso - 1),
        ])->title(__('Disponibilités'));
    }
}
