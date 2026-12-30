from pathlib import Path
import json, sys
from faster_whisper import WhisperModel

m = WhisperModel(
    sys.argv[1], device="cpu", compute_type="int8", local_files_only=True, cpu_threads=4
)
for p in Path("work/source").glob("*.wav"):
    seg, info = m.transcribe(
        str(p),
        language="ja",
        beam_size=3,
        condition_on_previous_text=False,
        vad_filter=True,
    )
    cues = [(s.start, s.end, s.text, s.avg_logprob) for s in seg]
    print(p.name, info.duration, len(cues), flush=True)
    p.with_suffix(".asr.json").write_text(json.dumps(cues, indent=1))
