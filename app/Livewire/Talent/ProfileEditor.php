<?php

namespace App\Livewire\Talent;

use App\Models\Category;
use App\Models\City;
use App\Models\Language;
use App\Models\Niche;
use App\Models\SocialAccount;
use App\Models\TalentProfile;
use App\Models\Video;
use App\Notifications\StatusChanged;
use App\Services\ContactFilter;
use App\Services\ProfileScorer;
use App\Support\AgencyNotifier;
use Illuminate\Validation\Rule;
use Livewire\Attributes\Layout;
use Livewire\Attributes\On;
use Livewire\Component;

/**
 * Onboarding talent en 5 étapes (mode « wizard ») et édition du profil (mode « edit », onglets libres) :
 * 1. catégorie → 2. niches → 3. infos et réseaux → 4. portfolio et showreel → 5. packs et disponibilités.
 */
#[Layout('components.layouts.dashboard')]
class ProfileEditor extends Component
{
    public string $mode = 'wizard';
    public int $step = 1;

    // Étape 1
    public ?int $primary_category_id = null;
    public array $secondary = [];
    // Étape 2
    public array $niches = [];
    // Étape 3
    public string $bio = '';
    public ?int $city_id = null;
    public string $country = 'FR';
    public bool $can_travel = false;
    public bool $remote = true;
    public int $years_experience = 0;
    public string $apparent_age = '';
    public array $languages = [];
    public array $details = [];
    public array $socials = [];
    public ?string $engagement_rate = null;
    public array $audience = ['top_country' => '', 'age' => '', 'female' => ''];
    // Étape 5
    public array $packs = [];
    public string $availability = 'available';
    public ?string $available_from = null;

    public function mount(string $mode = 'wizard'): void
    {
        $this->mode = $mode;
        $p = $this->profile();
        $this->step = $mode === 'wizard' ? max(1, min(5, $p->onboarding_step)) : (int) request('step', 1);
        $this->primary_category_id = $p->primary_category_id;
        $this->secondary = $p->categories->pluck('id')->map(fn ($i) => (string) $i)->all();
        $this->niches = $p->niches->pluck('id')->map(fn ($i) => (string) $i)->all();
        $this->bio = (string) $p->bio;
        $this->city_id = $p->city_id;
        $this->country = $p->country ?? 'FR';
        $this->can_travel = $p->can_travel;
        $this->remote = $p->remote;
        $this->years_experience = $p->years_experience;
        $this->apparent_age = (string) $p->apparent_age;
        $this->languages = $p->languages->pluck('id')->map(fn ($i) => (string) $i)->all();
        $this->details = $p->details ?? [];
        $this->socials = $p->socialAccounts->map(fn ($s) => ['network' => $s->network, 'handle' => $s->handle, 'url' => $s->url, 'followers' => $s->followers])->all();
        $this->engagement_rate = $p->engagement_rate !== null ? (string) $p->engagement_rate : null;
        $this->audience = array_merge($this->audience, $p->audience ?? []);
        $this->packs = $p->packs->map(fn ($k) => $k->only(['id', 'title', 'description', 'price', 'currency', 'delivery_days', 'revisions']))->all();
        $this->availability = $p->availability;
        $this->available_from = $p->available_from?->toDateString();
        $this->prepareDetails();
    }

    /** Les champs à choix multiples doivent être des tableaux pour les cases à cocher Livewire. */
    protected function prepareDetails(): void
    {
        $group = Category::find($this->primary_category_id)?->attribute_group;
        foreach (config("talent_attributes.$group", []) as $key => $field) {
            if ($field['type'] === 'multi') {
                $this->details[$key] = array_values((array) ($this->details[$key] ?? []));
            }
        }
    }

    public function updatedPrimaryCategoryId(): void
    {
        $this->prepareDetails();
    }

    public function profile(): TalentProfile
    {
        return auth()->user()->talentProfile()->with(['categories', 'niches', 'languages', 'socialAccounts', 'packs', 'videos'])->firstOrFail();
    }

