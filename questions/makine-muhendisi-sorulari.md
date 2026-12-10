# Makine mühendisine sorular

> Hazırlandı: 10 Aralık 2026. Henüz sorulmadı. Cevap geldikçe her sorunun altındaki
> **Cevap** satırı doldurulur.
>
> Amaç: ölçtüğümüz büyüklükler ve izlediğimiz yöntem, bir akışkanlar mekaniği uzmanının
> gözünden doğru mu? Her soruda üç şey yazıyor: soru, neden sorduğumuz, ve cevabın neyi nasıl
> değiştireceği.

## Önce okunması gerekenler (yaklaşık 30 dakika)

1. [README.md](../README.md): çalışmaların özeti, kurallar ve cerraha öneri tablosu.
2. [STUDY_1_SUDDEN_STEPS.md](../STUDY_1_SUDDEN_STEPS.md): yöntem, ölçütler ve iki kuralın
   türetilmesi.
3. [study5/phase0/PHASE0_FINDINGS.md](../study5/phase0/PHASE0_FINDINGS.md): 0.1 mm'de
   karşılaştığımız sayısal sorun (M6 ve M7 için).

## Yöntemin bir sayfalık özeti

- **Problem:** ince bir arter (çap D1, yaklaşık 1 mm) daha kalın bir artere (D2) uç uca
  dikiliyor. Araya çapı D3 olan bir ven grefti konursa akış ne kadar düzelir?
