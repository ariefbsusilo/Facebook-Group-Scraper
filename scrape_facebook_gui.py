import tkinter as tk
from tkinter import ttk, messagebox
from scrape_facebook import scrape_facebook
import threading
import os
import subprocess
from datetime import datetime

def append_log(msg):
    log_text.config(state=tk.NORMAL)
    log_text.insert(tk.END, msg + '\n')
    log_text.see(tk.END)
    log_text.config(state=tk.DISABLED)
    status_text.set(msg)

def start_scraping():
    keyword = entry_keyword.get().strip()
    try:
        jumlah = int(entry_jumlah.get())
    except:
        messagebox.showerror("Input Error", "Jumlah post harus berupa angka!")
        return
    if not keyword:
        messagebox.showerror("Input Error", "Keyword tidak boleh kosong!")
        return
    btn_scrape.config(state=tk.DISABLED)
    btn_open_file.config(state=tk.DISABLED)
    append_log("Memulai scraping...")
    debug_mode = var_debug.get()
    def run():
        try:
            # Generate nama file dengan timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"hasil_facebook_{timestamp}.xlsx"
            
            # Update fungsi scrape_facebook untuk menggunakan nama file custom dan debug
            scrape_facebook(keyword, jumlah, status_callback=append_log, filename=filename, debug=debug_mode)
            append_log(f"Selesai! Data tersimpan di {filename}")
            btn_open_file.config(state=tk.NORMAL)
        except Exception as e:
            append_log(f"Error: {e}")
        btn_scrape.config(state=tk.NORMAL)
    threading.Thread(target=run, daemon=True).start()

def open_file():
    # Cari file hasil terbaru
    files = [f for f in os.listdir('.') if f.startswith('hasil_facebook_') and f.endswith('.xlsx')]
    if files:
        # Ambil file terbaru berdasarkan timestamp
        latest_file = max(files)
        file_path = os.path.abspath(latest_file)
        try:
            if os.name == 'nt':
                os.startfile(file_path)
            else:
                subprocess.call(['open', file_path])
        except Exception as e:
            messagebox.showerror("Gagal membuka file", str(e))
    else:
        messagebox.showwarning("File tidak ditemukan", "File hasil scraping belum ada.")

def open_browser_debug():
    try:
        # Jalankan browser Chrome dengan remote debugging
        cmd = r' start chrome.exe --remote-debugging-port=9222 --user-data-dir="D:/AI GARDEN/FB DATA SCRAPER/chrome-profile"'
        os.system(cmd)
    except Exception as e:
        messagebox.showerror("Gagal membuka browser debug", str(e))

root = tk.Tk()
root.title("Facebook Scraper GUI")
root.geometry("500x420")

frame = ttk.Frame(root, padding=20)
frame.pack(fill=tk.BOTH, expand=True)

label_keyword = ttk.Label(frame, text="Keyword Pencarian:")
label_keyword.pack(anchor=tk.W)
entry_keyword = ttk.Entry(frame, width=40)
entry_keyword.pack(fill=tk.X, pady=5)

label_jumlah = ttk.Label(frame, text="Jumlah Post diambil:")
label_jumlah.pack(anchor=tk.W)
entry_jumlah = ttk.Entry(frame, width=10)
entry_jumlah.insert(0, "15")
entry_jumlah.pack(pady=5, anchor=tk.W)

# Tambahkan checkbox debug
var_debug = tk.BooleanVar()
checkbox_debug = ttk.Checkbutton(frame, text="Debug Mode (simpan HTML & info class)", variable=var_debug)
checkbox_debug.pack(anchor=tk.W, pady=2)

btn_browser = ttk.Button(frame, text="Buka Browser Debug", command=open_browser_debug)
btn_browser.pack(pady=5)

btn_scrape = ttk.Button(frame, text="Mulai Scraping", command=start_scraping)
btn_scrape.pack(pady=10)

btn_open_file = ttk.Button(frame, text="Buka File Hasil", command=open_file, state=tk.DISABLED)
btn_open_file.pack(pady=5)

status_text = tk.StringVar()
status_label = ttk.Label(frame, textvariable=status_text, foreground="blue", wraplength=450)
status_label.pack(pady=5)

log_label = ttk.Label(frame, text="Log:")
log_label.pack(anchor=tk.W)
log_text = tk.Text(frame, height=7, state=tk.DISABLED, wrap=tk.WORD)
log_text.pack(fill=tk.BOTH, expand=True, pady=5)

# Copyright di bawah window
copyright_label = ttk.Label(root, text="Created and developed by Arief B Susilo", 
                           foreground="gray", font=("Arial", 8))
copyright_label.pack(side=tk.BOTTOM, fill=tk.X, pady=2)

root.mainloop() 