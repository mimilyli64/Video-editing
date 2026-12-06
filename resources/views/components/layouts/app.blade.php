@props([
    'title' => null,
    'description' => null,
    'noindex' => false,
    'universe' => null,   // App\Models\Niche : applique les couleurs de l'univers à toute l'interface
    'bare' => false,      // sans header/footer (pages d'auth plein écran)
    'ogImage' => null,
])
@php
    $pageTitle = $title ? $title.' · '.platform_name() : platform_name().' — '.__('Votre équipe vidéo vérifiée en quelques minutes');
    $pageDescription = $description ?? __('UGC, vidéastes, monteurs, influenceurs, animatrices live et scénaristes vérifiés par :agency. Montez votre squad de production vidéo en quelques minutes.', ['agency' => agency_name()]);
@endphp
<!DOCTYPE html>
<html lang="{{ str_replace('_', '-', app()->getLocale()) }}" dir="{{ is_rtl() ? 'rtl' : 'ltr' }}"
      @if($universe) style="{{ $universe->cssVars() }}" @endif>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
    <meta name="csrf-token" content="{{ csrf_token() }}">
    <meta name="theme-color" content="#0A0A0F">
    <title>{{ $pageTitle }}</title>
    <meta name="description" content="{{ $pageDescription }}">
    @if($noindex)
        <meta name="robots" content="noindex, nofollow, noarchive">
    @else
        <link rel="canonical" href="{{ url()->current() }}">
        @foreach(array_keys(config('platform.locales')) as $loc)
            <link rel="alternate" hreflang="{{ $loc }}" href="{{ url()->current() }}?lang={{ $loc }}">
        @endforeach
    @endif
    <meta property="og:type" content="website">
    <meta property="og:site_name" content="{{ platform_name() }}">
    <meta property="og:title" content="{{ $pageTitle }}">
    <meta property="og:description" content="{{ $pageDescription }}">
    <meta property="og:image" content="{{ $ogImage ?? asset('images/og-image.jpg') }}">
    <meta property="og:locale" content="{{ app()->getLocale() }}">
    <meta name="twitter:card" content="summary_large_image">
    <link rel="icon" href="{{ asset('favicon.png') }}" type="image/png">
    <link rel="apple-touch-icon" href="{{ asset('apple-touch-icon.png') }}">
    <script>if (localStorage.getItem('theme') === 'light') document.documentElement.classList.add('light');</script>
    @fonts
    @vite(['resources/css/app.css', 'resources/js/app.js'])
    @livewireStyles
    @stack('head')
</head>
<body class="min-h-dvh overflow-x-hidden">
    <a href="#contenu" class="sr-only focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:z-[100] btn btn-primary">{{ __('Aller au contenu') }}</a>

    {{-- Fond vivant : halos aux couleurs de l'univers actif + grain film --}}
    <div class="aurora" aria-hidden="true"><span></span><span></span><span></span></div>
    <div class="grain" aria-hidden="true"></div>
    <div class="cursor-dot" x-data="cursor" aria-hidden="true"></div>

    @unless($bare)
        <x-site-header />
    @endunless

    <main id="contenu" {{ $attributes->merge(['class' => 'relative']) }}>
        <x-flash />
        {{ $slot }}
    </main>

    @unless($bare)
        <x-site-footer />
    @endunless

    <x-cookie-consent />
    @livewireScriptConfig
    @stack('scripts')
</body>
</html>