- **Model:** OpenFOAM v2512, `pimpleFoam` (PISO modunda: 1 dış döngü, 2 basınç düzeltmesi).
  Eksenel simetrik 5 derecelik kama (wedge) ağ. Laminer, sıkıştırılamaz, Newton tipi akışkan
  (μ = 3.5 mPa·s, ρ = 1060 kg/m³). Rijit duvar (Study 4'te duvar hareketi dışarıdan verildi).
- **Ağ ve şemalar:** radyal hücre 0.03 mm, eksenel hücre 0.08 ile 0.2 mm (yaklaşık 17 radyal
  hücre). Zaman: `backward` (ikinci mertebe). Konveksiyon: `linearUpwind`. Courant en fazla 1,
  zaman adımı en fazla 1 ms.
- **Sınır koşulları:** girişte zamana bağlı debi Q(t) ile parabolik hız profili (karotis
  benzeri dalga, 70 atım/dk); çıkışta p = 0; duvarda kaymama.
- **Boyutsuz sayılar:** Re_peak 21 ile 88, Womersley sayısı 0.75 (1 mm'de). Study 5'te
  Re_peak 0.4'e, Womersley 0.075'e kadar iniyor.
- **Süre:** 3 kalp atımı; ilk atım atılıyor, ortalamalar 2. ve 3. atımdan alınıyor.
- **Ölçütler:**
  1. ters akış uzunluğu: tepe sistolde duvar kayma gerilmesinin eksi olduğu bölgenin boyu,
  2. OSI > 0.1 uzunluğu: salınımlı kayma indeksinin 0.1'i aştığı duvar boyu,
  3. TAWSS: zaman ortalamalı duvar kayma gerilmesi,
  4. toparlanma uzunluğu: TAWSS'nin tam gelişmiş değerin %10 yakınına döndüğü mesafe.
- **Çıkan iki kural:** greft çapı `D3 = √(D1·D2)`; en kısa greft boyu
  `L_min = 0.14·Re_peak·(D3 − D1)` (toparlanma uzunluğunun 2 katı; 24 ölçüme uydurma, RMS
  sapma %12).

## Öncelik sırası

| Sıra | Soru | Neden önce |
|---|---|---|
| 1 | M1, M2: ölçütler ve eşikler doğru mu | Bütün sonuçlar bunlara dayanıyor |
| 2 | M3, M4: iki kuralın fiziksel dayanağı | Çalışmanın ana çıktısı |
| 3 | M5: doğrulama (deney ya da kıyaslama) | Yayın için en büyük eksik |
| 4 | M6, M7: sayısal ayarlar | Study 5'in üretim koşularından önce kesinleşmeli |
| 5 | Diğerleri | Kapsam ve sunum |

---

## A. Ölçütler ve yöntem

### M1. Seçtiğimiz ölçütler bu soru için doğru ölçütler mi?

**Soru:** Bir çap geçişinin "ne kadar kötü" olduğunu dört büyüklükle ölçüyoruz: tepe
sistoldeki ters akış uzunluğu, OSI > 0.1 uzunluğu, TAWSS ve toparlanma uzunluğu. Bunlar bir
akışkanlar mekaniği uzmanının seçeceği büyüklükler mi? Eksik ya da yanıltıcı olan var mı?
Özellikle şunları eklemeli miyiz: basınç kaybı (ya da viskoz enerji yitimi), kalma süresi
(pasif skaler ya da parçacık izleme ile), duvar kayma gerilmesi gradyanı, kayma hızına
maruz kalma süresi (trombosit etkinleşmesi için)?

**Neden soruyoruz:** Ölçütleri damar hemodinamiği literatüründen aldık, ama hangisinin
"greft gerekir" kararını taşıyacağını biz seçtik. Bir ölçüt eklemeyi denedik (düşük TAWSS
uzunluğu) ve başarısız oldu: çap farkı büyüdükçe büyümüyordu. Max RRT'yi de bıraktık, çünkü
ortalama kayma gerilmesinin işaret değiştirdiği noktada sonsuza gidiyor ve ağa bağlı
kalıyor.

**Cevap neyi nasıl etkiler:**
- Ölçütler uygunsa: değişiklik yok; yazıma "ölçütler bir makine mühendisi tarafından gözden
  geçirildi" notu eklenir.
- Basınç kaybı ya da enerji yitimi önerilirse: mevcut bütün koşulardan sonradan
  hesaplanabilir (yeniden koşmak gerekmez); kuralları bu ölçütle de sınarız.
- Kalma süresi önerilirse: yeniden koşu gerekir (ek bir taşınım denklemi); önce birkaç vakada
  deneriz.

**Cevap:** (bekleniyor)

### M2. Eşik değerleri keyfi mi?

**Soru:** Üç eşik kullanıyoruz: OSI > 0.1, toparlanma için "tam gelişmiş değerin %10'u" ve
kuralın "tuttuğunu" söylemek için %15 tolerans. Bu eşiklerin sonuçlara etkisini nasıl
göstermeliyiz? Eşikten bağımsız bir büyüklük (örneğin bir integral) daha doğru olur mu?

**Neden soruyoruz:** Study 4'te duvar hareketi ters akış bölgesini büyütmediği halde
OSI > 0.1 uzunluğunu 1.34 mm'den 1.85 mm'ye çıkardı, çünkü OSI o bölgede 0.1'in hemen
çevresindeydi. Yani eşik tabanlı uzunluklar eşiğe yakın bölgelerde kırılgan.

**Cevap neyi nasıl etkiler:**
- "Eşik duyarlılığını raporlayın" denirse: her uzunluğu iki komşu eşikle de (örneğin 0.08 ve
  0.12) veririz; yalnızca analiz betiği değişir.
- İntegral bir büyüklük önerilirse (örneğin OSI'nin duvar boyunca integrali): onu ana ölçüt,
  eşikli uzunluğu yardımcı ölçüt yaparız; kurallar bu büyüklükle yeniden uydurulur.

**Cevap:** (bekleniyor)

### M3. Boy kuralı `L_min = 0.14·Re_peak·(D3 − D1)` fiziksel olarak savunulabilir mi?

**Soru:** Laminer ani genişlemede yeniden yapışma uzunluğunun Re·h ile orantılı olduğu
biliniyor (h basamak yüksekliği). Biz nabızlı akışta toparlanma uzunluğunu Re_peak ile
ölçekledik ve 24 ölçüme doğrusal bir uydurma yaptık. (a) Nabızlı akışta Re_peak doğru
ölçek mi, yoksa ortalama Re ya da ikisinin birleşimi mi olmalı? (b) Düşük Re'de (1'in
altında) bu kural sıfıra gidiyor, oysa sürünme akışında da sonlu bir köşe girdabı var.
Önerdiğimiz düzeltilmiş biçim `a·D_down + b·Re_peak·h`; bu biçim makul mü? (c) "Greft boyu
toparlanma uzunluğunun 2 katı olmalı" varsayımı (iki dikiş hattının bozulmuş bölgeleri üst
üste binmesin diye) doğru bir tasarım ölçütü mü?

**Neden soruyoruz:** Kural ampirik; arkasına fiziksel bir gerekçe koyabilirsek yayında çok
daha güçlü olur. Study 5 bu kuralı Re_peak 0.4'e kadar sınayacak.

**Cevap neyi nasıl etkiler:**
- Re_peak doğru ölçekse: Study 5'in Series A tasarımı (yalnızca Re'yi değiştiren kontrollü
  seri) olduğu gibi kalır.
