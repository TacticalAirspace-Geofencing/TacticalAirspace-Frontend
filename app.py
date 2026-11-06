
# -*- coding: utf-8 -*-
# Python dosyamızın UTF-8 karakter kodlamasını kullandığını belirtir.
# Böylece Türkçe karakterleri yorumlarda sorunsuz kullanabiliriz.


# ============================================================
# STREAMLIT AUTHENTICATION FRONTEND
# ============================================================

# Bu dosya uygulamamızın frontend kısmını oluşturur.
# Kullanıcıların Login (giriş) ve Register (kayıt) ekranlarını yönetir.
# Gerçek kullanıcı doğrulama ve veritabanı işlemleri henüz eklenmemiştir.


# ============================================================
# 1. KÜTÜPHANELER
# ============================================================

import streamlit as st
# Streamlit kütüphanesini projeye dahil ediyoruz.
# "as st" sayesinde streamlit yerine kısaca st yazabiliyoruz.
# Örnek: streamlit.title() yerine st.title() kullanıyoruz.


# ============================================================
# 2. SAYFA AYARLARI
# ============================================================

st.set_page_config(
    # Tarayıcı sekmesinde görünecek uygulama adını belirliyoruz.
    page_title="TacticalAirspace-Geofencing",

    # Tarayıcı sekmesinin yanındaki küçük simgeyi belirliyoruz.
    page_icon="✈️",

    # Sayfa içeriğinin ortalanmış ve dar bir alanda görünmesini sağlıyoruz.
    layout="centered"
)

# NOT:
# Sayfa ayarlarını uygulamanın başlangıcında bir kez tanımlıyoruz.
# Login ve Register sayfaları bu ortak ayarları kullanıyor.


# ============================================================
# 3. SESSION STATE (SAYFA DURUMU YÖNETİMİ)
# ============================================================

# Streamlit, kullanıcı bir butona bastığında kodu yeniden çalıştırabilir.
# Session State, bu yeniden çalıştırmalarda bazı bilgileri korumamızı sağlar.

if "page" not in st.session_state:
    # Session State içerisinde "page" adlı değişken yoksa
    # uygulamanın ilk kez açıldığını varsayıyoruz.

    st.session_state.page = "login"
    # Başlangıç sayfasını Login olarak belirliyoruz.
    # Böylece kullanıcı uygulamayı açtığında giriş ekranını görür.

# ÖNEMLİ:
# Buradaki "page" değişkeni kullanıcının hangi ekranda olduğunu tutar.
# "login"    -> Giriş ekranı
# "register" -> Kayıt ekranı
#
# Bu değişken gerçek authentication oturumu değildir.
# Yalnızca frontend ekranları arasında geçiş yapmak için kullanılır.


# ============================================================
# 4. LOGIN PAGE (GİRİŞ EKRANI)
# ============================================================

