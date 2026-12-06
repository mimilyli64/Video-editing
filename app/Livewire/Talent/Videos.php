<?php

namespace App\Livewire\Talent;

use App\Models\Niche;
use App\Services\ProfileScorer;
use App\Services\Video\VideoStorage;
use Livewire\Attributes\Layout;
use Livewire\Attributes\On;
use Livewire\Component;

#[Layout('components.layouts.dashboard')]
class Videos extends Component
{
    public function deleteVideo(string $uuid): void
    {
        $profile = auth()->user()->talentProfile;
        $video = $profile->videos()->where('uuid', $uuid)->firstOrFail();
        $storage = app(VideoStorage::class);
        foreach (['path', 'light_path', 'thumbnail_path', 'blurred_path', 'teaser_path'] as $f) {
            $storage->for($video)->delete($video->{$f});
        }
        $video->delete();
        app(ProfileScorer::class)->refresh($profile);
    }

    public function toggleConsent(string $uuid): void
    {
        $video = auth()->user()->talentProfile->videos()->where('uuid', $uuid)->firstOrFail();
        $video->update(['promo_consent' => ! $video->promo_consent, 'in_showcase' => $video->promo_consent ? false : $video->in_showcase]);
    }

    #[On('video-uploaded')]
    public function refreshList(): void
    {
        app(ProfileScorer::class)->refresh(auth()->user()->talentProfile);
    }

    public function render()
    {
        $profile = auth()->user()->talentProfile;

        return view('livewire.talent.videos', [
            'videos' => $profile->videos()->where('kind', '!=', 'casting')->get(),
            'niches' => Niche::visible()->get(),
            'max' => $profile->isPro() ? config('platform.videos.max_per_talent_pro') : (int) \App\Support\Settings::get('video_max_per_talent', 15),
            'hasProcessing' => $profile->videos()->where('status', 'processing')->exists(),
        ])->title(__('Mes vidéos'));
    }
}