- Ortalama Re ya da dalga biçimi de önemliyse: Series A'ya ikinci bir dalga biçimi eklenir
  (bugün yalnızca 3 çapta var) ve kural iki parametreyle yazılır.
- Başka bir uydurma biçimi önerilirse: mevcut verilerle hemen sınanır, yeniden koşu
  gerekmez.

**Cevap:** (bekleniyor)

### M4. Çap kuralı `D3 = √(D1·D2)` için kuramsal bir dayanak var mı?

**Soru:** Greft çapını geometrik ortalama seçmek, iki geçişte de aynı çap oranını verir.
Simülasyonda en kısa ters akış bu çapta çıktı, ama en iyi değerin çevresi düz (1 mm ile 2 mm
arasında 1.2 ile 1.55 mm benzer). Bunun kuramsal bir açıklaması var mı? Örneğin iki ardışık
ani genişlemede toplam Borda-Carnot kaybını en aza indiren ara çap nedir ve bu, geometrik
ortalamayla örtüşüyor mu?

**Neden soruyoruz:** Bu kuralı yalnızca simülasyondan ve boyut analizinden çıkardık.
Kuramsal bir dayanak, kuralın başka çap oranlarına ve akışlara taşınabileceğini gösterir.

**Cevap neyi nasıl etkiler:**
- Kuramsal en iyi çap geometrik ortalamayla örtüşüyorsa: bunu yazıma türetmesiyle ekleriz.
- Farklı bir çap çıkıyorsa (örneğin alan oranına dayalı): Study 5'te üç aday çapı zaten
  karşılaştırıyoruz (1.3, 1.41, 1.55); kuramsal adayı da ekleriz.

**Cevap:** (bekleniyor)

### M5. Deneysel doğrulama olmadan bu sonuçlar yayınlanabilir mi?

**Soru:** Bugüne kadarki doğrulamamız şunlardan ibaret: düz boruda Poiseuille çözümü (%1
içinde), ağ ve zaman adımı inceltme, ve Study 5 için planlanan Oliveira 1998 ani genişleme
kıyaslaması (Re 0.5 ile 5). Deney yok. Bir makine mühendisi olarak hangi ek doğrulamayı
şart görürsünüz? Büyütülmüş bir modelde (dinamik benzerlik: aynı Re ve Womersley) PIV ya da
basınç ölçümü yapılabilir mi; laboratuvarınızda böyle bir imkân var mı? Kıyaslamak için
bildiğiniz bir deney veri seti var mı (örneğin nabızlı akışta eksenel simetrik ani
genişleme)?

**Neden soruyoruz:** Hakemlerin ilk sorusu doğrulama olacak. 1 mm'lik damarda ölçüm
yapmak çok zor, ama benzerlik sayesinde 20 ya da 50 kat büyütülmüş bir modelde aynı akış
kurulabilir.

**Cevap neyi nasıl etkiler:**
- Deney mümkünse: en az iki vaka (doğrudan geçiş ve greftli) deneyle karşılaştırılır; bu
  çalışmanın en değerli eklentisi olur ve ayrı bir iş paketi olarak planlanır.
- Yalnızca literatür kıyaslaması öneriliyorsa: önerilen veri setlerini Study 5'in sayısal
  yeterlilik adımına (Faz 0b) ekleriz.
- "Model çalışması olarak yayınlanabilir" denirse: sınırlılıklar bölümünü buna göre yazarız.

**Cevap:** (bekleniyor)

---

## B. Sayısal ayarlar

### M6. Küçük çapta gördüğümüz salınım tanıdık bir sorun mu?

