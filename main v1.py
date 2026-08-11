import os
import subprocess
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


class SoftwareManagerApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Debian Software Manager")
        self.root.geometry("800x600")

        # Notebook (Tab Layout)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=5, pady=5)

        # Tab 1: Installed Apps
        self.uninstall_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.uninstall_tab, text=" Installed Software ")

        # Tab 2: Install New .deb Tab
        self.install_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.install_tab, text=" Install New (.deb) ")

        self.setup_uninstall_tab()
        self.setup_install_tab()

    def setup_uninstall_tab(self):
        # Top Bar: Search & Refresh
        top_frame = tk.Frame(self.uninstall_tab, bg="#f0f0f0")
        top_frame.pack(fill="x", padx=10, pady=5)

        tk.Label(
            top_frame, text="Search App:", font=("Arial", 10), bg="#f0f0f0"
        ).pack(side="left", padx=5)
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self.filter_installed_apps)
        tk.Entry(
            top_frame, textvariable=self.search_var, font=("Arial", 10), width=25
        ).pack(side="left", padx=5)

        tk.Button(
            top_frame,
            text="🔄 Refresh List",
            command=self.load_installed_apps,
            bg="#2196F3",
            fg="white",
            font=("Arial", 9, "bold"),
        ).pack(side="right", padx=5)

        # Middle Area: Treeview (Table)
        table_frame = tk.Frame(self.uninstall_tab)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("name", "version", "description")
        self.tree = ttk.Treeview(
            table_frame, columns=columns, show="headings", selectmode="browse"
        )

        self.tree.heading("name", text="Package Name")
        self.tree.heading("version", text="Version")
        self.tree.heading("description", text="Description")

        self.tree.column("name", width=220)
        self.tree.column("version", width=120)
        self.tree.column("description", width=400)

        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Double click event to uninstall directly
        self.tree.bind("<Double-1>", lambda event: self.uninstall_app())

        # Bottom Bar: Uninstall Button (Always Visible)
        bottom_frame = tk.Frame(self.uninstall_tab, bg="#e0e0e0", height=50)
        bottom_frame.pack(fill="x", side="bottom", padx=10, pady=10)

        tk.Button(
            bottom_frame,
            text="❌ Uninstall Selected Package",
            command=self.uninstall_app,
            bg="#f44336",
            fg="white",
            font=("Arial", 11, "bold"),
            padx=15,
            pady=5,
        ).pack(side="right", padx=10, pady=5)

        self.all_installed_packages = []
        self.load_installed_apps()

    def load_installed_apps(self):
        def fetch():
            for item in self.tree.get_children():
                self.tree.delete(item)

            cmd = [
                "dpkg-query",
                "-W",
                "-f=${Package}||${Version}||${Summary}\n",
            ]
            try:
                res = subprocess.run(
                    cmd, capture_output=True, text=True, check=True
                )
                lines = res.stdout.strip().split("\n")
                self.all_installed_packages = []

                for line in lines:
                    if "||" in line:
                        parts = line.split("||")
                        pkg_name = parts[0]
                        ver = parts[1]
                        desc = parts[2] if len(parts) > 2 else ""
                        self.all_installed_packages.append(
                            (pkg_name, ver, desc)
                        )

                self.update_treeview(self.all_installed_packages)
            except Exception as e:
                messagebox.showerror(
                    "Error", f"Failed to fetch packages: {str(e)}"
                )

        threading.Thread(target=fetch).start()

    def update_treeview(self, data_list):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for pkg in data_list:
            self.tree.insert("", "end", values=pkg)

    def filter_installed_apps(self, *args):
        query = self.search_var.get().lower()
        filtered = [
            pkg
            for pkg in self.all_installed_packages
            if query in pkg[0].lower() or query in pkg[2].lower()
        ]
        self.update_treeview(filtered)

    def uninstall_app(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning(
                "Warning", "Please select a software from the list first!"
            )
            return

        pkg_name = self.tree.item(selected_item[0])["values"][0]

        confirm = messagebox.askyesno(
            "Confirm Uninstall",
            f"Are you sure you want to uninstall '{pkg_name}'?",
        )
        if confirm:
            cmd = f"pkexec apt remove -y {pkg_name}"
            try:
                res = subprocess.run(
                    cmd, shell=True, capture_output=True, text=True
                )
                if res.returncode == 0:
                    messagebox.showinfo(
                        "Success",
                        f"'{pkg_name}' has been successfully uninstalled!",
                    )
                    self.load_installed_apps()
                else:
                    messagebox.showerror(
                        "Error", f"Uninstall Failed:\n{res.stderr}"
                    )
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def setup_install_tab(self):
        frame = ttk.Frame(self.install_tab)
        frame.pack(expand=True, fill="both", padx=30, pady=30)

        tk.Label(
            frame,
            text="Select a .deb File to Install",
            font=("Arial", 14, "bold"),
        ).pack(pady=20)

        self.deb_path_var = tk.StringVar()
        entry_frame = ttk.Frame(frame)
        entry_frame.pack(fill="x", pady=10)

        ttk.Entry(
            entry_frame, textvariable=self.deb_path_var, width=50
        ).pack(side="left", fill="x", expand=True, padx=(0, 10))
        ttk.Button(
            entry_frame, text="Browse .deb", command=self.browse_deb_file
        ).pack(side="right")

        tk.Button(
            frame,
            text="📥 Install Software Now",
            bg="#4CAF50",
            fg="white",
            font=("Arial", 11, "bold"),
            padx=10,
            pady=8,
            command=self.install_deb_package,
        ).pack(pady=30)

    def browse_deb_file(self):
        file = filedialog.askopenfilename(
            filetypes=[("Debian Package", "*.deb")]
        )
        if file:
            self.deb_path_var.set(file)

    def install_deb_package(self):
        deb_file = self.deb_path_var.get().strip()
        if not deb_file or not os.path.exists(deb_file):
            messagebox.showerror(
                "Error", "Please select a valid .deb file first!"
            )
            return

        cmd = f"pkexec apt install -y '{deb_file}'"
        messagebox.showinfo(
            "Installing",
            "Installation started! Please enter your password when prompted.",
        )

        def run_install():
            res = subprocess.run(
                cmd, shell=True, capture_output=True, text=True
            )
            if res.returncode == 0:
                messagebox.showinfo(
                    "Success", "Software installed successfully!"
                )
                self.deb_path_var.set("")
                self.load_installed_apps()
            else:
                messagebox.showerror(
                    "Installation Error",
                    f"Failed to install package:\n{res.stderr}",
                )

        threading.Thread(target=run_install).start()


if __name__ == "__main__":
    root = tk.Tk()
    app = SoftwareManagerApp(root)
    root.mainloop()
