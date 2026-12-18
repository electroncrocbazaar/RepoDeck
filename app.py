name='RepoDeck'
accent='#81ddff'
hint='Выбери папку репозитория или введи owner/repo для клонирования'

import tkinter as tk
from tkinter import filedialog, messagebox
import os, threading, queue, subprocess
from pathlib import Path

root = tk.Tk()
root.title(name)
root.geometry("850x550")
root.minsize(760,440)
bg = "#101421"
root.configure(bg=bg)
def label(value,size,color):
    tk.Label(root,text=value,bg=bg,fg=color,font=("Segoe UI",size,"bold")).pack(anchor="w",padx=24)
tk.Frame(root,height=20,bg=bg).pack()
label(name,23,accent)
label(hint,11,"#bcc8df")
field=tk.Entry(root,bg="#202b41",fg="white",insertbackground="white",relief="flat",font=("Segoe UI",13))
field.pack(fill="x",padx=24,pady=12,ipady=8)
bar=tk.Frame(root,bg=bg)
bar.pack(fill="x",padx=24)
out=tk.Text(root,bg="#171e30",fg="#e2e9ff",wrap="word",font=("Consolas",11),relief="flat",padx=16,pady=14,state="disabled")
out.pack(fill="both",expand=True,padx=24,pady=18)
def show(s,clear=True):
    out.config(state="normal")
    if clear: out.delete("1.0","end")
    out.insert("end",str(s)+"\n")
    out.see("end")
    out.config(state="disabled")
def button(title,fn):
    tk.Button(bar,text=title,command=fn,bg=accent,fg="#101421",font=("Segoe UI",10,"bold"),relief="flat",cursor="hand2",padx=12,pady=6).pack(side="left",padx=(0,8))
def change(s):
    if s:
        field.delete(0,"end")
        field.insert(0,s)
def run(fn,done=show):
    for b in bar.winfo_children(): b.config(state="disabled")
    field.config(state="disabled")
    q=queue.Queue()
    def worker():
        try: q.put((True,fn()))
        except Exception as e: q.put((False,str(e)))
    def poll():
        if q.empty(): return root.after(100,poll)
        ok,result=q.get()
        for b in bar.winfo_children(): b.config(state="normal")
        field.config(state="normal")
        if ok: done(result)
        else: show("Ошибка • "+result,False)
    threading.Thread(target=worker,daemon=True).start()
    poll()

import re
def git(folder,*args):
    p=subprocess.run(["git","--no-pager","-C",folder,*args],capture_output=True,encoding="utf8",errors="replace",env=dict(os.environ,GIT_TERMINAL_PROMPT="0"),creationflags=subprocess.CREATE_NO_WINDOW)
    if p.returncode: raise ValueError(p.stderr)
    return (p.stdout or p.stderr)[:60000] or "Нет изменений"
def check(*args):
    path=field.get().strip()
    run(lambda:git(path,*args))
def choose():
    path=filedialog.askdirectory()
    if path:
        change(path)
        check("status","-sb")
def clone():
    slug=field.get().strip().removesuffix(".git")
    if not re.fullmatch(r"[a-zA-Z0-9-]+/[\w.-]+",slug) or slug.split("/")[1] in (".",".."):
        return show("Пример • octocat/Hello-World")
    folder=filedialog.askdirectory()
    if folder:
        show("Клонирование…")
        run(lambda:git(folder,"clone","https://github.com/"+slug+".git"),lambda s:(change(str(Path(folder)/slug.split("/")[1])),show(s)))
button("Открыть",choose)
button("Клонировать",clone)
button("Статус",lambda:check("status","-sb"))
button("Ветки",lambda:check("branch","-v"))
button("История",lambda:check("log","-30","--oneline"))
button("Изменения",lambda:check("diff","--no-ext-diff","--no-textconv"))
show("Для начала открой локальный проект или введи имя публичного репозитория GitHub.")

root.mainloop()