def login_page():
    # Login ekranını oluşturan fonksiyonu tanımlıyoruz.
    # Bu fonksiyon çağrıldığında giriş ekranındaki tüm bileşenler çizilir.

    st.title("Welcome Back!")
    # Sayfanın üst kısmında büyük bir başlık gösteriyoruz.

    st.write("Login to your account.")
    # Başlığın altında kullanıcıya açıklama metni gösteriyoruz.

    # --------------------------------------------------------
    # LOGIN FORMU
    # --------------------------------------------------------

    with st.form("login_form"):
        # Giriş alanlarını bir form içerisinde topluyoruz.
        # "login_form" formun benzersiz kimliğidir.
        #
        # Form sayesinde kullanıcı e-posta ve şifreyi girdikten sonra
        # Login butonuna basarak iki bilgiyi birlikte gönderebilir.

        email = st.text_input(
            "Email Address"
        )
        # Kullanıcının e-posta adresini yazacağı alanı oluşturuyoruz.
        # Girilen metin "email" değişkenine atanıyor.

        password = st.text_input(
            "Password",

            type="password"
            # Yazılan şifrenin ekranda gizlenmesini sağlıyoruz.
            # Karakterler normal metin yerine gizli olarak gösterilir.
        )
        # Kullanıcının yazdığı şifre "password" değişkenine atanır.
        #
        # NOT: type="password" sadece görsel gizleme sağlar.
        # Şifreyi şifrelemez veya güvenli biçimde saklamaz.

        login_button = st.form_submit_button(
            "Login",
            type="primary",

            use_container_width=True
            # Butonun bulunduğu alanın genişliğini kaplamasını sağlıyoruz.
        )
        # Kullanıcı Login butonuna bastığında
        # "login_button" değişkeni True değerini alır.
        #
        # Butona basılmadığında False olur.

    # --------------------------------------------------------
    # LOGIN FORM KONTROLLERİ
    # --------------------------------------------------------

    if login_button:
        # Kullanıcı Login butonuna bastıysa aşağıdaki kontroller yapılır.

        if email == "" or password == "":
            # E-posta veya şifre alanlarından biri boşsa bu koşul sağlanır.
            # "or" operatörü koşullardan birinin doğru olmasının
            # yeterli olduğunu belirtir.

            st.warning("Please fill in all fields.")
            # Kullanıcıya sarı renkte bir uyarı mesajı gösteriyoruz.
            # Boş alanların doldurulması gerektiğini söylüyoruz.

        else:
            # E-posta ve şifre alanları boş değilse bu bölüm çalışır.
            #
            # Henüz girilen bilgilerin doğru olup olmadığını bilmiyoruz.
            # Çünkü backend authentication bağlantımız bulunmuyor.

            st.info(
                "Login form submitted. Backend not connected yet."
            )
            # Kullanıcıya formun gönderildiğini belirten bilgi mesajı.
            # Bu mesaj başarılı giriş yapıldığı anlamına GELMEZ.

            # TODO: BACKEND LOGIN CONNECTION
            #
            # İleride burada backend'e Login isteği göndereceğiz.
            #
            # Backend şu işlemleri gerçekleştirecek:
            # 1. E-posta adresinin kayıtlı olup olmadığını kontrol eder.
            # 2. Şifrenin doğruluğunu güvenli biçimde kontrol eder.
            # 3. Giriş sonucunu frontend'e gönderir.
            #
            # Frontend ise sonuca göre hata gösterecek
            # veya kullanıcıyı Dashboard ekranına yönlendirecek.

    # --------------------------------------------------------
    # REGISTER SAYFASINA GEÇİŞ
    # --------------------------------------------------------

    st.divider()
    # Login formunun altına yatay bir ayırıcı çizgi ekliyoruz.

    if st.button(
        "Don't have an account? Register",

        use_container_width=True
        # Butonun bulunduğu alanın genişliğini kaplamasını sağlıyoruz.
    ):
        # Kullanıcı Register butonuna bastığında bu blok çalışır.

        st.session_state.page = "register"
        # Session State içerisindeki mevcut sayfa bilgisini değiştiriyoruz.
        # Artık gösterilmesini istediğimiz ekran Register.

        st.rerun()
        # Streamlit uygulamasını yeniden çalıştırıyoruz.
        #
        # Kod tekrar başladığında session_state.page değeri "register"
        # olduğu için Register ekranı gösterilecek.


# ============================================================
# 5. REGISTER PAGE (KAYIT EKRANI)
# ============================================================