    protected function rulesFor(int $step): array
    {
        return match ($step) {
            1 => [
                'primary_category_id' => ['required', 'exists:categories,id'],
                'secondary' => ['array', 'max:3'], 'secondary.*' => ['exists:categories,id'],
            ],
            2 => ['niches' => ['required', 'array', 'min:1', 'max:5'], 'niches.*' => ['exists:niches,id']],
            3 => [
                'bio' => ['required', 'string', 'min:40', 'max:1500'],
                'city_id' => ['required', 'exists:cities,id'],
                'can_travel' => ['boolean'], 'remote' => ['boolean'],
                'years_experience' => ['integer', 'min:0', 'max:60'],
                'apparent_age' => ['nullable', 'string', 'max:20'],
                'languages' => ['required', 'array', 'min:1'], 'languages.*' => ['exists:languages,id'],
                'details' => ['array'],
                'socials' => ['array', 'max:6'],
                'socials.*.network' => ['required', Rule::in(SocialAccount::NETWORKS)],
                'socials.*.handle' => ['nullable', 'string', 'max:100'],
                'socials.*.url' => ['nullable', 'url', 'max:255'],
                'socials.*.followers' => ['nullable', 'integer', 'min:0', 'max:999999999'],
                'engagement_rate' => ['nullable', 'numeric', 'min:0', 'max:100'],
                'audience.top_country' => ['nullable', 'string', 'max:60'],
                'audience.age' => ['nullable', 'string', 'max:20'],
                'audience.female' => ['nullable', 'integer', 'min:0', 'max:100'],
            ],
            5 => [
                'packs' => ['required', 'array', 'min:1', 'max:4'],
                'packs.*.title' => ['required', 'string', 'max:100'],
                'packs.*.description' => ['nullable', 'string', 'max:500'],
                'packs.*.price' => ['required', 'numeric', 'min:1', 'max:1000000'],
                'packs.*.currency' => ['required', Rule::in(array_keys(config('platform.currencies')))],
                'packs.*.delivery_days' => ['required', 'integer', 'min:1', 'max:120'],
                'packs.*.revisions' => ['required', 'integer', 'min:0', 'max:10'],
                'availability' => ['required', Rule::in(['available', 'busy', 'from'])],
                'available_from' => ['nullable', 'required_if:availability,from', 'date'],
            ],
            default => [],
        };
    }

    protected function messages(): array
    {
        return [
            'niches.max' => __('5 niches maximum.'),
            'packs.min' => __('Créez au moins un pack.'),
            'packs.max' => __('4 packs maximum.'),
            'bio.min' => __('Votre bio doit faire au moins 40 caractères.'),
        ];
    }

    public function saveStep(): void
    {
        $this->validate($this->rulesFor($this->step), $this->messages());
        $p = $this->profile();
        $filter = app(ContactFilter::class);
        $uid = auth()->id();

        match ($this->step) {
            1 => (function () use ($p) {
                $p->primary_category_id = $this->primary_category_id;
                $p->save();
                $p->categories()->sync(array_diff($this->secondary, [(string) $this->primary_category_id]));
            })(),
            2 => $p->niches()->sync($this->niches),
            3 => (function () use ($p, $filter, $uid) {
                $res = $filter->filterAndReport($this->bio, $uid, $p, 'bio');
                $this->bio = $res['text'];
                $city = City::find($this->city_id);
                $p->fill([
                    'bio' => $res['text'], 'city_id' => $this->city_id, 'region' => $city?->region, 'country' => $city?->country ?? $this->country,
                    'can_travel' => $this->can_travel, 'remote' => $this->remote, 'years_experience' => $this->years_experience,
                    'apparent_age' => $this->apparent_age ?: null, 'details' => $this->cleanDetails(),
                    'engagement_rate' => $this->engagement_rate !== '' ? $this->engagement_rate : null,
                    'audience' => array_filter($this->audience, fn ($v) => $v !== '' && $v !== null) ?: null,
                ])->save();
                $p->languages()->sync($this->languages);
                // Les réseaux sont stockés pour l'admin uniquement (vérification), jamais montrés aux entreprises.
                $p->socialAccounts()->delete();
                foreach ($this->socials as $s) {
                    if (! empty($s['network'])) {
                        $p->socialAccounts()->create(['network' => $s['network'], 'handle' => $s['handle'] ?? null, 'url' => $s['url'] ?? null, 'followers' => (int) ($s['followers'] ?? 0)]);
                    }
                }
            })(),
            5 => (function () use ($p, $filter, $uid) {
                $keep = [];
                foreach (array_values($this->packs) as $i => $pk) {
                    $title = $filter->filterAndReport($pk['title'], $uid, $p, 'pack_title')['text'];
                    $desc = $filter->filterAndReport($pk['description'] ?? '', $uid, $p, 'pack_description')['text'];
                    $model = $p->packs()->updateOrCreate(['id' => $pk['id'] ?? null], [
                        'title' => $title, 'description' => $desc, 'price' => $pk['price'], 'currency' => $pk['currency'],
                        'delivery_days' => $pk['delivery_days'], 'revisions' => $pk['revisions'], 'sort' => $i,
                    ]);
                    $keep[] = $model->id;
                }
                $p->packs()->whereNotIn('id', $keep)->delete();
                $p->update(['availability' => $this->availability, 'available_from' => $this->availability === 'from' ? $this->available_from : null, 'currency' => $this->packs[0]['currency'] ?? 'EUR']);
            })(),
            default => null,
        };

        $p->refresh();
        if ($this->mode === 'wizard' && $this->step < 5) {
            $p->onboarding_step = max($p->onboarding_step, $this->step + 1);
            $p->saveQuietly();
        }
        app(ProfileScorer::class)->refresh($p);

        if ($this->mode === 'wizard') {
            if ($this->step < 5) {
                $this->step++;
            } else {
                $this->submit();
            }
        } else {
            $this->dispatch('toast', type: 'success', text: __('Modifications enregistrées.'));
        }
    }

