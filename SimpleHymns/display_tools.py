"""Windows monitor selection; manual fallback on other platforms."""
import sys

def monitors():
    if sys.platform!='win32':return []
    import ctypes as c
    from ctypes import wintypes as w
    class Info(c.Structure):_fields_=[('cbSize',w.DWORD),('rcMonitor',w.RECT),('rcWork',w.RECT),('dwFlags',w.DWORD)]
    result=[]
    callback=c.WINFUNCTYPE(w.BOOL,w.HANDLE,w.HDC,c.POINTER(w.RECT),w.LPARAM)
    @callback
    def visit(handle,dc,rect,param):
        info=Info();info.cbSize=c.sizeof(info)
        if c.windll.user32.GetMonitorInfoW(handle,c.byref(info)):
            r=info.rcMonitor;result.append((r.left,r.top,r.right-r.left,r.bottom-r.top,bool(info.dwFlags&1)))
        return True
    c.windll.user32.EnumDisplayMonitors(None,None,visit,0);return result

def place_projector(window,monitor=None):
    try:
        choices=monitors();target=monitor or next((m for m in choices if not m[4]),None)
        if target:
            x,y,w,h,_=target
            # Windows positioning supports monitors left of the primary screen.
            import ctypes
            window.update_idletasks();hwnd=ctypes.windll.user32.GetParent(window.winfo_id()) or window.winfo_id()
            ctypes.windll.user32.SetWindowPos(hwnd,0,x,y,min(w,800),min(h,450),0x0014)
            return True
    except Exception:pass
    return False

def settings(app):
    import tkinter as tk
    from tkinter import ttk
    from projection import Screen
    w=tk.Toplevel(app.r);w.title('Projector settings and test');w.geometry('550x390')
    ttk.Label(w,text='Projector setup',font=('Segoe UI',18,'bold')).pack(pady=8)
    ttk.Label(w,text='Use Windows + P → Extend. Test opens a private preview first.',wraplength=500).pack()
    choices=monitors();cb=ttk.Combobox(w,state='readonly',values=[f'Display {i+1}: {m[2]} × {m[3]}'+(' (primary)' if m[4] else '') for i,m in enumerate(choices)]);cb.pack(fill='x',padx=8,pady=5)
    if choices:cb.current(next((i for i,m in enumerate(choices) if not m[4]),0))
    def choose():
        app.projector()
        if choices:place_projector(app.out,choices[cb.current()])
    ttk.Button(w,text='Open / move projector',command=choose).pack(pady=4)
    ttk.Button(w,text='Choose background colour',command=app.colour).pack(pady=4)
    controls=ttk.Frame(w);controls.pack(fill='x',padx=8)
    ttk.Label(controls,text='Maximum text size').pack(side='left');size=tk.IntVar(value=app.font_limit);ttk.Spinbox(controls,from_=24,to=150,textvariable=size,width=5).pack(side='left')
    ttk.Label(controls,text='Margins (%)').pack(side='left',padx=5);margin=tk.IntVar(value=app.margin);ttk.Spinbox(controls,from_=5,to=20,textvariable=margin,width=4).pack(side='left')
    def apply():
        try:
            app.font_limit=max(24,min(150,size.get()));app.margin=max(5,min(20,margin.get()));app.render();test.configure(max_font=app.font_limit,margin=app.margin)
        except (ValueError,tk.TclError):return
    ttk.Button(controls,text='Apply',command=apply).pack(side='right')
    test=Screen(w,bg='black',height=120);test.pack(fill='both',expand=True,padx=8,pady=4);test.configure(text='Projector test\nCheck that all words are readable.')
    ttk.Button(w,text='Close',command=w.destroy).pack(pady=4)
