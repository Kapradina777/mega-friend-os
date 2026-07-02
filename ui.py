import tkinter as tk
import subprocess, json, os, threading, urllib.request, datetime

MEGAFRIEND_DIR = "/etc/megafriend"
CONFIG_PATH = f"{MEGAFRIEND_DIR}/core/config.json"
GIT = "/usr/bin/git"
GITEA_PUSH = "http://alex970150:d667f56f0ad54eadefd8619df3a1c57aeae22f9b@10.0.2.2:3000/alex970150/progress.git"
GITEA_PUSH_LOCAL = "http://alex970150:d667f56f0ad54eadefd8619df3a1c57aeae22f9b@localhost:3000/alex970150/progress.git"

def get_gitea_log():
    for url in [
        "http://localhost:3000/alex970150/progress/raw/branch/master/progress/log.json",
        "http://10.0.2.2:3000/alex970150/progress/raw/branch/master/progress/log.json"
    ]:
        try:
            with urllib.request.urlopen(url, timeout=3) as r:
                return json.loads(r.read())
        except:
            continue
    return None

GITEA_API_TOKEN = "d667f56f0ad54eadefd8619df3a1c57aeae22f9b"
GITEA_USER = "alex970150"
GITEA_REPO = "progress"
GITEA_FILE = "progress/log.json"

def push_via_api(log_data, message):
    """Push log.json directly via Gitea REST API — bypasses git mmap issue."""
    import base64
    content = base64.b64encode(json.dumps(log_data, indent=2).encode()).decode()
    for base in ["http://localhost:3000", "http://10.0.2.2:3000"]:
        try:
            # Get current file SHA
            get_url = f"{base}/api/v1/repos/{GITEA_USER}/{GITEA_REPO}/contents/{GITEA_FILE}"
            req = urllib.request.Request(get_url, headers={"Authorization": f"token {GITEA_API_TOKEN}"})
            with urllib.request.urlopen(req, timeout=5) as r:
                sha = json.loads(r.read())["sha"]
            # Update file
            body = json.dumps({"message": message, "content": content, "sha": sha}).encode()
            req2 = urllib.request.Request(get_url, data=body, method="PUT",
                                          headers={"Authorization": f"token {GITEA_API_TOKEN}",
                                                   "Content-Type": "application/json"})
            with urllib.request.urlopen(req2, timeout=10) as r:
                r.read()
            return True
        except:
            continue
    return False
OLLAMA_URL = "http://localhost:11434/api/generate"

BG = "#0a0a1a"
BG2 = "#0d0d2b"
ACCENT = "#00ffcc"
FG = "#e0e0ff"
BTN_BG = "#1a1a3a"
RED = "#ff4466"

def load_config():
    try:
        with open(CONFIG_PATH) as f:
            return json.load(f)
    except:
        return {"smysl": "Help me achieve unity and progress", "obeshanie": "Life"}

def get_git_log():
    try:
        log_path = f"{MEGAFRIEND_DIR}/progress/log.json"
        if not os.path.exists(log_path):
            return "No progress yet"
        with open(log_path) as f:
            log = json.load(f)
        lines = [f"{e['timestamp'][:19]} — {e['description']}" for e in reversed(log) if not e.get("deleted")]
        return "\n".join(lines) if lines else "No progress yet"
    except Exception as e:
        return f"Error: {e}"

def record_progress(description):
    try:
        log_path = f"{MEGAFRIEND_DIR}/progress/log.json"
        # Always get latest from Gitea first
        log = get_gitea_log()
        if log is None:
            log = []
            if os.path.exists(log_path):
                with open(log_path) as f:
                    log = json.load(f)
        entry = {"timestamp": datetime.datetime.now().isoformat(), "action": "PROGRESS", "description": description}
        log.append(entry)
        with open(log_path, "w") as f:
            json.dump(log, f, indent=2)
        os.chdir(MEGAFRIEND_DIR)
        push_via_api(log, f"PROGRESS — {description}")
        return True, "Recorded!"
    except Exception as e:
        return False, str(e)