    protected function cleanDetails(): array
    {
        $group = Category::find($this->primary_category_id)?->attribute_group;
        $allowed = array_keys(config("talent_attributes.$group", []));

        return collect($this->details)->only($allowed)->filter(fn ($v) => $v !== '' && $v !== null && $v !== [])->all();
    }

    public function goTo(int $step): void
    {
        $max = $this->mode === 'wizard' ? $this->profile()->onboarding_step : 5;
        if ($step >= 1 && $step <= $max) {
            $this->step = $step;
        }
    }

    public function nextFromVideos(): void
    {
        $p = $this->profile();
        if (! $p->videos->where('kind', 'showreel')->count() && ! $p->videos->where('kind', 'portfolio')->count()) {
            $this->addError('videos', __('Ajoutez au moins votre showreel ou une vidéo de portfolio.'));

            return;
        }
        $p->onboarding_step = max($p->onboarding_step, 5);
        $p->saveQuietly();
        $this->step = 5;
    }

    public function addPack(): void
    {
        if (count($this->packs) < 4) {
            $this->packs[] = ['id' => null, 'title' => '', 'description' => '', 'price' => '', 'currency' => \App\Support\Settings::get('default_currency', 'EUR'), 'delivery_days' => 7, 'revisions' => 1];
        }
    }

    public function removePack(int $i): void
    {
        unset($this->packs[$i]);
        $this->packs = array_values($this->packs);
    }

    public function addSocial(): void
    {
        if (count($this->socials) < 6) {
            $this->socials[] = ['network' => 'instagram', 'handle' => '', 'url' => '', 'followers' => ''];
        }
    }

    public function removeSocial(int $i): void
    {
        unset($this->socials[$i]);
        $this->socials = array_values($this->socials);
    }

    public function deleteVideo(string $uuid): void
    {
        $video = $this->profile()->videos()->where('uuid', $uuid)->firstOrFail();
        $storage = app(\App\Services\Video\VideoStorage::class);
        foreach (['path', 'light_path', 'thumbnail_path', 'blurred_path', 'teaser_path'] as $f) {
            $storage->for($video)->delete($video->{$f});
        }
        $video->delete();
        app(ProfileScorer::class)->refresh($this->profile());
    }

    #[On('video-uploaded')]
    public function refreshVideos(): void
    {
        app(ProfileScorer::class)->refresh($this->profile());
    }

    /** Envoi du profil à l'agence pour validation. */
    public function submit(): void
    {
        $p = $this->profile();
        if (! auth()->user()->hasVerifiedEmail()) {
            $this->addError('submit', __('Confirmez d’abord votre adresse e-mail (lien reçu par e-mail) pour envoyer votre profil.'));

            return;
        }
        if (in_array($p->status, [TalentProfile::STATUS_DRAFT, TalentProfile::STATUS_CHANGES], true)) {
            $p->status = TalentProfile::STATUS_PENDING;
            $p->save();
            AgencyNotifier::notify(new StatusChanged(__('Nouveau profil talent à valider : :code', ['code' => $p->public_code]), [__('Un talent vient d’envoyer son profil pour validation.')], __('Voir le profil'), route('admin.talents.show', $p)));
        }
        $this->dispatch('celebrate');
        session()->flash('success', __('Profil envoyé ! L’agence le vérifie et vous prévient par e-mail.'));
        $this->redirectRoute('talent.dashboard', navigate: true);
    }

    public function render()
    {
        $p = $this->profile();
        $group = Category::find($this->primary_category_id)?->attribute_group;

        return view('livewire.talent.profile-editor', [
            'profile' => $p,
            'categories' => Category::active()->with('children')->roots()->get(),
            'allNiches' => Niche::visible()->get(),
            'cities' => City::orderBy('country')->orderBy('name')->get()->groupBy('country'),
            'allLanguages' => Language::orderBy('sort')->get(),
            'attributeFields' => config("talent_attributes.$group", []),
            'isInfluencer' => $group === 'influenceur',
            'videos' => $p->videos()->where('kind', '!=', 'casting')->get(),
            'completion' => app(ProfileScorer::class)->completion($p),
        ])->title($this->mode === 'wizard' ? __('Créer mon profil') : __('Mon profil'));
    }
}