**Soru:** 0.1 mm'lik damarda, viskoz sayı `ν·Δt/Δr²` büyüdüğünde (düz ağda yaklaşık 4'ün
üstünde) PISO çözümü salınmaya başlıyor; sahte hızlar Courant sınırlı zaman adımını
çökertiyor. İki çare bulduk: (a) zaman adımını `ν·Δt/Δr² ≤ 3.5` olacak şekilde sınırlamak
(kararlı ve doğru, ama pahalı), (b) momentum tahmin adımını kapatmak (`momentumPredictor
no`; kararlı ve hızlı, ama 1 mm'deki vakada ters akış uzunluğunu %10, OSI uzunluğunu %20
değiştirdi). Bu davranış bilinen bir şey mi? Sizin önereceğiniz ayar ne olurdu: daha çok dış
döngü (PIMPLE), SIMPLEC, birleşik (coupled) çözücü, ya da düşük Re için kararlı (steady)
çözümlerden kurulan yarı-kararlı bir yaklaşım?

**Neden soruyoruz:** Study 5'in yaklaşık 160 koşusu bu ayara dayanacak. Bugünkü kararımız ağ
tipine göre seçmek: dikişsiz ağlarda (a), dikişli ağlarda (b). Dikişli ağda (a) da salınıyor
ve nedenini tam açıklayamıyoruz (ağ çarpıklığı olduğunu düşünüyoruz).

**Cevap neyi nasıl etkiler:**
- Daha iyi bir ayar önerilirse: Faz 0b'de birkaç vakada denenir; tutarsa bütün koşular tek
  ayarla yapılır ve dikişli ile dikişsiz vakaların karşılaştırması temizlenir.
- Bugünkü yaklaşım makul bulunursa: değişiklik yok.
- Düşük Womersley sayısında yarı-kararlı yaklaşım yeterli denirse: 0.3 mm ve altındaki
  koşular çok ucuzlar (zamana bağlı koşu yerine birkaç kararlı çözüm).

**Cevap:** (bekleniyor)

### M7. Ağ ve zaman adımı yakınsamasını nasıl raporlamalıyız?

**Soru:** Yakınsamayı "hücreleri yarıya indir, sonucu karşılaştır" biçiminde yapıyoruz ve
kabul sınırımız uzunluklarda %5 ya da bir hücre. Richardson ekstrapolasyonu ve GCI (grid
convergence index) ile üç ağ düzeyi raporlamak gerekli mi? Yaklaşık 17 radyal hücre, duvar
kayma gerilmesi için yeterli mi? Duvar kayma gerilmesinin işaret değiştirdiği noktayı
(yeniden yapışma noktası) hücre merkezlerinden doğrusal ara değerle buluyoruz; bu yeterli
mi?

**Neden soruyoruz:** Ölçtüğümüz uzunlukların bir kısmı birkaç hücre boyunda (özellikle düşük
Re'de köşe girdabı). Sayısal hatanın fiziksel farktan küçük olduğunu göstermemiz gerekiyor.

**Cevap neyi nasıl etkiler:**
- GCI şart denirse: Faz 0b'deki ağ çalışması iki yerine üç düzeyle yapılır (yaklaşık 8 ek
  koşu) ve her ölçüt için belirsizlik bandı verilir.
- Bugünkü yöntem yeterliyse: değişiklik yok.

**Cevap:** (bekleniyor)

### M8. Sınır koşulları yeterli mi?

**Soru:** Girişte debiyi veriyoruz (parabolik profil, Womersley sayısı 0.75'in altında
olduğu için), çıkışta basınç sıfır. Çıkışta bir direnç ya da Windkessel modeli yok. Giriş
bölgesi 5 mm, çıkış bölgesi 20 ile 30 mm. (a) Ölçtüğümüz büyüklükler (duvar kayma
gerilmesine dayalı uzunluklar) çıkış basınç düzeyinden gerçekten bağımsız mı? (b) Rijit
duvarda bu doğruysa, esnek duvarda (Study 4) basınç düzeyi ve dalga yansıması önem kazanır
mı? (c) Karotis benzeri dalga biçimini bütün damarlara uygulamak ne kadar sorun?

**Neden soruyoruz:** Bu, modelin en basit tutulan kısmı. Rijit ve sıkıştırılamaz akışta
basınç düzeyinin önemsiz olduğunu düşünüyoruz, ama emin olmak istiyoruz.

**Cevap neyi nasıl etkiler:**
- Yeterliyse: değişiklik yok.
- Çıkış direnci gerekli denirse: birkaç vakada üç elemanlı Windkessel ile karşılaştırma
  yapılır; fark küçükse sınırlılık olarak yazılır.

**Cevap:** (bekleniyor)

---

## C. Modelin kapsamı

### M9. Eksenel simetrik ve laminer model nereye kadar geçerli?

