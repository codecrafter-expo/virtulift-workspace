import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path

from finish_drafts import ROOT, decode, probe, save_json


class LocalLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = set()

    def handle_starttag(self, tag, attributes):
        for name, value in attributes:
            if name in {"src", "href"} and value and not value.startswith(("http:", "https:", "#", "data:")):
                self.paths.add(value.split("#")[0])


def main():
    ledger = json.loads((ROOT / "DRAFT-LEDGER.json").read_text(encoding="utf-8"))
    exports = json.loads((ROOT / "DRAFT-EXPORTS.json").read_text(encoding="utf-8"))
    edits = json.loads((ROOT / "DRAFT-EDITS.json").read_text(encoding="utf-8"))
    assert len(exports) == 3
    assert ledger["final_net_task_spend"] <= ledger["authorized_cap"] == 200
    assert sum(job["quoted_credits"] for job in ledger["jobs"]) - ledger["confirmed_refunds"] == ledger["final_net_task_spend"]
    for record in exports:
        path = ROOT / record["path"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == record["sha256"]
        metadata = probe(path)
        streams = metadata["streams"]
        video = next(stream for stream in streams if stream["codec_type"] == "video")
        assert [video["width"], video["height"]] == [480, 854]
        assert abs(float(metadata["format"]["duration"]) - 15) < 0.05
        assert any(stream["codec_type"] == "audio" for stream in streams)
        decode(path)
        for event in edits[record["key"]]:
            assert 0 <= event["start"] < event["end"] <= 15
            assert event["text"].strip()
    links = LocalLinks()
    links.feed((ROOT / "index.html").read_text(encoding="utf-8"))
    missing = [path for path in sorted(links.paths) if not (ROOT / path).exists()]
    assert not missing, missing
    youtube = json.loads((ROOT / "youtube-top10.json").read_text(encoding="utf-8"))
    instagram = json.loads((ROOT / "instagram-sample.json").read_text(encoding="utf-8"))
    manifest = json.loads((ROOT / "download-manifest.json").read_text(encoding="utf-8"))
    assert len(youtube) == 10
    selected_codes = {row["code"] for row in instagram[:10]}
    downloaded_slides = [row for row in manifest if row["code"] in selected_codes and row["status"] == "downloaded"]
    assert len(downloaded_slides) == 92
    result = {"status": "passed", "edited_videos": 3, "dimensions": [480, 854], "duration_seconds_each": 15, "full_decode_and_hash_checks": "passed", "caption_intervals": "passed", "local_gallery_links": len(links.paths), "youtube_reference_copies": 10, "instagram_reference_slides": 92, "actual_task_credits": ledger["final_net_task_spend"], "cap": 200, "limitations": "Automated file/transcript checks and sampled visual review; not human audio/continuous-motion playback or a conversion test"}
    save_json(ROOT / "DELIVERY-QA.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
