<?php

namespace App\Http\Controllers\Talent;

use App\Http\Controllers\Controller;
use App\Models\Casting;
use App\Services\MatchingService;
use App\Services\ProfileScorer;
use Illuminate\Support\Facades\DB;

class DashboardController extends Controller
{
    public function __invoke(ProfileScorer $scorer)
    {
        $profile = auth()->user()->talentProfile()->with(['primaryCategory', 'niches', 'videos', 'packs'])->firstOrFail();

        if ($profile->status === 'draft' && $profile->onboarding_step <= 5 && ! $profile->primary_category_id) {
            return redirect()->route('talent.onboarding');
        }

        $views30 = DB::table('profile_views')->where('talent_profile_id', $profile->id)->where('created_at', '>', now()->subDays(30))->count();
        $videoViews = (int) $profile->videos->sum('views_count');
        $castings = class_exists(MatchingService::class) && $profile->status === 'published'
            ? app(MatchingService::class)->castingsFor($profile, 3) : collect();

        return view('talent.dashboard', [
            'profile' => $profile,
            'completion' => $scorer->completion($profile),
            'stats' => [
                ['label' => __('Vues du profil (30 j)'), 'value' => $views30, 'icon' => 'eye'],
                ['label' => __('Vues de vos vidéos'), 'value' => $videoViews, 'icon' => 'play'],
                ['label' => __('Ajouts en favori'), 'value' => $profile->favorites_count, 'icon' => 'heart'],
                ['label' => __('Apparitions en recherche'), 'value' => $profile->search_appearances, 'icon' => 'search'],
            ],
            'castings' => $castings,
            'applications' => $profile->applications()->with('casting')->latest()->limit(5)->get(),
        ]);
    }
}
