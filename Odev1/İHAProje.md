# Proje Tanıtımı
Tasarladığım drone multikopter yapısında bir İHA ve afet veya arama-kurtarma sonrasında ulaşılması zor ya da tehlikeli alanlarda örneğin çöken binaların çevresinde, enkazlık bölgelerde insan ya da ısı kaynağı tespiti yapmak için kullanılacak. Arama-kurtarma ekiplerinin tehlikeli ya da geniş alanları yaya taraması hem zaman alıyor hem de risk oluşturuyor. Bu drone bölgeye hızlıca ulaşıp havadan görüntü ve konum bilgisi göndererek ekiplerin doğru noktaya yönlenmesini sağlıyor. Çalışma mantığında yer kontrol istasyonundan yüklenen tarama rotasına göre kalkış yapıp belirlenen alanda otonom uçuyor, kameradan aldığı görüntüyü işleyerek şüpheli bir durum veya insan izi gördüğünde o noktanın GPS koordinatını ve görüntüsünü yere aktarıyor ve ardından göreve devam edip kalkış noktasına dönüyor.

# MVP Özellikleri
Drone'un ilk olarak kalkış yapması, haritada işaretlenen noktalara sırayla uçması ve görev bitince kalkış noktasına dönüp inmesi gerekiyor çünkü keşif alanını sistematik taramak ve manuel kontrol yükünü azaltmak için bu temel şart. Bunu da ArduPilot veya PX4 uçuş kontrol yazılımı ile Mission Planner ya da QGroundControl üzerinden hazırlanan otonom görev modlarıyla yapabiliyoruz. Bunun yanında batarya yüzdesini veya voltajını, irtifayı, hızı, GPS durumunu ve anlık konumu yer istasyonuna göndermesi şart çünkü uçuşun güvenliğini takip etmek ve pil bitmeden aracı geri çağırmak gerekiyor, bu da uçuş kontrolcü ile yer istasyonu arasında MAVLink protokolü ve telemetri radyo modülleriyle sağlanıyor. Kameradan aldığı görüntüyü işleyip alanda insan veya hedef nesne algıladığında bunu işaretleyip koordinatıyla bildirmesi projenin ana amacını gerçekleştirmek için gerekli ve Raspberry Pi veya Jetson gibi bir görev bilgisayarında Python, OpenCV ve YOLOv8 benzeri bir modelle gerçekleştirilebiliyor. Bağlantı koptuğunda, batarya kritik seviyeye indiğinde veya GPS sensör hatası olduğunda otomatik güvenli moda geçmesi enkaz ya da engebeli alanda drone'un düşmesini veya kaybolmasını önlemek için kritik ve uçuş kontrol yazılımındaki RC, Battery ve EKF GPS failsafe ayarlarının RTL veya Land aksiyonlarına bağlanmasıyla çalışıyor. Son olarak belirlenen maksimum irtifa ve mesafe sınırının dışına çıkmaması ve iniş sırasında zemine güvenli yaklaşması çevredeki engellere çarpmamak için önemli ve geofence sınırları ile aşağı bakan mesafe sensörü verisinin uçuş kontrol yazılımına entegre edilmesiyle sağlanıyor.
# Flowchart
<img width="733" height="1312" alt="Flowchart drawio" src="https://github.com/user-attachments/assets/363cb00c-a123-4733-969a-95d4774952db" />


# Pseudocode
```
BAŞLA
  Uçuş kontrolcüsünü, sensörleri kamerayı ve görev bilgisayarını başlat
  Batarya seviyesini, GPS uydu sayısını ve sensör kalibrasyonunu kontrol et

  EĞER sensörler hazır DEĞİLSE VEYA GPS kilidi yetersizSE:
    Yer istasyonuna "Kalkışa hazır değil" uyarısı gönder
    Sistem hazır olana kadar BEKLE
  DEĞİLSE:
    Görev rotasını waypoint listesini uçuş kontrolcüsüne yükle
    Motorları çalıştır ve belirlenen kalkış irtifasına yüksel

  GÖREV_TAMAMLANDI = YANLIŞ

  GÖREV_TAMAMLANDI YANLIŞ OLDUĞU SÜRECE:
    Batarya, kumanda, telemetri bağlantısı ve geofence sınırını kontrol et

    EĞER batarya kritik seviyedeyse VEYA bağlantı koptuysa VEYA sınır aşıldıysa:
      Kalkış noktasına dön RTL veya güvenli iniş başlat
      GÖREV_TAMAMLANDI = DOĞRU
      DÖNGÜDEN ÇIK

    Sıradaki waypoint noktasına doğru uç
    Kameradan anlık görüntü al ve insan tespit algoritmasını çalıştır

    EĞER hedef tespit edildiyse:
      Drone'un anlık GPS koordinatını, saati ve görüntüyü yer istasyonuna gönder

    EĞER son waypoint noktasına ulaşıldıysa:
      GÖREV_TAMAMLANDI = DOĞRU
  DÖNGÜ SONU

  Kalkış noktasına geri dön ve güvenli şekilde iniş yap
  Motorları durdur ve uçuş loglarını kaydet
BİTİR
```

# Sistem ve Veri Akış Diyagramı
<img width="1032" height="699" alt="SistemVeriAkısDiyagramı drawio" src="https://github.com/user-attachments/assets/41d07161-a129-4ba6-866f-ba5075e8e4a4" />


# Sorun ve Çözüm Önerileri
Açık alanda ani rüzgar veya türbülans yüzünden rotadan sapma olduğunda waypoint hassasiyeti düşüyor, batarya daha hızlı tüketiliyor ve engellere yaklaşma riski artıyor. Bunun için PID hız ve konum kazançlarını rüzgara göre ayarlamak, maksimum yatay hızı sınırlamak ve uçuş öncesi rüzgar hızını kontrol etmek gerekiyor. Enkaz çevresi, yüksek yapılar veya sık ağaçlar nedeniyle GPS sinyali zayıfladığında ya da koptuğunda konum kestirimi bozulup otonom uçuş ve GPS tabanlı RTL aksayabiliyor. Bunu önlemek için GPS pusula modülünü manyetik parazitten uzağa koymak, EKF failsafe ayarını yapmak ve GPS kaybında barometre veya optik akış destekli güvenli inişe geçmesini sağlamak mantıklı. Menzil aşımı, fiziksel engeller veya parazit yüzünden telemetri ya da kontrol bağlantısı kesildiğinde canlı veri ve komut akışı durup müdahale gecikebiliyor. Bu durumda uygun frekansta anten yerleşimi yapmak, uçuş öncesi menzil testi yapmak ve RC GCS failsafe süresini ayarlayıp otomatik RTL veya Land devreye sokmak gerekiyor. Rüzgara karşı uçuş, soğuk hava veya görev bilgisayarının yükü yüzünden batarya beklenenden hızlı tükendiğinde görev yarım kalıp acil iniş gerekebiliyor. Bu yüzden batarya failsafe eşiklerini erken seviyeye çekmek, dönüş için yedek enerji bırakmak ve görev süresini pil kapasitesine göre planlamak gerekiyor. Düşük ışık, hareket bulanıklığı veya karmaşık arka plan nedeniyle görüntü işlemede hatalı ya da eksik tespit yaşanıp yanlış alarm çıkabiliyor veya hedef kaçırılabiliyor. Bunu da tespit güven eşiğini ayarlamak, ardışık karelerde doğrulama kullanmak ve kritik durumlarda görüntüyle birlikte operatör onayı almakla çözebiliriz.