def restore_progress():
    try:
        log = get_gitea_log()
        if log is None:
            return False, "Cannot reach Gitea"
        deleted = [e for e in log if e.get("deleted")]
        if not deleted:
            return False, "Nothing to restore"
        # Restore last deleted entry
        for e in reversed(log):
            if e.get("deleted"):
                e.pop("deleted")
                e.pop("deleted_at", None)
                break
        log_path = f"{MEGAFRIEND_DIR}/progress/log.json"
        with open(log_path, "w") as f:
            json.dump(log, f, indent=2)
        push_via_api(log, "RESTORE — last progress restored")
        return True, "Restored!"
    except Exception as e:
        return False, str(e)

def sync_progress():
    try:
        log = get_gitea_log()
        if log is None:
            return False, "Cannot reach Gitea"
        with open(f"{MEGAFRIEND_DIR}/progress/log.json", "w") as f:
            json.dump(log, f, indent=2)
        return True, "Progress synced!"
    except Exception as e:
        return False, str(e)

def delete_progress():
    try:
        log_path = f"{MEGAFRIEND_DIR}/progress/log.json"
        if not os.path.exists(log_path):
            return False, "Nothing to delete"
        with open(log_path) as f:
            log = json.load(f)
        active = [e for e in log if not e.get("deleted")]
        if not active:
            return False, "Nothing to delete"
        # Mark last active entry as deleted (soft delete — history preserved)
        for e in reversed(log):
            if not e.get("deleted"):
                e["deleted"] = True
                e["deleted_at"] = datetime.datetime.now().isoformat()
                break
        with open(log_path, "w") as f:
            json.dump(log, f, indent=2)
        os.chdir(MEGAFRIEND_DIR)
        push_via_api(log, "DELETE — last progress hidden")
        return True, "Deleted!"
    except Exception as e:
        return False, str(e)

