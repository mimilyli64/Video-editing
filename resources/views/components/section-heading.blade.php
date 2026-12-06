@props(['eyebrow' => null, 'title', 'subtitle' => null, 'center' => false])
<div {{ $attributes->merge(['class' => ($center ? 'text-center mx-auto ' : '').'max-w-3xl']) }}>
    @if($eyebrow)
        <p x-reveal class="inline-flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.18em] text-muted mb-4">
            <span class="h-px w-8 bg-gradient-brand"></span>{{ $eyebrow }}
        </p>
    @endif
    <h2 x-reveal class="font-display text-3xl sm:text-5xl font-bold leading-[1.05]">{!! $title !!}</h2>
    @if($subtitle)
        <p x-reveal="100" class="mt-5 text-lg text-muted leading-relaxed">{{ $subtitle }}</p>
    @endif
</div>
