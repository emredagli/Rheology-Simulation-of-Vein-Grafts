# Doktorlara sorular (açık olanlar)

> Hazırlandı: 10 Aralık 2026. **Güncellendi: 13 Aralık 2026, Study 5 hesaplamaları bittikten
> sonra.** Henüz sorulmadı. İlk tur soruların cevapları:
> [doctor-answers-2026-12-10.md](doctor-answers-2026-12-10.md). Cevap geldikçe her sorunun
> altındaki **Cevap** satırı doldurulur.
>
> Her soruda üç şey yazıyor: soru, neden sorduğumuz, ve cevabın neyi nasıl değiştireceği.
> "Şimdilik varsayım" satırı, cevap gelene kadar modelde neyi kullandığımızı söyler; yani
> hiçbir soru çalışmayı durdurmuyor.

## Study 5'in sonucu, kısaca (soruların dayandığı sayılar)

Ayrıntı: [STUDY_5_SMALL_DIAMETERS.md](../STUDY_5_SMALL_DIAMETERS.md). Model 0.1 ile 0.9 mm
arası verici damarı, kendisinin iki katı çapta bir damara uç uca bağladı.

- **Elle dikilmiş 1:2 birleşimde 0.6 mm'ye kadar ters akış da salınımlı kayma da yok.**
  0.7 ile 0.8 mm arasında, nabzın tepesinde kısa süreli küçük bir ters akış bölgesi beliriyor
  (0.1 ile 0.3 mm uzunluğunda); 0.9 mm'den itibaren tablo 1 mm çalışmalarındaki gibi.
- **Bu sınır varsaydığımız kan akışına bağlı.** Perforatör tipi (yumuşak nabızlı) akış
  varsaydık. Güçlü nabızlı akışta kısa süreli ters akış 0.5 mm'de de görülüyor (0.1 ile
  0.5 mm arası hesaplanmadı). Parmak arterleri bizim varsayımımızın iki katı kan taşıyorsa
  aynı akış koşulu yaklaşık 0.4 mm'de oluşur; bu bir hesap, ayrıca simüle edilmedi.
- **Sınırdaki vakaları daha ince hesapla yineledik, sonuç değişmedi.** 0.6 ile 0.8 mm
  arasındaki ayrım, ters akışın atım içinde hiç belirip belirmediğine dayanıyor; bu ölçü
  tepe anındaki ölçülerden daha az kesin. 0.6, 0.7, 0.8 ve 0.9 mm'yi dört kat ince zaman
  adımıyla yeniden hesapladık: sınıflar aynı kaldı (0.6 mm'de ters akış yok, 0.7 ve 0.8 mm
  sınırda, 0.9 mm'de greft yararlı). Ters akış uzunlukları ise %15 ile 20 oynadı.
- **Araya dikilen ven grefti** salınımlı kayma bölgesini her çapta kaldırdı, nabzın tepesindeki
  ters akışı %80 ile %100 azalttı. Modelde iki dikiş hattının sığdığı en kısa greft 2 ile 3 damar çapı
  boyunda; bu boy her çapta akış için yeterli.
- **Yumuşak (7 derecelik) geçiş** her çapta bozulmayı tamamen kaldırdı.
- **Dikiş hattındaki daralma** 0.3 mm'de akış desenini değiştirmedi ama dikiş hattındaki
  kayma hızını belirledi: daralma yokken 880, %15 daralmayla 1280, %25 daralmayla 1950 (1/s).
  **Sınırdaki 0.7 mm'de ise sonucu daralma belirliyor:** daralma yokken hiç ters akış yok,
  %15 daralmayla 0.1 mm'lik kısa süreli bir bölge, %25 daralmayla 0.5 mm'lik ters akış ve
  salınımlı kayma bölgesi.

## Öncelik sırası

| Sıra | Soru | Neden önce |
|---|---|---|
| 1 | D1: akış yönü (küçükten büyüğe mi?) | Bütün çalışmaların temel varsayımı |
| 2 | D13: parmak arterinde kan akışı ve nabız | "Greft gerekmez" sınırı (0.6 mm mi, 0.3 mm mi) buna bağlı |
| 3 | D14: 1 mm altında 1.5 kat kuralı | Model ile sizin pratiğiniz arasındaki tek açık fark |
| 4 | D8: bu çapta greft dikmek mümkün mü | Greft kurallarının 1 mm altında pratik değeri |
| 5 | D2, D3: gerçek çaplar ve ilk tercih | Sonuçların hangi kısmı klinikte kullanılır |
| 6 | Diğerleri | Dikiş geometrisi, doğrulama |

---

## A. Study 5 (0.1 ile 0.9 mm) sonuçlarının yorumu için sorular

### D1. Kan hangi durumlarda küçük damardan büyük damara akıyor?

**Soru:** Modellerimizin hepsinde kan ince damardan (verici) kalın damara (alıcı) akıyor,
yani akış yönünde bir genişleme var. Sizin ameliyatlarınızda bu durum hangi onarımlarda ve
ne sıklıkta oluyor? Örneğin parmak replantasyonunda arterde kan normalde kalın (proksimal)
uçtan ince (distal) uca akar; serbest flepte besleyici arter flebin arterinden kalın ya da
ince olabilir. Ters yön (kalından inceye) sizin için bir sorun mu?

**Neden soruyoruz:** Akışkanlar mekaniğinde ani genişleme arkasında ters akış bölgesi
oluşur; ani daralmada ise oluşan bölge çok daha küçüktür. Bütün kurallarımız (greft çapı,
greft boyu, "1.5 kattan fazlaysa greft") genişleme yönü için türetildi. İlk cevaplarda
"yan-uç onarımda besleyici damar küçük, flebin damarı büyükse sorun olabilir" dendi; bu,
sorunun genişleme yönünde olduğunu düşündürüyor ama emin değiliz.

**Cevap neyi nasıl etkiler:**
- Sorun yalnızca küçükten büyüğe akışta görülüyorsa: çalışmalar doğru soruyu cevaplıyor;
  yazımda "kurallar yalnızca bu yön için geçerlidir" diye açıkça belirtiriz.
- Kalından inceye akış da sık ve sorunluysa: yeni bir çalışma gerekir (daralma yönü).
  Geometri aynı kalır; akışın girdiği taraf ve giriş koşulları değişir.
- Arterde kan çoğunlukla kalından inceye, vende inceden kalına akıyorsa: ven tarafı için
  nabızsız (sürekli) akışla ayrı bir seri eklemek gerekir.
- Parmak replantasyonunda arter kalından inceye akıyorsa: Study 5'in sonuçları (hepsi
  inceden kalına) parmak arteri için doğrudan geçerli olmaz; bunu açıkça yazarız.

