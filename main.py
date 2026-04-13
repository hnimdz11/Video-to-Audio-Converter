import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter import scrolledtext
import threading
import subprocess
import os
import queue
import shutil

class AudioConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Phần Mềm Chuyển Đổi Video Sang Audio Hàng Loạt")
        self.root.geometry("700x650")
        self.root.minsize(600, 500)
        
        # Biến lưu trữ dữ liệu
        self.file_paths = []
        self.output_dir = tk.StringVar(value=os.path.expanduser("~")) # Mặc định là thư mục Home
        self.progress_var = tk.DoubleVar(value=0.0)
        self.queue = queue.Queue() # Dùng để giao tiếp giữa thread chuyển đổi và GUI chính
        self.is_converting = False

        self.setup_ui()
        self.check_dependencies()
        
        # Bắt đầu vòng lặp kiểm tra hàng đợi (queue) để cập nhật giao diện
        self.root.after(100, self.process_queue)

    def setup_ui(self):
        # --- Khung chứa danh sách File ---
        frame_files = ttk.LabelFrame(self.root, text="Danh sách Video", padding=(10, 5))
        frame_files.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Nút chức năng cho file
        frame_file_btns = ttk.Frame(frame_files)
        frame_file_btns.pack(fill=tk.X, pady=(0, 5))
        
        btn_add = ttk.Button(frame_file_btns, text="➕ Chọn Video", command=self.add_files)
        btn_add.pack(side=tk.LEFT, padx=(0, 5))
        
        btn_clear = ttk.Button(frame_file_btns, text="🗑️ Xóa danh sách", command=self.clear_files)
        btn_clear.pack(side=tk.LEFT)

        # Danh sách (Listbox)
        self.listbox = tk.Listbox(frame_files, selectmode=tk.EXTENDED, height=6)
        scrollbar = ttk.Scrollbar(frame_files, orient=tk.VERTICAL, command=self.listbox.yview)
        self.listbox.config(yscrollcommand=scrollbar.set)
        
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # --- Khung Cài đặt (Settings) ---
        frame_settings = ttk.LabelFrame(self.root, text="Cài đặt Đầu ra", padding=(10, 5))
        frame_settings.pack(fill=tk.X, padx=10, pady=5)

        # Định dạng Output
        ttk.Label(frame_settings, text="Định dạng:").grid(row=0, column=0, sticky=tk.W, pady=5, padx=5)
        self.format_cb = ttk.Combobox(frame_settings, values=["MP3", "WAV", "AAC", "FLAC", "OGG"], state="readonly", width=15)
        self.format_cb.set("MP3")
        self.format_cb.grid(row=0, column=1, sticky=tk.W, pady=5)

        # Bitrate
        ttk.Label(frame_settings, text="Bitrate:").grid(row=0, column=2, sticky=tk.W, pady=5, padx=(20, 5))
        self.bitrate_cb = ttk.Combobox(frame_settings, values=["64k", "128k", "192k", "256k", "320k"], state="readonly", width=15)
        self.bitrate_cb.set("192k")
        self.bitrate_cb.grid(row=0, column=3, sticky=tk.W, pady=5)

        # Thư mục Output
        ttk.Label(frame_settings, text="Lưu tại:").grid(row=1, column=0, sticky=tk.W, pady=5, padx=5)
        self.lbl_outdir = ttk.Label(frame_settings, textvariable=self.output_dir, width=45, relief=tk.SUNKEN, anchor=tk.W)
        self.lbl_outdir.grid(row=1, column=1, columnspan=3, sticky=tk.W, pady=5, padx=(0, 5))
        
        btn_outdir = ttk.Button(frame_settings, text="Chọn Thư mục", command=self.select_output_dir)
        btn_outdir.grid(row=1, column=4, sticky=tk.W, pady=5)

        # --- Khung Tiến trình ---
        frame_progress = ttk.Frame(self.root, padding=(10, 5))
        frame_progress.pack(fill=tk.X, padx=10, pady=5)

        self.progress_bar = ttk.Progressbar(frame_progress, orient=tk.HORIZONTAL, mode='determinate', variable=self.progress_var)
        self.progress_bar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

        self.lbl_pct = ttk.Label(frame_progress, text="0.0%", width=6, anchor=tk.E)
        self.lbl_pct.pack(side=tk.LEFT, padx=(0, 10))

        self.btn_start = ttk.Button(frame_progress, text="▶ Bắt Đầu Chuyển Đổi", command=self.start_conversion)
        self.btn_start.pack(side=tk.RIGHT)

        # --- Khung Nhật ký hệ thống (Log) ---
        frame_log = ttk.LabelFrame(self.root, text="Nhật ký hệ thống", padding=(10, 5))
        frame_log.pack(fill=tk.BOTH, expand=True, padx=10, pady=(5, 10))

        self.txt_log = scrolledtext.ScrolledText(frame_log, state=tk.DISABLED, height=8, bg="#f4f4f4", font=("Consolas", 9))
        self.txt_log.pack(fill=tk.BOTH, expand=True)

    def log(self, message):
        """Hàm ghi log, đưa message vào queue để thread chính xử lý an toàn"""
        self.queue.put(("log", message))

    def update_progress(self, percentage):
        """Đưa thông tin phần trăm vào queue"""
        self.queue.put(("progress", percentage))

    def check_dependencies(self):
        """Kiểm tra xem ffmpeg đã được cài đặt trong hệ thống chưa"""
        if shutil.which("ffmpeg") is None:
            self.log("⚠️ CẢNH BÁO: Không tìm thấy 'ffmpeg' trong hệ thống!")
            self.log("👉 Vui lòng cài đặt FFmpeg và thêm vào biến môi trường PATH để phần mềm hoạt động.")
            messagebox.showwarning("Thiếu FFmpeg", "Không tìm thấy FFmpeg. Phần mềm cần FFmpeg để xử lý media.\nVui lòng cài đặt FFmpeg.")
        else:
            self.log("✅ Đã tìm thấy FFmpeg. Hệ thống sẵn sàng.")

    def add_files(self):
        files = filedialog.askopenfilenames(
            title="Chọn Video",
            filetypes=[
                ("Video Files", "*.mp4 *.avi *.mkv *.mov *.flv *.wmv *.webm"),
                ("All Files", "*.*")
            ]
        )
        for f in files:
            if f not in self.file_paths:
                self.file_paths.append(f)
                self.listbox.insert(tk.END, os.path.basename(f))
        self.log(f"Đã thêm {len(files)} file vào danh sách.")

    def clear_files(self):
        self.file_paths.clear()
        self.listbox.delete(0, tk.END)
        self.log("Đã xóa toàn bộ danh sách file.")
        self.update_progress(0.0)

    def select_output_dir(self):
        directory = filedialog.askdirectory(title="Chọn thư mục lưu file")
        if directory:
            self.output_dir.set(directory)
            self.log(f"Đã chọn thư mục đầu ra: {directory}")

    def process_queue(self):
        """Vòng lặp chạy trên main thread để lấy dữ liệu từ queue và cập nhật GUI"""
        try:
            while True: # Xử lý tất cả các message đang có trong queue
                msg_type, data = self.queue.get_nowait()
                
                if msg_type == "log":
                    self.txt_log.config(state=tk.NORMAL)
                    self.txt_log.insert(tk.END, data + "\n")
                    self.txt_log.see(tk.END)
                    self.txt_log.config(state=tk.DISABLED)
                
                elif msg_type == "progress":
                    self.progress_var.set(data)
                    self.lbl_pct.config(text=f"{data:.1f}%")
                
                elif msg_type == "finish":
                    self.is_converting = False
                    self.btn_start.config(state=tk.NORMAL)
                    self.btn_start.config(text="▶ Bắt Đầu Chuyển Đổi")
                    messagebox.showinfo("Hoàn thành", "Quá trình chuyển đổi đã hoàn tất!")
                
                elif msg_type == "error":
                    self.is_converting = False
                    self.btn_start.config(state=tk.NORMAL)
                    self.btn_start.config(text="▶ Bắt Đầu Chuyển Đổi")
                    messagebox.showerror("Lỗi", f"Đã xảy ra lỗi:\n{data}")
                    
        except queue.Empty:
            pass
        finally:
            # Lặp lại hàm này sau 100ms
            self.root.after(100, self.process_queue)

    def start_conversion(self):
        if self.is_converting:
            return

        if not self.file_paths:
            messagebox.showwarning("Trống", "Vui lòng chọn ít nhất một video để chuyển đổi.")
            return

        if not os.path.exists(self.output_dir.get()):
            messagebox.showwarning("Lỗi thư mục", "Thư mục đầu ra không tồn tại.")
            return

        if shutil.which("ffmpeg") is None:
            messagebox.showerror("Lỗi", "Không tìm thấy FFmpeg! Vui lòng cài đặt FFmpeg.")
            return

        self.is_converting = True
        self.btn_start.config(state=tk.DISABLED)
        self.btn_start.config(text="⏳ Đang xử lý...")
        self.update_progress(0.0)
        self.log("\n" + "="*40)
        self.log(f"🚀 Bắt đầu chuyển đổi {len(self.file_paths)} file...")

        # Chạy thread ẩn để không làm đơ giao diện
        thread = threading.Thread(target=self.conversion_task, daemon=True)
        thread.start()

    def conversion_task(self):
        """Hàm thực hiện công việc chuyển đổi, chạy trên một Thread riêng biệt"""
        target_format = self.format_cb.get().lower()
        bitrate = self.bitrate_cb.get()
        out_dir = self.output_dir.get()
        
        total_files = len(self.file_paths)
        
        for index, file_path in enumerate(self.file_paths):
            try:
                filename = os.path.basename(file_path)
                name_without_ext = os.path.splitext(filename)[0]
                output_file = os.path.join(out_dir, f"{name_without_ext}.{target_format}")
                
                self.log(f"[{index+1}/{total_files}] Đang xử lý: {filename}")
                
                # Cấu hình lệnh ffmpeg tùy theo định dạng
                cmd = ["ffmpeg", "-y", "-i", file_path, "-vn"] # -vn: bỏ video (chỉ giữ audio)
                
                if target_format == "mp3":
                    cmd.extend(["-c:a", "libmp3lame", "-b:a", bitrate])
                elif target_format == "wav":
                    cmd.extend(["-c:a", "pcm_s16le"]) # WAV là lossless, không cần cấu hình bitrate
                elif target_format == "aac":
                    cmd.extend(["-c:a", "aac", "-b:a", bitrate])
                elif target_format == "flac":
                    cmd.extend(["-c:a", "flac"]) # FLAC là lossless
                elif target_format == "ogg":
                    cmd.extend(["-c:a", "libvorbis", "-b:a", bitrate])

                cmd.append(output_file)

                # Thực thi lệnh FFmpeg (ẩn cửa sổ console trên Windows)
                startupinfo = None
                if os.name == 'nt':
                    startupinfo = subprocess.STARTUPINFO()
                    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                    startupinfo.wShowWindow = subprocess.SW_HIDE

                process = subprocess.run(
                    cmd, 
                    stdout=subprocess.PIPE, 
                    stderr=subprocess.PIPE,
                    startupinfo=startupinfo,
                    text=True
                )

                if process.returncode == 0:
                    self.log(f"   => Thành công: {os.path.basename(output_file)}")
                else:
                    self.log(f"   => ❌ Lỗi khi xử lý {filename}")
                    self.log(f"   Chi tiết lỗi FFmpeg: {process.stderr[-200:]}")

            except Exception as e:
                self.log(f"   => ❌ Ngoại lệ hệ thống: {str(e)}")
            
            # Cập nhật tiến trình tổng
            current_progress = ((index + 1) / total_files) * 100
            self.update_progress(current_progress)

        self.queue.put(("finish", ""))

if __name__ == "__main__":
    root = tk.Tk()
    app = AudioConverterApp(root)
    root.mainloop()