<?php

namespace App\Livewire\Talent;

use App\Models\Casting;
use App\Models\Video;
use App\Notifications\StatusChanged;
use App\Services\ContactFilter;
use App\Services\MatchingService;
use App\Support\AgencyNotifier;
use Livewire\Attributes\Layout;
use Livewire\Attributes\On;
use Livewire\Component;

/** Détail d'un casting + candidature (message + vidéo de 30 s : upload léger ou vidéo existante). */
#[Layout('components.layouts.dashboard')]
class CastingShow extends Component
{
    public Casting $casting;
    public string $message = '';
    public string $video_uuid = '';

    public function mount(Casting $casting): void
    {
        abort_unless(in_array($casting->status, ['open', 'closed'], true), 404);
        $this->casting = $casting;
    }

    #[On('casting-video-uploaded')]
    public function videoUploaded(?string $uuid = null): void
    {
        if ($uuid) {
            $this->video_uuid = $uuid;
        }
    }

    public function apply(): void
    {
        $profile = auth()->user()->talentProfile;
        abort_unless($profile->status === 'published', 403);
        if (! $this->casting->newQuery()->open()->whereKey($this->casting->id)->exists()) {
            $this->addError('message', __('Ce casting est clos.'));

            return;
        }
        if ($profile->applications()->where('casting_id', $this->casting->id)->exists()) {
            $this->addError('message', __('Vous avez déjà postulé à ce casting.'));

            return;
        }
        $this->validate([
            'message' => ['required', 'string', 'min:20', 'max:1500'],
            'video_uuid' => ['nullable', 'string'],
        ], [], ['message' => __('message')]);

        $video = $this->video_uuid ? $profile->videos()->where('uuid', $this->video_uuid)->where('status', '!=', Video::STATUS_REJECTED)->first() : null;
        $clean = app(ContactFilter::class)->filterAndReport($this->message, auth()->id(), $profile, 'application_message')['text'];

        $this->casting->applications()->create([
            'talent_profile_id' => $profile->id,
            'message' => $clean,
            'video_id' => $video?->id,
            'status' => 'received',
            'position' => (int) $this->casting->applications()->max('position') + 1,
        ]);

        $notif = new StatusChanged(
            __('Nouvelle candidature : :t', ['t' => $this->casting->title]),
            [__(':talent a postulé à votre casting.', ['talent' => $profile->publicName()])],
            __('Voir les candidatures'), $this->casting->company ? route('company.castings.board', $this->casting) : null, false,
        );
        if ($this->casting->company?->user) {
            notify_safely($this->casting->company->user, $notif);
        } else {
            AgencyNotifier::notify($notif);
        }

        $this->reset('message', 'video_uuid');
        $this->dispatch('celebrate');
        $this->dispatch('toast', type: 'success', text: __('Candidature envoyée ! Bonne chance 🍀'));
    }

    public function render(MatchingService $matching)
    {
        $profile = auth()->user()->talentProfile;
        $this->casting->loadMissing(['category', 'niche', 'language', 'company']);

        return view('livewire.talent.casting-show', [
            'profile' => $profile,
            'match' => $matching->score($profile, $matching->criteriaFromCasting($this->casting)),
            'application' => $profile->applications()->where('casting_id', $this->casting->id)->with('video')->first(),
            'myVideos' => $profile->videos()->whereIn('status', [Video::STATUS_APPROVED, Video::STATUS_PENDING])->where(fn ($q) => $q->where('duration', '<=', 31)->orWhere('kind', 'casting')->orWhereNull('duration'))->latest()->limit(12)->get(),
            'isOpen' => $this->casting->status === 'open' && (! $this->casting->deadline || ! $this->casting->deadline->isPast()),
        ])->title($this->casting->title);
    }
}
