import os
import time
import shutil
import threading
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import tkinter as tk 
from tkinter import messagebox

IZLENECEK_KLASOR = os.path.join(os.path.expanduser("~"), "Desktop")

KLASOR_HARITASI = {
    '.pdf': 'Belgeler',
    '.docx': 'Belgeler', 
    '.txt': 'Belgeler', 
    '.xlsx': 'Belgeler',
    '.jpg': 'Görseller', 
    '.jpeg': 'Görseller',
    '.png': 'Görseller',
    '.gif': 'Görseller',
    '.mp4': 'Videolar', 
    '.mkv': 'Videolar', 
    '.avi': 'Videolar',
    '.zip': 'Arşivler', 
    '.rar': 'Arşivler', 
    '.7z': 'Arşivler',
    '.exe': 'Programlar',  
    '.msi': 'Programlar',
    '.py': 'Yazılım ve Kod',
    '.cpp': 'Yazılım ve Kod',
    '.html': 'Yazılım ve Kod',
    ".gcode": '3D yazıcı',
    ".stl": '3D yazıcı'
}

HEDEF_KLASORLER = set(KLASOR_HARITASI.values())
HEDEF_KLASORLER.add('Diğerleri')

def dosyayi_tasi(dosya_yolu):
    if not os.path.exists(dosya_yolu):
        return

    dosya_adi = os.path.basename(dosya_yolu)
    
    if dosya_adi in HEDEF_KLASORLER or dosya_adi == "boş.py" or dosya_adi.endswith('.tmp'):
        return

    _, uzanti = os.path.splitext(dosya_adi)
    uzanti = uzanti.lower()

    hedef_klasor_adi = KLASOR_HARITASI.get(uzanti, 'Diğerleri')
    hedef_klasor_yolu = os.path.join(IZLENECEK_KLASOR, hedef_klasor_adi)

    if not os.path.exists(hedef_klasor_yolu):
        os.makedirs(hedef_klasor_yolu)

    yeni_dosya_yolu = os.path.join(hedef_klasor_yolu, dosya_adi)

    sayac = 1
    orjinal_isim, orjinal_uzanti = os.path.splitext(dosya_adi)
    while os.path.exists(yeni_dosya_yolu):
        yeni_dosya_yolu = os.path.join(hedef_klasor_yolu, f"{orjinal_isim}_{sayac}{orjinal_uzanti}")
        sayac += 1

    try:
        shutil.move(dosya_yolu, yeni_dosya_yolu)
        print(f" Düzenlendi: {dosya_adi} -> {hedef_klasor_adi}/")
    except Exception as e:
        print(f" Hata ({dosya_adi}): {e}")

def mevcut_masaustunu_temizle():
    print(" Mevcut masaüstü dosyaları taranıyor ve düzenleniyor...")
    for eleman in os.listdir(IZLENECEK_KLASOR):
        tam_yol = os.path.join(IZLENECEK_KLASOR, eleman)
        if os.path.isfile(tam_yol):
            dosyayi_tasi(tam_yol)
    print(" Mevcut masaüstü temizliği tamamlandı!\n")
    messagebox.showinfo("Başarılı", "Masaüstü başarıyla temizlendi!")

class DosyaDuzenleyiciHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return
        time.sleep(1) 
        dosyayi_tasi(event.src_path)

def watchdog_baslat():
    event_handler = DosyaDuzenleyiciHandler()
    observer = Observer()
    observer.schedule(event_handler, path=IZLENECEK_KLASOR, recursive=False)
    observer.start()
    print(f"Gözüm üstünde! Yeni dosyalar izleniyor...")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

if __name__ == '__main__':
    if not os.path.exists(IZLENECEK_KLASOR):
        print(f"Hata: {IZLENECEK_KLASOR} yolu bulunamadı!")
        exit()

    izleme_thread = threading.Thread(target=watchdog_baslat, daemon=True)
    izleme_thread.start()

    root = tk.Tk()
    root.geometry("400x200")
    root.title("Masaüstü Düzenleyici")
    root.configure(bg="#1e1e1e")

    yaz = tk.Label(root, text="Masaüstü Düzenleyici", fg="#ffffff", bg="#1e1e1e", font=("Arial", 16, "bold"), pady=20)
    yaz.pack()

    buton = tk.Button(root, text="Şimdi Düzenle", command=mevcut_masaustunu_temizle, bg="#4CAF50", fg="white", font=("Arial", 12), padx=10, pady=5)
    buton.pack(pady=10)

    durum_yazisi = tk.Label(root, text="Durum: Arka planda izleniyor...", fg="#a0a0a0", bg="#1e1e1e", font=("Arial", 9, "italic"))
    durum_yazisi.pack(side="bottom", pady=10)

    root.mainloop()