"""Reproducible repair of the historical starter selections (maintainer only)."""
import json,pathlib
from hymn_parts import blocks,with_chorus,attach,structure
p=pathlib.Path(__file__).parent/'data/starter.json';rows=json.loads(p.read_text(encoding='utf-8'))
if any('parts' in h for h in rows):raise SystemExit('Repair already applied; refusing to repeat.')
for i,h in enumerate(rows):
    b=blocks(h['text']);t=h['title'].casefold();h['completeness']='Historical selection — completeness not checked'
    if h.get('version_label','').startswith('Short'):h['completeness']='Shortened selection'
    if t=='blessed assurance':
        verses=[b[0], 'Perfect submission, perfect delight,\nVisions of rapture now burst on my sight;\nAngels descending bring from above\nEchoes of mercy, whispers of love.', 'Perfect submission, all is at rest,\nI in my Saviour am happy and blest,\nWatching and waiting, looking above,\nFilled with his goodness, lost in his love.'];h=with_chorus(h,verses,b[1]);h['completeness']='Three-verse historical version with chorus';h['source']='https://hymnary.org/text/blessed_assurance_jesus_is_mine'
    elif t=='to god be the glory':
        verses=[b[0], 'O perfect redemption, the purchase of blood,\nTo every believer the promise of God;\nThe vilest offender who truly believes,\nThat moment from Jesus a pardon receives.', 'Great things he hath taught us, great things he hath done,\nAnd great our rejoicing through Jesus the Son;\nBut purer, and higher, and greater will be\nOur wonder, our transport, when Jesus we see.'];h=with_chorus(h,verses,b[1]);h['completeness']='Three-verse historical version with chorus';h['source']='https://hymnary.org/text/to_god_be_the_glory_great_things_he_hath'
    elif t=='and can it be':
        chorus='Amazing love! how can it be\nThat thou, my God, shouldst die for me?';b[0]='\n'.join(b[0].splitlines()[:-2]);h=with_chorus(h,b,chorus);h['completeness']='Four-verse selection' if h.get('version_of') else 'Five-verse historical selection with chorus'
    elif t=='the first nowell':
        chorus='\n'.join(b[0].splitlines()[-2:]);verses=['\n'.join(x.splitlines()[:-2]) for x in b];verses+=['This star drew nigh to the north-west,\nO’er Bethlehem it took its rest;\nAnd there it did both stop and stay,\nRight over the place where Jesus lay.', 'Then entered in those wise men three,\nFull reverently upon their knee,\nAnd offered there in his presence\nTheir gold and myrrh and frankincense.', 'Then let us all with one accord\nSing praises to our heavenly Lord,\nThat hath made heaven and earth of nought,\nAnd with his blood mankind hath bought.'];h=with_chorus(h,verses,chorus);h['completeness']='Six-verse traditional selection with refrain'
    elif t=='abide with me' and not h.get('version_of'):
        h['completeness']='Five-verse selection (not original eight)'
        extra=["Not a brief glance I beg, a passing word;\nBut as thou dwell'st with thy disciples, Lord,\nFamiliar, condescending, patient, free.\nCome not to sojourn, but abide with me.","Come not in terrors, as the King of kings,\nBut kind and good, with healing in thy wings;\nTears for all woes, a heart for every plea.\nCome, Friend of sinners, thus abide with me.","Thou on my head in early youth didst smile;\nAnd, though rebellious and perverse meanwhile,\nThou hast not left me, oft as I left thee.\nOn to the close, O Lord, abide with me."]
        v=dict(h,id=h['id']+'-eight',version_of=h['id'],version_label='Eight historical verses',completeness='Eight-verse historical transcription',text='\n\n'.join(b[:2]+extra+b[2:]));rows.append(v)
    if 'parts' not in h:h=attach(h,*structure(h['text']))
    rows[i]=h
p.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
