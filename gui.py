#!/usr/bin/env python3
"""
Google Takeout to Chrome - GUI
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
from pathlib import Path
from takeout_to_chrome import TakeoutImporter


class TakeoutToChromeGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Takeout to Chrome - Import Bookmarks")
        self.root.geometry("650x550")
        self.root.resizable(True, True)
        
        # Variables
        default_chrome = os.path.join(os.getenv('LOCALAPPDATA', ''), 'Google', 'Chrome', 'User Data')
        default_takeout = r"c:\Users\Administrator\Downloads\import\Takeout"
        
        self.chrome_path = tk.StringVar(value=default_chrome)
        self.profile_name = tk.StringVar(value="")
        self.takeout_path = tk.StringVar(value=default_takeout)
        self.close_chrome = tk.BooleanVar(value=True)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Thiết lập giao diện"""
        
        # Header
        header_frame = ttk.Frame(self.root, padding="15")
        header_frame.pack(fill=tk.X)
        
        title = ttk.Label(
            header_frame,
            text="🚀 Import Google Takeout to Chrome",
            font=("Arial", 16, "bold")
        )
        title.pack()
        
        subtitle = ttk.Label(
            header_frame,
            text="Import Bookmarks, Notes, Contacts, Tasks, Calendar, Mail từ Google Takeout",
            font=("Arial", 9)
        )
        subtitle.pack()
        
        info_label = ttk.Label(
            header_frame,
            text="📌 Bookmarks sẽ import vào Chrome. Dữ liệu khác sẽ export ra thư mục 'imported_data'",
            font=("Arial", 8, "italic"),
            foreground="blue",
            wraplength=600
        )
        info_label.pack(pady=5)
        
        # Create canvas with scrollbar
        canvas = tk.Canvas(self.root, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Main content (now inside scrollable frame)
        content_frame = ttk.Frame(scrollable_frame, padding="15")
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Chrome Path
        chrome_frame = ttk.LabelFrame(content_frame, text="📂 Chrome User Data Path", padding="10")
        chrome_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        ttk.Label(
            chrome_frame,
            text="Ví dụ: C:\\Users\\<tên bạn>\\AppData\\Local\\Google\\Chrome\\User Data",
            font=("Arial", 8, "italic"),
            foreground="gray"
        ).pack(fill=tk.X, anchor=tk.W)
        
        chrome_entry_frame = ttk.Frame(chrome_frame)
        chrome_entry_frame.pack(fill=tk.X, pady=5)
        
        ttk.Entry(
            chrome_entry_frame,
            textvariable=self.chrome_path,
            font=("Arial", 9)
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        ttk.Button(
            chrome_entry_frame,
            text="Chọn...",
            command=self.browse_chrome,
            width=10
        ).pack(side=tk.RIGHT)
        
        # Profile Name
        profile_frame = ttk.LabelFrame(content_frame, text="👤 Tên Profile", padding="10")
        profile_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        ttk.Label(
            profile_frame,
            text="Nhập tên profile Chrome (ví dụ: 1. anh, Work, Personal, ...)",
            font=("Arial", 8, "italic"),
            foreground="gray"
        ).pack(fill=tk.X, anchor=tk.W)
        
        ttk.Entry(
            profile_frame,
            textvariable=self.profile_name,
            font=("Arial", 10)
        ).pack(fill=tk.X, pady=5)
        
        # Takeout Path
        takeout_frame = ttk.LabelFrame(content_frame, text="📦 Thư mục Takeout", padding="10")
        takeout_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        ttk.Label(
            takeout_frame,
            text="Thư mục chứa dữ liệu Google Takeout đã giải nén",
            font=("Arial", 8, "italic"),
            foreground="gray"
        ).pack(fill=tk.X, anchor=tk.W)
        
        takeout_entry_frame = ttk.Frame(takeout_frame)
        takeout_entry_frame.pack(fill=tk.X, pady=5)
        
        ttk.Entry(
            takeout_entry_frame,
            textvariable=self.takeout_path,
            font=("Arial", 9)
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        ttk.Button(
            takeout_entry_frame,
            text="Chọn...",
            command=self.browse_takeout,
            width=10
        ).pack(side=tk.RIGHT)
        
        # Options
        options_frame = ttk.Frame(content_frame)
        options_frame.pack(fill=tk.X, pady=10)
        
        ttk.Checkbutton(
            options_frame,
            text="Tự động đóng Chrome trước khi import",
            variable=self.close_chrome
        ).pack(anchor=tk.W)
        
        # Pack canvas and scrollbar
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Enable mouse wheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", on_mousewheel)
        
        # Buttons
        button_frame = ttk.Frame(self.root, padding="15")
        button_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.import_btn = ttk.Button(
            button_frame,
            text="🚀 Import Bookmarks",
            command=self.start_import,
            style="Accent.TButton"
        )
        self.import_btn.pack(side=tk.RIGHT, padx=5)
        
        ttk.Button(
            button_frame,
            text="❌ Đóng",
            command=self.root.quit
        ).pack(side=tk.RIGHT)
        
        # Progress
        self.progress_frame = ttk.Frame(self.root, padding="15")
        
        self.progress_label = ttk.Label(
            self.progress_frame,
            text="",
            font=("Arial", 9)
        )
        self.progress_label.pack()
        
        self.progress_bar = ttk.Progressbar(
            self.progress_frame,
            mode='indeterminate',
            length=400
        )
    
    def browse_chrome(self):
        """Chọn thư mục Chrome"""
        path = filedialog.askdirectory(
            title="Chọn thư mục Chrome User Data",
            initialdir=self.chrome_path.get()
        )
        if path:
            self.chrome_path.set(path)
    
    def browse_takeout(self):
        """Chọn thư mục Takeout"""
        path = filedialog.askdirectory(
            title="Chọn thư mục Takeout",
            initialdir=self.takeout_path.get()
        )
        if path:
            self.takeout_path.set(path)
    
    def validate_inputs(self):
        """Kiểm tra inputs"""
        if not self.chrome_path.get():
            messagebox.showerror("Lỗi", "Vui lòng chọn thư mục Chrome User Data")
            return False
        
        if not Path(self.chrome_path.get()).exists():
            messagebox.showerror("Lỗi", "Thư mục Chrome không tồn tại")
            return False
        
        if not self.profile_name.get():
            messagebox.showerror("Lỗi", "Vui lòng nhập tên profile")
            return False
        
        if not self.takeout_path.get():
            messagebox.showerror("Lỗi", "Vui lòng chọn thư mục Takeout")
            return False
        
        if not Path(self.takeout_path.get()).exists():
            messagebox.showerror("Lỗi", "Thư mục Takeout không tồn tại")
            return False
        
        return True
    
    def start_import(self):
        """Bắt đầu import"""
        if not self.validate_inputs():
            return
        
        # Hiển thị cảnh báo
        if self.close_chrome.get():
            response = messagebox.askyesno(
                "Xác nhận",
                "Chrome sẽ bị đóng để import.\n\n"
                "• Bookmarks hiện tại sẽ được backup tự động\n"
                "• Bookmarks mới sẽ thay thế bookmarks cũ\n\n"
                "Tiếp tục?",
                icon='warning'
            )
            if not response:
                return
        
        # Disable button
        self.import_btn.config(state='disabled')
        
        # Show progress
        self.progress_frame.pack(fill=tk.X, side=tk.BOTTOM, before=self.root.winfo_children()[0])
        self.progress_label.config(text="Đang import...")
        self.progress_bar.pack(pady=5)
        self.progress_bar.start()
        
        # Run in thread
        thread = threading.Thread(target=self.run_import, daemon=True)
        thread.start()
    
    def run_import(self):
        """Chạy import trong background"""
        try:
            importer = TakeoutImporter(
                self.chrome_path.get(),
                self.profile_name.get(),
                self.takeout_path.get()
            )
            
            results = importer.import_all()
            
            # Success
            self.root.after(0, self.import_success, results)
            
        except Exception as e:
            # Error
            self.root.after(0, self.import_error, str(e))
    
    def import_success(self, results):
        """Import thành công"""
        self.progress_bar.stop()
        self.progress_frame.pack_forget()
        self.import_btn.config(state='normal')
        
        # Build message
        message_parts = ["✅ Import hoàn tất!\n"]
        
        if results.get('bookmarks', 0) > 0:
            profile = results.get('profile_info', {})
            message_parts.append(f"� Bookmarks: {results['bookmarks']} items → Chrome profile '{profile.get('name', '')}'")
        
        if results.get('notes', 0) > 0:
            message_parts.append(f"� Keep Notes: {results['notes']} notes → imported_data/keep_notes_markdown/")
        
        if results.get('contacts', 0) > 0:
            message_parts.append(f"� Contacts: {results['contacts']} contacts → imported_data/contacts.csv")
        
        if results.get('tasks', 0) > 0:
            message_parts.append(f"✅ Tasks: {results['tasks']} tasks → imported_data/tasks.csv")
        
        if results.get('calendar', 0) > 0:
            message_parts.append(f"📅 Calendar: {results['calendar']} files → imported_data/calendar_ics/")
        
        if results.get('mail', 0) > 0:
            message_parts.append(f"📧 Mail: {results['mail']} files → imported_data/mail_mbox/")
        
        message_parts.append("\n📋 Bước tiếp theo:")
        message_parts.append("1. Mở Chrome và bật đồng bộ (Settings → Sync)")
        message_parts.append("2. Kiểm tra thư mục 'imported_data' cho các dữ liệu khác")
        
        message = "\n".join(message_parts)
        
        messagebox.showinfo("Thành công", message)
    
    def import_error(self, error_message):
        """Import thất bại"""
        self.progress_bar.stop()
        self.progress_frame.pack_forget()
        self.import_btn.config(state='normal')
        
        messagebox.showerror("Lỗi", f"Import thất bại:\n\n{error_message}")


def main():
    try:
        root = tk.Tk()
        
        # Style
        style = ttk.Style()
        try:
            style.theme_use('vista' if os.name == 'nt' else 'clam')
        except:
            pass  # Use default theme if vista/clam not available
        
        app = TakeoutToChromeGUI(root)
        
        # Center window
        root.update_idletasks()
        width = root.winfo_width()
        height = root.winfo_height()
        x = (root.winfo_screenwidth() // 2) - (width // 2)
        y = (root.winfo_screenheight() // 2) - (height // 2)
        root.geometry(f'{width}x{height}+{x}+{y}')
        
        # Bring window to front
        root.lift()
        root.attributes('-topmost', True)
        root.after_idle(root.attributes, '-topmost', False)
        
        root.mainloop()
        
    except Exception as e:
        import traceback
        error_msg = f"Error starting GUI:\n{str(e)}\n\n{traceback.format_exc()}"
        print(error_msg)
        try:
            messagebox.showerror("Error", error_msg)
        except:
            pass
        input("\nPress Enter to exit...")


if __name__ == "__main__":
    main()