**Şimdilik varsayım:** Yalnızca küçükten büyüğe (genişleme) yönü modelleniyor.

**Cevap:** (bekleniyor)

### D2. 1 mm'nin altında gerçekte hangi çapta arter dikiyorsunuz?

**Soru:** Parmak replantasyonu ve perforatör onarımında diktiğiniz arterler en sık hangi
çapta? Yakın tarihli birkaç ameliyatınızdan örnek verebilir misiniz (damar, iç çap, karşı
damarın çapı)? 0.1 ile 0.3 mm arasında bir arter hiç dikiliyor mu, yoksa bu boyut yalnızca
lenfatik-ven bağlantısında mı görülüyor?

**Neden soruyoruz:** Study 5 her 0.1 mm için hesaplandı (0.1, 0.2, ..., 0.9 mm). Literatürde
dikilen en küçük arterler 0.3 ile 0.5 mm civarında; 0.1 ve 0.2 mm için arter onarımı
bulamadık (parmak ucundaki distal arteriyoller 0.85 ± 0.1 mm, "ultra-mikrocerrahi" 0.5 mm
altı). Bulamamış olmamız, yapılmadığı anlamına gelmeyebilir.

**Cevap neyi nasıl etkiler:**
- 0.1 ve 0.2 mm arter onarımı yoksa: bu iki çap sonuç tablosunda "arter için klinik karşılığı
  yok, lenfatik çalışmaya hazırlık" diye işaretli kalır (şimdiki durum).
- Varsa: 0.1 ve 0.2 mm'deki dikiş geometrisini daha dikkatli kurmamız gerekir (D4).
- En sık çap 0.7 ile 0.9 mm ise: modelin "sınırda" dediği bölge sizin en sık çalıştığınız
  bölgedir; orada ek hesap yapmaya değer.

**Şimdilik varsayım:** Klinik olarak anlamlı arter aralığı 0.3 ile 0.9 mm; 0.1 ve 0.2 mm
keşif amaçlıdır.

**Cevap:** (bekleniyor)

### D3. Çap farkı 1.5 ile 2.5 kat arasındayken ilk tercihiniz ne?

