import streamlit as st
import psycopg2
import pandas as pd

# Sayfa ayarı
st.set_page_config(page_title="İnciroğlu Otomotiv | Müşteri Takip Sistemi", layout="wide")

# Bana ilettiğiniz Neon.tech Veritabanı Bağlantınız
DB_URL = "postgresql://neondb_owner:npg_0afpRg5dUwAZ@ep-young-violet-at90a7rq.c-9.us-east-1.aws.neon.tech/neondb?sslmode=require"

# Veritabanı bağlantı fonksiyonu
def get_connection():
    return psycopg2.connect(DB_URL)

# Uygulama açıldığında tabloyu otomatik oluştur (Eğer yoksa)
try:
    conn = get_connection()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS musteriler 
                 (isim TEXT, model TEXT, danisman TEXT, durum TEXT, notlar TEXT)''')
    conn.commit()
    conn.close()
except Exception as e:
    st.error(f"Veritabanı bağlantı hatası: {e}")

# Sol Menü (Sidebar)
st.sidebar.title("İnciroğlu Otomotiv")
st.sidebar.markdown("---")
st.sidebar.info("Müşteri Takip Sistemi - Veritabanı Aktif ✅")

# Ana Başlık
st.title("Müşteri Takip Sistemi")

# 1. BÖLÜM: Müşteri Giriş Formu
with st.form("musteri_formu", clear_on_submit=True):
    st.subheader("📝 Yeni Müşteri Notu Ekle")
    col1, col2 = st.columns(2)
    isim = col1.text_input("Müşteri İsim Soyisim")
    
    tum_modeller = ["BMW 1 Serisi", "BMW 2 Serisi", "BMW 3 Serisi", "BMW 4 Serisi", 
                    "BMW 5 Serisi", "BMW 7 Serisi", "BMW i4", "BMW i5", 
                    "BMW iX3 50 xDrive", "BMW iX", "BMW i7", "BMW X1", "BMW X2", "BMW X3", "BMW X5", "BMW X7"]
    model = col2.selectbox("İlgilendiği Model", tum_modeller)
    
    col3, col4 = st.columns(2)
    danismanlar = ["Çavuş Karakaya", "Furkan Benli", "Raife Karakız", "M.Tugay Karsantı"]
    danisman = col3.selectbox("İlgilenen Danışman", danismanlar)
    durum = col4.selectbox("Satış Durumu", ["Beklemede", "Satış Gerçekleşti", "Kaybedildi"])
    
    notlar = st.text_area("Notlar (Son Görüşme Özeti)")
    
    # Kaydet Butonuna Basıldığında Olacaklar
    if st.form_submit_button("➕ Sistemi Kaydet"):
        if isim != "":
            conn = get_connection()
            c = conn.cursor()
            c.execute("INSERT INTO musteriler (isim, model, danisman, durum, notlar) VALUES (%s, %s, %s, %s, %s)", 
                      (isim, model, danisman, durum, notlar))
            conn.commit()
            conn.close()
            st.success(f"{isim} başarıyla veritabanına kaydedildi!")
        else:
            st.warning("Lütfen müşteri ismini giriniz.")

# 2. BÖLÜM: Durum Paneli ve Kayıtları Listeleme
st.markdown("---")
st.header("📊 Kayıtlı Müşteriler")

# Veritabanından tüm kayıtları çek
try:
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM musteriler", conn)
    conn.close()

    if not df.empty:
        tab1, tab2, tab3 = st.tabs(["✅ Satış Gerçekleşti", "⏳ Beklemede", "❌ Kaybedildi"])
        
        with tab1:
            st.dataframe(df[df["durum"] == "Satış Gerçekleşti"], use_container_width=True)
        with tab2:
            st.dataframe(df[df["durum"] == "Beklemede"], use_container_width=True)
        with tab3:
            st.dataframe(df[df["durum"] == "Kaybedildi"], use_container_width=True)
    else:
        st.info("Sistemde henüz kayıtlı müşteri bulunmuyor. Yukarıdan ilk müşterinizi ekleyebilirsiniz.")
except Exception as e:
    st.error("Veriler yüklenirken bir hata oluştu.")