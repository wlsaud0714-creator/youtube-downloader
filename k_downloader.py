import tkinter as tk
from tkinter import messagebox, filedialog, ttk
import yt_dlp
import threading
import os

class KDownloader:
    def __init__(self, root):
        self.root = root
        self.root.title("K-Downloader (유튜브 다운로더)")
        self.root.geometry("500x350")
        self.root.resizable(False, False)

        # UI 스타일 설정
        self.style = ttk.Style()
        self.style.configure("TButton", font=("Malgun Gothic", 10))
        self.style.configure("TLabel", font=("Malgun Gothic", 10))

        # 메인 레이아웃
        self.main_frame = ttk.Frame(root, padding="20")
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # URL 입력 영역
        self.url_label = ttk.Label(self.main_frame, text="유튜브 또는 동영상 URL:")
        self.url_label.pack(pady=(0, 5), anchor="w")
        
        self.url_entry = ttk.Entry(self.main_frame, width=60)
        self.url_entry.pack(pady=(0, 20), fill=tk.X)

        # 옵션 선택 (비디오/오디오)
        self.format_var = tk.StringVar(value="video")
        self.format_frame = ttk.LabelFrame(self.main_frame, text="다운로드 형식", padding="10")
        self.format_frame.pack(pady=(0, 20), fill=tk.X)

        self.rb_video = ttk.Radiobutton(self.format_frame, text="비디오 (MP4)", variable=self.format_var, value="video")
        self.rb_video.pack(side=tk.LEFT, padx=10)
        self.rb_audio = ttk.Radiobutton(self.format_frame, text="오디오만 (MP3)", variable=self.format_var, value="audio")
        self.rb_audio.pack(side=tk.LEFT, padx=10)

        # 상태 및 진행바
        self.status_label = ttk.Label(self.main_frame, text="준비됨", foreground="blue")
        self.status_label.pack(pady=(0, 5), anchor="w")

        self.progress = ttk.Progressbar(self.main_frame, mode='determinate')
        self.progress.pack(pady=(0, 20), fill=tk.X)

        # 다운로드 버튼
        self.btn_download = ttk.Button(self.main_frame, text="다운로드 시작", command=self.start_download_thread)
        self.btn_download.pack(pady=10)

    def progress_hook(self, d):
        if d['status'] == 'downloading':
            p = d.get('_percent_str', '0%').replace('%', '')
            try:
                self.progress['value'] = float(p)
                self.status_label.config(text=f"다운로드 중... ({p}%)", foreground="orange")
                self.root.update_idletasks()
            except ValueError:
                pass
        elif d['status'] == 'finished':
            self.progress['value'] = 100
            self.status_label.config(text="처리 완료! (변환 중...)", foreground="green")

    def start_download_thread(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("경고", "URL을 입력해 주세요.")
            return
        
        # 버튼 비활성화
        self.btn_download.config(state=tk.DISABLED)
        self.progress['value'] = 0
        
        # 별도 쓰레드에서 다운로드 실행 (UI 멈춤 방지)
        thread = threading.Thread(target=self.download, args=(url,))
        thread.daemon = True
        thread.start()

    def download(self, url):
        save_path = filedialog.askdirectory(title="저장할 폴더를 선택하세요")
        if not save_path:
            self.btn_download.config(state=tk.NORMAL)
            return

        is_audio = self.format_var.get() == "audio"
        
        ydl_opts = {
            'format': 'bestaudio/best' if is_audio else 'bestvideo+bestaudio/best',
            'outtmpl': f'{save_path}/%(title)s.%(ext)s',
            'progress_hooks': [self.progress_hook],
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }] if is_audio else [],
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            messagebox.showinfo("성공", "다운로드가 완료되었습니다!")
        except Exception as e:
            messagebox.showerror("오류", f"다운로드 중 오류가 발생했습니다:\n{str(e)}")
        finally:
            self.status_label.config(text="준비됨", foreground="blue")
            self.progress['value'] = 0
            self.btn_download.config(state=tk.NORMAL)

if __name__ == "__main__":
    root = tk.Tk()
    app = KDownloader(root)
    root.mainloop()
