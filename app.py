from flask import Flask, request, send_file
import yt_dlp
from rembg import remove, new_session
import os
import glob
import time

app = Flask(__name__)

# Render sunucusunda gereksiz dosyaları temizleme fonksiyonu
def clear_temp_files():
    for f in glob.glob("/tmp/temp_*"):
        try: os.remove(f)
        except: pass

# RAM tasarrufu için rembg'nin küçük modelini (u2netp) kullanıyoruz
session = new_session("u2netp")

@app.route('/', methods=['GET'])
def home():
    return "Süper Medya API Çalışıyor!", 200

@app.route('/download', methods=['POST'])
def download():
    clear_temp_files()
    data = request.json
    url = data.get('url')
    fmt = data.get('format')

    try:
        file_path = f"/tmp/temp_media_{int(time.time())}.%(ext)s"
        ydl_opts = {'outtmpl': file_path, 'quiet': True, 'noplaylist': True}

        if fmt == "MP3":
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'}],
            })
        else: # MP4
            ydl_opts.update({
                'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
                'merge_output_format': 'mp4'
            })

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        downloaded_file = glob.glob("/tmp/temp_media_*")[0]
        return send_file(downloaded_file, as_attachment=True)
    except Exception as e:
        return str(e), 500

@app.route('/remove_bg', methods=['POST'])
def remove_bg():
    clear_temp_files()
    try:
        if 'image' not in request.files:
            return "Fotoğraf bulunamadı", 400
            
        file = request.files['image']
        input_data = file.read()
        
        # Arka planı sil (hafif model ile)
        output_data = remove(input_data, session=session)
        
        output_path = f"/tmp/temp_bg_{int(time.time())}.png"
        with open(output_path, 'wb') as o:
            o.write(output_data)
            
        return send_file(output_path, mimetype='image/png', as_attachment=True)
    except Exception as e:
        return str(e), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
