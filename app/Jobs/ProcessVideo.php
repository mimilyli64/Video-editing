<?php

namespace App\Jobs;

use App\Models\Video;
use App\Services\Video\VideoProcessor;
use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Queue\Queueable;

class ProcessVideo implements ShouldQueue
{
    use Queueable;

    public int $timeout = 1200;
    public int $tries = 1;

    public function __construct(public Video $video, public string $sourcePath, public ?string $clientThumb = null) {}

    public function handle(VideoProcessor $processor): void
    {
        $processor->process($this->video, $this->sourcePath, $this->clientThumb);
    }
}
