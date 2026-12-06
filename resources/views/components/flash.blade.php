@php $msgs = array_filter(['success' => session('success'), 'error' => session('error'), 'info' => session('status') ?? session('info')]); @endphp
<div x-data="{ toasts: @js(collect($msgs)->map(fn($m, $t) => ['type' => $t, 'text' => $m])->values()) }"
     @toast.window="toasts.push($event.detail); setTimeout(() => toasts.shift(), 5000)"
     x-init="if (toasts.length) setTimeout(() => toasts = [], 6000)"
     class="fixed top-24 inset-x-0 z-[60] flex flex-col items-center gap-2 pointer-events-none px-4" aria-live="polite">
    <template x-for="(t, i) in toasts" :key="i">
        <div x-transition class="pointer-events-auto bg-page/95 backdrop-blur-xl border border-line rounded-2xl px-5 py-3 text-sm font-medium shadow-2xl flex items-center gap-3 max-w-md"
             :class="{ 'border-red-500/40': t.type === 'error', 'border-emerald-500/40': t.type === 'success' }">
            <span class="size-2 rounded-full" :class="t.type === 'error' ? 'bg-red-400' : (t.type === 'success' ? 'bg-emerald-400' : 'bg-gradient-brand')"></span>
            <span x-text="t.text"></span>
        </div>
    </template>
</div>
