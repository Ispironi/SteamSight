import requests
import pandas as pd

# SteamSpy API URL'si - Sadece 'Indie' etiketli oyunları hedefliyoruz
url = "https://steamspy.com/api.php?request=tag&tag=Indie"

response = requests.get(url)

if response.status_code == 200:
    data = response.json()
    
    # SteamSpy veriyi sözlük (dictionary) formatında döndürüyor, 
    # bunu satır ve sütunları düzgün olan bir tabloya (DataFrame) çeviriyoruz
    df = pd.DataFrame.from_dict(data, orient='index')

    # Bize projenin "başarı" metrikleri için lazım olan sütunları seçiyoruz
    # name: Oyun adı, developer: Geliştirici
    # price: Fiyat, positive/negative: İnceleme sayıları, 
    # ccu: Anlık oyuncu (popülerlik/başarı metriği olabilir), owners: Sahip olma aralığı
    secili_sutunlar = ['name', 'developer', 'price', 'positive', 'negative', 'ccu', 'owners']
    df_temiz = df[secili_sutunlar]

    # Ufak bir veri temizliği: SteamSpy fiyatları cent cinsinden verir. 
    # Analiz ederken kafamız karışmasın diye 100'e bölüp dolar formatına getiriyoruz.
    df_temiz['price'] = pd.to_numeric(df_temiz['price'], errors='coerce').fillna(0) / 100.0

    # Veriyi CSV dosyası olarak kaydediyoruz ki sonraki aşamalarda rahatça okuyalım
    df_temiz.to_csv("indie_oyun_verileri.csv", index=False)
    print("İşlem tamam! 'indie_oyun_verileri.csv' dosyası çalışma klasörüne kaydedildi.")

else:
    print(f"API'ye bağlanırken bir sıkıntı çıktı kanka. Hata kodu: {response.status_code}")