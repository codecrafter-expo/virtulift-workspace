"""Download an unchanged KaloRIP original, including multipart large files.

Usage: python retrieve-original.py 07 --output-dir ./originals
Requires Python 3 only. Verifies size and SHA-256 before saving the MP4.
"""
import argparse,hashlib,json,os,tempfile,urllib.request
from pathlib import Path
from urllib.parse import urlparse
HOST='https://leggings-ad-library.vercel.app'
def fetch(url):
    if urlparse(url).hostname!='leggings-ad-library.vercel.app':raise ValueError('Unexpected download host')
    return urllib.request.urlopen(url,timeout=120)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video_id');parser.add_argument('--output-dir',type=Path,default=Path('originals'))
    args=parser.parse_args()
    with fetch(HOST+'/data/kalorip.json') as response:data=json.load(response)
    video=next(v for v in data['videos'] if v['id']==args.video_id.zfill(2))
    args.output_dir.mkdir(parents=True,exist_ok=True);target=args.output_dir/Path(video['filename']).name
    if target.exists():
        with target.open('rb') as stream:actual=hashlib.file_digest(stream,'sha256').hexdigest()
        if actual==video['sha256']:print('Verified existing original:',target.resolve());return
        raise FileExistsError('A different file already exists: '+str(target))
    original=video['originalFile'];parts=original.get('parts') or [{'url':original['downloadUrl'],'bytes':video['bytes'],'sha256':video['sha256']}]
    digest=hashlib.sha256();total=0;temporary=None
    try:
        with tempfile.NamedTemporaryFile(dir=args.output_dir,suffix='.partial',delete=False) as output:
            temporary=Path(output.name)
            for index,part in enumerate(parts,1):
                print(f'Downloading original part {index}/{len(parts)}',flush=True);part_hash=hashlib.sha256();size=0
                with fetch(part['url']) as response:
                    while chunk:=response.read(1024*1024):output.write(chunk);digest.update(chunk);part_hash.update(chunk);size+=len(chunk)
                if size!=part['bytes'] or part_hash.hexdigest()!=part['sha256']:raise ValueError('Part verification failed')
                total+=size
        if total!=video['bytes'] or digest.hexdigest()!=video['sha256']:raise ValueError('Complete original verification failed')
        if target.exists():raise FileExistsError(target)
        os.replace(temporary,target);temporary=None
        print('Verified original saved:',target.resolve());print('SHA-256:',video['sha256'])
    finally:
        if temporary and temporary.exists():temporary.unlink()
if __name__=='__main__':main()