**Soru:** İlk cevaplarda iki farklı ifade vardı. Bir yerde "1.5 ile 2.5 arasında eğik kesim,
balık ağzı, manşet ya da kalın damarın ağzını dikişle daraltma; 2.5'in üstünde uç-yan onarım
ya da ven grefti" dendi. Başka bir yerde "1.5 kattan büyük fark olunca greft koyuyorum"
dendi. 1.5 ile 2.5 arasında ilk tercihiniz hangisi? Ven greftini hangi durumda seçiyorsunuz
(yalnızca damar boyu yetmediğinde mi, yoksa çap farkı için de mi)? 1 mm'nin altında sıra
değişiyor mu?

**Neden soruyoruz:** Greft kurallarımızın (çap ve boy) klinikte ne zaman kullanılacağını
bilmemiz gerekiyor. Okuduğumuz 2025 tarihli bir derleme, çap farkı için ven greftini "çok
nadiren tercih" ettiğini, bunun yerine eğik kesim ve uç-yan onarımı önerdiğini yazıyor.

**Cevap neyi nasıl etkiler:**
- İlk tercih eğik kesim ya da kalın damarı daraltma ise: yumuşak geçiş sonucu (Study 2;
  Study 5'te her çapta bozulmayı tamamen kaldırdı) klinik olarak en önemli sonuç olur; öneri
  tablosunda onu öne alırız ve greft kurallarını "damar boyu yetmediğinde ya da fark çok
  büyük olduğunda" diye sunarız.
- İlk tercih greft ise: mevcut sunum sırası doğru.
- "Kalın damarın ağzını dikişle daraltma" sık kullanılıyorsa: bunu Study 3'teki dikişli
  modelle zaten temsil ediyoruz (kalın ucun dikişle toplanması); ayrı bir vaka olarak öne
  çıkarırız.

**Şimdilik varsayım:** İkisi de raporlandı; her çapta hem yumuşak geçiş hem greft vakası
hesaplandı.

**Cevap:** (bekleniyor)

### D4. İğne çapı ve duvar kalınlığı

**Soru:** 11-0 ve 12-0 iplikle kullandığınız iğnenin çapı kaç mikron? 0.3 mm ve 0.8 mm'lik
bir arterde duvar kalınlığı kabaca ne kadar?

**Neden soruyoruz:** "İğneyi kenardan en az iğne çapının 2 ile 3 katı içeriden geçiririz"
kuralı, damar küçülse de küçülmeyen bir alt sınır demek. Literatürde 0.5 mm altı için
"50 mikron iğneli 11-0" geçiyor; buna göre alt sınır 0.10 ile 0.15 mm olur. Bu, 0.3 mm'lik
damarda çapın yaklaşık yarısı, 0.1 mm'lik damarda çapından fazla.

**Cevap neyi nasıl etkiler:**
- İğne 50 mikron civarındaysa: modelde iğnenin kenardan giriş mesafesini en az 0.125 mm
  olarak tutarız (şimdiki varsayım). Küçük damarda dikiş bölgesi oransal olarak uzar,
  dikilebilir en kısa greft de uzar.
- İğne daha inceyse (örneğin 30 mikron): alt sınır 0.06 ile 0.09 mm'ye iner. Study 5'te bunu
  0.3 mm'de denedik: akış deseni değişmedi (ters akış yine yok), ama dikiş hattındaki kayma
  hızı 1280'den 1780'e (1/s) çıktı, çünkü dikiş bölgesi kısalınca daralma daha keskin oluyor.
  Yani iğne çapı "greft gerekir mi" kararını değil, dikiş hattındaki kayma hızını etkiliyor.
- Duvar kalınlığı beklediğimizden (çapın yaklaşık %15 ile 20'si) çok farklıysa: Study 3'teki
  "giriş mesafesi yaklaşık 1.5 duvar kalınlığı" varsayımı da güncellenir.

**Şimdilik varsayım:** 50 mikron iğne; kenardan giriş mesafesi çapın %15'i, ama en az
0.125 mm; duvar kalınlığı çapın %15 ile 20'si.

**Cevap:** (bekleniyor)

### D5. Dikiş hattında lümen: "küçük damara yakın" ne demek?

**Soru:** "Çap farkı varsa dikiş hattı küçük çaplı olana yakın bir değer oluyor" dediniz.
Bunu şöyle mi anlamalıyız: dikiş hattında lümen, ince damarın (dilatasyondan sonraki) çapı
kadardır, onun altına inmez; kalın damar dikişle ona doğru toplanır ve birkaç yüz mikron
sonra kendi çapına açılır? Yoksa dikiş hattı ince damarın çapından da dar mı kalıyor?
Mümkünse üç ayrı değer: ince damarın işlem öncesi çapı, genişletildikten sonraki çapı ve
dikiş bittikten sonra dikiş hattındaki en dar iç çap.

**Neden soruyoruz:** Modelimizde dikiş hattında, tek bir fare arterinde yapılmış OCT
ölçümüne dayanarak %15'lik bir daralma var. "İdeal olarak daralmaz" cevabı bu değerin
bazı onarımlarda sıfır olabileceğini söylüyor.

**Cevap neyi nasıl etkiler:** Study 5'te 0.3 mm ve 0.7 mm'de üçünü de hesapladık (%0, %15,
%25). 0.3 mm'de üçünde de ters akış yok; fark dikiş hattındaki kayma hızında: 880, 1280 ve
1950 (1/s). Daralmasız vakadaki 880, o damarın dikişsiz halindeki değerle aynı. 0.7 mm'de
daralma sonucu değiştiriyor: ters akış uzunluğu 0, 0.1 ve 0.5 mm; kayma hızı 720, 1390 ve
2440 (1/s).
- "İnce damarın çapının altına inmez" ise: temel vakayı daralmasız (%0) alırız. Küçük damarda
  bu, dikiş hattının kayma hızını hiç artırmadığı anlamına gelir. 1 mm civarında ise
  (Study 3) daralmasız vakada ters akış da sıfır çıkmıştı, yani sonuçlar iyimser yönde
  değişir ve "greft gerekir" sınırı daha büyük çapa kayar.
- "Genelde biraz dar kalır" ise: şimdiki %15 temel varsayımı kalır.

**Şimdilik varsayım:** Temel %15; 0.3 mm ve 0.7 mm'de %0 ve %25 duyarlılık vakaları.

**Cevap:** (bekleniyor)

### D6. Karaciğer nakli ve 1.5 ile 2.5 mm aralığı ayrı bir çalışma olsun mu?

**Soru:** Asıl kullanım alanınız 1.5 ile 2.5 mm (karaciğer nakli, serbest doku nakli). Bu
aralık için ayrı bir çalışma ister misiniz? İsterseniz: karaciğer naklindeki Doppler
ölçümünden tipik tepe hızı, RI ve arter çapını alabilir miyiz? Verici ve alıcı arter
arasındaki tipik çap farkı ne kadar?

**Neden soruyoruz:** Serbest flep damarları (5 ile 15 mL/dk) mevcut çalışmaların akış
aralığında kalıyor. Karaciğer arteri ise çok daha fazla kan taşıyor (literatürde yetişkinde
ortalama 300 mL/dk civarı; küçük çocukta 60 mL/dk'nın altında tromboz riski yüksek). Bu akışta
Reynolds sayısı bizim sınadığımız aralığın 5 ile 10 katı; orada akış gerçekten türbülansa
yaklaşabilir ve bugünkü (laminer, eksenel simetrik) model yetmeyebilir.

**Cevap neyi nasıl etkiler:**
- İsteniyorsa: ayrı bir çalışma planlanır; büyük olasılıkla üç boyutlu model gerekir, yani
  maliyeti Study 5'ten yüksektir. Tepe hızı, RI ve çap bize akış için bir tahmin verir;
  varsa cihazın verdiği zaman ortalamalı akış (mL/dk) çok daha iyidir.
- İstenmiyorsa: ana sayfaya "kurallar 1 mm'lik verici damarda ve flep akışına karşılık
  gelen Reynolds sayılarına kadar hesaplandı; 1.5 ile 2.5 mm çaplar ayrıca hesaplanmadı,
  karaciğer arteri kapsam dışı" notu konur.

**Şimdilik varsayım:** Study 5'e dahil değil; yazımda kapsam dışı olarak belirtilecek.

**Cevap:** (bekleniyor)

---

## B. Önceki çalışmalar (Study 1 ile 4) ve kuralların pratikte kullanımı

### D7. Greft çapını ne kadar hassas seçebiliyorsunuz?

**Soru:** Kuralımız greft çapının iki damarın geometrik ortalaması olmasını söylüyor
(örneğin 1 mm ile 2 mm arasında 1.4 mm). Ameliyatta istediğiniz çapta ven bulabiliyor
musunuz? Çapı ne kadar hassas ölçüyorsunuz (0.1 mm, 0.25 mm)? Ven arter basıncı altında ne
kadar genişliyor?

**Neden soruyoruz:** Study 1'de en iyi çapın çevresi oldukça düz çıktı: 1 mm ile 2 mm arasında
1.2 ile 1.55 mm'lik her greft benzer sonuç veriyor. Kuralı bir tek sayı yerine bir aralık
olarak vermek daha kullanışlı olabilir.

**Cevap neyi nasıl etkiler:**
- Ölçüm hassasiyeti 0.2 ile 0.3 mm ise: öneriyi "şu aralıktaki her çap uygundur" biçiminde
  yazarız ve cerrah için basit bir tablo hazırlarız.
- Ven basınç altında belirgin genişliyorsa (örneğin %20 ile 30): kural "basınç altındaki çap"
  için yazılmalı; "boş ven şu kadar ince seçilmeli" diye bir düzeltme ekleriz.

**Şimdilik varsayım:** Çaplar basınç altındaki iç çaptır; greft çapı seçilebilir kabul
ediliyor.

**Cevap:** (bekleniyor)

### D8. 1 mm'nin altında ven grefti dikmek pratikte mümkün mü, hangi boyda?

**Soru:** 0.3 ile 0.8 mm'lik bir arterde araya 2 ile 3 damar çapı boyunda (yani 0.6 ile
2.4 mm) bir ven grefti dikmek teknik olarak mümkün mü? Yoksa bu çapta greft ancak çok daha
uzun olabilir, ya da pratikte hiç seçenek değil mi? Daha büyük damarlarda kullandığınız
greftler genelde kaç mm; kıvrılma (kinking) hangi boydan sonra sorun oluyor?

**Neden soruyoruz:** Boy kuralımız 1 mm altında çok kısa bir greft istiyor (yarım ile bir
buçuk damar çapı). Modelde iki dikiş hattının yan yana sığdığı en kısa greft bundan uzun:
0.3 mm ve üstünde yaklaşık 2.1 çap, 0.2 mm'de 2.3 çap, 0.1 mm'de 3 çap. Bu sayı bizim
geometri kurgumuzdan geliyor (iki dikiş bölgesi ve aralarında çok kısa bir serbest ven
parçası), cerrahi bir ölçüm değil. Study 5'in "dikilebilen her greft akış için yeterince
uzundur" sonucu bu sayıya dayanıyor.

**Cevap neyi nasıl etkiler:**
- Pratik en kısa boy bundan da uzunsa: sonuç değişmez, daha da güçlenir; boy kuralı 1 mm
  altında bağlayıcı değildir ve boy tamamen cerrahi bir seçimdir.
- Bu çapta greft pratikte dikilemiyorsa: greft kuralları 1 mm altında yalnızca kuramsal
  kalır; öneriyi yumuşak geçiş, eğik kesim, manşet ya da uç-yan onarım üzerine kurarız.
- Kıvrılma kısa boyda bile sorunsa: bunu sınırlılık olarak yazarız (model düz damar
  varsayıyor).

**Şimdilik varsayım:** Dikişli greftin boyu, kuralın verdiği değer ile modelde iki dikiş
bölgesinin sığdığı en kısa boydan büyük olanı (2.1 ile 3 damar çapı).

**Cevap:** (bekleniyor)

### D9. İnce ucu büyütme ve kalın ucu küçültme: geçiş ne kadar uzun olabiliyor?

**Soru:** İlk cevaplarınıza göre iki ayrı yol var; ikisi için ayrı soruyoruz.
- **İnce damarın ağzını büyütmek** (eğik kesim, balık ağzı): ağız ne kadar büyüyor (örneğin
  1 mm'lik damarda 1.3 mm'ye mi, 1.5 mm'ye mi)? Bu büyüme damar boyunca kaç mm'lik bir
  uzunluğa yayılıyor?
- **Kalın damarı ince damara uydurmak** (ağzını dikişle daraltmak, kama çıkarmak): kalın
  damarın daraldığı bölge kaç mm uzunluğunda oluyor? Örneğin 1 mm'den 2 mm'ye geçişi 4 mm'lik
  bir uzunluğa yaymak mümkün mü, yoksa geçiş 1 mm'den kısa mı kalıyor? 0.5 mm'lik bir damarda
  2 mm'lik bir geçiş yapılabilir mi?

**Neden soruyoruz:** Modelde 7 derecelik yumuşak bir geçiş, hem 1 mm'de (Study 2) hem 0.1 ile
0.9 mm arasındaki her çapta (Study 5) bozulmayı tamamen kaldırdı. Ama 7 derece, 1:2 çap
farkında yaklaşık 4 damar çapı uzunluğunda bir geçiş demek (1 mm'lik damarda 4 mm, 0.5 mm'lik
damarda 2 mm). 20 derecelik dik geçişte (yaklaşık 1.4 çap) 1 mm'de ters akış kalıyordu. Hangi
uzunluğun gerçekçi olduğunu bilmiyoruz. Ayrıca modelimizde geçiş her yönden simetrik bir
koni; eğik kesim ve balık ağzı simetrik değil.

**Cevap neyi nasıl etkiler:**
- Gerçekçi geçiş kısaysa (dik açı): her çapta hesapladığımız yumuşak geçiş vakasını o açıyla
  yeniden hesaplarız (13 vaka) ve "yumuşak geçiş her şeyi çözer" sonucunu yumuşatırız.
- 4 çap civarı mümkünse: 7 derece sonucu olduğu gibi kullanılır ve en güçlü önerimiz olur.

**Şimdilik varsayım:** 7 derecelik simetrik geçiş; 20 derece yalnızca 1 mm için hesaplandı.

**Cevap:** (bekleniyor)

### D10. Sizin için en önemli sonuç hangisi: erken tromboz mu, geç daralma mı?

**Soru:** Çap farkı olan onarımlarda gördüğünüz sorun ne zaman ve nerede ortaya çıkıyor?
İlk saatler ve günlerde pıhtı mı (tam dikiş hattında mı, hemen arkasında mı), yoksa haftalar
sonra damar duvarının kalınlaşması mı?

**Neden soruyoruz:** Ölçtüğümüz büyüklükler farklı mekanizmalara bağlanıyor. Dikiş
hattındaki yüksek kayma hızı literatürde trombosit tutunması ve erken pıhtıyla
ilişkilendiriliyor (kullandığımız 1000 1/s düzeyi yalnızca bir gösterge; kesin bir eşik
değil). Ters akış ve salınımlı kayma (kayma yönünün her atımda değişmesi, OSI) ise kanın
duvarda oyalanmasına ve uzun vadede duvar kalınlaşmasına bağlanıyor. Hangi büyüklüğün sizin
gördüğünüz soruna karşılık geldiğini bilirsek kuralları o büyüklüğe göre kurarız.

**Cevap neyi nasıl etkiler:**
- Sorun erken pıhtı ve dikiş hattındaysa: karar ölçütü olarak dikiş hattındaki tepe kayma
  hızını öne alırız. Study 5'e göre bu büyüklük çapla neredeyse değişmiyor (0.1 ile 1 mm
  arasında 1270 ile 1470 1/s), ama bunun anlamı değişiyor: 1 mm'de dikiş hattı kayma hızını
  dikişsiz damara göre 2.3 katına çıkarıyor, 0.1 mm'de yalnızca 1.2 katına. Yani küçük damarda
  dikiş hattının göreli etkisi azalıyor; o zaman belirleyici olan dikiş hattındaki daralma
  olur (D5) ve greft bu ölçütü iyileştirmez (greftli vakada iki dikiş hattı var).
- Sorun dikiş hattının arkasındaki bölgedeyse: bugünkü ölçütler (ters akış uzunluğu,
  salınımlı kayma) doğru.

**Şimdilik varsayım:** Ters akış uzunluğu ve OSI ana ölçüt; dikişli vakalarda tepe kayma hızı
ayrıca raporlanıyor.

**Cevap:** (bekleniyor)

### D11. Ven greftinde kapakçık ve yön

**Soru:** Ara greft olarak kullandığınız ven parçasında kapakçık oluyor mu? Grefti ters
çevirerek mi dikiyorsunuz? Kısa greftlerde kapakçıksız bir parça seçebiliyor musunuz?

**Neden soruyoruz:** Modelimizde greft düz, kapakçıksız bir borudur. Kapakçık varsa akışı
greftin içinde ayrıca bozar.

**Cevap neyi nasıl etkiler:**
- Kısa greftlerde kapakçık yoksa: model yeterli, yalnızca bunu yazarız.
- Kapakçık sık bulunuyorsa: sınırlılık olarak yazarız; istenirse kapakçıklı bir greft vakası
  eklenebilir (üç boyutlu model gerekir).

**Şimdilik varsayım:** Kapakçıksız düz greft.

**Cevap:** (bekleniyor)

### D12. Sonuçları gerçek verilerle karşılaştırma imkânı var mı?

**Soru:** Elinizde çap farkı ve onarım yöntemine göre açıklık (patency) sonuçlarını içeren
bir vaka serisi var mı? Ameliyatta akış ölçümü (transit-time akış ölçer ya da Doppler)
yapma imkânınız olur mu? Hayvan modelinde (örneğin sıçan femoral arteri) bir doğrulama
deneyi düşünülebilir mi?

**Neden soruyoruz:** Bütün sonuçlarımız modele dayalı. Hakemli bir yayında en çok sorulacak
soru "bu gerçek hastalarda ya da deneyde doğrulandı mı?" olacak.

**Cevap neyi nasıl etkiler:**
- Vaka serisi varsa: model tahminlerini gerçek sonuçlarla yan yana koyarız (damar çapı, çap
  oranı, yöntem, sorun çıktıysa ne zaman ve nerede); bu, çalışmanın değerini en çok artıracak
  adım olur.
- Akış ölçümü mümkünse: en zayıf girdimiz olan akış miktarını ölçümle değiştiririz (bkz.
  D13).
- Hiçbiri yoksa: sonuçlar "hipotez üreten model çalışması" olarak sunulur.

**Şimdilik varsayım:** Doğrulama verisi yok; sonuçlar model tabanlı karşılaştırmadır.

**Cevap:** (bekleniyor)

---

## C. Study 5 sonuçlarının doğurduğu yeni sorular

### D13. Parmak arterinde ve perforatörde kan akışı ne kadar, nabız ne kadar güçlü?

**Soru:** 1 mm'nin altında diktiğiniz arterlerin çoğu parmak arteri mi, perforatör mü?
Parmak arterinde ya da perforatörde ameliyat sırasında ya da sonrasında Doppler ile tepe
hızı ve direnç indeksi (RI) ölçme imkânınız var mı? Varsa birkaç ölçüm (damar çapıyla
birlikte) alabilir miyiz? Hangi küçük arterlerde nabız belirgin biçimde güçlüdür?

**Neden soruyoruz:** Study 5'in en zayıf girdisi kan akışı. Küçük damarlar için ölçüm
bulamadığımız için akışı göz arterlerinde ölçülmüş bir yasadan ve 1 mm için kendi
varsayımımızdan türettik, nabzı da flep perforatörlerinden aldık. "0.6 mm'ye kadar greft
gerekmez" sonucu bu varsayımla çıkıyor. Okuduğumuz bir çalışmaya göre parmak arterleri bizim
1 mm varsayımımızın 2 ile 2.5 katı kan taşıyor ve nabızları daha güçlü; iki kat akışta aynı
akış koşulu yaklaşık 0.4 mm'de oluşur (hesap; simüle edilmedi), güçlü nabızda sınır daha da
küçük olabilir.

**Cevap neyi nasıl etkiler:**
- Ölçüm alınabiliyorsa: o damarın akış koşulunu (Reynolds sayısı) hesaplar ve tablodaki
  yerine bakarız. Nabız biçimi bizimkinden çok farklıysa birkaç ek simülasyon gerekir.
- Çoğu onarım parmak arteriyse ve ölçüm yoksa: öneriyi "perforatörde 0.6 mm'ye kadar; parmak
  arterinde sınır büyük olasılıkla daha küçük (yaklaşık 0.4 mm ya da altı)" diye iki satırda
  veririz.
- Çoğu onarım perforatörse: şimdiki sunum doğru.

**Şimdilik varsayım:** Perforatör tipi akış; güçlü nabız yalnızca 0.1, 0.5 ve 0.9 mm'de
hesaplandı.

**Cevap:** (bekleniyor)

### D14. 1 mm'nin altında da "1.5 kattan büyük farkta greft" kuralını uyguluyor musunuz?

**Soru:** İlk cevaplarda "fark 1.5 kattan büyük olunca greft koyuyorum" ve "bu boyutlarda
greft kullanıyorum" dediniz; aynı zamanda "çap küçüldükçe uyumsuzluğa tolerans artıyor"
dediniz. 0.5 ile 0.8 mm arasında 1:2 farkı olan bir arteri greftsiz, doğrudan diktiğiniz
oldu mu? Sonuç ne oldu? Bu çapta greft koyduğunuzda nedeni çap farkı mı, damar boyunun
yetmemesi mi?

**Neden soruyoruz:** Model, perforatör tipi akışta 1:2 farkta 0.6 mm'ye kadar akış açısından
grefte gerek görmüyor. Sizin pratiğiniz daha temkinli görünüyor. İkisi çelişmek zorunda
değil (greftin başka nedenleri olabilir, ya da modelin akış varsayımı düşük olabilir), ama
hangisi olduğunu bilmemiz gerekiyor.

**Cevap neyi nasıl etkiler:**
- Bu çapta doğrudan dikiş sorunsuz gidiyorsa: model sonucu klinik gözlemle desteklenmiş
  olur; yazımda böyle belirtiriz.
- Doğrudan dikişte sorun görüyorsanız: nedeni modelin bir varsayımı (akış, nabız, dikiş
  hattındaki daralma, yön) olabilir, ama modelde hiç olmayan etkenler de olabilir (dikiş
  travması, spazm, gerginlik). D5 ve D13'ün cevaplarıyla hangisinin olası olduğuna bakarız
  ve "greft gerekmez" sonucunu yalnızca "akış açısından" diye sınırlı tutarız.
- Greftin nedeni damar boyuysa: çap farkı için öneriyi model sonucuna göre, boy için sizin
  pratiğinize göre ayrı yazarız.

**Şimdilik varsayım:** Sonuç yalnızca "akış açısından" ifadesiyle veriliyor ve klinikte
sınanmadığı belirtiliyor.

**Cevap:** (bekleniyor)

### D15. Küçük ve kısa süreli bir ters akış bölgesi klinik olarak önemli mi?

**Soru:** Model iki durumda dikiş hattının hemen arkasında kısa süreli bir ters akış bölgesi
gösteriyor; ikisinde de bu bölge atımın yaklaşık onda biri kadar bir süre var:

- 0.7 mm'lik damarda: en çok 0.2 mm uzunluğunda; kayma yönünün kalıcı olarak değiştiği bir
  bölge hiç yok.
- 0.8 mm'lik damarda: en çok 0.4 mm uzunluğunda; kayma yönünün atım içinde değiştiği
  0.06 mm'lik bir bölge var. Greft bu ters akışı %90 azaltıyor.

Sizce bu büyüklükte ve bu kadar kısa süreli bir bölge önemsenmeli mi? Hangi boy ya da hangi
süre sizi rahatsız ederdi? Elinizde bu çaplarda doğrudan dikilmiş ve sorun çıkarmış ya da
çıkarmamış olgular varsa, hangi tarafa yazmamız gerektiğini onlar gösterir.

**Neden soruyoruz:** "Greft gerekmez", "sınırda" ve "greft yararlı" sınıflarını bizim
koyduğumuz ölçülerle ayırıyoruz: dikişli birleşimde atımın hiçbir anında ters akış yoksa
"gerekmez"; kayma yönünün değiştiği bölge damar çapının onda birinden uzunsa "yararlı"; arası
"sınırda". Bu ölçüler klinik bir eşik değil, modelin işaretleri. 0.7 ve 0.8 mm'nin hangi
tarafa yazılacağı sizin değerlendirmenize bağlı.

**Cevap neyi nasıl etkiler:**
- Bu kadar küçük ve kısa süreli bir bölge önemsizse: 0.7 mm, belki 0.8 mm de "greft
  gerekmez" tarafına geçer.
- Her ters akış önemliyse: sınır 0.6 mm'de kalır; 0.8 mm "greft yararlı" tarafına yazılır.

**Şimdilik varsayım:** 0.7 ve 0.8 mm "sınırda".

**Cevap:** (bekleniyor)

### D16. 1 mm'nin altında 1:2'den büyük çap farkı oluyor mu?

**Soru:** 1 mm'nin altındaki onarımlarda karşılaştığınız en büyük çap farkı ne kadar? 1:3
gibi farklar oluyor mu?

**Neden soruyoruz:** Study 5 yalnızca 1:2 farkı hesapladı (ilk cevaplarda bunun gerçekçi
olduğunu söylemiştiniz). 1 mm'lik damarda 1:3 farkta tek greft yetmiyordu.

**Cevap neyi nasıl etkiler:**
- 1:2 üst sınırsa: Study 5 yeterli.
- 1:3 de görülüyorsa: 0.3, 0.5 ve 0.7 mm'de 1:3 için birkaç ek hesap yaparız (yaklaşık 10
  vaka, bir günden az).

**Şimdilik varsayım:** 1 mm altında 1:2.

**Cevap:** (bekleniyor)
