"""Export local bilingual message dictionaries and guard English-only Git files."""
import json
from pathlib import Path
import re

folder = Path("work/translation/en")
japanese = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uff66-\uff9f]")


def clean(value):
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items() if k not in ("jp", "ja", "source_jp")}
    if isinstance(value, list):
        return [clean(v) for v in value]
    return value


def check(path, data):
    # Only fixed UI tables have paired source labels for byte validation.
    if path.name in {"labels.en.json", "menu.en.json"}:
        data = [pair[1] for table in data.values() for pair in table.values()]
    if clean(data) != data or japanese.search(json.dumps(data, ensure_ascii=False)):
        raise ValueError(f"Source script content in {path}")


if __name__ == "__main__":
    for source in folder.glob("*.json"):
        if source.name.endswith(".en.json"):
            continue
        out = source.with_suffix(".en.json")
        data = clean(json.loads(source.read_text(encoding="utf8")))
        check(out, data)
        if out.exists() and json.loads(out.read_text(encoding="utf8")) != data:
            raise ValueError(f"Resolve differing translations in {out} before exporting")
        if not out.exists():
            out.write_text(json.dumps(data, indent=1), encoding="utf8")
    files = sorted(folder.glob("*.en.json"))
    for path in files:
        check(path, json.loads(path.read_text(encoding="utf8")))
    print(f"Checked {len(files)} translation exports")
