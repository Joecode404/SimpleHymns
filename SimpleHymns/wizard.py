"""Step-by-step volunteer workflow; legacy application methods remain the storage engine."""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import calendar_ui, seasonal, session_editor
from projection import Screen

def build(a):
    r=a.r
    # Explicitly match every header surface: Windows themes can otherwise
    # paint individual labels with different backgrounds.
    bg='#f5f7f6'; ink='#20332b'
    header=tk.Frame(r,bg=bg,padx=16,pady=10);header.pack(fill='x')
    top=tk.Frame(header,bg=bg);top.pack(fill='x')
    tk.Label(top,text='SimpleHymns',font=('Segoe UI',24,'bold'),bg=bg,fg=ink).pack(side='left')
    for label,cmd in [('Help',a.help),('Updates',a.updates),('Open service / USB',a.load)]:
        ttk.Button(top,text=label,command=cmd).pack(side='right',padx=3)
    a.service_label=tk.StringVar();tk.Label(header,textvariable=a.service_label,font=('Segoe UI',12),bg=bg,fg='#52675b',anchor='w').pack(fill='x',pady=(5,0));a.label_service()
    a.page_title=tk.StringVar();tk.Label(header,textvariable=a.page_title,font=('Segoe UI',19,'bold'),bg=bg,fg=ink,anchor='w').pack(fill='x',pady=(4,0))
    tk.Frame(r,bg='#d6dfd9',height=1).pack(fill='x')
    nav=ttk.Frame(r,padding=(16,8));nav.pack(side='bottom',fill='x');body=ttk.Frame(r,padding=(16,8));body.pack(fill='both',expand=True)
    pages=[ttk.Frame(body) for _ in range(5)];a.page=0;a.pages=pages
    titles=['1 of 5 — Choose a date','2 of 5 — Choose hymns','3 of 5 — Review and edit','4 of 5 — Save or export','5 of 5 — Present service']
    mirrors=[]
    def choose_mirror(lst):
        sel=lst.curselection()
        if sel:
            a.order.selection_clear(0,'end');a.order.selection_set(sel[0]);a.preview()
    def sync_mirrors():
        for lst in mirrors:
            lst.delete(0,'end');lst.insert('end',*[f'{i+1}. {h["title"]}' for i,h in enumerate(a.queue)])
            if a.queue:lst.selection_set(a.selected() if a.selected() is not None else 0)
    a.sync_mirrors=sync_mirrors
    def page(n):
        if n<0 or n>=5:return
        if n>=2 and not a.queue:messagebox.showinfo('Choose hymns','Add at least one service item first.');return
        for p in pages:p.pack_forget()
        pages[n].pack(fill='both',expand=True);a.page=n;
        if n==0:
            for child in calendar_holder.winfo_children():child.destroy()
            calendar_ui.show(a,calendar_holder)
        a.page_title.set(titles[n]);sync_mirrors();a.preview();summary.set(f'{len(a.queue)} items ready to save.\nYour service includes all selected lyrics and wording changes.')
        back.configure(state='normal' if n else 'disabled');
        if n==0:forward.pack_forget()
        else:forward.pack(side='right')
        forward.configure(text=['Continue / create service →','Review wording →','Save or export →','Present service →',''][n],state='normal' if n<4 else 'disabled')
    a.show_page=page
    back=ttk.Button(nav,text='← Back',command=lambda:page(a.page-1));back.pack(side='left');forward=ttk.Button(nav,style='Live.TButton',command=lambda:(a.calendar_continue() if a.page==0 else page(a.page+1)));forward.pack(side='right')
    ttk.Button(nav,text='Home / calendar',command=lambda:page(0)).pack(side='left',padx=10)
    p=pages[0];ttk.Label(p,text='Select a date, then create a service or open a saved service.',font=('Segoe UI',14)).pack(anchor='w',pady=3);calendar_holder=ttk.Frame(p);calendar_holder.pack(fill='both',expand=True)
    # Use the persistent footer for continuing the current service.
    p=pages[1];panes=ttk.Panedwindow(p,orient='horizontal');panes.pack(fill='both',expand=True);left=ttk.Frame(panes,padding=8);right=ttk.Frame(panes,padding=8);panes.add(left,weight=3);panes.add(right,weight=2)
    ttk.Label(left,text='Search by title, number, author or lyrics').pack(anchor='w');a.search=tk.StringVar();a.search_entry=ttk.Entry(left,textvariable=a.search);a.search_entry.pack(fill='x',pady=5);a.search.trace_add('write',lambda *_:a.search_changed());r.bind('<Control-f>',lambda e:(page(1),a.search_entry.focus_set()))
    ttk.Button(left,text='Clear search',command=lambda:a.search.set('')).pack(anchor='w');a.category=tk.StringVar(value='All hymns');cb=ttk.Combobox(left,textvariable=a.category,values=seasonal.CATEGORIES,state='readonly',font=('Segoe UI',13));cb.pack(fill='x',pady=5);cb.bind('<<ComboboxSelected>>',lambda e:a.run_search());a.show_short=tk.BooleanVar(value=False);ttk.Checkbutton(left,text='Show short / unchecked selections',variable=a.show_short,command=a.run_search).pack(anchor='w');a.library_count=tk.StringVar();ttk.Label(left,textvariable=a.library_count).pack(anchor='w');a.lib=a.listbox(left);a.lib.bind('<Double-Button-1>',lambda e:a.add());a.lib.bind('<ButtonPress-1>',lambda e:a.startdrag(e,'library'),add='+');a.lib.bind('<ButtonRelease-1>',a.drop,add='+')
    a.buttons(left,[('Add selected hymn →',a.add),('Choose wording version…',a.choose_version),('Manage hymn library…',a.manage)])
    ttk.Label(right,text='Your service order',font=('Segoe UI',16,'bold')).pack(anchor='w');a.order=a.listbox(right);a.order.bind('<<ListboxSelect>>',lambda e:a.preview());a.order.bind('<ButtonPress-1>',lambda e:a.startdrag(e,'order'),add='+');a.order.bind('<ButtonRelease-1>',a.drop,add='+');a.buttons(right,[('Move up',lambda:a.move(-1)),('Move down',lambda:a.move(1)),('Remove selected item',a.remove)])
    def split(p):
        p.columnconfigure(0,weight=2,uniform='review');p.columnconfigure(1,weight=3,uniform='review');p.rowconfigure(0,weight=1);l=ttk.Frame(p,padding=8);l.grid(row=0,column=0,sticky='nsew');rr=ttk.Frame(p,padding=8);rr.grid(row=0,column=1,sticky='nsew');return l,rr
    l,rr=split(pages[2]);ttk.Label(l,text='Select an item to review').pack(anchor='w');review=a.listbox(l);mirrors.append(review);review.bind('<<ListboxSelect>>',lambda e:choose_mirror(review));a.buttons(l,[('Preview all slides',lambda:session_editor.show(a)),('Edit wording',lambda:session_editor.show(a,True)),('Arrange verses and choruses',lambda:session_editor.arrange(a)),('Choose another version',lambda:a.choose_version(True))]);ttk.Label(rr,text='Private preview — not live').pack(anchor='w');a.previewbox=Screen(rr,bg='#101827',width=1,height=1);a.previewbox.pack(fill='both',expand=True);a.verses=tk.Listbox(rr,exportselection=False);a.verses.bind('<<ListboxSelect>>',lambda e:a.preview_text()); controls=ttk.Frame(rr);controls.pack(fill='x',pady=8);a.preview_status=tk.StringVar();a.preview_prev=ttk.Button(controls,text='Previous slide',command=lambda:a.review_step(-1));a.preview_prev.pack(side='left');a.preview_next=ttk.Button(controls,text='Next slide',command=lambda:a.review_step(1));a.preview_next.pack(side='right');ttk.Label(controls,textvariable=a.preview_status).pack(side='left',expand=True)
    p=pages[3];summary=tk.StringVar();ttk.Label(p,textvariable=summary,font=('Segoe UI',16),wraplength=800).pack(pady=20);a.buttons(p,[('Save locally / export to USB',a.save),('Review again',lambda:page(2))]);ttk.Label(p,text='Export includes only this service. The church can open it without the internet.',wraplength=800).pack(pady=20)
    l,rr=split(pages[4]);ttk.Label(l,text='Service order').pack(anchor='w');liveorder=a.listbox(l);mirrors.append(liveorder);liveorder.bind('<<ListboxSelect>>',lambda e:choose_mirror(liveorder));a.buttons(l,[('Open projector window',a.projector),('Projector settings / test',lambda:__import__('display_tools').settings(a)),('SHOW ON SCREEN',a.go),('Previous slide',lambda:a.step(-1)),('Next slide',lambda:a.step(1)),('Blank / restore screen',a.blank)]);a.status=tk.StringVar(value='Ready • output blank');ttk.Label(rr,textvariable=a.status).pack(anchor='w');a.screen=Screen(rr,bg='#101827',width=1,height=1);a.screen.pack(fill='both',expand=True);ttk.Label(rr,text='Choose a hymn, then Show on screen. Next slide advances through the service.',wraplength=460).pack(pady=10)
    r.bind('<F8>',lambda e:a.blank() if a.page==4 else None);r.bind('<F5>',lambda e:a.go() if a.page==4 else None);r.bind('<Right>',lambda e:a.step(1) if a.page==4 and not isinstance(r.focus_get(),(tk.Entry,ttk.Entry,tk.Text)) else None);r.bind('<Left>',lambda e:a.step(-1) if a.page==4 and not isinstance(r.focus_get(),(tk.Entry,ttk.Entry,tk.Text)) else None)
    page(0)
