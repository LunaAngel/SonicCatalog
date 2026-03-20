import os
import requests
import time
import re
import json
import threading
import pandas as pd
import ctypes
import shutil
import glob
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from googleapiclient.discovery import build
from mutagen import File
from mutagen.mp3 import MP3
from mutagen.id3 import ID3, TDRC, TYER
from mutagen.mp4 import MP4
from mutagen.asf import ASF
from mutagen.oggvorbis import OggVorbis
from mutagen.apev2 import APEv2

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

class SonicCatalogApp:
    def __init__(self, root):
        self.root = root
        self.root.geometry("850x800")
        self.is_running = False
        self.config_file = "config.json"
        self.current_lang_code = tk.StringVar(value="en")
        self.import_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.log_path = tk.StringVar()
        self.kk_id = tk.StringVar()
        self.kk_secret = tk.StringVar()
        self.sp_id = tk.StringVar()
        self.sp_secret = tk.StringVar()
        self.yt_key = tk.StringVar()
        self.delay = tk.DoubleVar(value=1.5)
        self.tb_csv_path = tk.StringVar()
        self.tb_audio_path = tk.StringVar()
        self.load_config()
        self.init_i18n()
        self.root.title(self.lang.get("app_title", "SonicCatalog V1.0"))
        self.setup_ui()

    def init_i18n(self):
        locales_dir = "locales"
        os.makedirs(locales_dir, exist_ok=True)
        zh_dict = {
            "app_title": "SonicCatalog V1.0", "tab_main": "主控台 (Main)", "tab_toolbox": "工具箱 (Toolbox)",
            "tab_settings": "設定 (Settings)", "tab_about": "關於 (About)", "lbl_import": "匯入資料夾 *:",
            "lbl_output": "輸出資料夾 *:", "lbl_log_dir": "Log資料夾:", "btn_browse": "瀏覽",
            "btn_start": "開始掃描", "btn_stop": "停止", "status_ready": "就緒 (0%)",
            "col_filename": "檔案名稱", "col_artist": "歌手", "col_song": "曲名", "col_id3_year": "ID3年份",
            "col_platform_year": "串流平台年份", "col_source": "來源判斷", "tb_lbl_csv": "選擇來源 CSV:",
            "tb_lbl_audio": "目標音檔資料夾:", "tb_btn_id3": "執行：年份寫入 ID3 標籤", 
            "tb_btn_org": "執行：依年代分類資料夾", "msg_done": "任務處理完畢。"
        }
        en_dict = {
            "app_title": "SonicCatalog V1.0", "tab_main": "Main", "tab_toolbox": "Toolbox",
            "tab_settings": "Settings", "tab_about": "About", "lbl_import": "Import Folder *:",
            "lbl_output": "Output Folder *:", "lbl_log_dir": "Log Folder:", "btn_browse": "Browse",
            "btn_start": "Start", "btn_stop": "Stop", "status_ready": "Ready (0%)",
            "col_filename": "File Name", "col_artist": "Artist", "col_song": "Song", "col_id3_year": "ID3 Year",
            "col_platform_year": "Platform Year", "col_source": "Source", "tb_lbl_csv": "Select Source CSV:",
            "tb_lbl_audio": "Target Audio Folder:", "tb_btn_id3": "Execute: Write Year to ID3", 
            "tb_btn_org": "Execute: Organize Folders by Decade", "msg_done": "Task Completed."
        }
        zh_path = os.path.join(locales_dir, "zh_TW.json")
        en_path = os.path.join(locales_dir, "en.json")
        if not os.path.exists(zh_path):
            with open(zh_path, 'w', encoding='utf-8') as f: json.dump(zh_dict, f, ensure_ascii=False, indent=4)
        if not os.path.exists(en_path):
            with open(en_path, 'w', encoding='utf-8') as f: json.dump(en_dict, f, ensure_ascii=False, indent=4)
        lang_file = os.path.join(locales_dir, f"{self.current_lang_code.get()}.json")
        try:
            with open(lang_file, 'r', encoding='utf-8') as f: self.lang = json.load(f)
        except:
            self.lang = en_dict

    def setup_ui(self):
        self.tab_control = ttk.Notebook(self.root)
        self.main_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.main_tab, text=self.lang.get("tab_main", "Main"))
        path_frame = ttk.LabelFrame(self.main_tab, text="Paths")
        path_frame.pack(fill="x", padx=10, pady=5)
        self.create_path_row(path_frame, self.lang.get("lbl_import", "Import:"), self.import_path, 0)
        self.create_path_row(path_frame, self.lang.get("lbl_output", "Output:"), self.output_path, 1)
        self.create_path_row(path_frame, self.lang.get("lbl_log_dir", "Log:"), self.log_path, 2)
        btn_frame = ttk.Frame(self.main_tab)
        btn_frame.pack(pady=10)
        self.start_btn = ttk.Button(btn_frame, text=self.lang.get("btn_start", "Start"), command=self.start_task)
        self.start_btn.pack(side="left", padx=20)
        self.stop_btn = ttk.Button(btn_frame, text=self.lang.get("btn_stop", "Stop"), command=self.stop_task, state="disabled")
        self.stop_btn.pack(side="left", padx=20)
        self.progress = ttk.Progressbar(self.main_tab, orient="horizontal", length=800, mode="determinate")
        self.progress.pack(pady=5)
        self.progress_label = ttk.Label(self.main_tab, text=self.lang.get("status_ready", "Ready"))
        self.progress_label.pack()
        log_frame = ttk.LabelFrame(self.main_tab, text="Console")
        log_frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.log_text = tk.Text(log_frame, bg="black", fg="white", font=("Consolas", 10))
        self.log_text.pack(fill="both", expand=True)
        
        self.tb_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.tb_tab, text=self.lang.get("tab_toolbox", "Toolbox"))
        tb_config_frame = ttk.LabelFrame(self.tb_tab, text="Toolbox Configuration")
        tb_config_frame.pack(fill="x", padx=10, pady=10)
        ttk.Label(tb_config_frame, text=self.lang.get("tb_lbl_csv", "CSV:")).grid(row=0, column=0, sticky="w", padx=5)
        ttk.Entry(tb_config_frame, textvariable=self.tb_csv_path, width=70).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(tb_config_frame, text=self.lang.get("btn_browse", "Browse"), command=self.browse_csv).grid(row=0, column=2, padx=5)
        ttk.Label(tb_config_frame, text=self.lang.get("tb_lbl_audio", "Audio Folder:")).grid(row=1, column=0, sticky="w", padx=5)
        ttk.Entry(tb_config_frame, textvariable=self.tb_audio_path, width=70).grid(row=1, column=1, padx=5, pady=5)
        ttk.Button(tb_config_frame, text=self.lang.get("btn_browse", "Browse"), command=lambda: self.browse_folder(self.tb_audio_path)).grid(row=1, column=2, padx=5)
        tb_action_frame = ttk.Frame(self.tb_tab)
        tb_action_frame.pack(pady=10)
        ttk.Button(tb_action_frame, text=self.lang.get("tb_btn_id3", "ID3"), command=self.run_id3_task, width=30).pack(side="left", padx=10)
        ttk.Button(tb_action_frame, text=self.lang.get("tb_btn_org", "Org"), command=self.run_org_task, width=30).pack(side="left", padx=10)
        tb_log_frame = ttk.LabelFrame(self.tb_tab, text="Toolbox Console")
        tb_log_frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.tb_log_text = tk.Text(tb_log_frame, bg="#1e1e1e", fg="#00ff00", font=("Consolas", 10))
        self.tb_log_text.pack(fill="both", expand=True)
        
        self.set_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.set_tab, text=self.lang.get("tab_settings", "Settings"))
        lang_frame = ttk.LabelFrame(self.set_tab, text="Language / 語系")
        lang_frame.pack(fill="x", padx=10, pady=5)
        locales_list = [f.replace('.json', '') for f in os.listdir("locales") if f.endswith('.json')] if os.path.exists("locales") else ["en", "zh_TW"]
        lang_cb = ttk.Combobox(lang_frame, textvariable=self.current_lang_code, values=locales_list, state="readonly", width=15)
        lang_cb.pack(side="left", padx=10, pady=5)
        ttk.Label(lang_frame, text="(Requires Restart / 需重啟生效)", foreground="gray").pack(side="left", padx=10)
        adv_frame = ttk.LabelFrame(self.set_tab, text="Advanced Settings")
        adv_frame.pack(fill="x", padx=10, pady=5)
        ttk.Label(adv_frame, text="Delay (sec):").grid(row=0, column=0, padx=5, pady=5)
        ttk.Entry(adv_frame, textvariable=self.delay, width=10).grid(row=0, column=1, sticky="w")
        api_frame = ttk.LabelFrame(self.set_tab, text="API Keys")
        api_frame.pack(fill="x", padx=10, pady=10)
        self.create_api_row(api_frame, "KKBOX Client ID:", self.kk_id, 0)
        self.create_api_row(api_frame, "KKBOX Client Secret:", self.kk_secret, 1)
        self.create_api_row(api_frame, "Spotify Client ID:", self.sp_id, 2)
        self.create_api_row(api_frame, "Spotify Client Secret:", self.sp_secret, 3)
        self.create_api_row(api_frame, "YouTube API Key:", self.yt_key, 4)
        ttk.Button(self.set_tab, text="Save Settings", command=self.save_config).pack(pady=10)
        
        self.about_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.about_tab, text=self.lang.get("tab_about", "About"))
        ttk.Label(self.about_tab, text="SonicCatalog", font=("Helvetica", 24, "bold")).pack(pady=10)
        ttk.Label(self.about_tab, text="Version: V1.0", font=("Helvetica", 12)).pack(pady=5)
        ttk.Separator(self.about_tab, orient='horizontal').pack(fill='x', pady=20)
        ttk.Label(self.about_tab, text="Author: Leon Sun", font=("Helvetica", 12, "bold")).pack(pady=5)
        ttk.Label(self.about_tab, text="Email: luna_angel@hotmail.com", font=("Helvetica", 12)).pack(pady=5)
        ttk.Label(self.about_tab, text="© 2026 Leon Sun. All rights reserved.", font=("Helvetica", 9)).pack(pady=10)
        
        self.tab_control.pack(expand=1, fill="both")

    def clean_name(self, text):
        if not text: return ""
        text = re.sub(r'\(.*?\)|（.*?）|\[.*?\]', '', str(text))
        return re.sub(r'[^a-zA-Z0-9\u4e00-\u9fff]', '', text).lower()

    def is_smart_match(self, exp_a, exp_s, res_a, res_s):
        c_exp_a, c_exp_s = self.clean_name(exp_a), self.clean_name(exp_s)
        c_res_a, c_res_s = self.clean_name(res_a), self.clean_name(res_s)
        garbage = ['various', '群星', '合輯', 'live', 'remix', '翻唱', 'cover']
        if any(g in c_res_a or g in c_res_s for g in garbage): return False
        exp_parts = re.split(r'&|/|及|與', c_exp_a)
        artist_ok = any(p != "" and (p in c_res_a or c_res_a in p) for p in exp_parts)
        return artist_ok and (c_exp_s == c_res_s)

    def fetch_spotify_years(self, token, artist, song):
        if not token: return []
        try:
            url = "https://api.spotify.com/v1/search"
            headers = {"Authorization": f"Bearer {token}"}
            params = {"q": f"track:{song} artist:{artist}", "type": "track", "limit": 5}
            res = requests.get(url, headers=headers, params=params, timeout=10).json()
            return [t['album']['release_date'][:4] for t in res.get('tracks', {}).get('items', [])
                    if self.is_smart_match(artist, song, t['artists'][0]['name'], t['name'])]
        except: return []

    def fetch_kkbox_years(self, token, artist, song):
        if not token: return []
        try:
            url = "https://api.kkbox.com/v1.1/search"
            headers = {"Authorization": f"Bearer {token}"}
            params = {"q": f"{artist} {song}", "type": "track", "territory": "TW", "limit": 5}
            res = requests.get(url, headers=headers, params=params, timeout=10).json()
            return [t['album']['release_date'][:4] for t in res.get('tracks', {}).get('data', [])
                    if self.is_smart_match(artist, song, t['album']['artist']['name'], t['name'])]
        except: return []

    def fetch_itunes_years(self, artist, song):
        try:
            url = "https://itunes.apple.com/search"
            params = {"term": f"{artist} {song}", "media": "music", "country": "TW", "limit": 5}
            res = requests.get(url, params=params, timeout=10).json()
            return [item.get('releaseDate')[:4] for item in res.get('results', [])
                    if self.is_smart_match(artist, song, item.get('artistName'), item.get('trackName'))]
        except: return []

    def fetch_youtube_years(self, artist, song):
        try:
            youtube = build('youtube', 'v3', developerKey=self.yt_key.get(), static_discovery=False, cache_discovery=False)
            req = youtube.search().list(q=f"{artist} {song}", part="snippet", maxResults=3, type="video")
            res = req.execute()
            years = []
            for item in res.get('items', []):
                title = item['snippet']['title']
                if self.is_smart_match(artist, song, title, title):
                    m = re.search(r'\b(19|20)\d{2}\b', title)
                    years.append(m.group(0) if m else item['snippet']['publishedAt'][:4])
            return years
        except Exception as e:
            if "quotaExceeded" in str(e): self.write_log("YouTube API Quota Exceeded.")
            return []

    def browse_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if path: self.tb_csv_path.set(path)
        
    def tb_print(self, msg):
        self.tb_log_text.insert(tk.END, f"{msg}\n")
        self.tb_log_text.see(tk.END)

    def run_id3_task(self):
        if not self.tb_csv_path.get() or not self.tb_audio_path.get():
            messagebox.showwarning("Warning", "Please select CSV and Audio Folder.")
            return
        threading.Thread(target=self._id3_worker, daemon=True).start()

    def _id3_worker(self):
        self.tb_print("=== ID3 Task Started ===")
        try:
            try:
                df = pd.read_csv(self.tb_csv_path.get(), encoding="utf-8-sig")
            except UnicodeDecodeError:
                self.tb_print("Error: CSV encoding issue. Please ensure it is saved as UTF-8.")
                return
            col_file = self.lang.get("col_filename", "File Name")
            col_year = self.lang.get("col_platform_year", "Platform Year")
            if col_file not in df.columns or col_year not in df.columns:
                self.tb_print(f"Error: Missing columns ({col_file} or {col_year})")
                return
            base_dir = self.tb_audio_path.get()
            success, skip = 0, 0
            for _, row in df.iterrows():
                filename = str(row[col_file]).strip()
                target_year = str(row[col_year]).strip()
                if pd.isna(target_year) or target_year == "" or target_year == "nan": continue
                file_path = os.path.join(base_dir, filename) if not os.path.isabs(filename) else filename
                if not os.path.exists(file_path): continue
                try:
                    year_match = re.search(r'\b(19|20)\d{2}\b', target_year)
                    if not year_match: continue
                    year_str = year_match.group(0)
                    ext = file_path.lower().split('.')[-1]
                    if ext == 'mp3':
                        audio_file = MP3(file_path)
                        if audio_file.tags is None:
                            audio_file.add_tags()
                        for k in list(audio_file.tags.keys()):
                            if k.startswith('TDRC') or k.startswith('TYER') or k.startswith('TDAT'):
                                del audio_file.tags[k]
                        audio_file.tags.add(TDRC(encoding=1, text=[year_str]))
                        audio_file.save(v2_version=3)
                        self.tb_print(f"Write: {filename} -> {year_str}")
                        success += 1
                    elif ext in ['flac', 'ogg']:
                        audio_file = File(file_path)
                        if audio_file is not None:
                            audio_file["date"] = [year_str]
                            audio_file.save()
                            self.tb_print(f"Write: {filename} -> {year_str}")
                            success += 1
                        else: skip += 1
                    elif ext == 'm4a':
                        audio_file = MP4(file_path)
                        if audio_file.tags is None:
                            audio_file.add_tags()
                        audio_file.tags["\xa9day"] = [year_str]
                        audio_file.save()
                        self.tb_print(f"Write: {filename} -> {year_str}")
                        success += 1
                    elif ext == 'wma':
                        audio_file = ASF(file_path)
                        audio_file.tags["WM/Year"] = [year_str]
                        audio_file.save()
                        self.tb_print(f"Write: {filename} -> {year_str}")
                        success += 1
                    elif ext == 'ape':
                        try:
                            audio_file = APEv2(file_path)
                        except:
                            audio_file = APEv2()
                        audio_file["Year"] = year_str
                        audio_file.save(file_path)
                        self.tb_print(f"Write: {filename} -> {year_str}")
                        success += 1
                    elif ext == 'wav':
                        self.tb_print(f"Skip Tag (WAV): {filename}")
                        skip += 1
                except PermissionError:
                    self.tb_print(f"Permission Denied (Locked): {filename}")
                except Exception as e:
                    self.tb_print(f"Fail {filename}: {e}")
            self.tb_print(f"=== Task Finished | Success: {success}, Skip: {skip} ===")
        except Exception as e:
            self.tb_print(f"Fatal Error: {e}")

    def run_org_task(self):
        if not self.tb_csv_path.get() or not self.tb_audio_path.get():
            messagebox.showwarning("Warning", "Please select CSV and Audio Folder.")
            return
        threading.Thread(target=self._org_worker, daemon=True).start()

    def _org_worker(self):
        self.tb_print("=== Organize Task Started ===")
        try:
            try:
                df = pd.read_csv(self.tb_csv_path.get(), encoding="utf-8-sig")
            except UnicodeDecodeError:
                self.tb_print("Error: CSV encoding issue. Please ensure it is saved as UTF-8.")
                return
            col_file = self.lang.get("col_filename", "File Name")
            col_year = self.lang.get("col_platform_year", "Platform Year")
            base_dir = self.tb_audio_path.get()
            success = 0
            for _, row in df.iterrows():
                filename = str(row[col_file]).strip()
                year_val = str(row[col_year]).strip()
                file_path = os.path.join(base_dir, filename) if not os.path.isabs(filename) else filename
                if not os.path.exists(file_path): continue
                try:
                    match = re.search(r'\b(19|20)\d{2}\b', year_val)
                    decade = str((int(match.group(0)) // 10) * 10) if match else "Unknown"
                    target_dir = os.path.join(base_dir, decade)
                    os.makedirs(target_dir, exist_ok=True)
                    shutil.move(file_path, os.path.join(target_dir, filename))
                    self.tb_print(f"Move: {filename} -> [{decade}]")
                    success += 1
                except PermissionError:
                    self.tb_print(f"Permission Denied (Locked): {filename}")
                except Exception as e:
                    self.tb_print(f"Fail {filename}: {e}")
            self.tb_print(f"=== Task Finished | Moved: {success} ===")
        except Exception as e:
            self.tb_print(f"Fatal Error: {e}")

    def create_path_row(self, parent, label, var, row):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=5)
        ttk.Entry(parent, textvariable=var, width=60).grid(row=row, column=1, padx=5, pady=5)
        ttk.Button(parent, text=self.lang.get("btn_browse", "Browse"), command=lambda: self.browse_folder(var)).grid(row=row, column=2, padx=5)

    def create_api_row(self, parent, label, var, row):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=5)
        ttk.Entry(parent, textvariable=var, width=60, show="*").grid(row=row, column=1, padx=5, pady=5)

    def browse_folder(self, var):
        path = filedialog.askdirectory()
        if path: var.set(path)

    def load_config(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    c = json.load(f)
                    self.current_lang_code.set(c.get("language", "en"))
                    self.import_path.set(c.get("import_path", ""))
                    self.output_path.set(c.get("output_path", ""))
                    self.log_path.set(c.get("log_path", ""))
                    self.kk_id.set(c.get("kk_id", ""))
                    self.kk_secret.set(c.get("kk_secret", ""))
                    self.sp_id.set(c.get("sp_id", ""))
                    self.sp_secret.set(c.get("sp_secret", ""))
                    self.yt_key.set(c.get("yt_key", ""))
                    self.delay.set(c.get("delay", 1.5))
            except: pass

    def save_config(self):
        config = {
            "language": self.current_lang_code.get(),
            "import_path": self.import_path.get(),
            "output_path": self.output_path.get(),
            "log_path": self.log_path.get(),
            "kk_id": self.kk_id.get(),
            "kk_secret": self.kk_secret.get(),
            "sp_id": self.sp_id.get(),
            "sp_secret": self.sp_secret.get(),
            "yt_key": self.yt_key.get(),
            "delay": self.delay.get()
        }
        with open(self.config_file, 'w') as f: json.dump(config, f)
        messagebox.showinfo("OK", "Settings saved. Restart to apply language changes.")

    def write_log(self, message):
        self.log_text.insert(tk.END, f"[{time.strftime('%H:%M:%S')}] {message}\n")
        self.log_text.see(tk.END)
        if self.log_path.get():
            try:
                log_file = os.path.join(self.log_path.get(), f"sonic_log_{time.strftime('%Y%m%d')}.txt")
                with open(log_file, "a", encoding="utf-8") as f: f.write(f"[{time.strftime('%H:%M:%S')}] {message}\n")
            except: pass

    def start_task(self):
        if not self.import_path.get() or not self.output_path.get():
            messagebox.showerror("Error", "Please select Import and Output paths!")
            return
        test_file = os.path.join(self.output_path.get(), "p_test.tmp")
        try:
            with open(test_file, 'w') as f: f.write('ok')
            os.remove(test_file)
        except Exception as e:
            messagebox.showerror("Error", f"Output path is not writable!\n{e}")
            return
        self.is_running = True
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        threading.Thread(target=self.worker_process, daemon=True).start()

    def stop_task(self):
        self.is_running = False

    def worker_process(self):
        self.write_log("Starting...")
        kk_t, sp_t = None, None
        try:
            res = requests.post("https://account.kkbox.com/oauth2/token", auth=(self.kk_id.get(), self.kk_secret.get()), data={"grant_type": "client_credentials"})
            kk_t = res.json().get("access_token")
        except: self.write_log("KKBOX Auth Failed")
        try:
            res = requests.post("https://accounts.spotify.com/api/token", data={"grant_type": "client_credentials"}, auth=(self.sp_id.get(), self.sp_secret.get()))
            sp_t = res.json().get("access_token")
        except: self.write_log("Spotify Auth Failed")
        files = [f for f in os.listdir(self.import_path.get()) if f.lower().endswith(('.mp3', '.flac', '.m4a', '.wma', '.ogg', '.ape', '.wav'))]
        results = []
        for i, filename in enumerate(files, 1):
            if not self.is_running: break
            p = int((i / len(files)) * 100)
            self.progress["value"] = p
            self.progress_label.config(text=f"{self.lang.get('status_ready', 'Ready').split(' ')[0]} {filename} ({p}%)")
            base = os.path.splitext(filename)[0]
            artist, song = (base.split('-', 1) if '-' in base else ("", base))
            artist, song = artist.strip(), song.strip()
            self.write_log(f"{artist} | {song}")
            id3_y = None
            try:
                audio = File(os.path.join(self.import_path.get(), filename))
                if audio:
                    prio_k = ['TDRC', 'TYER', 'date', 'year', '©day', 'TDRL', 'TYE']
                    for k in prio_k:
                        if k in audio:
                            m = re.search(r'\b(19|20)\d{2}\b', str(audio[k]))
                            if m: id3_y = m.group(0); break
                    if not id3_y:
                        for k in audio.keys():
                            m = re.search(r'\b(19|20)\d{2}\b', str(audio[k]))
                            if m: id3_y = m.group(0); break
            except: pass
            cy = []
            cy.extend(self.fetch_spotify_years(sp_t, artist, song))
            cy.extend(self.fetch_kkbox_years(kk_t, artist, song))
            cy.extend(self.fetch_itunes_years(artist, song))
            if not cy: cy.extend(self.fetch_youtube_years(artist, song))
            v = [int(y) for y in cy if y and str(y).isdigit()]
            fy, src = "", "No Match"
            if v:
                fy, src = str(min(v)), "Cloud Cross-Verified"
                if id3_y and int(id3_y) in v: fy, src = id3_y, "ID3 & Cloud Matched"
            elif id3_y: fy, src = id3_y, "Local ID3 Only"
            results.append({
                self.lang.get("col_filename", "File Name"): filename,
                self.lang.get("col_artist", "Artist"): artist,
                self.lang.get("col_song", "Song"): song,
                self.lang.get("col_id3_year", "ID3 Year"): id3_y or "",
                self.lang.get("col_platform_year", "Platform Year"): fy,
                self.lang.get("col_source", "Source"): src
            })
            output_csv = os.path.join(self.output_path.get(), "Catalog.csv")
            pd.DataFrame(results).to_csv(output_csv, index=False, encoding="utf-8-sig")
            self.tb_csv_path.set(output_csv)
            self.tb_audio_path.set(self.import_path.get())
            self.write_log(f" -> Year: {fy or '[Empty]'} ({src})")
            time.sleep(self.delay.get())
        self.write_log(self.lang.get("msg_done", "Task Completed."))
        self.is_running = False
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")

if __name__ == "__main__":
    root = tk.Tk()
    app = SonicCatalogApp(root)
    root.mainloop()