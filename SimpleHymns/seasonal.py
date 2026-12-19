"""Offline, multi-label suggestions; not an official hymnal index."""
import re
CATEGORIES=('All hymns','General worship','Advent','Christmas','Lent & Good Friday','Easter','Ascension','Pentecost','Harvest & thanksgiving','Weddings','Funerals & remembrance','Communion','Prayer & reflection','Methodist heritage','Notices')
RULES={
'Advent':r'long.expected|o come,? o come|advent|come, thou redeemer|on jordan',
'Christmas':r'herald angels|royal david|o come,? all ye faithful|silent night|bethlehem|manger|christmas|god rest you|first nowell|while shepherds|good king wenceslas|midnight clear|holly and the ivy|infant holy|joy to the world|realms of glory|winter.s snow|gladness men of old',
'Lent & Good Friday':r'wondrous cross|green hill|rock of ages|sacred head|were you there|beneath the cross|forty days|passion|calvary|crucified',
'Easter':r'risen today|thine be the glory|easter|risen lord|christ arose|day of resurrection|the strife is o.er|jesus lives|empty tomb',
'Ascension':r'ascension|hail the day|ascended|golden gates',
'Pentecost':r'holy ghost|holy spirit|spirit divine|come down,? o love divine|pentecost|spirit of god',
'Harvest & thanksgiving':r'harvest|plough|all good gifts|thank we all|thanksgiving|all things bright|praise god from whom',
'Weddings':r'perfect love|love divine|wedding|marriage',
'Funerals & remembrance':r'abide with me|nearer,? my god|be still,? my soul|lead,? kindly light|eternal father|lord.s my shepherd|o god,? our help|for all the saints|remembrance',
'Communion':r'break thou|bread of heaven|communion|let us break bread|bread of life|here,? o my lord',
'Prayer & reflection':r'prayer|take my life|dear lord and father|what a friend|just as i am|jesus,? lover|be thou my vision|sweet hour',
}
def categories(h):
    if h.get('id','').startswith('notice') or h.get('title','').casefold()=='welcome to church':return {'Notices'}
    title=h.get('title','').casefold(); text=h.get('text','').casefold(); author=h.get('author','').casefold()
    tags={k for k,p in RULES.items() if re.search(p,title+'\n'+text)}
    if 'wesley' in author:tags.add('Methodist heritage')
    if not tags.intersection(set(CATEGORIES[2:13])):tags.add('General worship')
    return tags

def select(rows,query='',category='All hymns'):
    q=query.casefold().strip()
    return [h for h in rows if (category=='All hymns' or category in categories(h)) and q in ' '.join(str(v) for v in h.values()).casefold()]
