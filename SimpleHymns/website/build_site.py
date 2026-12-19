"""Build a static Pages website from a verified GitHub release response."""
import argparse,json,html,pathlib,re
def render(template,repository,release):
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repository):raise ValueError('Invalid repository')
    repo='https://github.com/'+repository
    assets={a['name'] for a in release.get('assets',[]) if isinstance(a,dict) and 'name' in a}
    tag=html.escape(str(release.get('tagName','')))
    def link(name,label,button=False):
        if name not in assets:return ''
        return '<a '+('class="button" ' if button else '')+'href="'+repo+'/releases/latest/download/'+name+'">'+label+'</a>'
    exe=link('SimpleHymns-Setup.exe','Download for Windows',True)
    portable=link('SimpleHymns-Windows.zip','Portable ZIP')
    if exe:status=exe+'<p class="muted">Release '+tag+'</p>'
    else:status='<p>The Windows installer has not been published yet. Please return after the release build finishes.</p>'
    if portable:status+='<p>'+portable+'</p>'
    updates='<div class="secondary">'+' '.join(filter(None,[link('SimpleHymns-Library.hymnupdate','Library update for USB'),link('SimpleHymns-Database.zip','SQLite database'),'<a href="'+repo+'/releases">All releases</a>']))+'</div>'
    return template.replace('REPOSITORY_URL',repo).replace('DOWNLOAD_STATUS',status).replace('UPDATE_LINKS',updates)
def main():
    p=argparse.ArgumentParser();p.add_argument('--repo',required=True);p.add_argument('--release',type=pathlib.Path,required=True);p.add_argument('--out',type=pathlib.Path,required=True);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    (a.out/'index.html').write_text(render(pathlib.Path(__file__).with_name('index.html').read_text(encoding='utf-8'),a.repo,json.loads(a.release.read_text(encoding='utf-8'))),encoding='utf-8')
    (a.out/'.nojekyll').touch()
if __name__=='__main__':main()
