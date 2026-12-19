"""Private session preview and wording editor; no network or projector calls."""
import tkinter as tk
from tkinter import ttk, messagebox
from projection import Screen


def edited_item(item, text, validate):
    import hymn_parts
    if not text.strip():raise ValueError('Enter lyrics')
    if item.get('parts'):
        parts,order=hymn_parts.get(item);new=hymn_parts.blocks(text);lookup={p['id']:p for p in parts}
        if len(new)==len(order):
            updated=[];sequence=[];seen={}
            for k,words in zip(order,new):
                token=(k,words)
                if token not in seen:
                    ident='e'+str(len(updated)+1);seen[token]=ident;updated.append(dict(lookup[k],id=ident,text=words))
                sequence.append(seen[token])
            return validate(hymn_parts.attach(item,updated,sequence))
    return validate(dict(item, text=text.strip()))


def show(app, editing=False):
    i = app.selected()
    if i is None:
        messagebox.showinfo('Choose a hymn', 'Select an item in the service order first.', parent=app.r)
        return
    original = dict(app.queue[i])
    from app import slides, validate
    w = tk.Toplevel(app.r)
    w.title(('Edit wording — ' if editing else 'Preview — ') + original['title'])
    w.geometry('760x620'); w.minsize(600,480); w.transient(app.r); w.grab_set()
    outer = ttk.Frame(w,padding=12); outer.pack(fill='both',expand=True)
    ttk.Label(outer,text=original['title'],font=('Segoe UI',18,'bold'),wraplength=700).pack(anchor='w')
    ttk.Label(outer,text='Private preview — the congregation screen will not change.').pack(anchor='w',pady=5)
    text = None
    if editing:
        ttk.Label(outer,text='Edit the lyrics below. Leave a blank line between slides.').pack(anchor='w')
        text = tk.Text(outer,wrap='word',height=10,font=('Segoe UI',14),undo=True)
        text.pack(fill='both',expand=True,pady=5); text.insert('1.0',original['text'])
    idx = 0
    parts = slides(original['text'])
    screen = Screen(outer,bg=app.bg,height=220)
    screen.pack(fill='both',expand=True,pady=5,ipady=14)
    nav=ttk.Frame(outer);nav.pack(fill='x')
    status=tk.StringVar()
    def refresh(delta=0):
        nonlocal idx,parts
        parts=slides(text.get('1.0','end-1c') if text is not None else original['text'])
        idx=max(0,min(idx+delta,len(parts)-1))
        screen.configure(text=parts[idx] if parts else 'No lyrics entered')
        status.set(f'Slide {idx+1} of {len(parts)}' if parts else 'No slides')
        prev.configure(state='normal' if idx>0 else 'disabled')
        nxt.configure(state='normal' if idx+1<len(parts) else 'disabled')
    prev=ttk.Button(nav,text='Previous slide',command=lambda:refresh(-1));prev.pack(side='left')
    ttk.Label(nav,textvariable=status).pack(side='left',expand=True)
    nxt=ttk.Button(nav,text='Next slide',command=lambda:refresh(1));nxt.pack(side='right')
    footer=ttk.Frame(outer);footer.pack(fill='x',pady=8)
    def close():
        if text is not None and text.get('1.0','end-1c')!=original['text']:
            if not messagebox.askyesno('Discard changes?', 'Close without saving your wording changes?',parent=w):return
        w.destroy()
    if editing:
        def restore():
            text.delete('1.0','end');text.insert('1.0',original['text']);refresh()
        def save():
            try:
                updated=edited_item(original,text.get('1.0','end-1c'),validate)
                app.queue[i]=updated;app.sync(i);w.destroy()
            except (ValueError,OSError) as e:messagebox.showerror('Cannot save',str(e),parent=w)
        ttk.Button(footer,text='Restore opening wording',command=restore).pack(side='left')
        ttk.Button(footer,text='Save wording for this service',command=save).pack(side='right')
        text.bind('<KeyRelease>',lambda e:refresh())
        text.bind('<<Modified>>',lambda e:(text.edit_modified(False),refresh()) if text.edit_modified() else None)
    else:
        def edit():w.destroy();show(app,True)
        ttk.Button(footer,text='Edit wording',command=edit).pack(side='right')
    ttk.Button(footer,text='Cancel' if editing else 'Close preview',command=close).pack(side='left',padx=5)
    w.protocol('WM_DELETE_WINDOW',close);refresh()

def arrange(app):
    import hymn_parts
    from app import validate
    i=app.selected()
    if i is None:return
    original=app.queue[i];parts,order=hymn_parts.get(original);order=list(order)
    w=tk.Toplevel(app.r);w.title('Arrange verses and choruses');w.geometry('700x480');w.transient(app.r);w.grab_set()
    ttk.Label(w,text=original['title'],font=('Segoe UI',18,'bold')).pack(pady=5)
    ttk.Label(w,text='Select an occurrence to move or remove. Repeats are kept.').pack()
    footer=ttk.Frame(w);footer.pack(side='bottom',fill='x',pady=5)
    main=ttk.Frame(w);main.pack(fill='both',expand=True)
    lst=tk.Listbox(main,font=('Segoe UI',13),exportselection=False);lst.pack(side='left',fill='both',expand=True)
    screen=Screen(main,bg=app.bg,width=300,height=220);screen.pack(side='right',fill='both',expand=True)
    lookup={p['id']:p for p in parts}; choice=tk.StringVar(value=parts[0]['id'])
    def refresh(n=0):
        lst.delete(0,'end');lst.insert('end',*[f'{j+1}. {lookup[k]["label"]}' for j,k in enumerate(order)])
        if order:lst.selection_set(max(0,min(n,len(order)-1)))
        preview()
    def preview(e=None):
        ix=lst.curselection();screen.configure(text=lookup[order[ix[0]]]['text'] if ix else '')
    def move(d):
        ix=lst.curselection()
        if ix and 0<=ix[0]+d<len(order):j=ix[0];order[j],order[j+d]=order[j+d],order[j];refresh(j+d)
    def remove():
        ix=lst.curselection()
        if ix and len(order)>1:order.pop(ix[0]);refresh(ix[0])
    def repeat():
        ix=lst.curselection();j=ix[0] if ix else len(order)-1;order.insert(j+1,order[j]);refresh(j+1)
    def save():
        app.queue[i]=validate(hymn_parts.attach(original,parts,order));app.sync(i);w.destroy()
    lst.bind('<<ListboxSelect>>',preview)
    for label,cmd in [('Move up',lambda:move(-1)),('Move down',lambda:move(1)),('Repeat selected',repeat),('Remove',remove),('Restore order',lambda:(order.__setitem__(slice(None),hymn_parts.get(original)[1]),refresh()))]:ttk.Button(footer,text=label,command=cmd).pack(side='left',padx=2)
    bar=ttk.Frame(w);bar.pack(side='bottom',fill='x');labels=[p['label'] for p in parts];cb=ttk.Combobox(bar,values=labels,state='readonly');cb.current(0);cb.pack(side='left')
    def add():
        ix=lst.curselection();j=ix[0]+1 if ix else len(order);order.insert(j,parts[cb.current()]['id']);refresh(j)
    ttk.Button(bar,text='Insert section',command=add).pack(side='left');ttk.Button(bar,text='Save singing order',command=save).pack(side='right');ttk.Button(bar,text='Cancel',command=w.destroy).pack(side='right');refresh()
