import hashlib
import json
from html.parser import HTMLParser

from finish import FINAL, ROOT, decode, probe, save


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.local = []

    def handle_starttag(self, tag, attributes):
        for name, value in attributes:
            if name in {"src", "href"} and value and not value.startswith(("https:", "http:", "#")):
                self.local.append(value)


metadata = probe(FINAL)
video = next(stream for stream in metadata["streams"] if stream["codec_type"] == "video")
audio = next(stream for stream in metadata["streams"] if stream["codec_type"] == "audio")
assert (video["width"], video["height"]) == (720, 1280)
assert int(video["nb_frames"]) == 480
assert video["avg_frame_rate"] == "24/1"
assert abs(float(metadata["format"]["duration"]) - 20) < 0.001
assert audio["codec_name"] == "aac"
decode(FINAL)
export = json.loads((ROOT / "export.json").read_text(encoding="utf-8"))
assert hashlib.sha256(FINAL.read_bytes()).hexdigest() == export["sha256"]
ledger = json.loads((ROOT / "ledger.json").read_text(encoding="utf-8"))
assert ledger["spent_credits"] == 140 <= ledger["authorization_credits"] == 220
events = json.loads((ROOT / "captions.json").read_text(encoding="utf-8"))
assert all(0 <= event["start"] < event["end"] <= 20 for event in events)
assert all(event["text"].strip() for event in events)
links = Links()
links.feed((ROOT / "index.html").read_text(encoding="utf-8"))
assert all((ROOT / relative).is_file() for relative in links.local)
result = {"status": "technical_checks_passed", "dimensions": [720, 1280], "duration_seconds": 20, "frames": 480, "fps": 24, "full_decode": "passed", "sha256": export["sha256"], "caption_events": len(events), "local_links": len(links.local), "credits_spent": 140, "credits_authorized": 220, "remaining": 80, "scope": "Technical checks do not certify continuous lip-sync/audio quality or advertising performance"}
save(ROOT / "validation.json", result)
print(json.dumps(result, indent=2))
