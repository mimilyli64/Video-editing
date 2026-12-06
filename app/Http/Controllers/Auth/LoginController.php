<?php

namespace App\Http\Controllers\Auth;

use App\Http\Controllers\Controller;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;
use Illuminate\Validation\ValidationException;

class LoginController extends Controller
{
    public function show()
    {
        return view('auth.login');
    }

    public function store(Request $request)
    {
        $credentials = $request->validate([
            'email' => ['required', 'email'],
            'password' => ['required', 'string'],
        ]);

        if (! Auth::attempt($credentials, $request->boolean('remember'))) {
            throw ValidationException::withMessages(['email' => __('Identifiants incorrects.')]);
        }

        $user = Auth::user();
        if ($user->isSuspended()) {
            Auth::logout();
            throw ValidationException::withMessages(['email' => __('Ce compte est suspendu. Contactez l’agence.')]);
        }

        $request->session()->regenerate();
        $user->forceFill(['last_login_at' => now()])->save();
        session(['locale' => $user->locale]);

        return redirect()->intended($user->dashboardRoute());
    }

    public function destroy(Request $request)
    {
        Auth::logout();
        $request->session()->invalidate();
        $request->session()->regenerateToken();

        return redirect()->route('home');
    }
}
