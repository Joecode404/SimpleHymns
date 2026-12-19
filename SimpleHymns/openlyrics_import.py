"""OpenLyrics XML import preserving explicit verseOrder and repeat occurrences."""
import xml.etree.ElementTree as ET
from hymn_parts import attach

def parse(path,ident):
    root=ET.parse(path).getroot();title=root.find('.//{*}title')
    if title is None or not title.text:raise ValueError('OpenLyrics title missing')
    parts=[]
    for verse in root.findall('.//{*}verse'):
        name=verse.get('name') or 'v'+str(len(parts)+1)
        lines=[]
        for line in verse.findall('{*}lines'):
            # br elements mark line breaks; retain nested formatting text.
            def read(e):
                return (e.text or '')+''.join(('\n' if c.tag.split('}')[-1]=='br' else read(c))+(c.tail or '') for c in e)
            if read(line).strip():lines.append(read(line).strip())
        if lines:parts.append({'id':name,'label':('Chorus ' if name.lower().startswith('c') else 'Verse ' if name.lower().startswith('v') else 'Section ')+name[1:],'text':'\n'.join(lines)})
    order_element=root.find('.//{*}verseOrder')
    order=order_element.text.split() if order_element is not None and order_element.text else [p['id'] for p in parts]
    return attach(dict(id=ident,title=title.text,rights='Private import — verify lyric rights',completeness='Imported — check verse order against hymnal'),parts,order)
