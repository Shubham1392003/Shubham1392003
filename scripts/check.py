"""Check README references and SVG syntax before committing artwork."""
from pathlib import Path
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
from common import ROOT

root = Path(ROOT)
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images=set()
        self.links=set()
        self.targets=set()
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=="img" and d['src'].startswith('./'):
            self.images.add(d['src'][2:])
        if tag=="a":
            if d.get("href","").startswith("#"):
                self.links.add(d['href'][1:])
            if 'name' in d:
                self.targets.add(d['name'])

def check():
    doc=Links()
    doc.feed((root/'README.md').read_text(encoding='utf-8').replace('<!-- ARTWORK','').replace('ARTWORK -->',''))
    assert not doc.links-doc.targets,doc.links-doc.targets
    assert len(doc.images)>=6
    paths=list(root.glob("*.svg"))
    assert not doc.images-{p.name for p in paths}
    for path in paths:
        tree=ET.parse(path)
        ids=[el.attrib['id'] for el in tree.iter() if 'id' in el.attrib]
        assert len(set(ids))==len(ids),path
        for el in tree.iter():
            for val in el.attrib.values():
                if val.startswith('url(#'):
                    assert val[5:-1] in ids,(path,val)
            if 'keyTimes' in el.attrib:
                times=list(map(float,el.attrib['keyTimes'].split(';')))
                assert sorted(times)==times and times[0]==0 and times[-1]==1
                if 'values' in el.attrib:
                    assert len(times)==len(el.attrib['values'].split(';'))
                else:
                    assert len(times)==2 and 'from' in el.attrib and 'to' in el.attrib
    print(f"Verified {len(paths)} SVG files and {len(doc.links)} navigation links.")

if __name__=="__main__":
    check()
