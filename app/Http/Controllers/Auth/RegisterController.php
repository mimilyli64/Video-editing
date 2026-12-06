<?php

namespace App\Http\Controllers\Auth;

use App\Http\Controllers\Controller;
use App\Models\AnalyticsEvent;
use App\Models\Company;
use App\Models\TalentProfile;
use App\Models\User;
use App\Notifications\NewCompanyRegistered;
use App\Notifications\WelcomeCompany;
use App\Notifications\WelcomeTalent;
use App\Support\AgencyNotifier;
use Illuminate\Auth\Events\Registered;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;
use Illuminate\Support\Facades\DB;
use Illuminate\Validation\Rules\Password;

class RegisterController extends Controller
{
    public function talentForm()
    {
        return view('auth.register-talent');
    }

    public function companyForm()
    {
        return view('auth.register-company');
    }

    protected function honeypot(Request $request): void
    {
        // Champ invisible rempli = robot
        abort_if(filled($request->input('website_url')), 422);
    }

    public function storeTalent(Request $request)
    {
        $this->honeypot($request);
        $data = $request->validate([
            'name' => ['required', 'string', 'max:60'],
            'last_name' => ['required', 'string', 'max:60'],
            'email' => ['required', 'email:rfc', 'max:190', 'unique:users,email'],
            'phone' => ['nullable', 'string', 'max:30'],
            'password' => ['required', 'confirmed', Password::min(8)],
            'terms' => ['accepted'],
        ]);

        $user = DB::transaction(function () use ($data) {
            $user = User::create([
                ...collect($data)->only(['name', 'last_name', 'email', 'phone', 'password'])->all(),
                'role' => User::ROLE_TALENT,
                'locale' => app()->getLocale(),
                'terms_accepted_at' => now(),
            ]);
            $user->talentProfile()->create(['status' => TalentProfile::STATUS_DRAFT]);

            return $user;
        });

        try {
            event(new Registered($user)); // envoie l'e-mail de vérification
        } catch (\Throwable $e) {
            report($e);
        }
        notify_safely($user, new WelcomeTalent);
        AnalyticsEvent::record('signup_talent', $user->id);
        Auth::login($user);

        return redirect()->route('talent.onboarding');
    }

    public function storeCompany(Request $request)
    {
        $this->honeypot($request);
        $data = $request->validate([
            'company_name' => ['required', 'string', 'max:120'],
            'sector' => ['required', 'string', 'max:80'],
            'website' => ['nullable', 'string', 'max:190'],
            'socials' => ['nullable', 'string', 'max:190'],
            'siret' => ['nullable', 'string', 'max:40'],
            'name' => ['required', 'string', 'max:60'],
            'last_name' => ['nullable', 'string', 'max:60'],
            'phone' => ['required', 'string', 'max:30'],
            'main_need' => ['required', 'string', 'max:1000'],
            'email' => ['required', 'email:rfc', 'max:190', 'unique:users,email'],
            'password' => ['required', 'confirmed', Password::min(8)],
            'terms' => ['accepted'],
        ]);

        $user = DB::transaction(function () use ($data) {
            $user = User::create([
                'name' => $data['name'], 'last_name' => $data['last_name'] ?? null, 'email' => $data['email'],
                'phone' => $data['phone'], 'password' => $data['password'], 'role' => User::ROLE_COMPANY,
                'locale' => app()->getLocale(), 'terms_accepted_at' => now(),
            ]);
            $company = new Company([
                'name' => $data['company_name'], 'sector' => $data['sector'], 'website' => $data['website'] ?? null,
                'socials' => $data['socials'] ?? null, 'siret' => $data['siret'] ?? null, 'phone' => $data['phone'],
                'main_need' => $data['main_need'],
            ]);
            $company->status = Company::STATUS_PENDING; // toujours en attente de validation
            $user->company()->save($company);

            return $user;
        });

        try {
            event(new Registered($user)); // envoie l'e-mail de vérification
        } catch (\Throwable $e) {
            report($e);
        }
        notify_safely($user, new WelcomeCompany);
        AgencyNotifier::notify(new NewCompanyRegistered($user->company));
        AnalyticsEvent::record('signup_company', $user->id);
        Auth::login($user);

        return redirect()->route('company.onboarding');
    }
}
