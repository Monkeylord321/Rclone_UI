import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import subprocess
import threading

RCLONE_REMOTE = "gdrive:"  # change if your remote name is different


class RcloneGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Rclone Google Drive UI")
        self.root.geometry("800x600")

        self.create_widgets()

    def create_widgets(self):
        frame = tk.Frame(self.root)
        frame.pack(padx=10, pady=10, fill="x")

        tk.Label(frame, text="Remote Path (Google Drive):").grid(row=0, column=0, sticky="w")
        self.remote_entry = tk.Entry(frame, width=60)
        self.remote_entry.insert(0, RCLONE_REMOTE)
        self.remote_entry.grid(row=0, column=1, padx=5)

        tk.Label(frame, text="Local Path:").grid(row=1, column=0, sticky="w")
        self.local_entry = tk.Entry(frame, width=60)
        self.local_entry.grid(row=1, column=1, padx=5)

        tk.Button(frame, text="Browse", command=self.browse_local).grid(row=1, column=2)

        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="List Files", width=15, command=self.list_files).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="Upload", width=15, command=self.upload).grid(row=0, column=1, padx=5)
        tk.Button(btn_frame, text="Download", width=15, command=self.download).grid(row=0, column=2, padx=5)
        tk.Button(btn_frame, text="Sync → GDrive", width=15, command=self.sync_to_remote).grid(row=0, column=3, padx=5)
        tk.Button(btn_frame, text="Sync → Local", width=15, command=self.sync_to_local).grid(row=0, column=4, padx=5)

        tk.Label(self.root, text="Custom rclone command:").pack(anchor="w", padx=10)
        self.custom_cmd = tk.Entry(self.root)
        self.custom_cmd.pack(fill="x", padx=10)

        tk.Button(self.root, text="Run Custom Command", command=self.run_custom).pack(pady=5)

        self.output = scrolledtext.ScrolledText(self.root, height=20)
        self.output.pack(fill="both", expand=True, padx=10, pady=10)

    def browse_local(self):
        path = filedialog.askdirectory()
        if path:
            self.local_entry.delete(0, tk.END)
            self.local_entry.insert(0, path)

    def run_command(self, cmd):
        self.output.insert(tk.END, f"\n$ {' '.join(cmd)}\n")
        self.output.see(tk.END)

        def task():
            try:
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True
                )
                for line in process.stdout:
                    self.output.insert(tk.END, line)
                    self.output.see(tk.END)
                process.wait()
            except Exception as e:
                self.output.insert(tk.END, f"Error: {e}\n")

        threading.Thread(target=task, daemon=True).start()

    def list_files(self):
        remote = self.remote_entry.get()
        self.run_command(["rclone", "ls", remote])

    def upload(self):
        local = self.local_entry.get()
        remote = self.remote_entry.get()
        if not local:
            messagebox.showerror("Error", "Select a local path")
            return
        self.run_command(["rclone", "copy", local, remote, "-P"])

    def download(self):
        local = self.local_entry.get()
        remote = self.remote_entry.get()
        if not local:
            messagebox.showerror("Error", "Select a local path")
            return
        self.run_command(["rclone", "copy", remote, local, "-P"])

    def sync_to_remote(self):
        local = self.local_entry.get()
        remote = self.remote_entry.get()
        self.run_command(["rclone", "sync", local, remote, "-P"])

    def sync_to_local(self):
        local = self.local_entry.get()
        remote = self.remote_entry.get()
        self.run_command(["rclone", "sync", remote, local, "-P"])

    def run_custom(self):
        cmd = self.custom_cmd.get().strip()
        if not cmd.startswith("rclone"):
            messagebox.showerror("Error", "Command must start with 'rclone'")
            return
        self.run_command(cmd.split())


if __name__ == "__main__":
    root = tk.Tk()
    app = RcloneGUI(root)
    root.mainloop()
