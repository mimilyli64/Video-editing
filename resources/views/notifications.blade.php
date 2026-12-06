@php $layout = auth()->user()->isStaff() ? 'layouts.admin' : 'layouts.dashboard'; @endphp
<x-dynamic-component :component="$layout" :title="__('Notifications')">
    <div class="max-w-2xl space-y-2">
        @forelse($notifications as $n)
            <a href="{{ $n->data['url'] ?? '#' }}" class="card card-hover p-4 flex gap-3 {{ $n->read_at ? '' : '!border-[var(--u2)]/40' }}">
                <span class="size-9 rounded-full bg-surface-strong grid place-items-center shrink-0"><x-icon name="bell" class="size-4" /></span>
                <div class="min-w-0"><p class="font-medium text-sm">{{ $n->data['title'] ?? '' }}</p><p class="text-sm text-muted">{{ $n->data['body'] ?? '' }}</p><p class="text-xs text-muted mt-1">{{ $n->created_at->diffForHumans() }}</p></div>
            </a>
        @empty
            <div class="card p-10 text-center text-muted">{{ __('Aucune notification.') }}</div>
        @endforelse
        {{ $notifications->links() }}
    </div>
</x-dynamic-component>
