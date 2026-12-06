<div {{ $attributes->merge(['class' => 'relative']) }} x-data="{ o: false }" @click.outside="o = false">
    <button type="button" @click="o = !o" class="btn-ghost h-10 px-3 rounded-full inline-flex items-center gap-1.5 text-sm font-medium" aria-haspopup="true" :aria-expanded="o">
        <x-icon name="globe" class="size-4" /> {{ strtoupper(app()->getLocale()) }}
    </button>
    <div x-show="o" x-cloak x-transition class="absolute end-0 mt-2 w-40 glass rounded-2xl p-1.5 z-50">
        @foreach(config('platform.locales') as $code => $label)
            <a href="{{ route('locale.switch', $code) }}" class="block rounded-xl px-3 py-2 text-sm {{ app()->getLocale() === $code ? 'bg-surface-strong text-fg' : 'text-muted hover:text-fg hover:bg-surface' }}" lang="{{ $code }}">{{ $label }}</a>
        @endforeach
    </div>
</div>
