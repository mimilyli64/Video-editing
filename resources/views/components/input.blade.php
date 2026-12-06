@props(['name', 'label' => null, 'type' => 'text', 'hint' => null, 'model' => null])
<div {{ $attributes->only('class') }}>
    @if($label)<label for="f-{{ $name }}" class="field-label">{{ $label }}</label>@endif
    <input id="f-{{ $name }}" name="{{ $name }}" type="{{ $type }}"
           @if($model) wire:model.blur="{{ $model }}" @elseif($type !== 'password') value="{{ old($name) }}" @endif
           {{ $attributes->except('class')->merge(['class' => 'field']) }} @error($model ?? $name) aria-invalid="true" @enderror>
    @if($hint)<p class="text-xs text-muted mt-1.5">{{ $hint }}</p>@endif
    @error($model ?? $name)<p class="field-error">{{ $message }}</p>@enderror
</div>
