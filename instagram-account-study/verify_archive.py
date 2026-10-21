"""Verify every downloaded video against its receipt and evidence references."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def verify(root):
    rows = read(root/'manifest.json')['videos']
    errors, hashes, ids = [], set(), set()
    frame_count = 0
    for row in rows:
        ident = row['id']
        if ident in ids:
            errors.append(f'{ident}: duplicate ID')
        ids.add(ident)
        video = root/row['file']
        if not video.is_file():
            errors.append(f'{ident}: missing video')
            continue
        with video.open('rb') as handle:
            digest = hashlib.file_digest(handle, 'sha256').hexdigest()
        if digest != row['sha256'] or video.stat().st_size != row['bytes']:
            errors.append(f'{ident}: video receipt mismatch')
        hashes.add(digest)
        if row.get('metadata_owner') != 'thebranding.ai':
            errors.append(f'{ident}: unexpected owner')
        transcript = read(root/'transcripts'/f'{ident}.json')
        if transcript.get('source_sha256') != digest:
            errors.append(f'{ident}: transcript source mismatch')
        if not transcript.get('segments'):
            errors.append(f'{ident}: empty transcript')
        receipt = read(root/'evidence'/f'{ident}.json')
        frame_count += receipt['frame_count']
        for sheet in receipt['sheets']:
            if not (root/sheet).is_file():
                errors.append(f'{ident}: missing {sheet}')
        if len(list((root/'frames'/ident).glob('*.jpg'))) != receipt['frame_count']:
            errors.append(f'{ident}: sampled-frame count mismatch')
        overview = root/'review-sheets'/f"{row['rank']:03d}-{ident}.jpg"
        if not overview.is_file():
            errors.append(f'{ident}: missing review overview')
        review = read(root/'reviews'/f'{ident}.json')
        for key in ('title','mechanism','visual_observations','lesson','application','cta','caveats','evidence'):
            if not review.get(key):
                errors.append(f'{ident}: missing review field {key}')
        if review.get('reviewed') is not True:
            errors.append(f'{ident}: not reviewed')
    result = {'checked_at':datetime.now(timezone.utc).isoformat(),'videos_checked':len(rows),
        'unique_ids':len(ids),'unique_sha256':len(hashes),'total_bytes':sum(r['bytes'] for r in rows),
        'total_duration_seconds':sum(r['duration'] for r in rows),'sampled_frames_prepared':frame_count,
        'checks':'All file hashes and sizes; transcript source hashes; transcript presence; frame counts and sheet presence; editorial record fields.',
        'errors':errors,'passed':not errors,
        'review_method':'Full machine transcripts plus eight frames distributed across each video, with additional dense sheets where recorded. This does not claim frame-by-frame viewing or verbatim transcript verification.'}
    (root/'verification.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
    return not errors


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).parent/'data'/'thebranding.ai')
    raise SystemExit(0 if verify(parser.parse_args().root) else 1)
