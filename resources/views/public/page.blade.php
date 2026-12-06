<x-layouts.app :title="$page->t('title')">
    <article class="mx-auto max-w-3xl px-4 sm:px-6 pt-36 pb-16">
        <h1 class="font-display text-4xl sm:text-5xl font-bold">{{ $page->t('title') }}</h1>
        <p class="text-sm text-muted mt-3">{{ __('Mis à jour le :date', ['date' => $page->updated_at->translatedFormat('d F Y')]) }}</p>
        <div class="prose-x mt-10">{!! \Illuminate\Support\Str::markdown($page->t('body') ?: '', ['html_input' => 'strip', 'allow_unsafe_links' => false]) !!}</div>
    </article>
</x-layouts.app>
