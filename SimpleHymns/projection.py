"""Shared measured renderer for private and live displays."""
import tkinter as tk
import tkinter.font as fonts

def fit(text,width,height,measure,linespace,max_size=100,margin=5):
    width=max(1,int(width*(1-2*margin/100)));height=max(1,int(height*(1-2*max(8,margin)/100)))
    for size in range(max_size,0,-1):
        lines=[]
        for line in text.split('\n'):
            current=''
            for word in line.split():
                if current and measure(current+' '+word,size)>width:
                    lines.append(current);current=word
                else:current=(current+' '+word).strip()
            lines.append(current)
        if max((measure(l,size) for l in lines),default=0)<=width and len(lines)*linespace(size)<=height:return size,'\n'.join(lines)
    return 1,text

class Screen(tk.Canvas):
    def __init__(self,parent,**kw):
        super().__init__(parent,highlightthickness=0,**kw);self.words='';self.ink='white';self.max_font=100;self.margin=5;self.font=fonts.Font(root=self,family='Arial',weight='normal',size=-20);self.bind('<Configure>',lambda e:self.draw())
    def configure(self,cnf=None,**kw):
        if 'max_font' in kw:self.max_font=int(kw.pop('max_font'))
        if 'margin' in kw:self.margin=int(kw.pop('margin'))
        if 'text' in kw:self.words=kw.pop('text')
        if 'fg' in kw:self.ink=kw.pop('fg')
        kw.pop('wraplength',None);kw.pop('font',None)
        result=super().configure(cnf,**kw);self.draw();return result
    config=configure
    def draw(self):
        self.delete('all');w=self.winfo_width();h=self.winfo_height()
        if not self.words or w<20 or h<20:return
        def measure(s,n):self.font.configure(size=-n);return self.font.measure(s)
        def line(n):self.font.configure(size=-n);return self.font.metrics('linespace')
        size,text=fit(self.words,w,h,measure,line,min(self.max_font,max(8,h//5)),self.margin)
        self.font.configure(size=-size)
        item=self.create_text(w/2,h/2,text=text,font=self.font,fill=self.ink,justify='center',anchor='center',width=max(1,int(w*(1-2*self.margin/100))))
        # Tk's actual rendered bounds can differ from font metrics (DPI and fallback glyphs).
        bounds=self.bbox(item)
        while bounds and size>1 and (bounds[0]<0 or bounds[1]<0 or bounds[2]>w or bounds[3]>h):
            size-=1;self.font.configure(size=-size);bounds=self.bbox(item)
