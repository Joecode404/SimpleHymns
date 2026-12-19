"""SimpleHymns 1.0: offline volunteer presentation console."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog, colorchooser
import json, os, re, uuid, sqlite3, datetime, pathlib, urllib.request
import xml.etree.ElementTree as ET
import sys
import database_tools
import updates, library, sessions, calendar_ui, catalogue, seasonal
import hymn_search, session_editor, wizard, hymn_parts, quality
from projection import Screen
import unicodedata
from difflib import SequenceMatcher
ROOT=pathlib.Path(getattr(sys,'_MEIPASS',pathlib.Path(__file__).resolve().parent))
HOME=pathlib.Path(os.getenv('LOCALAPPDATA',str(pathlib.Path.home()/'.local/share')))/'SimpleHymns'
def slides(text):
    result=[]
    for block in re.split(r'\n\s*\n',text.strip()):
        if not block.strip():continue
        lines=[x.strip() for x in block.strip().splitlines()]; count=(len(lines)+5)//6
        # Balanced subdivisions avoid leaving a two-line orphan after a six-line slide.
        for i in range(count):result.append('\n'.join(lines[i*len(lines)//count:(i+1)*len(lines)//count]))
    return result
def normalise(s):
    verses=s.get('verses',[]); chorus=s.get('chorus',[])
    blocks=[]
    for v in verses:
        blocks.append('\n'.join(v) if isinstance(v,list) else str(v))
        if chorus: blocks.append('\n'.join(chorus))
    return {'id':'bhb-'+str(s['id']),'number':str(s['id']),'title':s['title'],'author':s.get('author',''),'rights':'Imported BHB; verify local lyric rights','text':'\n\n'.join(blocks)}
def key(text):
    text=unicodedata.normalize('NFKD',text.casefold()).replace('’',"'")
    return ''.join(c for c in text if c.isalnum())
def duplicate(a,b):
    if key(a['title'])==key(b['title']) or key(a['text'])==key(b['text']): return True
    x=key(a['text'].splitlines()[0]); y=key(b['text'].splitlines()[0])
    return len(x)>15 and x==y

def service_payload(items):
    return {'version':2,'format':'SimpleHymns service','date':datetime.date.today().isoformat(),'items':[validate(h) for h in items]}

def atomic(path,obj):
    path=pathlib.Path(path); tmp=path.with_suffix(path.suffix+'.tmp'); tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8',newline='\n'); tmp.replace(path)
def validate(h):
    if not isinstance(h,dict) or not all(isinstance(h.get(k),str) for k in ('id','title','text')) or not h['title'].strip() or not slides(h['text']): raise ValueError('Invalid hymn record')
    out={k:str(h.get(k,'')) for k in ('id','number','title','author','rights','text')} | {k:str(h[k]) for k in ('version_of','version_label','completeness','source','distinct_identity') if h.get(k)}
    if 'parts' in h and 'sequence' in h:
        parts,order=hymn_parts.get(h);out=hymn_parts.attach(out,parts,order)
    return out
class Store:
    def __init__(self,path):
        self.db=sqlite3.connect(path); self.db.execute('CREATE TABLE IF NOT EXISTS hymns (id TEXT PRIMARY KEY, data TEXT NOT NULL)'); self.db.commit()
    def put(self,h):
        h=validate(h)
        if catalogue.Index(self.all()).blocking(h): return False
        self.db.execute('INSERT OR REPLACE INTO hymns VALUES (?,?)',(h['id'],json.dumps(h))); self.db.commit(); return True
    def all(self): return sorted([json.loads(r[0]) for r in self.db.execute('SELECT data FROM hymns')],key=lambda h:h['title'].casefold())
    def delete(self,id): self.db.execute('DELETE FROM hymns WHERE id=?',(id,)); self.db.commit()
class App:
    def __init__(self,root):
        self.r=root; root.title('SimpleHymns 1.14 — Service planner'); root.geometry(f'{min(1200,root.winfo_screenwidth()-40)}x{min(760,root.winfo_screenheight()-100)}'); root.minsize(780,480)
        HOME.mkdir(parents=True,exist_ok=True); self.store=Store(HOME/'library.sqlite'); self.session=HOME/'current-service.json'; self.saved_folder=HOME/'services'; self.saved_folder.mkdir(exist_ok=True); self.service_date=datetime.date.today().isoformat(); self.service_name='Church service'; self.service_id=str(uuid.uuid4()); self.validator=validate; self.dirty=False
        self.recovery=True; self.queue=[]; self.live=[]; self.idx=0; self.hidden=True; self.out=None; self.bg='#101827'; self.fg='#ffffff'; self.font_limit=100; self.margin=5; self.drag=None
        if self.session.exists():
            try:
                saved=sessions.read(json.loads(self.session.read_text(encoding='utf-8')),validate); self.queue=saved['items']; self.service_date=saved['date']; self.service_name=saved['name']; self.service_id=saved['id']; self.dirty=True
            except Exception as e: messagebox.showwarning('Recovery',str(e))
        style=ttk.Style(); style.theme_use('clam'); style.configure('TButton',padding=7,font=('Segoe UI',12)); style.configure('TLabel',font=('Segoe UI',12)); style.configure('Live.TButton',font=('Segoe UI',14,'bold'),foreground='white',background='#17643b'); style.map('Live.TButton',background=[('active','#21834f')]); root.option_add('*Entry.font',('Segoe UI',13)); style.configure('Treeview',rowheight=28)
        root.configure(background='#f5f7f6')
        style.configure('TFrame',background='#f5f7f6')
        style.configure('TLabel',background='#f5f7f6',foreground='#20332b')
        style.configure('TCheckbutton',background='#f5f7f6',foreground='#20332b')
        style.configure('TButton',background='#ffffff',foreground='#20332b',bordercolor='#cbd5cf',lightcolor='#ffffff',darkcolor='#ffffff',relief='flat')
        style.map('TButton',background=[('active','#e2ece5'),('disabled','#edf0ee')],foreground=[('disabled','#68766e')])
        style.configure('Live.TButton',bordercolor='#17643b',lightcolor='#17643b',darkcolor='#17643b',relief='flat')
        style.map('Live.TButton',foreground=[('disabled','#68766e'),('!disabled','#ffffff')],background=[('disabled','#edf0ee'),('active','#21834f'),('!disabled','#17643b')])
        wizard.build(self)
        pack=updates.decode((ROOT/'data/library.hymnupdate').read_bytes())
        if library.version(self.store)=='Starter' or library.version(self.store)<pack['version']:
            if not database_tools.seed(self.store,ROOT/'data/catalogue.sqlite',pack):
                library.merge(self.store,pack,validate,duplicate)
            atomic(HOME/'official-library.hymnupdate',pack)
        self.refresh(); self.sync(changed=False); self.render(); root.protocol('WM_DELETE_WINDOW',self.close_app)
    def buttons(self,p,items):
        for label,cmd in items: ttk.Button(p,text=label,command=cmd,style='Live.TButton' if label=='SHOW ON SCREEN' else 'TButton').pack(fill='x',pady=2)
    def listbox(self,p,height=12):
        f=ttk.Frame(p); f.pack(fill='both',expand=True,pady=4); l=tk.Listbox(f,font=('Segoe UI',13),height=height,exportselection=False,activestyle='none'); s=ttk.Scrollbar(f,command=l.yview); l.configure(yscrollcommand=s.set); l.pack(side='left',fill='both',expand=True); s.pack(side='right',fill='y'); return l
    def search_changed(self):
        if getattr(self,'search_job',None):self.r.after_cancel(self.search_job)
        self.search_job=self.r.after(180,self.run_search)
    def refresh(self):
        self.search_index=hymn_search.Search(self.store.all()); self.run_search()
    def run_search(self):
        self.search_job=None
        matches=self.search_index.find(self.search.get(),self.category.get()); visible=[h for h in matches if not quality.hidden(h) or self.show_short.get()]; self.filtered=quality.preferred(visible); self.lib.delete(0,'end'); self.library_count.set(f'{len(self.filtered)} hymns • {len(matches)-len(visible)} short selections hidden')
        if self.filtered:self.lib.insert('end',*[f"{h['number']}  {h['title']}" + (" — "+h["version_label"] if h.get("version_label") else "") + (" [check wording]" if "not checked" in h.get("completeness","") else "") for h in self.filtered])
    def picklib(self): return self.filtered[self.lib.curselection()[0]] if self.lib.curselection() else None
    def selected(self): return self.order.curselection()[0] if self.order.curselection() else None
    def sync(self,i=None,changed=True):
        if changed: self.dirty=True
        self.label_service()
        self.order.delete(0,'end')
        for n,h in enumerate(self.queue):self.order.insert('end',f"{n+1}. {h['title']}")
        if self.queue:self.order.selection_set(min(i if i is not None else 0,len(self.queue)-1))
        
        if self.recovery and self.dirty and self.queue: atomic(self.session,self.payload())
        else: self.session.unlink(missing_ok=True)
        self.preview()
        if hasattr(self,"sync_mirrors"):self.sync_mirrors()
    def add(self):
        h=self.picklib()
        if h:self.queue.append(dict(h)); self.sync(len(self.queue)-1)
    def startdrag(self,e,kind):
        w=e.widget; self.drag=(kind,w.nearest(e.y)) if w.size() else None
    def drop(self,e):
        if not self.drag:return
        kind,i=self.drag; self.drag=None; x,y=e.x_root,e.y_root; w=self.order
        if not (w.winfo_rootx()<=x<=w.winfo_rootx()+w.winfo_width() and w.winfo_rooty()<=y<=w.winfo_rooty()+w.winfo_height()):return
        j=w.nearest(y-w.winfo_rooty()) if w.size() else 0
        if kind=='library' and i<len(self.filtered):self.queue.insert(j,dict(self.filtered[i])); self.sync(j)
        elif kind=='order' and i!=j and i<len(self.queue):self.queue.insert(j,self.queue.pop(i)); self.sync(j)
    def move(self,d):
        i=self.selected()
        if i is not None and 0<=i+d<len(self.queue):self.queue[i],self.queue[i+d]=self.queue[i+d],self.queue[i];self.sync(i+d)
    def remove(self):
        i=self.selected()
        if i is not None:self.queue.pop(i);self.sync(i)
    def preview(self):
        i=self.selected(); self.verses.delete(0,'end'); self.parts=slides(self.queue[i]['text']) if i is not None else []
        for n,s in enumerate(self.parts):self.verses.insert('end',f'{n+1}. {s.splitlines()[0]}')
        if self.parts:self.verses.selection_set(0)
        self.preview_text()
    def preview_text(self):
        s=self.verses.curselection(); self.previewbox.configure(text=self.parts[s[0]] if s and self.parts else '')
        if hasattr(self,'preview_status'):
            i=s[0] if s else 0; self.preview_status.set(f'Slide {i+1} of {len(self.parts)}' if self.parts else 'Select a hymn to review'); self.preview_prev.configure(state='normal' if i>0 else 'disabled'); self.preview_next.configure(state='normal' if i+1<len(self.parts) else 'disabled')
    def review_step(self,d):
        s=self.verses.curselection(); i=(s[0] if s else 0)+d
        if 0<=i<len(self.parts):self.verses.selection_clear(0,'end');self.verses.selection_set(i);self.preview_text()
    def go(self):
        i=self.selected()
        if i is None:return
        self.live_item=i; self.live=slides(self.queue[i]['text']); self.live_title=self.queue[i]['title']; self.idx=0 if self.page==4 else (self.verses.curselection()[0] if self.verses.curselection() else 0); self.hidden=False; self.render()
    def step(self,d):
        if not self.live:return
        target=self.idx+d
        if 0<=target<len(self.live):self.idx=target;self.render();return
        i=getattr(self,'live_item',0)+d
        if 0<=i<len(self.queue):
            was_blank=self.hidden;self.order.selection_clear(0,'end');self.order.selection_set(i);self.preview();self.sync_mirrors();self.go();self.hidden=was_blank;self.render()
            if d<0:self.idx=len(self.live)-1;self.render()
    def blank(self):self.hidden=not self.hidden;self.render()
    def colour(self):
        v=colorchooser.askcolor(self.bg)[1]
        if v:self.bg=v;self.render()
    def render(self):
        text=self.live[self.idx] if self.live and not self.hidden else ''; self.screen.configure(text=text,bg=self.bg,fg=self.fg,max_font=self.font_limit,margin=self.margin); self.status.set(('BLANK • ' if self.hidden else 'LIVE • ')+(f'{self.live_title} — {self.idx+1}/{len(self.live)}' if self.live else 'No slide'))
        if self.out and self.out.winfo_exists():self.output.configure(text=text,bg=self.bg,fg=self.fg,max_font=self.font_limit,margin=self.margin)
    def projector(self):
        if self.out and self.out.winfo_exists():self.out.lift();return
        self.out=tk.Toplevel(self.r);self.out.title('SimpleHymns — Projector (move to second screen, F11 fullscreen)');self.out.geometry('800x450');self.output=Screen(self.out,bg=self.bg);self.output.pack(fill='both',expand=True)
        from display_tools import place_projector
        place_projector(self.out)
        self.out.bind('<F11>',lambda e:self.out.attributes('-fullscreen',not bool(self.out.attributes('-fullscreen'))));self.out.bind('<Escape>',lambda e:self.out.attributes('-fullscreen',False));self.out.bind('<F8>',lambda e:self.blank());self.out.bind('<Right>',lambda e:self.step(1));self.out.bind('<Left>',lambda e:self.step(-1));self.render()
    def choose_version(self,replace=False):
        i=self.selected(); h=self.queue[i] if replace and i is not None else self.picklib() if not replace else None
        if not h:messagebox.showinfo('Choose a hymn','Select a hymn first.');return
        group=h.get('version_of') or h['id']; options=sorted([x for x in self.store.all() if (x.get('version_of') or x['id'])==group and (not quality.hidden(x) or self.show_short.get())],key=quality.rank,reverse=True)
        if not options:options=[h]
        w=tk.Toplevel(self.r);w.title('Choose wording version');w.geometry('760x560');w.transient(self.r);w.grab_set()
        ttk.Label(w,text=h['title'],font=('Segoe UI',18,'bold')).pack(pady=8);lst=self.listbox(w,height=5)
        for x in options:lst.insert('end',(x.get('version_label') or 'Original library wording')+' — '+x.get('completeness','Not checked'))
        box=Screen(w,bg=self.bg,height=220);box.pack(fill='both',expand=True,padx=8,pady=8)
        def show(e=None):
            ix=lst.curselection();box.configure(text=slides(options[ix[0]]['text'])[0] if ix else '')
        def use():
            ix=lst.curselection()
            if not ix:return
            if replace:self.queue[i]=dict(options[ix[0]]);self.sync(i)
            else:self.queue.append(dict(options[ix[0]]));self.sync(len(self.queue)-1)
            w.destroy()
        lst.bind('<<ListboxSelect>>',show);lst.selection_set(0);show();ttk.Button(w,text='Use selected version',command=use).pack(pady=8)
        def create_version():
            label=simpledialog.askstring('New wording version','Name this version (e.g. Church preferred wording):',parent=w)
            if not label or not label.strip():return
            ix=lst.curselection();original=options[ix[0]] if ix else h
            w.destroy();self.edit(dict(original,id=str(uuid.uuid4()),version_of=group,version_label=label.strip()))
        ttk.Button(w,text='Create local wording version',command=create_version).pack(pady=4)
        ttk.Button(w,text='Close',command=w.destroy).pack(pady=5)
    def edit(self,h=None):
        win=tk.Toplevel(self.r);win.title('Hymn editor');win.geometry('650x600'); fields={}
        for k in ('number','title','author','rights'):
            ttk.Label(win,text=k.title()).pack(anchor='w',padx=10); v=tk.StringVar(value=h.get(k,'') if h else '');fields[k]=v;ttk.Entry(win,textvariable=v).pack(fill='x',padx=10)
        ttk.Label(win,text='Lyrics / notice (blank line between verses)').pack(anchor='w',padx=10); t=tk.Text(win,wrap='word',font=('Segoe UI',12));t.pack(fill='both',expand=True,padx=10,pady=5);t.insert('1.0',h['text'] if h else '')
        def save():
            try:
                if not self.store.put(dict(h or {},id=h['id'] if h else str(uuid.uuid4()),text=t.get('1.0','end-1c'),completeness='Local wording — user supplied',**{k:v.get() for k,v in fields.items()})): raise ValueError('A hymn with this title or opening line already exists. Edit the existing hymn instead.')
                self.refresh();win.destroy()
            except Exception as e:messagebox.showerror('Cannot save',str(e),parent=win)
        ttk.Button(win,text='Save hymn',command=save).pack(pady=8)
    def delete(self):
        h=self.picklib()
        if h and messagebox.askyesno('Delete hymn',h['title']+'? Saved service copies are unaffected.'):self.store.delete(h['id']);self.refresh()
    def ingest(self,records):
        checked=[validate(h) for h in records]; index=catalogue.Index(self.store.all());added=0
        with self.store.db:
            for h in checked:
                if h['id'] in index.ids or index.blocking(h):continue
                self.store.db.execute('INSERT INTO hymns VALUES (?,?)',(h['id'],json.dumps(h)));index.add(h);added+=1
        self.refresh();messagebox.showinfo('Import',f'{added} added; {len(checked)-added} duplicate or possible variant records skipped. Existing hymns preserved.')
    def importfile(self):
        p=filedialog.askopenfilename(filetypes=[('Hymn files','*.json *.xml'),('All files','*')]);
        if not p:return
        try:
            if pathlib.Path(p).suffix.lower()=='.xml':
                from openlyrics_import import parse
                self.ingest([parse(p,str(uuid.uuid4()))])
            else:
                data=json.loads(pathlib.Path(p).read_text(encoding='utf-8')); self.ingest([normalise(h) if 'verses' in h else h for h in data])
        except Exception as e:messagebox.showerror('Import failed',str(e))
    def finish(self):
        self.create_dated(datetime.date.today().isoformat(),'Church service');self.show_page(0)
    def updates(self):
        w=tk.Toplevel(self.r);w.title('Manual updates');w.geometry('550x490');w.transient(self.r)
        status=tk.StringVar(value='Offline by default. Library: '+library.version(self.store))
        ttk.Label(w,text='Software and hymn updates',font=('Segoe UI',18,'bold')).pack(pady=12)
        ttk.Label(w,textvariable=status,wraplength=500).pack(pady=8)
        checked={}
        def check():
            if not messagebox.askyesno('Internet access','Connect to GitHub to check for updates now?',parent=w):return
            try:
                checked.clear();m,b=updates.manifest(json.loads((ROOT/'config.json').read_text()));checked.update(man=m,base=b)
                status.set('Available library: '+m['library_version']+' | Installed: '+library.version(self.store)+'\nAvailable software: '+m['software_version']+' | Installed: '+updates.VERSION)
            except Exception as e:messagebox.showerror('Check failed',str(e),parent=w)
        def apply(pack):
            # Validate before replacing the single previous backup.
            for h in pack['records']:validate(h)
            import sqlite3
            backup=sqlite3.connect(HOME/'previous-library.sqlite')
            try:self.store.db.backup(backup)
            finally:backup.close()
            a,c,k=library.merge(self.store,pack,validate,duplicate);atomic(HOME/'official-library.hymnupdate',pack);self.refresh();status.set('Library: '+library.version(self.store));messagebox.showinfo('Update complete',f'{a} added, {c} corrected, {k} preserved or skipped.',parent=w)
        def download():
            if not checked:messagebox.showinfo('Updates','Press Check for updates first.',parent=w);return
            if not messagebox.askyesno('Internet access','Download the official library now?',parent=w):return
            try:apply(updates.download(checked['man'],checked['base']))
            except Exception as e:messagebox.showerror('Update failed',str(e),parent=w)
        def import_usb():
            p=filedialog.askopenfilename(parent=w,filetypes=[('Library update','*.hymnupdate')])
            if p:
                try:apply(updates.decode(updates.read_bytes(p)))
                except Exception as e:messagebox.showerror('Update failed',str(e),parent=w)
        def export_usb():
            p=filedialog.asksaveasfilename(parent=w,defaultextension='.hymnupdate',initialfile='UK-hymns-'+library.version(self.store)+'.hymnupdate')
            if p:
                try:
                    source=HOME/'official-library.hymnupdate'
                    atomic(p,updates.decode((source if source.exists() else ROOT/'data/library.hymnupdate').read_bytes()));messagebox.showinfo('Export complete','Official library saved. Private hymns are not included.',parent=w)
                except Exception as e:messagebox.showerror('Export failed',str(e),parent=w)
        self.buttons(w,[('Check for updates',check),('Download hymn update',download),('Import library update from USB',import_usb),('Export library update to USB',export_usb),('Close',w.destroy)])
    def help(self):
        messagebox.showinfo('SimpleHymns help','1. Choose a date on the calendar.\n2. Choose hymns and arrange them.\n3. Review and edit wording privately.\n4. Save or export to USB.\n5. Present service: open projector, move to second display and press F11. Use Show on screen and Next slide.\n\nAll normal actions work offline.\n\nHymn research source: Hymnary.org at Calvin University (hymnary.org).')
    def manage(self):
        w=tk.Toplevel(self.r); w.title('Manage hymn library'); w.geometry('420x440')
        ttk.Label(w,text='Library tools',font=('Segoe UI',18,'bold')).pack(pady=10)
        self.buttons(w,[('New hymn / notice',lambda:self.edit()),('Edit selected hymn',lambda:self.edit(self.picklib()) if self.picklib() else None),('Delete selected hymn',self.delete),('Import hymn file',self.importfile),('Backup hymn library',self.backup),('Background colour',self.colour),('Close',w.destroy)])
    def save(self):
        w=tk.Toplevel(self.r); w.title('Save your service'); w.geometry('440x260'); w.transient(self.r)
        ttk.Label(w,text='Where would you like to save?',font=('Segoe UI',16,'bold')).pack(pady=15)
        def choose(usb=False):
            try:
                if usb:
                    folder=filedialog.askdirectory(parent=w,title='Select your USB drive (for example E: or F:)')
                    if not folder:return
                    p=pathlib.Path(folder)/(self.service_date+'-'+self.service_id+'.simplehymns')
                    if p.exists() and not messagebox.askyesno('Replace service?',f'{p.name} already exists. Replace it?',parent=w):return
                else:
                    p=self.saved_folder/(self.service_date+'-'+self.service_id+'.simplehymns')
                atomic(p,self.payload()); self.dirty=False; self.session.unlink(missing_ok=True); messagebox.showinfo('Service saved',f'Saved to:\n{p}\n\n'+('You may now safely eject your USB drive using Windows.' if usb else 'Your service includes all lyrics.'),parent=w);w.destroy()
                if usb and messagebox.askyesno('Finish service?', 'Close this service and remove its temporary recovery copy? Your USB file and hymn library will remain.'):
                    self.finish()
            except Exception as e:messagebox.showerror('Could not save',str(e),parent=w)
        def everything():
            folder=filedialog.askdirectory(parent=w,title='Choose USB folder for service and official library')
            if not folder:return
            try:
                dest=pathlib.Path(folder); service=dest/(self.service_date+'-'+self.service_id+'.simplehymns'); pack=dest/('UK-hymns-'+library.version(self.store)+'.hymnupdate')
                if (service.exists() or pack.exists()) and not messagebox.askyesno('Replace files?', 'Replace existing service or update files?',parent=w):return
                source=HOME/'official-library.hymnupdate'; official=updates.decode((source if source.exists() else ROOT/'data/library.hymnupdate').read_bytes())
                atomic(service,self.payload());atomic(pack,official);self.dirty=False;self.session.unlink(missing_ok=True);messagebox.showinfo('Export complete','Service and official library saved. Safely eject the USB drive.',parent=w);w.destroy()
                if messagebox.askyesno('Finish service?', 'Close the service and clear temporary data?'):self.finish()
            except Exception as e:messagebox.showerror('Export failed',str(e),parent=w)
        w.geometry('500x320')
        self.buttons(w,[('Save to this computer',choose),('Export to USB stick',lambda:choose(True)),('Export service and library to USB',everything),('Cancel',w.destroy)])
    def payload(self):
        return sessions.make(self.queue,self.service_date,self.service_name,self.service_id,validate)
    def label_service(self):
        if hasattr(self,'service_label'):self.service_label.set(datetime.date.fromisoformat(self.service_date).strftime('%A %d %B %Y')+'  —  '+self.service_name)
    def close_app(self):
        if self.confirm_replace():
            self.session.unlink(missing_ok=True); self.store.db.close(); self.r.destroy()
    def confirm_replace(self):
        return not self.dirty or messagebox.askyesno('Unsaved changes','Discard unsaved changes? Choose No to return and save first.')
    def create_dated(self,date,name):
        sessions.make([],date,name,str(uuid.uuid4()),validate); self.service_date=date;self.service_name=name;self.service_id=str(uuid.uuid4());self.queue=[];self.live=[];self.hidden=True;self.dirty=False;self.recovery=True;self.sync(changed=False);self.render();self.show_page(1)
    def open_payload(self,obj):
        obj=sessions.read(obj,validate);self.service_date=obj['date'];self.service_name=obj['name'];self.service_id=obj['id'];self.queue=obj['items'];self.live=[];self.hidden=True;self.dirty=False;self.recovery=True;self.sync(changed=False);self.render();self.show_page(4 if self.queue else 1)
    def load(self):
        p=filedialog.askopenfilename(filetypes=[('SimpleHymns service','*.simplehymns *.json'),('All files','*')])
        if p and self.confirm_replace():
            try:self.open_payload(json.loads(updates.read_bytes(p)))
            except Exception as e:messagebox.showerror('Cannot open',str(e))
    def new(self):
        if self.confirm_replace():self.finish()
    def backup(self):
        p=filedialog.asksaveasfilename(defaultextension='.json',initialfile='hymn-library-backup.json');
        if p:atomic(p,self.store.all())
if __name__=='__main__':
    root=tk.Tk();App(root);root.mainloop()