**Soru:** Eksenel simetrik ani genişlemede akışın simetrisini kaybettiği ve zamana bağlı
hale geldiği bir Re sınırı var. Bizim aralığımızda (Re_peak 88'e kadar, çap oranı 3'e kadar,
nabızlı) eksenel simetri varsayımı güvenli mi? Doktorlar sorunu "türbülans" diye
adlandırıyor; bu Re'lerde gördüğümüz şeyin doğru adı laminer ayrılma mı? Karaciğer arterinde
(ortalama Re yaklaşık 250 ile 650, tepe değeri daha yüksek) hangi model gerekir: üç boyutlu
laminer, DNS, LES?

**Neden soruyoruz:** Asıl klinik kullanım alanlarından biri (karaciğer nakli, 1.5 ile 2.5 mm
arterler, yüksek debi) bugünkü modelin Re aralığının çok üstünde. Oraya genişlemeden önce
hangi modelin gerektiğini bilmek istiyoruz.

**Cevap neyi nasıl etkiler:**
- Bugünkü aralıkta eksenel simetri güvenliyse: Studies 1 ile 5 olduğu gibi kalır; terim
  olarak "türbülans" yerine "akış ayrılması ve ters akış" kullanırız.
- Sınır daha düşükse (örneğin Re 50 civarı): en yüksek Re'li birkaç vaka üç boyutlu olarak
  yeniden koşulur ve karşılaştırılır.
- Karaciğer arteri için öneri: ayrı çalışmanın (Study 7) yöntemini ve maliyetini belirler.

**Cevap:** (bekleniyor)

### M10. Newton tipi akışkan ve sürekli ortam varsayımı küçük çapta tutuyor mu?

**Soru:** Kanı sabit viskoziteli (3.5 mPa·s) Newton tipi akışkan alıyoruz; bir duyarlılık
vakasında Carreau modeli var. 0.3 mm'nin altında Fåhræus-Lindqvist etkisi görünür
viskoziteyi düşürüyor (0.1 mm'de yaklaşık %24); bunu yalnızca tek bir düşük viskozite
vakasıyla sınıyoruz. 0.1 mm'lik damarda (yaklaşık 12 alyuvar çapı) sürekli ortam modeli ve
ayrılma bölgesindeki düşük kayma hızları için Newton varsayımı hâlâ kabul edilebilir mi?

**Neden soruyoruz:** Ters akış bölgesi tam da kayma hızının düşük olduğu yer; kan orada
Newton tipi davranmaz. 1 mm'de etkinin küçük olduğunu gördük, ama küçük çapta emin değiliz.

**Cevap neyi nasıl etkiler:**
- Kabul edilebilirse: değişiklik yok.
- Küçük çapta Newton dışı model şartsa: 0.1 ile 0.3 mm koşuları Carreau (ya da hücresiz
  tabaka içeren iki katmanlı bir model) ile tekrarlanır; maliyet yaklaşık 15 koşu.

**Cevap:** (bekleniyor)

### M11. Benzerlik yaklaşımımız (Series A ve Series B) doğru mu?

**Soru:** Study 5'te iki seri var. Series A: çap 1 mm'de sabit, yalnızca debi ölçekleniyor
(Re_peak 0.42 ile 44; Womersley 0.75 sabit). Series B: gerçek çaplar (0.1 ile 0.9 mm), her
biri kendi debisiyle. İddiamız: rijit duvar ve Newton tipi akışkan için çözüm yalnızca Re,
Womersley sayısı, dalga biçimi ve çap oranlarına bağlıdır; Womersley sayısı 1'in altında
olduğu için etkisi küçüktür. Bunu üç "ikiz" vakayla sınıyoruz (aynı Re, farklı çap). Bu
tasarım doğru mu; ikiz sayısı yeterli mi?

**Neden soruyoruz:** Çalışmanın bütün mantığı bu benzerlik iddiasına dayanıyor. Doğruysa,
belirsiz olan debi tahmininden bağımsız bir sonuç veriyor.

**Cevap neyi nasıl etkiler:**
- Doğruysa: plan olduğu gibi uygulanır.
- Womersley etkisi düşündüğümüzden önemliyse: Series A ikinci bir Womersley değeriyle de
  koşulur (yaklaşık 15 ek ucuz koşu).

**Cevap:** (bekleniyor)

### M12. Dikişli birleşimi eksenel simetrik bir halka olarak modellemek kabul edilebilir mi?

**Soru:** Study 3'te dikiş hattını eksenel simetrik bir daralma olarak modelledik (%15 çap
daralması, kısa bir bölgede). Gerçekte 1 mm'lik damarda yaklaşık 10, 0.3 mm'lik damarda 4
ile 5 ayrı dikiş var; lümen yıldız ya da çokgen biçimine yakın. Dikiş sayısı azaldıkça
eksenel simetrik model ne kadar yanıltıcı olur? Üç boyutlu bir kontrol vakası gerekli mi?

