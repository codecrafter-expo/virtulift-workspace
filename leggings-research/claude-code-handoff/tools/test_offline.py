"""Exercise a genuine cached fetch with networking forbidden and no credential."""
import argparse, hashlib, json, os, pathlib, tempfile
import library
original=library.ROOT
with tempfile.TemporaryDirectory(dir=original, prefix='offline-test-') as tmp:
    library.ROOT=pathlib.Path(tmp)
    os.environ.pop('FOREPLAY_API_KEY',None)
    params={'query':'offline-test','limit':1}
    endpoint='/api/discovery/ads'
    signature=hashlib.sha256(json.dumps([endpoint,params],sort_keys=True,separators=(',',':')).encode()).hexdigest()
    library.write(library.ROOT/'raw/api'/f'{signature}.json',{'metadata':{'processed_at':0},'data':[{'id':'test-ad','name':'Test Brand','description':'Exact primary text','headline':'Exact headline','running_duration':{'days':90}}]})
    def blocked(*args,**kwargs):raise AssertionError('Network must not be called on cache hit')
    library.urllib.request.urlopen=blocked
    library.fetch(argparse.Namespace(endpoint='discovery',params=json.dumps(params),gap=None,refresh=False))
    assert library.read(library.ROOT/'library.json',{})['test-ad']['primary_text_raw']=='Exact primary text'
    assert not (library.ROOT/'.coordinator.lock').exists()
    library.query(argparse.Namespace(text='test-ad',brand=None,format=None,limit=1,min_days=60,saved_only=False))
    print('PASS: cache hit worked without credentials or network; exact copy, ID search and lock cleanup verified.')
library.ROOT=original
