import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import tkinter.font as tkfont
import string
import shutil
import subprocess
import ctypes # For Windows drive space

def get_all_drives():
    drives = []
    for letter in string.ascii_uppercase:
        drive = f"{letter}:\\"
        if os.path.exists(drive):
            drives.append(drive)
    return drives

def get_drive_label(path):
    if path.endswith(':\\'):
        return path
    return os.path.basename(os.path.normpath(path)) or path

def format_size(size_in_bytes):
    if size_in_bytes is None:
        return ""
    mb = size_in_bytes / (1024 * 1024)
    if mb >= 1000:
        return f"{mb/1024:.2f} GB"
    else:
        return f"{mb:.2f} MB"

class FolderTreeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Folder Space Analyzer")
        self.geometry("1200x800")

        # --- Style Configuration (Unchanged) ---
        style = ttk.Style(self)
        bigfont = tkfont.Font(family="Segoe UI", size=16)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("Treeview",
                        font=bigfont,
                        rowheight=32,
                        background="#f7faff",
                        fieldbackground="#f7faff",
                        foreground="#222",
                        bordercolor="#b3c6e0",
                        borderwidth=1)
        style.map("Treeview",
                  background=[('selected', '#b3e0ff')],
                  foreground=[('selected', '#1a237e')])
        style.configure("Treeview.Heading",
                        font=("Segoe UI", 15, "bold"),
                        background="#e0e0e0",
                        foreground="#444",
                        borderwidth=1)
        style.layout("Treeview.Heading", [
            ('Treeheading.cell', {'sticky': 'nswe'}),
            ('Treeheading.border', {'sticky': 'nswe', 'children': [
                ('Treeheading.padding', {'sticky': 'nswe', 'children': [
                    ('Treeheading.image', {'side': 'right', 'sticky': ''}),
                    ('Treeheading.text', {'sticky': 'we'})
                ]})
            ]})
        ])

        # --- Main Frame and Treeview ---
        self.drive_frame = tk.LabelFrame(self, text="Drives", font=("Segoe UI", 16, "bold"), padx=10, pady=10, bd=3, relief=tk.GROOVE, fg="#111", bg="#e3f2fd")
        self.drive_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # --- MODIFICATION: Added "raw_size" and "mod_date" columns for sorting ---
        self.tree = ttk.Treeview(self.drive_frame, columns=("fullpath", "used", "raw_size", "mod_date"), show="tree headings")
        
        self.tree.heading("#0", text="Folder/Drive")
        self.tree.heading("used", text="Used Space")
        
        self.tree.column("#0", width=600)
        self.tree.column("used", width=250, anchor=tk.CENTER)
        
        # Hide the new columns, as they are only for internal sorting logic
        self.tree.column("fullpath", width=0, stretch=False)
        self.tree.column("raw_size", width=0, stretch=False)
        self.tree.column("mod_date", width=0, stretch=False)
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.bind("<Double-1>", self.on_expand)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.bind("<Button-3>", self.on_right_click)

        self.drives = get_all_drives()
        for drive in self.drives:
            self.insert_folder('', drive, calculate_size=False, tree=self.tree)
        self.drive_trees = {drive: self.tree for drive in self.drives}

        self.space_bars = {}

        # --- Menu Bar (Unchanged) ---
        self.menubar = tk.Menu(self)
        filemenu = tk.Menu(self.menubar, tearoff=0)
        filemenu.add_command(label="Open Folder", command=self.open_folder)
        self.menubar.add_cascade(label="File", menu=filemenu)
        cut_menu = tk.Menu(self.menubar, tearoff=0)
        cut_menu.add_command(label="Cut", command=self.cut_file)
        self.menubar.add_cascade(label="Cut", menu=cut_menu)
        copy_menu = tk.Menu(self.menubar, tearoff=0)
        copy_menu.add_command(label="Copy", command=self.copy_file)
        self.menubar.add_cascade(label="Copy", menu=copy_menu)
        paste_menu = tk.Menu(self.menubar, tearoff=0)
        paste_menu.add_command(label="Paste", command=self.paste_file)
        self.menubar.add_cascade(label="Paste", menu=paste_menu)
        delete_menu = tk.Menu(self.menubar, tearoff=0)
        delete_menu.add_command(label="Delete", command=self.delete_file)
        self.menubar.add_cascade(label="Delete", menu=delete_menu)
        self.config(menu=self.menubar)

        # For cut/copy/paste
        self.clipboard_file = None
        self.clipboard_action = None

        # --- Status Bar (Unchanged) ---
        self.status_var = tk.StringVar()
        status_frame = tk.Frame(self, bg="#1976d2")
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        self.status_bar = tk.Label(status_frame, textvariable=self.status_var, anchor='w', font=("Segoe UI", 14), relief=tk.SUNKEN, bg="#1976d2", fg="#fff")
        self.status_bar.pack(fill=tk.X, side=tk.LEFT, expand=True)
        refresh_btn = tk.Button(status_frame, text="⟳ Refresh", font=("Segoe UI", 12, "bold"), bg="#b3e0ff", fg="#1a237e", relief=tk.RAISED, command=self.refresh_app, cursor="hand2")
        refresh_btn.pack(side=tk.RIGHT, padx=8, pady=2)


    # --- MODIFICATION: Added the core sorting logic ---
    def sort_tree_items(self, parent_item, key, reverse):
        """Sorts the children of a given tree item based on a key."""
        tree = self.get_focused_tree()
        if not tree:
            return

        children = tree.get_children(parent_item)
        items_to_sort = []
        
        for child_id in children:
            if key == 'name':
                sort_val = tree.item(child_id, 'text').lower()
            elif key == 'size':
                # Use the raw_size column for accurate numerical sorting
                try:
                    sort_val = float(tree.set(child_id, 'raw_size'))
                except (ValueError, TypeError):
                    sort_val = -1 # Put items with no size info at the bottom
            elif key == 'date':
                # Use the mod_date column (timestamp) for sorting
                try:
                    sort_val = float(tree.set(child_id, 'mod_date'))
                except (ValueError, TypeError):
                    sort_val = -1
            else:
                return # Invalid key

            items_to_sort.append((sort_val, child_id))

        # Sort the list
        items_to_sort.sort(key=lambda x: x[0], reverse=reverse)

        # Reorder the items in the treeview
        for i, (_, child_id) in enumerate(items_to_sort):
            tree.move(child_id, parent_item, i)
        
        self.status_var.set(f"Sorted by {key} {'descending' if reverse else 'ascending'}.")


    def insert_folder(self, parent, path, calculate_size=True, tree=None):
        if tree is None:
            tree = self.tree
        
        is_drive = path in self.drives
        used_bytes, total_bytes, mod_date = 0, 1, 0
        used_str = "Click to Expand"

        try:
            mod_date = os.path.getmtime(path)
        except OSError:
            mod_date = 0
            
        if is_drive:
            label = "🖴 " + get_drive_label(path)
            used_bytes, total_bytes = self.get_drive_space(path)
            if calculate_size:
                 used_str = format_size(used_bytes)
        else: # Is a folder
            label = "📁 " + get_drive_label(path)
            if calculate_size:
                used_bytes, _ = self.get_folder_space(path)
                used_str = format_size(used_bytes)
        
        # --- MODIFICATION: Pass raw_size and mod_date to the values tuple ---
        node = tree.insert(parent, 'end', text=label, values=(path, used_str, used_bytes, mod_date), open=False)

        if is_drive and not hasattr(self, 'spacebar_canvas'):
            self.spacebar_canvas = tk.Canvas(self.drive_frame, height=30, bg='#e3f2fd', highlightthickness=0, bd=0)
            self.spacebar_canvas.pack(fill=tk.X, padx=40, pady=(0, 10))
            self.space_bars = {}
        if is_drive:
            free_bytes = total_bytes - used_bytes
            self.draw_space_bar(path, used_bytes, free_bytes)

        if self.has_subfolders(path) or self.has_files(path):
            tree.insert(node, 'end') # Dummy child for expand arrow
        
        tree.item(node, open=False)
        return node
    
    def on_expand(self, event):
        """
        Event handler for expanding a tree node (double-click).
        Loads only immediate subfolders and files (lazy loading, BFS style).
        """
        tree = event.widget
        item = tree.focus()
        if not tree.get_children(item):  # Already expanded
            return

        path = tree.set(item, "fullpath")
        # Remove all children (including dummy)
        tree.delete(*tree.get_children(item))

        # Only get immediate subfolders and files
        subfolders = self.get_subfolders(path)
        files = self.get_files(path)

        for subfolder in subfolders:
            if not self.has_node(item, subfolder, tree=tree):
                node = self.insert_folder(item, subfolder, calculate_size=False, tree=tree)
                # Add dummy child for expand arrow if subfolder has children
                if self.has_subfolders(subfolder) or self.has_files(subfolder):
                    tree.insert(node, 'end')

        for file_path in files:
            if not self.has_node(item, file_path, tree=tree):
                filename = os.path.basename(file_path)
                try:
                    size_bytes = os.path.getsize(file_path)
                    mod_date = os.path.getmtime(file_path)
                except OSError:
                    size_bytes = 0
                    mod_date = 0
                except PermissionError:
                    size_bytes = 0
                    mod_date = 0
                label = "📄 " + filename
                tree.insert(item, 'end', text=label, values=(file_path, format_size(size_bytes), size_bytes, mod_date), open=False)

    # --- MODIFICATION: Enhanced on_right_click to include sorting ---
    def on_right_click(self, event):
        """
        Event handler for right-click context menu on tree items.
        Builds the menu dynamically based on file/folder type.
        """
        tree = event.widget
        item = tree.identify_row(event.y)
        if not item:
            return

        tree.selection_set(item)
        path = tree.set(item, "fullpath")
        
        # Build context menu dynamically
        menu = tk.Menu(self, tearoff=0, bg="#e3f2fd", fg="#1976d2", activebackground="#b3e0ff", activeforeground="#1a237e")
        menu.add_command(label="Copy Path", command=self.copy_path)
        menu.add_command(label="Open in Explorer", command=self.open_in_explorer)
        menu.add_separator()
        menu.add_command(label="Delete", command=self.delete_file)

        # Add file/folder specific options
        if os.path.isfile(path):
            menu.add_separator()
            menu.add_command(label="Cut", command=self.cut_file)
            menu.add_command(label="Copy", command=self.copy_file)
        
        if os.path.isdir(path):
            menu.add_separator()
            menu.add_command(label="Paste", state=tk.NORMAL if self.clipboard_file else tk.DISABLED, command=self.paste_file)
            # Add Scan option for drives and folders
            menu.add_command(label="Scan", command=lambda: self.scan_folder(item, path))
            # Add the 'Sort by' submenu for folders/drives
            if tree.get_children(item) or not tree.item(item, 'open'):
                sort_menu = tk.Menu(menu, tearoff=0)
                menu.add_cascade(label="Sort by", menu=sort_menu)
                # Lambda functions capture the current item, key, and order
                sort_menu.add_command(label="Name (A-Z)", command=lambda i=item: self.sort_tree_items(i, 'name', False))
                sort_menu.add_command(label="Name (Z-A)", command=lambda i=item: self.sort_tree_items(i, 'name', True))
                sort_menu.add_separator()
                sort_menu.add_command(label="Size (Largest First)", command=lambda i=item: self.sort_tree_items(i, 'size', True))
                sort_menu.add_command(label="Size (Smallest First)", command=lambda i=item: self.sort_tree_items(i, 'size', False))
                sort_menu.add_separator()
                sort_menu.add_command(label="Date (Newest First)", command=lambda i=item: self.sort_tree_items(i, 'date', True))
                sort_menu.add_command(label="Date (Oldest First)", command=lambda i=item: self.sort_tree_items(i, 'date', False))

        # Show the popup menu
        menu.tk_popup(event.x_root, event.y_root)
        menu.grab_release()

    def scan_folder(self, item, path):
        """
        Scan the selected drive or folder, calculate its used space, and update the 'Used' column in the treeview.
        For folders, also scan and update the used size for all immediate subfolders, loading them if necessary.
        """
        self.status_var.set(f"Scanning: {path} ...")
        self.update_idletasks()
        if path in self.drives:
            # Scan drive space (unchanged)
            used_bytes, total_bytes = self.get_drive_space(path)
            used_str = format_size(used_bytes)
            self.tree.set(item, "used", used_str)
            self.tree.set(item, "raw_size", used_bytes)
            self.status_var.set(f"Scanned drive: {path} | Used: {used_str}")
        else:
            # Scan folder space
            used_bytes, _ = self.get_folder_space(path)
            used_str = format_size(used_bytes)
            self.tree.set(item, "used", used_str)
            self.tree.set(item, "raw_size", used_bytes)
            label = "📁 " + get_drive_label(path)
            self.tree.item(item, text=label)
            self.status_var.set(f"Scanned: {path} | Used: {used_str}")

            # Ensure immediate subfolders are loaded in the tree
            subfolders = self.get_subfolders(path)
            for subfolder in subfolders:
                # Check if subfolder node exists, if not, insert it
                found = False
                for child in self.tree.get_children(item):
                    child_path = self.tree.set(child, "fullpath")
                    if child_path == subfolder:
                        found = True
                        child_id = child
                        break
                if not found:
                    used_b, _ = self.get_folder_space(subfolder)
                    used_s = format_size(used_b)
                    label = "📁 " + get_drive_label(subfolder)
                    mod_date = 0
                    try:
                        mod_date = os.path.getmtime(subfolder)
                    except OSError:
                        mod_date = 0
                    child_id = self.tree.insert(item, 'end', text=label, values=(subfolder, used_s, used_b, mod_date), open=False)
                    if self.has_subfolders(subfolder) or self.has_files(subfolder):
                        self.tree.insert(child_id, 'end')
                else:
                    used_b, _ = self.get_folder_space(subfolder)
                    used_s = format_size(used_b)
                    self.tree.set(child_id, "used", used_s)
                    self.tree.set(child_id, "raw_size", used_b)

    def get_drive_space(self, drive):
        """Returns (used, total) in BYTES."""
        try:
            if os.name == 'nt':
                free_bytes = ctypes.c_ulonglong(0)
                total_bytes = ctypes.c_ulonglong(0)
                ctypes.windll.kernel32.GetDiskFreeSpaceExW(ctypes.c_wchar_p(drive), None, ctypes.byref(total_bytes), ctypes.byref(free_bytes))
                used = total_bytes.value - free_bytes.value
                total = total_bytes.value
                return used, total
            else: # For Linux/Mac
                st = os.statvfs(drive)
                total = st.f_blocks * st.f_frsize
                free = st.f_bavail * st.f_frsize
                used = total - free
                return used, total
        except Exception:
            return 0, 1
            
    def get_folder_space(self, path):
        """Returns (total_size in BYTES, 0)."""
        total_size = 0
        try:
            for dirpath, dirnames, filenames in os.walk(path):
                for f in filenames:
                    fp = os.path.join(dirpath, f)
                    try:
                        total_size += os.path.getsize(fp)
                    except OSError:
                        pass
        except Exception:
            pass
        return total_size, 0 # Second value is unused, kept for tuple consistency

    def draw_space_bar(self, drive, used_bytes, free_bytes):
        # Convert to MB for display formatting
        used_mb = used_bytes / (1024*1024)
        total_mb = (used_bytes + free_bytes) / (1024*1024)

        if drive in self.space_bars:
            for item in self.space_bars[drive].values(): self.spacebar_canvas.delete(item)
            
        total = used_bytes + free_bytes
        percent = used_bytes / total if total > 0 else 0
        width = 400
        idx = self.drives.index(drive) if drive in self.drives else 0
        x0, y0, bar_height = 20 + idx * 420, 5, 20
        used_width = int(width * percent)
        
        used_rect = self.spacebar_canvas.create_rectangle(x0, y0, x0 + used_width, y0 + bar_height, fill='#e57373', outline='#b71c1c', width=2)
        free_rect = self.spacebar_canvas.create_rectangle(x0 + used_width, y0, x0 + width, y0 + bar_height, fill='#81c784', outline='#1b5e20', width=2)
        text = self.spacebar_canvas.create_text(x0 + width // 2, y0 + bar_height // 2, text=f"{drive} Used: {format_size(used_bytes)} / Total: {format_size(used_bytes + free_bytes)}", font=("Segoe UI", 13, "bold"), fill="#1a237e")
        self.space_bars[drive] = {'used': used_rect, 'free': free_rect, 'text': text}

    def on_select(self, event):
        tree = event.widget
        item = tree.focus()
        if not item: return
        path = tree.set(item, "fullpath")
        used = tree.set(item, "used")
        self.status_var.set(f"Selected: {path} | Used: {used}")
    
    # --- Other methods (refresh, file operations, etc.) are mostly unchanged ---
    # --- Note: All size functions now work with BYTES internally ---
    # --- and use format_size() for display. This change has been made ---
    # --- in get_drive_space, get_folder_space, and on_expand. ---
    
    def refresh_app(self):
        for widget in self.drive_frame.winfo_children():
            widget.destroy()
        if hasattr(self, 'spacebar_canvas'):
            self.spacebar_canvas.destroy()
            del self.spacebar_canvas
        self.space_bars = {}
        # --- MODIFICATION: Recreate treeview with correct columns ---
        self.tree = ttk.Treeview(self.drive_frame, columns=("fullpath", "used", "raw_size", "mod_date"), show="tree headings")
        self.tree.heading("#0", text="Folder/Drive")
        self.tree.heading("used", text="Used Space")
        self.tree.column("#0", width=600)
        self.tree.column("used", width=250, anchor=tk.CENTER)
        self.tree.column("fullpath", width=0, stretch=False)
        self.tree.column("raw_size", width=0, stretch=False)
        self.tree.column("mod_date", width=0, stretch=False)
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.bind("<Double-1>", self.on_expand)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.bind("<Button-3>", self.on_right_click)
        self.drives = get_all_drives()
        for drive in self.drives:
            self.insert_folder('', drive, calculate_size=False, tree=self.tree)
        self.drive_trees = {drive: self.tree for drive in self.drives}
        self.status_var.set("Refreshed to initial state.")

    def delete_file(self):
        tree = self.get_focused_tree()
        if not tree: return
        item = tree.focus()
        if not item: return
        path = tree.set(item, "fullpath")
        if not os.path.exists(path):
            self.status_var.set("File/Folder does not exist.")
            return
        if messagebox.askyesno("Delete", f"Are you sure you want to delete:\n{path}"):
            try:
                if os.path.isfile(path):
                    os.remove(path)
                else:
                    shutil.rmtree(path)
                self.status_var.set(f"Deleted: {path}")
                tree.delete(item) # Remove from tree without full refresh
            except Exception as e:
                self.status_var.set(f"Delete failed: {e}")

    def cut_file(self):
        tree = self.get_focused_tree()
        if not tree: return
        item = tree.focus()
        if not item: return
        path = tree.set(item, "fullpath")
        self.clipboard_file = path
        self.clipboard_action = 'cut'
        self.status_var.set(f"Cut: {path}")

    def copy_file(self):
        tree = self.get_focused_tree()
        if not tree: return
        item = tree.focus()
        if not item: return
        path = tree.set(item, "fullpath")
        self.clipboard_file = path
        self.clipboard_action = 'copy'
        self.status_var.set(f"Copied: {path}")

    def paste_file(self):
        if not self.clipboard_file or not self.clipboard_action:
            self.status_var.set("Nothing to paste.")
            return
        tree = self.get_focused_tree()
        if not tree: return
        item = tree.focus()
        if not item: return
        dest_folder = tree.set(item, "fullpath")
        if not os.path.isdir(dest_folder):
            dest_folder = os.path.dirname(dest_folder)
        
        src = self.clipboard_file
        dst = os.path.join(dest_folder, os.path.basename(src))
        
        if os.path.abspath(src) == os.path.abspath(dst):
            self.status_var.set("Source and destination are the same.")
            return

        try:
            if self.clipboard_action == 'copy':
                shutil.copy2(src, dst)
                self.status_var.set(f"Copied to: {dst}")
            elif self.clipboard_action == 'cut':
                shutil.move(src, dst)
                self.status_var.set(f"Moved to: {dst}")
                self.clipboard_file = None
                self.clipboard_action = None
            
            # Smart refresh: only update the affected parts of the tree
            # For simplicity, we can just do a full refresh. A more advanced
            # implementation would update just the source and destination nodes.
            self.refresh_app()

        except Exception as e:
            self.status_var.set(f"Paste failed: {e}")

    def open_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            # Remove all widgets in drive_frame
            for widget in self.drive_frame.winfo_children():
                widget.destroy()
            if hasattr(self, 'spacebar_canvas'):
                self.spacebar_canvas.destroy()
                del self.spacebar_canvas
            self.space_bars = {}
            # Recreate the treeview for the selected folder
            self.tree = ttk.Treeview(self.drive_frame, columns=("fullpath", "used", "raw_size", "mod_date"), show="tree headings")
            self.tree.heading("#0", text="Folder/Drive")
            self.tree.heading("used", text="Used Space")
            self.tree.column("#0", width=600)
            self.tree.column("used", width=250, anchor=tk.CENTER)
            self.tree.column("fullpath", width=0, stretch=False)
            self.tree.column("raw_size", width=0, stretch=False)
            self.tree.column("mod_date", width=0, stretch=False)
            self.tree.pack(fill=tk.BOTH, expand=True)
            self.tree.bind("<Double-1>", self.on_expand)
            self.tree.bind("<<TreeviewSelect>>", self.on_select)
            self.tree.bind("<Button-3>", self.on_right_click)
            self.insert_folder('', folder, calculate_size=False, tree=self.tree)
            self.status_var.set(f"Opened folder: {folder}")


    def copy_path(self):
        tree = self.get_focused_tree()
        if not tree: return
        item = tree.focus()
        if not item: return
        path = tree.set(item, "fullpath")
        self.clipboard_clear()
        self.clipboard_append(path)
        self.status_var.set(f"Copied path: {path}")

    def open_in_explorer(self):
        tree = self.get_focused_tree()
        if not tree: return
        item = tree.focus()
        if not item: return
        path = tree.set(item, "fullpath")
        if os.path.exists(path):
            subprocess.Popen(f'explorer /select,"{os.path.normpath(path)}"')
            self.status_var.set(f"Opened in Explorer: {path}")
        else:
            self.status_var.set(f"Path does not exist: {path}")

    def get_subfolders(self, path):
        try:
            return [os.path.join(path, d) for d in os.listdir(path) if os.path.isdir(os.path.join(path, d))]
        except Exception:
            return []

    def get_files(self, path):
        try:
            return [os.path.join(path, f) for f in os.listdir(path) if os.path.isfile(os.path.join(path, f))]
        except Exception:
            return []
            
    def has_subfolders(self, path):
        try:
            return any(os.path.isdir(os.path.join(path, d)) for d in os.listdir(path))
        except Exception:
            return False

    def has_files(self, path):
        try:
            return any(os.path.isfile(os.path.join(path, f)) for f in os.listdir(path))
        except Exception:
            return False
            
    def has_node(self, parent, folder, tree=None):
        if tree is None:
            tree = self.tree
        for child in tree.get_children(parent):
            if tree.set(child, "fullpath") == folder:
                return True
        return False

    def get_focused_tree(self):
        focus_widget = self.focus_get()
        if isinstance(focus_widget, ttk.Treeview):
            return focus_widget
        return self.tree # Fallback

if __name__ == "__main__":
    app = FolderTreeApp()
    app.mainloop()