**Neden soruyoruz:** Dikişli vakalar en gerçekçi olanlar, ama geometrileri en çok varsayım
içerenler.

**Cevap neyi nasıl etkiler:**
- Kabul edilebilirse: sınırlılık olarak yazılır.
- Üç boyutlu kontrol gerekliyse: bir ya da iki vaka üç boyutlu koşulur (ağ ve süre açısından
  pahalı; ayrı bir iş paketi).

**Cevap:** (bekleniyor)

### M13. Esnek duvarı "dışarıdan verilen duvar hareketi" ile modellemek yeterli mi?

**Soru:** Study 4'te tam akışkan-yapı etkileşimi (FSI) yerine duvarın yarıçapını basınç
dalgasıyla orantılı olarak dışarıdan hareket ettirdik (arterde atım başına yaklaşık %1.2 çap
değişimi). Etki küçük çıktı (ölçütlerde en fazla yaklaşık %15). Bu yaklaşım, "esneklik
sonucu değiştirmez" demek için yeterli mi? Arter ile ven grefti arasındaki esneklik
uyumsuzluğu için FSI gerekir mi?

**Neden soruyoruz:** Esneklik uyumsuzluğu literatürde greft başarısızlığının nedenlerinden
biri sayılıyor; bizim yöntemimiz yalnızca akış tarafını görüyor, duvar gerilmesini görmüyor.

**Cevap neyi nasıl etkiler:**
- Yeterliyse: Study 4 sonucu olduğu gibi kalır.
- FSI gerekliyse: Study 4'ün sonucu "akış açısından etkisi küçük; duvar gerilmesi
  incelenmedi" diye daraltılır; FSI ayrı bir çalışma olarak planlanır.

**Cevap:** (bekleniyor)

---

## D. Sunum ve yayın

### M14. Belirsizliği nasıl sunmalıyız?

**Soru:** Girdilerimizin belirsizliği büyük: küçük damarlardaki debi birkaç kat belirsiz,
dikiş geometrisi tek bir ölçüme dayanıyor, viskozite küçük çapta %24 oynuyor. Buna karşılık
sayısal toleransımız %5. Sonuçları tek sayı yerine aralık olarak mı vermeliyiz? Duyarlılık
analizini nasıl düzenlemeliyiz (tek tek parametre değiştirme yeterli mi)?

**Neden soruyoruz:** Cerraha "şu çapta greft gerekir" gibi basit bir tablo vermek istiyoruz,
ama tablonun arkasındaki belirsizliği de dürüstçe göstermek gerekiyor.

**Cevap neyi nasıl etkiler:**
- Aralık önerilirse: sonuç tablosu Re_peak eksenine göre ve her satırda belirsizlik bandıyla
  verilir (plan zaten bu yönde).
- Daha sistemli bir yöntem önerilirse: koşu listesi ona göre genişletilir.

**Cevap:** (bekleniyor)

### M15. Bir mühendislik dergisine göndermek için ne eksik?

**Soru:** Bu çalışmayı hakemli bir dergide yayınlamak istesek, sizce hangi dergi uygun
(biyomekanik, akışkanlar mekaniği, mikrocerrahi) ve bugünkü haliyle en büyük üç eksik ne?
Çalışmaya ortak yazar olarak hangi kısımda katkı vermek istersiniz?

**Neden soruyoruz:** Çalışma şimdiye kadar bir cerrah ve bir yazılım mühendisi tarafından
yürütüldü; akışkanlar mekaniği açısından bağımsız bir göz ilk kez bakıyor.

**Cevap neyi nasıl etkiler:**
- Eksikler listesi, Study 5'ten sonraki iş planını belirler (örneğin deney, üç boyutlu
  kontrol, GCI).

**Cevap:** (bekleniyor)