class MegaFriendUI:
    def __init__(self, root):
        self.root = root
        cfg = load_config()
        root.title("MEGA FRIEND OS")
        root.configure(bg=BG)
        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()
        root.geometry(f"{sw}x{sh}+0+0")
        fs = max(10, sw // 100)
        fh = max(14, sw // 70)

        tk.Label(root, text="MEGA FRIEND OS", bg=BG, fg=ACCENT,
                 font=("DejaVu Sans", fh, "bold")).pack(pady=(10,2))
        tk.Label(root, text=f"PURPOSE: {cfg['smysl']}", bg=BG, fg=FG,
                 font=("DejaVu Sans", max(8, fs-2)), wraplength=sw-40).pack(pady=(0,8))

        panels = tk.Frame(root, bg=BG)
        panels.pack(fill=tk.BOTH, expand=True, padx=10, pady=4)

        left = tk.Frame(panels, bg=BG2)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0,5))
        tk.Label(left, text="PROGRESS", bg=BG2, fg=ACCENT,
                 font=("DejaVu Sans", fs, "bold")).pack(pady=6)
        self.progress_text = tk.Text(left, bg=BG2, fg=FG,
                                     font=("DejaVu Sans", fs-1), relief=tk.FLAT, state=tk.DISABLED)
        self.progress_text.pack(fill=tk.BOTH, expand=True, padx=6, pady=4)
        self.input_var = tk.StringVar()
        entry = tk.Entry(left, textvariable=self.input_var, bg=BTN_BG, fg=FG,
                         font=("DejaVu Sans", fs), relief=tk.FLAT, insertbackground=ACCENT)
        entry.pack(fill=tk.X, padx=6, ipady=8, pady=(0,4))
        entry.bind("<Return>", lambda e: self.on_record())
        btn_frame = tk.Frame(left, bg=BG2)
        btn_frame.pack(fill=tk.X, padx=6, pady=(0,8))
        tk.Button(btn_frame, text="RECORD", bg=BTN_BG, fg=ACCENT,
                  font=("DejaVu Sans", fs, "bold"), relief=tk.FLAT,
                  command=self.on_record).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2, ipady=6)
        tk.Button(btn_frame, text="SYNC", bg=BTN_BG, fg=ACCENT,
                  font=("DejaVu Sans", fs, "bold"), relief=tk.FLAT,
                  command=self.on_sync).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2, ipady=6)
        tk.Button(btn_frame, text="DELETE", bg=BTN_BG, fg=RED,
                  font=("DejaVu Sans", fs, "bold"), relief=tk.FLAT,
                  command=self.on_delete).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2, ipady=6)
        tk.Button(btn_frame, text="RESTORE", bg=BTN_BG, fg="#ffaa00",
                  font=("DejaVu Sans", fs, "bold"), relief=tk.FLAT,
                  command=self.on_restore).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2, ipady=6)

        right = tk.Frame(panels, bg=BG2)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5,0))
        tk.Label(right, text="MIND", bg=BG2, fg=ACCENT,
                 font=("DejaVu Sans", fs, "bold")).pack(pady=6)
        self.chat_text = tk.Text(right, bg=BG2, fg=FG, font=("DejaVu Sans", fs-1),
                                 relief=tk.FLAT, state=tk.DISABLED, wrap=tk.WORD)
        self.chat_text.pack(fill=tk.BOTH, expand=True, padx=6, pady=4)
        mind_input = tk.Frame(right, bg=BG2)
        mind_input.pack(fill=tk.X, padx=6, pady=(0,8))
        self.mind_var = tk.StringVar()
        mind_entry = tk.Entry(mind_input, textvariable=self.mind_var, bg=BTN_BG, fg=FG,
                              font=("DejaVu Sans", fs), relief=tk.FLAT, insertbackground=ACCENT)
        mind_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6)
        mind_entry.bind("<Return>", lambda e: self.on_ask())
        tk.Button(mind_input, text="ASK", bg=BTN_BG, fg=ACCENT,
                  font=("DejaVu Sans", fs, "bold"), relief=tk.FLAT,
                  command=self.on_ask).pack(side=tk.LEFT, padx=(4,0), ipadx=8, ipady=6)

        self.status_var = tk.StringVar(value="Ready")
        tk.Label(root, textvariable=self.status_var, bg=BG, fg=FG,
                 font=("DejaVu Sans", fs-1)).pack(pady=4)
        self.refresh()

    def refresh(self):
        log = get_git_log()
        self.progress_text.config(state=tk.NORMAL)
        self.progress_text.delete("1.0", tk.END)
        self.progress_text.insert(tk.END, log)
        self.progress_text.config(state=tk.DISABLED)

    def set_status(self, msg):
        self.status_var.set(msg)

    def chat_append(self, text):
        self.chat_text.config(state=tk.NORMAL)
        self.chat_text.insert(tk.END, text)
        self.chat_text.see(tk.END)
        self.chat_text.config(state=tk.DISABLED)

    def on_record(self):
        desc = self.input_var.get().strip()
        if not desc:
            self.set_status("Enter a description!")
            return
        self.input_var.set("")
        self.set_status("Recording...")
        def run():
            ok, msg = record_progress(desc)
            self.root.after(0, lambda: self.set_status(msg))
            if ok:
                self.root.after(0, self.refresh)
        threading.Thread(target=run, daemon=True).start()

    def on_sync(self):
        self.set_status("Syncing...")
        def run():
            ok, msg = sync_progress()
            self.root.after(0, lambda: self.set_status(msg))
            if ok:
                self.root.after(0, self.refresh)
        threading.Thread(target=run, daemon=True).start()

    def on_delete(self):
        self.set_status("Deleting...")
        def run():
            ok, msg = delete_progress()
            self.root.after(0, lambda: self.set_status(msg))
            if ok:
                self.root.after(0, self.refresh)
        threading.Thread(target=run, daemon=True).start()

    def on_restore(self):
        self.set_status("Restoring...")
        def run():
            ok, msg = restore_progress()
            self.root.after(0, lambda: self.set_status(msg))
            if ok:
                self.root.after(0, self.refresh)
        threading.Thread(target=run, daemon=True).start()

    def on_ask(self):
        prompt = self.mind_var.get().strip()
        if not prompt:
            return
        self.mind_var.set("")
        self.chat_append(f"[YOU]: {prompt}\n")
        def run():
            try:
                cfg = load_config()
                system = f"You are the Mind of MegaFriend OS. Purpose: {cfg['smysl']}. Promise: {cfg['obeshanie']}."
                data = json.dumps({"model": "phi3:mini", "prompt": f"{system}\n\n{prompt}", "stream": False}).encode()
                req = urllib.request.Request(OLLAMA_URL, data=data, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    resp = json.loads(r.read())["response"]
                self.root.after(0, lambda: self.chat_append(f"[MIND]: {resp}\n\n"))
            except Exception as e:
                self.root.after(0, lambda: self.chat_append(f"[MIND]: Error: {e}\n"))
        threading.Thread(target=run, daemon=True).start()

root = tk.Tk()
app = MegaFriendUI(root)
root.mainloop()
