"""Desktop UI; Python's standard Tkinter keeps installation lightweight."""
import tkinter as tk
from tkinter import ttk, messagebox
from protocols import uart, spi, i2c

BG, PANEL, FG, MUTED, ACCENT = '#101820', '#192630', '#e4edf2', '#9bb3bf', '#54d4c0'

class Simulator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Communication Protocol Simulator')
        self.geometry('1040x760'); self.minsize(720, 580); self.configure(bg=BG)
        style = ttk.Style(self); style.theme_use('clam')
        style.configure('.', background=PANEL, foreground=FG, font=('Segoe UI', 10))
        style.configure('TButton', padding=7); style.configure('TCombobox', fieldbackground=FG, foreground=BG)
        style.configure('TEntry', fieldbackground=FG, foreground=BG)
        style.configure('TNotebook', background=BG, borderwidth=0)
        style.map('TNotebook.Tab', background=[('selected', '#285768')])
        tk.Label(self, text='Communication Protocol Simulator', bg=BG, fg=FG, font=('Segoe UI', 23, 'bold')).pack(anchor='w', padx=22, pady=(18, 0))
        tk.Label(self, text='Interactive UART, SPI and I²C byte-level timing models', bg=BG, fg=MUTED, font=('Segoe UI', 11)).pack(anchor='w', padx=24, pady=(0, 14))
        self.tabs = ttk.Notebook(self); self.tabs.pack(fill='both', expand=True, padx=18, pady=(0,18))
        for protocol in ('UART', 'SPI', 'I²C'):
            self.build_tab(protocol)

    def build_tab(self, protocol):
        tab = ttk.Frame(self.tabs, padding=12); self.tabs.add(tab, text=protocol)
        settings = ttk.Frame(tab); settings.pack(fill='x')
        fields = {}
        def field(label, default, values=None, width=14):
            holder = ttk.Frame(settings); holder.pack(side='left', padx=(0, 12), pady=4)
            ttk.Label(holder, text=label).pack(anchor='w')
            var = tk.StringVar(value=default); fields[label] = var
            widget = ttk.Combobox(holder, textvariable=var, values=values, width=width, state='readonly') if values else ttk.Entry(holder, textvariable=var, width=width)
            widget.pack(anchor='w')
        field('Data (UTF-8)', 'Hello', width=18)
        if protocol == 'UART':
            field('Baud', '9600', ['9600','19200','38400','57600','115200'], 9)
            field('Parity', 'None', ['None','Even','Odd'], 8)
            field('Stop bits', '1', ['1','2'], 7)
        elif protocol == 'SPI':
            field('Mode', '0', ['0','1','2','3'], 6)
            field('Bit order', 'MSB', ['MSB','LSB'], 7)
            field('RX byte (hex)', 'A5', width=12)
        else:
            field('Address (hex)', '48', width=12)
            field('Device response', 'ACK', ['ACK','NACK'], 10)
        actions = ttk.Frame(tab); actions.pack(fill='x', pady=8)
        status = tk.StringVar(value='Ready')
        ttk.Label(actions, textvariable=status).pack(side='right')
        graph = tk.Canvas(tab, bg=BG, highlightthickness=0, height=220)
        graph.pack(fill='both', expand=True, pady=(2,0))
        scrollbar = ttk.Scrollbar(tab, orient='horizontal', command=graph.xview); scrollbar.pack(fill='x'); graph.configure(xscrollcommand=scrollbar.set)
        log_holder = ttk.Frame(tab); log_holder.pack(fill='both', expand=True, pady=(10,0))
        log = tk.Text(log_holder, height=10, bg=BG, fg=FG, insertbackground=FG, relief='flat', font=('Consolas', 10), wrap='word', state='disabled')
        log.pack(side='left', fill='both', expand=True)
        bar = ttk.Scrollbar(log_holder, command=log.yview); bar.pack(side='right', fill='y'); log.configure(yscrollcommand=bar.set)
        def write(text):
            log.configure(state='normal'); log.delete('1.0','end'); log.insert('1.0',text); log.configure(state='disabled')
        def send():
            try:
                data = fields['Data (UTF-8)'].get().encode('utf-8')
                if not 1 <= len(data) <= 64:
                    raise ValueError('Enter between 1 and 64 UTF-8 bytes.')
                if protocol == 'UART':
                    trace = uart(data,int(fields['Baud'].get()),fields['Parity'].get(),int(fields['Stop bits'].get()))
                elif protocol == 'SPI':
                    rx = int(fields['RX byte (hex)'].get(),16)
                    if not 0 <= rx <= 255: raise ValueError('RX must be a byte (00–FF).')
                    trace = spi(data,bytes([rx])*len(data),int(fields['Mode'].get()),fields['Bit order'].get()=='LSB')
                else:
                    trace = i2c(data,int(fields['Address (hex)'].get(),16),fields['Device response'].get()=='ACK')
                write(trace.log); self.draw(graph, trace); status.set(f'Simulated {len(data)} requested byte(s)')
            except ValueError as exc:
                messagebox.showerror('Invalid input', str(exc), parent=self)
        def clear():
            write(''); graph.delete('all'); graph.configure(scrollregion=(0,0,0,0)); status.set('Ready')
        ttk.Button(actions,text='Simulate transfer',command=send).pack(side='left', padx=(0,8))
        ttk.Button(actions,text='Clear',command=clear).pack(side='left')
        send()

    @staticmethod
    def draw(canvas, trace):
        canvas.delete('all'); canvas.xview_moveto(0)
        x0, step, row_h = 130, 17, 44
        n = max(map(len,trace.lanes.values())); width = x0+n*step+24; height = 30+len(trace.lanes)*row_h
        canvas.create_text(12,12,text=f'Logic trace — {trace.unit}',anchor='nw',fill=MUTED,font=('Segoe UI',10))
        for idx,(name,values) in enumerate(trace.lanes.items()):
            y = 41+idx*row_h
            canvas.create_text(10,y+8,text=name,anchor='w',fill=FG,font=('Consolas',10))
            for j in range(n+1):
                x=x0+j*step; canvas.create_line(x,y-3,x,y+23,fill='#24343e')
            points=[]
            for j,bit in enumerate(values):
                level=y if bit else y+20; x=x0+j*step
                points.extend([x,level,x+step,level])
            canvas.create_line(*points,fill=ACCENT,width=2)
        canvas.configure(scrollregion=(0,0,width,height))
