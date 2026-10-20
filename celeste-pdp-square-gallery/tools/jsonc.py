# -*- coding: utf-8 -*-
"""Load a Shopify JSON template that may start with /* comments */."""
import json, re

def loads(txt):
    txt = re.sub(r"/\*.*?\*/", "", txt, flags=re.S)
    return json.loads(txt)

def load(path):
    return loads(open(path, encoding="utf-8").read())
