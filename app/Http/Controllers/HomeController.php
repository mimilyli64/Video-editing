<?php

namespace App\Http\Controllers;

use App\Models\AnalyticsEvent;
use App\Models\CaseStudy;
use App\Models\Category;
use App\Models\City;
use App\Models\Language;
use App\Models\Niche;
use App\Models\PartnerLogo;
use App\Models\TalentProfile;
use App\Models\Testimonial;
use App\Services\ShowcaseService;
use Illuminate\Support\Facades\File;

class HomeController extends Controller
{
    public function __invoke(ShowcaseService $showcase)
    {
        if (! session()->has('visit_recorded')) {
            AnalyticsEvent::record('visit');
            session()->put('visit_recorded', true);
        }

        // Talents à la une : toujours en version floutée pour les visiteurs.
        $featured = TalentProfile::published()->where('is_featured', true)->orderBy('featured_order')
            ->with(['primaryCategory', 'niches', 'city', 'showreel', 'approvedVideos'])->limit(8)->get();
        $newVerified = TalentProfile::published()->where('is_verified', true)->latest('verified_at')
            ->with(['primaryCategory', 'niches', 'city', 'showreel', 'approvedVideos'])->limit(4)->get();

        return view('home', [
            'counters' => $showcase->counters(),
            'bestOf' => $showcase->bestOf(10),
            'teasers' => $showcase->teasers([], 8),
            'featured' => \App\Http\Resources\TalentTeaserResource::collection($featured)->resolve(),
            'newVerified' => \App\Http\Resources\TalentTeaserResource::collection($newVerified)->resolve(),
            'prices' => $showcase->priceRanges(),
            'categories' => Category::active()->roots()->get(),
            'universes' => Niche::visible()->where('is_universe', true)->get(),
            'languages' => Language::orderBy('sort')->get(),
            'cities' => City::orderBy('name')->get(),
            'caseStudies' => CaseStudy::where('is_published', true)->orderBy('sort')->limit(3)->get(),
            'testimonials' => Testimonial::where('is_published', true)->orderBy('sort')->limit(6)->get(),
            'logos' => PartnerLogo::orderBy('sort')->get(),
            'ambiance' => collect(File::glob(public_path('videos/ambiance/*.mp4')))->map(fn ($f) => asset('videos/ambiance/'.basename($f)))->values()->all(),
        ]);
    }
}
