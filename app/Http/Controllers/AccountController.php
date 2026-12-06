<?php

namespace App\Http\Controllers;

use App\Services\Video\VideoStorage;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Hash;
use Illuminate\Validation\Rule;
use Illuminate\Validation\Rules\Password;

/** Paramètres du compte + droits RGPD (export et suppression des données). */
class AccountController extends Controller
{
    public function edit(Request $request)
    {
        return view('account.edit', ['user' => $request->user()]);
    }

    public function update(Request $request)
    {
        $user = $request->user();
        $data = $request->validate([
            'name' => ['required', 'string', 'max:60'],
            'last_name' => ['nullable', 'string', 'max:60'],
            'email' => ['required', 'email', 'max:190', Rule::unique('users')->ignore($user->id)],
            'phone' => ['nullable', 'string', 'max:30'],
            'locale' => ['required', Rule::in(array_keys(config('platform.locales')))],
        ]);
        $emailChanged = $data['email'] !== $user->email;
        $user->fill($data);
        if ($emailChanged) {
            $user->email_verified_at = null;
        }
        $user->save();
        session(['locale' => $user->locale]);
        if ($emailChanged) {
            try { $user->sendEmailVerificationNotification(); } catch (\Throwable $e) { report($e); }
        }

        return back()->with('success', __('Informations enregistrées.'));
    }

    public function password(Request $request)
    {
        $request->validate([
            'current_password' => ['required', 'current_password'],
            'password' => ['required', 'confirmed', Password::min(8)],
        ]);
        $request->user()->update(['password' => $request->password]);

        return back()->with('success', __('Mot de passe modifié.'));
    }

    /** Export RGPD : toutes les données personnelles du compte au format JSON. */
    public function export(Request $request)
    {
        $user = $request->user()->load(['talentProfile.packs', 'talentProfile.socialAccounts', 'talentProfile.videos', 'company']);
        $data = [
            'compte' => $user->only(['name', 'last_name', 'email', 'phone', 'role', 'locale', 'created_at', 'terms_accepted_at']),
            'profil_talent' => $user->talentProfile?->makeVisible(['address', 'website'])->toArray(),
            'reseaux' => $user->talentProfile?->socialAccounts->map->makeVisible(['handle', 'url'])->toArray(),
            'entreprise' => $user->company?->toArray(),
            'messages' => DB::table('messages')->where('user_id', $user->id)->select('body', 'created_at')->get(),
        ];

        return response()->streamDownload(fn () => print(json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE)), 'mes-donnees-'.now()->format('Y-m-d').'.json', ['Content-Type' => 'application/json']);
    }

    /** Suppression du compte et des fichiers associés. */
    public function destroy(Request $request, VideoStorage $storage)
    {
        $request->validate(['password' => ['required', 'current_password']]);
        $user = $request->user();
        abort_if($user->isAdmin() && \App\Models\User::where('role', 'admin')->count() <= 1, 422, __('Impossible de supprimer le dernier administrateur.'));

        foreach ($user->talentProfile?->videos ?? [] as $video) {
            foreach (['path', 'light_path', 'thumbnail_path', 'blurred_path', 'teaser_path'] as $f) {
                try { $storage->for($video)->delete($video->{$f}); } catch (\Throwable) {}
            }
        }
        Auth::logout();
        $user->delete();
        $request->session()->invalidate();
        $request->session()->regenerateToken();

        return redirect()->route('home')->with('success', __('Votre compte et vos données ont été supprimés.'));
    }
}