def register_page():
    # Yeni kullanıcıların hesap oluşturmak için kullanacağı
    # kayıt ekranını oluşturan fonksiyonu tanımlıyoruz.

    st.title("Create Account")
    # Register ekranının ana başlığını gösteriyoruz.

    st.write("Register to get started.")
    # Kullanıcıya kayıt işlemiyle ilgili kısa açıklama gösteriyoruz.

    # --------------------------------------------------------
    # REGISTER FORMU
    # --------------------------------------------------------

    with st.form("register_form"):
        # Kayıt ekranındaki bilgileri bir form içerisinde topluyoruz.
        # "register_form" formun benzersiz kimliğidir.

        email = st.text_input(
            "Email Address"
        )
        # Kullanıcının kayıt olmak istediği e-posta adresini alıyoruz.
        # Girilen değer "email" değişkeninde saklanır.

        password = st.text_input(
            "Password",

            type="password"
            # Kullanıcının oluşturduğu şifreyi ekranda gizliyoruz.
        )
        # Girilen şifre "password" değişkenine atanır.

        confirm_password = st.text_input(
            "Confirm Password",

            type="password"
            # Şifre tekrarını da gizli biçimde alıyoruz.
        )
        # Kullanıcının şifreyi doğru yazdığını kontrol etmek için
        # ikinci kez şifre girmesini istiyoruz.
        #
        # Girilen değer "confirm_password" değişkenine atanır.

        register_button = st.form_submit_button(
            "Register",
            type="primary",

            use_container_width=True
            # Register butonunun genişliğini ayarlıyoruz.
        )
        # Kullanıcı Register butonuna bastığında
        # "register_button" değişkeni True olur.

    # --------------------------------------------------------
    # REGISTER FORM KONTROLLERİ
    # --------------------------------------------------------

    if register_button:
        # Kullanıcı kayıt formunu gönderdiyse kontrolleri başlatıyoruz.

        if not email or not password or not confirm_password:
            # Üç alandan herhangi biri boşsa bu koşul sağlanır.
            #
            # Python'da boş string ("") False olarak değerlendirilir.
            # "not" operatörü bu durumu tersine çevirir.
            #
            # Dolayısıyla not email ifadesi:
            # "email değişkeni boş mu?" kontrolünü gerçekleştirir.

            st.warning("Please fill in all fields.")
            # Kullanıcıya tüm alanların doldurulması gerektiğini söylüyoruz.

        elif len(password) < 8:
            # "elif" önceki koşul yanlışsa kontrol edilir.
            #
            # len(password) şifrenin karakter sayısını hesaplar.
            # Karakter sayısı 8'den küçükse bu koşul sağlanır.

            st.error("Password must have at least 8 characters.")
            # Kullanıcıya şifrenin en az 8 karakter olması
            # gerektiğini belirten hata mesajı gösteriyoruz.

        elif password != confirm_password:
            # Kullanıcının ilk yazdığı şifre ile ikinci yazdığı şifreyi
            # karşılaştırıyoruz.
            #
            # "!=" operatörü iki değerin birbirine eşit olmadığını belirtir.

            st.error("Passwords do not match.")
            # İki şifre farklıysa kullanıcıya hata mesajı gösteriyoruz.

        else:
            # Bütün frontend kontrolleri başarıyla tamamlandıysa
            # bu kod bloğu çalışır.
            #
            # Ancak kullanıcı henüz veritabanına kaydedilmedi.

            st.info(
                "Registration form submitted. Backend not connected yet."
            )
            # Form doğrulamasının tamamlandığını gösteriyoruz.
            #
            # Bu mesaj kullanıcının gerçekten kayıt olduğu anlamına GELMEZ.

            # TODO: BACKEND REGISTER CONNECTION
            #
            # İleride burada backend'e kayıt isteği göndereceğiz.
            #
            # Backend şu işlemleri yapacak:
            # 1. E-posta adresinin daha önce kullanılıp kullanılmadığını kontrol eder.
            # 2. Şifreyi güvenli bir parola hash algoritmasıyla işler.
            # 3. Kullanıcı bilgilerini veritabanına kaydeder.
            # 4. İşlemin sonucunu frontend'e bildirir.
            #
            # Kayıt başarılı olursa kullanıcıyı Login ekranına
            # yönlendirebiliriz.

    # --------------------------------------------------------
    # LOGIN SAYFASINA GERİ DÖNÜŞ
    # --------------------------------------------------------

    st.divider()
    # Kayıt formunun altına yatay ayırıcı çizgi ekliyoruz.

    if st.button(
        "Already have an account? Login",

        use_container_width=True
        # Butonun bulunduğu alanın genişliğini kaplamasını sağlıyoruz.
    ):
        # Kullanıcı bu butona tıklarsa giriş ekranına döner.

        st.session_state.page = "login"
        # Mevcut sayfayı Login olarak değiştiriyoruz.

        st.rerun()
        # Uygulamayı yeniden çalıştırıyoruz.
        #
        # Session State "login" olduğu için Login ekranı açılır.


# ============================================================
# 6. MAIN APPLICATION (ANA UYGULAMA AKIŞI)
# ============================================================

# Python dosyamız çalıştırıldığında hangi ekranın gösterileceğine
# bu bölüm karar verir.

if st.session_state.page == "login":
    # Session State içerisindeki page değişkeni "login" ise
    # kullanıcının giriş ekranını görmesi gerektiğini anlıyoruz.

    login_page()
    # Yukarıda tanımladığımız login_page fonksiyonunu çağırıyoruz.
    # Böylece Login ekranının bütün bileşenleri oluşturulur.

elif st.session_state.page == "register":
    # Kullanıcı Register ekranına geçmişse
    # page değişkeninin değeri "register" olur.

    register_page()
    # register_page fonksiyonunu çağırıyoruz.
    # Böylece kayıt ekranının bütün bileşenleri oluşturulur.
