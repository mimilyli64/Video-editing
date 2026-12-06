{{-- Logo Talent X Agency. Remplaçable : public/images/logo.png (ou logo.svg) --}}
@props(['variant' => 'full'])
@if(file_exists(public_path('images/logo.svg')))
    <img src="{{ asset('images/logo.svg') }}" alt="{{ agency_name() }}" {{ $attributes->merge(['class' => 'w-auto']) }}>
@else
    <img src="{{ asset('images/logo.png') }}" alt="{{ agency_name() }}" width="648" height="279" {{ $attributes->merge(['class' => 'w-auto']) }}>
@endif
