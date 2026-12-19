"""Compact calendar with visible actions and explicit empty state."""
import calendar, datetime as dt
import tkinter as tk
from tkinter import ttk, simpledialog, messagebox
import sessions

def show(app,parent=None):
    w=tk.Toplevel(app.r) if parent is None else ttk.Frame(parent)
    if parent is None:w.title('Service calendar');w.geometry('660x480');w.transient(app.r)
    else:w.pack(fill='both',expand=True)
    selected=dt.date.fromisoformat(app.service_date); month=[selected.year,selected.month];day=[selected];matches=[]
    heading=tk.StringVar();current=tk.StringVar();empty=tk.StringVar()
    bar=ttk.Frame(w);bar.pack(fill='x',padx=8,pady=2)
    def shift(delta):
        y,m=month;n=y*12+m-1+delta;month[:]=[n//12,n%12+1];draw()
    ttk.Button(bar,text='Previous month',command=lambda:shift(-1)).pack(side='left')
    ttk.Label(bar,textvariable=heading,font=('Segoe UI',15,'bold')).pack(side='left',expand=True)
    ttk.Button(bar,text='Next month',command=lambda:shift(1)).pack(side='right')
    grid=ttk.Frame(w);grid.pack(fill='x',padx=8)
    actions=ttk.Frame(w);actions.pack(side='bottom',fill='x',padx=8,pady=4)
    ttk.Label(w,textvariable=current,font=('Segoe UI',13,'bold')).pack(pady=3)
    content=ttk.Frame(w);content.pack(fill='both',expand=True,padx=8)
    listing=tk.Listbox(content,font=('Segoe UI',12),height=2,exportselection=False)
    info=ttk.Label(content,textvariable=empty,anchor='center',wraplength=600)
    def select(d):
        day[0]=d;current.set(d.strftime('%A %d %B %Y'));matches[:]=sessions.list_day(app.saved_folder,d.isoformat(),app.validator)
        listing.delete(0,'end');info.pack_forget();listing.pack_forget()
        if matches:
            listing.pack(fill='both',expand=True)
            for _,s in matches:listing.insert('end',s['name']+' — '+str(len(s['items']))+' items')
            listing.selection_set(0)
        else:empty.set('No services planned for this date. Choose Create service to begin.');info.pack(fill='x',pady=8)
        open_button.configure(state='normal' if matches else 'disabled');draw()
    def draw():
        for child in grid.winfo_children():child.destroy()
        y,m=month;heading.set(dt.date(y,m,1).strftime('%B %Y'))
        for c,n in enumerate(('Mon','Tue','Wed','Thu','Fri','Sat','Sun')):
            grid.columnconfigure(c,weight=1,uniform='day');ttk.Label(grid,text=n,anchor='center').grid(row=0,column=c,sticky='ew')
        dates={p.name[:10] for p in app.saved_folder.glob('*.simplehymns')}
        for r,week in enumerate(calendar.monthcalendar(y,m),1):
            for c,n in enumerate(week):
                if n:
                    d=dt.date(y,m,n);chosen=d==day[0]
                    tk.Button(grid,text=str(n)+(' •' if d.isoformat() in dates else ''),bg='#17643b' if chosen else '#ffffff',fg='white' if chosen else '#20332b',activebackground='#dcebe0',activeforeground='#20332b',relief='flat',overrelief='flat',borderwidth=0,highlightthickness=0,font=('Segoe UI',11,'bold' if chosen else 'normal'),pady=3,command=lambda d=d:select(d)).grid(row=r,column=c,sticky='ew',padx=3,pady=2)
    def create():
        name=simpledialog.askstring('New service','Service name:',initialvalue='Sunday service',parent=w.winfo_toplevel())
        if name and name.strip() and app.confirm_replace():
            try:app.create_dated(day[0].isoformat(),name);w.destroy()
            except ValueError as e:messagebox.showerror('Cannot create service',str(e),parent=app.r)
    def proceed():
        if day[0].isoformat()==app.service_date and app.queue:app.show_page(1)
        else:create()
    app.calendar_continue=proceed
    def load():
        ix=listing.curselection()
        if ix and app.confirm_replace():app.open_payload(matches[ix[0]][1]);w.destroy()
    ttk.Button(actions,text='Create service',style='Live.TButton',command=create).pack(side='left',expand=True,fill='x',padx=3)
    open_button=ttk.Button(actions,text='Open saved service',command=load);open_button.pack(side='left',expand=True,fill='x',padx=3)
    if parent is None:ttk.Button(actions,text='Close',command=w.destroy).pack(side='left')
    listing.bind('<Double-Button-1>',lambda _:load());select(selected)
