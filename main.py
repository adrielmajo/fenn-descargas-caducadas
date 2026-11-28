"""Descargas caducadas: your Downloads folder by age (fresh, forgotten,
expired) with what each group weighs. Expired files go to the Recycle Bin
with two clicks, and "Ordenar" files the loose ones into folders by type
(with undo)."""
import datetime as dt
import json
import os
import shutil
import threading
import time

import sys

import fenn

for _s in (sys.stdin, sys.stdout, sys.stderr):  # Fenn speaks UTF-8 JSON
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass
import i18n
import win

app = fenn.Plugin()
cfg = {"caducado_dias": 30, **(app.load("config", {}) or {})}
OPTS = [14, 30, 60, 90]
FRESH = 7
DL = win.downloads_dir()

CATS = {
    "Imágenes": {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg", ".heic", ".avif", ".tif", ".tiff", ".ico", ".psd"},
    "Vídeos": {".mp4", ".mkv", ".mov", ".avi", ".webm", ".wmv", ".flv", ".m4v"},
    "Música": {".mp3", ".wav", ".flac", ".m4a", ".aac", ".ogg", ".opus", ".wma"},
    "Documentos": {".pdf", ".doc", ".docx", ".odt", ".rtf", ".txt", ".md", ".xls", ".xlsx", ".ods", ".csv",
                   ".ppt", ".pptx", ".odp", ".epub"},
    "Comprimidos": {".zip", ".rar", ".7z", ".tar", ".gz", ".xz", ".bz2", ".tgz", ".iso", ".img"},
    "Instaladores": {".exe", ".msi", ".msix", ".appx", ".appinstaller", ".apk", ".jar"},
    "Código": {".py", ".js", ".ts", ".json", ".html", ".css", ".lua", ".toml", ".yml", ".yaml", ".xml", ".sql",
               ".c", ".cpp", ".cs", ".java", ".sh", ".ps1", ".bat", ".cmd", ".ipynb"},
}
EN = {
    # folder names used by "sort by type"
    "Imágenes": "Images", "Vídeos": "Videos", "Música": "Music", "Documentos": "Documents",
    "Comprimidos": "Archives", "Instaladores": "Installers", "Código": "Code", "Otros": "Other",
    "Descargas": "Downloads",
    "{mem} caducados": "{mem} expired",
    "Todo fresco": "All fresh",
    "{n} elementos · {sub}": "{n} items · {sub}",
    "FRESCOS": "FRESH", "OLVIDADOS": "FORGOTTEN", "CADUCADOS": "EXPIRED",
    "< {d} días": "< {d} days", "{a}–{b} días": "{a}–{b} days", "> {d} días": "> {d} days",
    "Frescos": "Fresh", "Olvidados": "Forgotten", "Caducados": "Expired",
    "Clic: abrir": "Click: open",
    "Clic dos veces: a la papelera": "Click twice: Recycle Bin",
    "Pulsa otra vez para mandarlo a la papelera": "Click again to send it to the Recycle Bin",
    "sin abrir desde hace {t}": "not opened for {t}",
    " · carpeta": " · folder",
    "Nada en este grupo.": "Nothing in this group.",
    "¿Seguro? Pulsa otra vez": "Sure? Click again",
    "Caducados a la papelera ({mem})": "Expired to Recycle Bin ({mem})",
    "¿Ordenar? Pulsa otra vez": "Sort? Click again",
    "Ordenar por tipo": "Sort by type",
    "Deshacer el último orden": "Undo the last sort",
    "Abrir Descargas": "Open Downloads",
    "Caducado tras": "Expired after",
    "{d} días": "{d} days",
    "Volver a mirar": "Scan again",
    "Devueltos {n} archivos a su sitio.": "Moved {n} files back where they were.",
    "{n} elementos ({mem}) a la papelera.": "{n} items ({mem}) sent to the Recycle Bin.",
    "No se pudo mover todo a la papelera.": "Couldn't move everything to the Recycle Bin.",
    "Ordenados {n} archivos en carpetas por tipo. Puedes deshacerlo con ↺.":
        "Sorted {n} files into folders by type. You can undo it with ↺.",
    "{name} a la papelera.": "{name} sent to the Recycle Bin.",
    "No se pudo borrar {name}.": "Couldn't delete {name}.",
}
T = i18n.Lang(app, EN)
# sort folders in both languages, so switching language never re-sorts them
FOLDERS = set(CATS) | {"Otros"} | {EN[c] for c in list(CATS) + ["Otros"]}
PARTIAL = {".crdownload", ".part", ".tmp", ".download", ".partial", ".opdownload"}
UNDO = os.path.join(app.data_dir, "deshacer.json")

lock = threading.Lock()
data = {"files": [], "groups": {}, "at": 0.0}
pending = {"id": "", "until": 0.0}
note = {"text": "", "until": 0.0}
view = {"tab": 2}   # 0 frescos, 1 olvidados, 2 caducados


def say(t, s=6):
    note.update(text=t, until=time.time() + s)


_sizes = {}


def folder_size(path, mtime, limit=4000):
    hit = _sizes.get(path)
    if hit and hit[0] == mtime:
        return hit[1]
    total, n = 0, 0
    for root, _, files in os.walk(path):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
            n += 1
            if n > limit:
                break
        if n > limit:
            break
    _sizes[path] = (mtime, total)
    return total


def scan():
    now = time.time()
    exp = cfg["caducado_dias"] * 86400
    files = []
    try:
        entries = list(os.scandir(DL))
    except OSError:
        entries = []
    for e in entries:
        try:
            if e.name.startswith(".") or e.name.lower() == "desktop.ini":
                continue
            st = e.stat()
            is_dir = e.is_dir()
            if is_dir and e.name in FOLDERS:
                continue
            # st_ctime on Windows = when it was downloaded; st_atime = last opened (if tracked).
            used = max(st.st_ctime, st.st_atime if not is_dir else st.st_mtime)
            age = now - used
            size = folder_size(e.path, st.st_mtime) if is_dir else st.st_size
            g = 0 if age < FRESH * 86400 else 1 if age < exp else 2
            files.append({"name": e.name, "path": e.path, "size": size, "age": age, "dir": is_dir, "g": g})
        except OSError:
            pass
    groups = {g: {"n": 0, "size": 0} for g in range(3)}
    for f in files:
        groups[f["g"]]["n"] += 1
        groups[f["g"]]["size"] += f["size"]
    files.sort(key=lambda f: f["size"], reverse=True)
    with lock:
        data.update(files=files, groups=groups, at=now)


def category(name):
    ext = os.path.splitext(name)[1].lower()
    for c, exts in CATS.items():
        if ext in exts:
            return T(c)
    return T("Otros")


def unique(dest):
    if not os.path.exists(dest):
        return dest
    base, ext = os.path.splitext(dest)
    i = 2
    while os.path.exists(f"{base} ({i}){ext}"):
        i += 1
    return f"{base} ({i}){ext}"


def sort_files():
    moves = []
    now = time.time()
    for e in os.scandir(DL):
        try:
            if not e.is_file() or e.name.lower() == "desktop.ini" or e.name.startswith("."):
                continue
            if os.path.splitext(e.name)[1].lower() in PARTIAL or now - e.stat().st_mtime < 120:
                continue            # still downloading
            dest_dir = os.path.join(DL, category(e.name))
            os.makedirs(dest_dir, exist_ok=True)
            dest = unique(os.path.join(dest_dir, e.name))
            shutil.move(e.path, dest)
            moves.append([e.path, dest])
        except OSError:
            pass
    if moves:
        with open(UNDO, "w", encoding="utf-8") as f:
            json.dump({"at": now, "moves": moves}, f, ensure_ascii=False)
    return len(moves)


def undo_sort():
    try:
        with open(UNDO, encoding="utf-8") as f:
            moves = json.load(f)["moves"]
    except (OSError, ValueError, KeyError):
        return 0
    n = 0
    for src, dest in moves:
        try:
            if os.path.exists(dest) and not os.path.exists(src):
                shutil.move(dest, src)
                n += 1
        except OSError:
            pass
    for c in FOLDERS:
        d = os.path.join(DL, c)
        try:
            if os.path.isdir(d) and not os.listdir(d):
                os.rmdir(d)
        except OSError:
            pass
    os.remove(UNDO)
    return n


def armed(i):
    return pending["id"] == i and time.time() < pending["until"]


def draw():
    with lock:
        files, groups = list(data["files"]), dict(data["groups"])
    exp = cfg["caducado_dias"]
    g2 = groups.get(2, {"n": 0, "size": 0})
    app.tile(fenn.row([
        fenn.icon("download-simple", size=26, color="orange" if g2["size"] > 1 << 30 else "accent"),
        fenn.column([
            fenn.text(T("Descargas"), size="small", color="dim", bold=True),
            fenn.text(T("{mem} caducados", mem=win.size_txt(g2['size'])) if g2["n"] else T("Todo fresco"), wrap=False),
        ], gap=0),
    ], gap=8, align="center"))

    def card(g, title, sub, color):
        d = groups.get(g, {"n": 0, "size": 0})
        return fenn.card([
            fenn.text(title, size="small", color="dim", bold=True),
            fenn.text(win.size_txt(d["size"]), size="title", bold=True, color=color),
            fenn.text(T("{n} elementos · {sub}", n=d['n'], sub=sub), size="small", color="faint"),
        ], padding=10, gap=2)

    kids = []
    if time.time() < note["until"]:
        kids.append(fenn.card([fenn.text(note["text"], size="small", color="accent", wrap=True)], padding=8))
    kids.append(fenn.grid(3, [
        card(0, T("FRESCOS"), T("< {d} días", d=FRESH), "green"),
        card(1, T("OLVIDADOS"), T("{a}–{b} días", a=FRESH, b=exp), "yellow"),
        card(2, T("CADUCADOS"), T("> {d} días", d=exp), "red"),
    ], gap=8))
    kids.append(fenn.row([
        fenn.chips("tab", [T("Frescos"), T("Olvidados"), T("Caducados")], view["tab"]),
        fenn.spacer(),
        fenn.text(T("Clic: abrir") if view["tab"] < 2 else T("Clic dos veces: a la papelera"),
                  size="small", color="faint"),
    ], align="center"))
    shown = [f for f in files if f["g"] == view["tab"]][:25]
    if shown:
        rows = []
        for f in shown:
            key = "f:" + f["name"]
            sub = (T("Pulsa otra vez para mandarlo a la papelera") if armed(key) else
                   T("sin abrir desde hace {t}", t=win.ago(f['age'])) + (T(" · carpeta") if f["dir"] else ""))
            rows.append(fenn.item(key, f["name"], subtitle=sub, trailing=win.size_txt(f["size"]),
                                  icon="warning-circle" if armed(key) else ("folder" if f["dir"] else "file"),
                                  selected=armed(key)))
        kids.append(fenn.list_view(rows))
    else:
        kids.append(fenn.text(T("Nada en este grupo."), color="faint"))
    btns = []
    if g2["n"]:
        btns.append(fenn.button("purgar", icon="trash", primary=armed("purgar"),
                                label=(T("¿Seguro? Pulsa otra vez") if armed("purgar") else
                                       T("Caducados a la papelera ({mem})", mem=win.size_txt(g2['size'])))))
    btns.append(fenn.button("ordenar", icon="folders", primary=armed("ordenar"),
                            label=T("¿Ordenar? Pulsa otra vez") if armed("ordenar") else T("Ordenar por tipo")))
    if os.path.exists(UNDO):
        btns.append(fenn.button("deshacer", icon="arrow-counter-clockwise", tooltip=T("Deshacer el último orden")))
    btns += [fenn.spacer(), fenn.button("carpeta", icon="folder-open", tooltip=T("Abrir Descargas"))]
    kids.append(fenn.row(btns, align="center", gap=6))
    kids.append(fenn.divider())
    kids.append(fenn.row([
        fenn.text(T("Caducado tras"), size="small", color="dim"),
        fenn.chips("dias", [T("{d} días", d=d) for d in OPTS], OPTS.index(exp) if exp in OPTS else 1),
        fenn.spacer(),
        T.chips(),
    ], align="center", gap=8))
    app.page(fenn.column(kids, gap=8, scroll=True), actions=[
        {"id": "refrescar", "icon": "arrow-clockwise", "tooltip": T("Volver a mirar")}])


def run_bg(fn):
    def go():
        fn()
        scan()
        draw()
    threading.Thread(target=go, daemon=True).start()


@app.on_message("event")
def _(e):
    i = str(e.get("id", ""))
    if i == "tab":
        view["tab"] = e["value"]["index"]
    elif i == "dias":
        cfg["caducado_dias"] = OPTS[e["value"]["index"]]
        app.save("config", cfg)
        run_bg(lambda: None)
    elif i == "refrescar":
        run_bg(lambda: None)
    elif i == "carpeta":
        app.open(DL)
    elif i == "deshacer":
        run_bg(lambda: say(T("Devueltos {n} archivos a su sitio.", n=undo_sort())))
    elif i in ("purgar", "ordenar"):
        if armed(i):
            pending["id"] = ""
            if i == "purgar":
                def purge():
                    with lock:
                        victims = [f for f in data["files"] if f["g"] == 2]
                    ok = win.recycle([f["path"] for f in victims])
                    say(T("{n} elementos ({mem}) a la papelera.", n=len(victims),
                          mem=win.size_txt(sum(f['size'] for f in victims)))
                        if ok else T("No se pudo mover todo a la papelera."))
                run_bg(purge)
            else:
                run_bg(lambda: say(T("Ordenados {n} archivos en carpetas por tipo. Puedes deshacerlo con ↺.",
                                     n=sort_files())))
        else:
            pending.update(id=i, until=time.time() + 5)
    elif i.startswith("f:"):
        name = i[2:]
        with lock:
            f = next((x for x in data["files"] if x["name"] == name), None)
        if f and f["g"] < 2:
            app.open(f["path"])            # fresh/forgotten: a click just opens it
        elif f:
            if armed(i):
                pending["id"] = ""
                ok = win.recycle([f["path"]])
                say(T("{name} a la papelera.", name=name) if ok else T("No se pudo borrar {name}.", name=name))
                run_bg(lambda: None)
            else:
                pending.update(id=i, until=time.time() + 5)
    draw()


T.on_change(lambda: draw())


@app.on_message("page_open")
def _(m):
    draw()
    run_bg(lambda: None)


app.every(60, lambda: run_bg(lambda: None))
app.every(2, lambda: draw() if app.page_open and (time.time() < pending["until"] + 2
                                                   or time.time() < note["until"] + 2) else None)
draw()
run_bg(lambda: None)
app.run()
