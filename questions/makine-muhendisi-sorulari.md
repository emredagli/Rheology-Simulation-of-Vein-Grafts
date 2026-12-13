# Makine mühendisine sorular

> Hazırlandı: 10 Aralık 2026. **Güncellendi: 13 Aralık 2026, Study 5 hesaplamaları ve sayısal
> yeterlilik çalışması (Faz 0b) bittikten sonra.** Henüz sorulmadı. Cevap geldikçe her sorunun
> altındaki **Cevap** satırı doldurulur.
>
> Amaç: ölçtüğümüz büyüklükler ve izlediğimiz yöntem, bir akışkanlar mekaniği uzmanının
> gözünden doğru mu? Her soruda üç şey yazıyor: soru, neden sorduğumuz, ve cevabın neyi nasıl
> değiştireceği.

## Önce okunması gerekenler (yaklaşık 45 dakika)

1. [README.md](../README.md): çalışmaların özeti, kurallar ve cerraha öneri tablosu.
2. [STUDY_1_SUDDEN_STEPS.md](../STUDY_1_SUDDEN_STEPS.md): yöntem, ölçütler ve iki kuralın
   türetilmesi.
3. [STUDY_5_SMALL_DIAMETERS.md](../STUDY_5_SMALL_DIAMETERS.md): küçük çaplar; sonuçlar ve
   plandan sapmalar.
4. [study5/PHASE0B_FINDINGS.md](../study5/PHASE0B_FINDINGS.md): zaman adımı, ağ, kıyaslama,
   yeni çözücü ayarı ve Study 3'ün yeniden kontrolü (M6, M7, M16 ile M19 için).
5. [study5/phase0/PHASE0_FINDINGS.md](../study5/phase0/PHASE0_FINDINGS.md): 0.1 mm'de ilk
   karşılaştığımız sayısal sorun.

## Yöntemin bir sayfalık özeti

**Problem:** ince bir arter (çap D1) daha kalın bir artere (D2) uç uca dikiliyor. Araya çapı
D3 olan bir ven grefti konursa akış ne kadar düzelir?

**Ortak:** OpenFOAM v2512, `pimpleFoam`; eksenel simetrik 5 derecelik kama (wedge) ağ;
laminer, sıkıştırılamaz, Newton tipi akışkan (μ = 3.5 mPa·s, ρ = 1060 kg/m³); rijit duvar
(Study 4'te duvar hareketi dışarıdan verildi); zaman şeması `backward`, konveksiyon
`linearUpwind`; girişte zamana bağlı debi Q(t) ile parabolik hız profili, çıkışta p = 0,
duvarda kaymama; 3 kalp atımı (70 atım/dk), ortalamalar son iki atımdan.

| | Studies 1 ile 4 | Study 5 |
|---|---|---|
| Verici çap, Re_peak, Womersley | 1 mm; 21 ile 88; 0.75 | 0.1 ile 1 mm; 0.42 ile 44; 0.07 ile 0.75 |
| Dalga biçimi (tepe / ortalama) | karotis benzeri (4.75) | perforatör (2.63, RI 0.70) ve karotis benzeri (4.75) |
| Çözücü ayarı, dikişsiz ağ | momentum tahmini açık, 1 dış döngü, 2 basınç düzeltmesi; Courant ≤ 1, Δt ≤ 1 ms | momentum tahmini kapalı, 3 dış döngü, 2 basınç düzeltmesi; Courant ≤ 1, Δt ≤ T/4000 |
| Çözücü ayarı, dikişli ağ | aynı, 2 dış döngü ve sınırlı şemalarla | momentum tahmini kapalı, 2 dış döngü, 2 ortogonal olmayan düzeltme; Δt ≤ T/4000 |
| Ağ | radyal hücre 0.03 mm (17 hücre); eksenel 0.08 ile 0.2 mm | aynı ağ D1 biriminde; basamak arkasında eksenel hücre 0.02 ile 0.025·D1 |
| Ters akışın ölçüldüğü an | tepe akıştan yaklaşık 10 ms önceki kayıt | tam tepe akış; ayrıca atım içindeki en büyük değer |

**İşaret:** OpenFOAM'un duvar kayma gerilmesi alanında ileri akış `wss_x < 0`, ters akış
`wss_x > 0` verir.

**Ölçütler:**
1. **Ters akış uzunluğu** (tepe akışta, eksenel): keskin basamağın arkasında son yeniden
   tutunma noktası (işaret değişiminin doğrusal ara değeri); eğri duvarda (yumuşak geçiş,
   dikişli) ters akışlı bütün parçaların toplamı. Studies 1 ile 4 dikiş hattı başına yalnızca
   ilk ters parçayı sayıyordu; dikişli duvarda bu ana bölgeyi kaçırabiliyor (Faz 0b).
2. **OSI > 0.1 uzunluğu:** salınımlı kayma indeksinin 0.1'i aştığı eksenel duvar boyu (0.08
   ve 0.12 için de hesaplanıyor).
3. **TAWSS:** zaman ortalamalı duvar kayma gerilmesi büyüklüğü.
4. **Toparlanma uzunluğu:** zaman ortalamalı kayma **vektörünün** büyüklüğünün tam gelişmiş
   (Poiseuille) değerden en fazla %10 saptığı noktaya kadar olan mesafe.
5. **Tepe kayma hızı:** tepe akışta yan duvardaki en büyük eksenel kayma hızı (dikişli
   vakalarda dikiş hattında) ve bunun vericinin kendi Poiseuille değerine oranı.

**Çıkan iki kural:** greft çapı `D3 = √(D1·D2)`; en kısa greft boyu
`L_min = 0.14·Re_peak·(D3 − D1)`, Study 5'ten sonra `max(0.5·D1, 0.14·Re_peak·(D3 − D1))`.
Katsayı 0.14, toparlanma uzunluğunun 2 katından geliyor. (Sayım notu: Study 1 belgesindeki
uydurma 14 ölçüm ve en büyük sapma %14 diyor; sonradan eklenen vakalarla
`results/length_rule.md` 24 ölçüm, RMS sapma %12, en büyük sapma %36 veriyor. Geçerli olan
ikincisi.)

**Bilinen açık noktalar (Faz 0b):** Study 3'ün dikişli vakalarında yayımlanan OSI uzunlukları,
bozulmanın küçük ya da orta olduğu vakalarda fazla uzun (eski koşularda duvar kayma
gerilmesinde sıçramalar var); düzeltme notu henüz yazılmadı. Study 4'ün iki dikişli esnek
vakası yeniden hesaplanmadı.

## Öncelik sırası

| Sıra | Soru | Neden önce |
|---|---|---|
| 1 | M1, M2: ölçütler ve eşikler doğru mu | Bütün sonuçlar bunlara dayanıyor |
| 2 | M3, M4: iki kuralın fiziksel dayanağı | Çalışmanın ana çıktısı |
| 3 | M6, M16: çözücü ayarı ve dış döngü yakınsaması | Study 5 bu ayarla hesaplandı; savunulabilir mi |
| 4 | M5: doğrulama (deney ya da kıyaslama) | Yayın için en büyük eksik |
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
- Basınç kaybı önerilirse: Study 5 zaten modelin girişi ile çıkışı arasındaki ortalama basınç
  farkını veriyor; ama bu, bütün model parçasının sürtünmesini içeriyor ve greftli vakada
  parça daha uzun. Yerel kayıp katsayısı ya da viskoz enerji yitimi için ne önerirsiniz?
- Kalma süresi önerilirse: yeniden hesap gerekir (ek bir taşınım denklemi); önce birkaç
  vakada deneriz.

**Study 5'ten gelen iki alt soru:**
- Ters akış bölgesi tepe akıştan 20 ile 60 ms sonra en büyük boyuna ulaşıyor (0.7 mm dikişli
  vakada tepe anında 0.14, en çok 0.27·D1). Hangisini raporlamalıyız: tepe akış anı mı, atım
  içindeki en büyük değer mi, ters akışlı sürenin oranı mı?
- Geri akış ve OSI sıfırken yalnızca toparlanma uzunluğu kısalıyorsa (greft 0.6 mm'de
  0.52'den 0.36·D1'e indiriyor), bunu "greft yararlı" saymak anlamlı mı? Biz saymadık ve bunu
  plandan sapma olarak yazdık.

**Cevap:** (bekleniyor)

### M2. Eşik değerleri keyfi mi?

**Soru:** Üç eşik kullanıyoruz: OSI > 0.1, toparlanma için "tam gelişmiş değerin %10'u" ve
kuralın "tuttuğunu" söylemek için %15 tolerans. Bu eşiklerin sonuçlara etkisini nasıl
göstermeliyiz? Eşikten bağımsız bir büyüklük (örneğin bir integral) daha doğru olur mu?

**Neden soruyoruz:** Study 4'te duvar hareketi ters akış bölgesini büyütmediği halde
OSI > 0.1 uzunluğunu 1.34 mm'den 1.85 mm'ye çıkardı, çünkü OSI o bölgede 0.1'in hemen
çevresindeydi. Yani eşik tabanlı uzunluklar eşiğe yakın bölgelerde kırılgan.

**Not:** Yukarıdaki Study 4 örneği artık kendisi şüpheli: Faz 0b, Study 3'ün dikişli
vakalarındaki OSI uzunluklarının eski koşularda şiştiğini gösterdi; rijit 1.34 mm yeniden
üretildi, esnek 1.85 mm yeniden hesaplanmadı. Study 5'ten daha temiz bir örnek: 0.8 mm
dikişli vakada OSI uzunluğu 0.08 / 0.10 / 0.12 eşikleri için 0.15 / 0.07 / 0·D1.

**Cevap neyi nasıl etkiler:**
- "Eşik duyarlılığını raporlayın" denirse: üç eşik zaten hesaplanıyor ve Study 5 tablolarında
  veriliyor; bu yeterli mi?
- İntegral bir büyüklük önerilirse (örneğin OSI'nin duvar boyunca integrali): onu ana ölçüt,
  eşikli uzunluğu yardımcı ölçüt yaparız; kurallar bu büyüklükle yeniden uydurulur.

**Cevap:** (bekleniyor)

### M3. Boy kuralı `L_min = 0.14·Re_peak·(D3 − D1)` fiziksel olarak savunulabilir mi?

**Soru:** Laminer ani genişlemede yeniden tutunma uzunluğunun Re·h ile orantılı olduğu
biliniyor (h basamak yüksekliği). Biz nabızlı akışta toparlanma uzunluğunu Re_peak ile
ölçekledik ve 24 ölçüme doğrusal bir uydurma yaptık. (a) Nabızlı akışta Re_peak doğru
ölçek mi, yoksa ortalama Re ya da ikisinin birleşimi mi olmalı? (b) Düşük Re'de (1'in
altında) bu kural sıfıra gidiyor, oysa sürünme akışında da sonlu bir köşe girdabı var.
Study 5'te tabanı `max(0.5·D1, ...)` olarak koyduk; planda düşündüğümüz biçimler
`h·(a + b·Re_peak)` ve `a·D_down + b·Re_peak·h` idi. Hangisi fiziksel olarak daha doğru?
(c) Asıl soru: **hangi ölçüt greft boyunu belirlemeli?** Study 1'de kural "toparlanma
uzunluğunun 2 katı" olarak türetildi. Study 5'te toparlanma uzunluğu düşük Re'de tabana
oturuyor (1 → 1.41 basamakta yaklaşık 0.5·D1, 1 → 2 basamakta 0.9·D1), yani eski tanımla
en kısa greft yaklaşık 1·D1 olurdu. Ama 0.5·D1'lik greftte ikinci dikiş hattının arkasındaki
yeniden tutunma noktası, 3·D1'lik grefttekiyle %1.5 içinde aynı. Biz Study 5'te ikinci
ölçütü kullandık (yeniden tutunma noktası uzun greftinkinden en fazla %5 sapsın). Doğru
tasarım ölçütü hangisi?

**Neden soruyoruz:** Kural ampirik; arkasına fiziksel bir gerekçe koyabilirsek yayında çok
daha güçlü olur. Study 5 kuralı Re_peak 0.42 ile 44 arasında sınadı: kural boyundaki
greftler uzun greftten en fazla birkaç yüzde sapıyor, yaklaşık yarı boydakiler %5 ile %40.
Yani kural yeterli bir boy veriyor; en kısa boy olduğu gösterilmedi.

**Cevap neyi nasıl etkiler:**
- Re_peak doğru ölçekse: Study 5'in Series A tasarımı (yalnızca Re'yi değiştiren kontrollü
  seri) olduğu gibi kalır.
- Ortalama Re ya da dalga biçimi de önemliyse: Series A'ya ikinci bir dalga biçimi eklenir
  (bugün ikinci dalga biçimi yalnızca Series B'nin 3 çapında var) ve kural iki parametreyle
  yazılır.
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
- Farklı bir çap çıkıyorsa (örneğin alan oranına dayalı): kuramsal adayı da hesaplarız.

**Study 5'in bulgusu (Re_peak 1 ve 13, 1 mm, uzun greft):** 1.3, 1.41 ve 1.55·D1 için iki
dikiş hattındaki toplam ters akışlı duvar bir hücre içinde aynı; büyük çap bozulmayı ikinci
hattan birinciye taşıyor; toparlanma uzunluğu ve ikinci hattın arkasındaki ters akış büyük
çapta biraz daha kısa (Re_peak 1'de 0.79 / 0.72 / 0.63·D1, Re_peak 13'te 0.93 / 0.89 /
0.75·D1). Yani en iyi nokta gösterilmedi; planın sıralamasıyla (önce toparlanma) 1.55 biraz
daha iyi, fark %15'lik toleransın sınırında (%12 ile %16). Geometrik ortalama çap oranlarını eşitliyor, basamak yüksekliklerini değil
(0.21 ve 0.29·D1). Hangi büyüklüğün eşitlenmesi ya da en aza indirilmesi gerekir?

**Cevap:** (bekleniyor)

### M5. Deneysel doğrulama olmadan bu sonuçlar yayınlanabilir mi?

**Soru:** Bugüne kadarki doğrulamamız şunlardan ibaret: düz boruda Poiseuille çözümü (0.1 mm
tüpte tüm atım boyunca: eski ayarla %0.14, üretim ayarıyla %2, dikişli ayarla %3 içinde;
üretim vakalarının kendi verici bölgesinde ise basamakta %2, dikişli ve konik ağlarda %4 ile
8, tepe anında hepsinde %1 ile 2),
ağ ve zaman adımı inceltme, ve durağan ani genişleme için Oliveira 1998 kıyaslaması (Re 0.5
ile 5; ince ağda %1.5 içinde, çalışma ağında çap oranı 2 için %2.7, oran 1.5 için %8 ile 9,
yani yaklaşık bir hücre kısa). Bunlar sayısal doğrulama
(verification); bağımsız deneysel doğrulama (validation) yok. Bir makine mühendisi olarak hangi ek doğrulamayı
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
- Yalnızca literatür kıyaslaması öneriliyorsa: önerilen veri setlerini Faz 0b'deki
  kıyaslamaya ekleriz (özellikle nabızlı akış için bir veri seti arıyoruz).
- "Model çalışması olarak yayınlanabilir" denirse: sınırlılıklar bölümünü buna göre yazarız.

**Cevap:** (bekleniyor)

---

## B. Sayısal ayarlar

### M6. Seçtiğimiz çözücü ayarı savunulabilir mi?

**Soru:** İki sayısal sorunla karşılaştık ve ikisini de aynı ayarla çözdük; açıklamamız ve
çözümümüz doğru mu?
- **Salınım:** 0.1 mm'lik damarda viskoz sayı `ν·Δt/Δ²` büyüdüğünde (düz ağda 3.7'de kararlı,
  39'dan önce bir yerde salınıyor; dikişli ağda 3.5'te bile) momentum tahmini açık PISO
  çözümü salınıyor ve sahte hızlar Courant sınırlı zaman adımını çökertiyor.
- **Yakınsamama:** viskoz sayıyı 3.5'te tutunca çözüm kararlı, ama Re_peak yaklaşık 10'un
  altında zaman adımında yakınsamıyor: zaman adımını Courant sayısı değil üst sınır
  belirliyor ve adım başına tek PISO geçişi yetmiyor. Tepe ters akış yaklaşık %10, OSI
  uzunluğu 2 ile 4 kat fazla çıkıyor; zaman adımı 4 ve 16 kat küçültülünce aynı değere
  yakınsıyor.
- **Çözüm:** momentum tahmini kapalı, 3 dış döngü, `Δt ≤ T/4000`. Düşük Re'de yakınsamış
  değerle bir hücre içinde, Re_peak 24 ve 44'te eski ayarla %3 içinde uyuşuyor ve viskoz
  sınıra ihtiyaç duymuyor (0.1 mm'de viskoz sayı 100'ün üstünde, kararlı).

Bu davranış bilinen bir ayrıştırma (splitting) hatası mı? Sizin önereceğiniz ayar ne olurdu:
kalıntıya (residual) dayalı dış döngü yakınsaması, SIMPLEC, birleşik (coupled) çözücü, ya da
düşük Womersley sayısında durağan çözümlerden kurulan yarı-durağan bir yaklaşım?

**Neden soruyoruz:** Study 5'in 200'den fazla hesabı bu ayara dayanıyor. Dikişli ağlarda dış
döngü sayısı 2 (dikişsizde 3); dikişli ağda viskoz sınırlı ayarın neden salındığını tam
açıklayamıyoruz (ağ çarpıklığı olduğunu düşünüyoruz).

**Cevap neyi nasıl etkiler:**
- Daha iyi bir ayar önerilirse: birkaç vakada denenir; fark tolerans dışındaysa ilgili
  vakalar yeniden hesaplanır (vaka başına yaklaşık bir saat).
- Bugünkü yaklaşım makul bulunursa: değişiklik yok.
- Düşük Womersley sayısında yarı-durağan yaklaşım yeterli denirse: 0.5 mm'de durağan çözüm
  nabızlı tepe değeriyle %3 içinde uyuşuyor; 0.3 mm ve altı için bunu açıkça yazabiliriz.

**Cevap:** (bekleniyor)

### M7. Ağ ve zaman adımı yakınsamasını nasıl raporlamalıyız?

**Soru:** Yakınsamayı "hücreleri yarıya indir, sonucu karşılaştır" biçiminde yapıyoruz ve
kabul sınırımız uzunluklarda %5 ya da bir hücre. Richardson ekstrapolasyonu ve GCI (grid
convergence index) ile üç ağ düzeyi raporlamak gerekli mi? Yaklaşık 17 radyal hücre, duvar
kayma gerilmesi için yeterli mi? Duvar kayma gerilmesinin işaret değiştirdiği noktayı
(yeniden tutunma noktası) hücre merkezlerinden doğrusal ara değerle buluyoruz; bu yeterli
mi?

**Neden soruyoruz:** Ölçtüğümüz uzunlukların bir kısmı birkaç hücre boyunda (özellikle düşük
Re'de köşe girdabı). Sayısal hatanın fiziksel farktan küçük olduğunu göstermemiz gerekiyor.

**Faz 0b'nin sonucu:** hücreler yarıya indirilince tepe anındaki ölçütlerin çoğu (OSI
uzunluğu, basamakta toparlanma uzunluğu, ters akış var mı yok mu) %5 ya da bir hücre içinde
kaldı; tepe ters akış uzunluğu basamakta %11'e, dikişli duvarda %15'e kadar değişti. **İki
kontrol daha yaptık.** (1) Üretim ayarı (T/4000, 3 dış döngü) hücreleri yarıya indirilmiş
basamak ağında zaman adımı değişmeden yakınsamıyor (Re_peak 0.42: tepe ters akış 0.255
yerine 0.214·D1, OSI uzunluğu 0.06 yerine 0.17·D1). T/16000 ya da 8 dış döngüyle tepe ters
akış 0.250 ve 0.247·D1 oluyor (yakınsamış değerin %2 ile 3 içinde), ama atım içi en büyük
ters akış %6 ile 10 fazla, OSI iki ince hücre uzun kalıyor. Aynı ayarla iki ağ arasındaki
tepe ters akış farkı Re_peak 0.42 ve 3'te %3; Re_peak 13 ve 24.4 için üretim ayarının
yakınsamış bir ince ağ referansı yok. (2) 0.7 mm dikişli vakanın ince ağ kontrolünde ağı ve
zaman adımını birlikte değiştirdik: sınıf aynı kaldı, ama atım içi en büyük ters akış %21,
toparlanma %10 değişti ve iki etkiyi ayıramıyoruz. "Çap başına hücre sayısı artınca atım
başına adım sayısı ya da dış döngü sayısı da artmalı" sonucunu çıkardık; bu yorum doğru mu,
hangi çare daha doğru?
Ayrıca %5 ölçütünü bazı yerlerde
hücre boyunun altındaki farklara uyguluyoruz (uzunluk kuralı sınaması); doğrusal ara değerle
bulunan sıfır geçişi bu hassasiyeti taşır mı?

**Cevap neyi nasıl etkiler:**
- GCI şart denirse: ağ çalışması üçüncü bir düzeyle tamamlanır (yaklaşık 8 ek hesap) ve her
  ölçüt için belirsizlik bandı verilir.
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
hale geldiği bir Re sınırı var. Bizim aralığımızda (Studies 1 ile 4'te Re_peak 88'e kadar ve çap oranı 3'e
kadar; Study 5'te en çok 44 ve oran 2; nabızlı) eksenel simetri varsayımı güvenli mi? Doktorlar sorunu "türbülans" diye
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
- Karaciğer arteri için öneri: ayrı bir çalışmanın yöntemini ve maliyetini belirler.

**Cevap:** (bekleniyor)

### M10. Newton tipi akışkan ve sürekli ortam varsayımı küçük çapta tutuyor mu?

**Soru:** Kanı sabit viskoziteli (3.5 mPa·s) Newton tipi akışkan alıyoruz. Newton dışı
(Carreau) model hiçbir çalışmada hesaplanmadı; Study 5'te planlanan Carreau çifti
ertelendi. 0.3 mm'nin altında Fåhræus-Lindqvist etkisi görünür viskoziteyi düşürüyor (0.1 mm'de
yaklaşık %24); bunu 0.1 mm'de düşük viskoziteli (2.7 mPa·s) iki vakayla sınadık: ters akış ve
OSI değişmedi (0.259 ve 0.257·D1), basınç farkı viskoziteyle orantılı düştü. 0.1 mm'lik damarda (yaklaşık 12 alyuvar çapı) sürekli ortam modeli ve
ayrılma bölgesindeki düşük kayma hızları için Newton varsayımı hâlâ kabul edilebilir mi?

**Neden soruyoruz:** Ters akış bölgesi tam da kayma hızının düşük olduğu yer; kan orada
Newton tipi davranmaz. 1 mm'de etkinin küçük olduğunu gördük, ama küçük çapta emin değiliz.

**Cevap neyi nasıl etkiler:**
- Kabul edilebilirse: değişiklik yok.
- Küçük çapta Newton dışı model şartsa: 0.1 ile 0.3 mm vakaları Carreau (ya da hücresiz
  tabaka içeren iki katmanlı bir model) ile tekrarlanır; maliyet yaklaşık 15 hesap.

**Cevap:** (bekleniyor)

### M11. Benzerlik yaklaşımımız (Series A ve Series B) doğru mu?

**Soru:** Study 5'te iki seri var. Series A: çap 1 mm'de sabit, yalnızca debi ölçekleniyor
(Re_peak 0.42 ile 44; Womersley 0.75 sabit). Series B: gerçek çaplar (0.1 ile 0.9 mm), her
biri kendi debisiyle. İddiamız: rijit duvar ve Newton tipi akışkan için çözüm yalnızca Re,
Womersley sayısı, dalga biçimi ve çap oranlarına bağlıdır; Womersley sayısı 1'in altında
olduğu için etkisi küçüktür. Bunu "ikiz" vakalarla sınadık (aynı Re_peak, farklı çap). Sonuç:
keskin basamakta tepe ters akış uzunluğu ikizlerde %7 içinde, greftte %5 içinde aynı,
toparlanma uzunluğu birebir aynı; OSI uzunluğu ise 3 kata kadar ayrışıyor (Re_peak 0.42'de
1 mm'de 0.075, 0.1 mm'de 0.025·D1) ve aynı Re_peak'te güçlü nabız daha uzun bir OSI bölgesi
veriyor. Dikişli ikizlerde (Re_peak 9.9 ve 13) ters akışın zamanlaması ayrışıyor: 1 mm'de
(Womersley 0.75) tepe anında ters akış yok ama tepeden sonra 0.14 ve 0.41·D1'e ulaşıyor;
0.6 mm'de hiçbir anda yok, 0.7 mm'de tepe anında 0.14, en çok 0.27·D1. Yani Re_peak tepe ters
akışını ve toparlanmayı taşıyor; ters akışın atım içindeki zamanlaması ve OSI uzunluğu dalga
biçimine ve Womersley sayısına da bağlı. Dikişli sınıfımız atım içi ters akışa dayandığı için
aynı Re_peak 9.9'da 0.6 mm vakası "greft gerekmez", 1 mm ikizi "sınırda" çıkıyor; yani bu
sınıf tek bir Re_peak sınırıyla taşınamıyor görünüyordu. Ancak dikişli koşularımızda verici
duvar kayma gerilmesi tepe dışında %4 ile 8 sapıyor ve bu sayısal hata fiziksel Womersley
gecikmesiyle aynı yönde. İki ikiz çiftini iki tarafta da T/16000 ile yineledik: Re_peak
9.9'da 1 mm ikizindeki ters akış kayboldu (zaman adımının etkisiymiş, iki çap da "greft
gerekmez"); Re_peak 13'te zamanlama farkı kaldı (1 mm: tepe anında 0.06, en çok 0.31·D1;
0.7 mm: 0.17 ve 0.23·D1; ikisi de "sınırda"). Bu tasarım doğru mu; hangi büyüklükler için benzerlik iddia edebiliriz?

**Neden soruyoruz:** Çalışmanın bütün mantığı bu benzerlik iddiasına dayanıyor. Doğruysa,
belirsiz olan debi tahmininden bağımsız bir sonuç veriyor.

**Cevap neyi nasıl etkiler:**
- Doğruysa: sonuçları çap yerine Re_peak ile vermeye devam ederiz (cerrah kendi akışını
  bilirse çapa çevirir).
- Womersley ya da dalga biçimi etkisi önemliyse: Series A ikinci bir Womersley değeri ve
  ikinci dalga biçimiyle de hesaplanır (yaklaşık 15 ek ucuz hesap) ve OSI için ayrı bir
  ölçekleme aranır.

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
- Aralık önerilirse: Study 5 sınırı zaten önce Re_peak ile, sonra üç akış üssü ve iki akış
  düzeyi için çap olarak veriyor; buna sayısal belirsizlik bandı da eklenir.
- Daha sistemli bir yöntem önerilirse: koşu listesi ona göre genişletilir.

**Cevap:** (bekleniyor)

### M15. Bir mühendislik dergisine göndermek için ne eksik?

**Soru:** Bu çalışmayı hakemli bir dergide yayınlamak istesek, sizce hangi dergi uygun
(biyomekanik, akışkanlar mekaniği, mikrocerrahi) ve bugünkü haliyle en büyük üç eksik ne?
(Ayrı bir konu olarak: çalışmaya hangi kısımda katkı vermek istersiniz? Bunu yüz yüze
konuşalım.)

**Neden soruyoruz:** Çalışma şimdiye kadar bir cerrah ve bir yazılım mühendisi tarafından
yürütüldü; akışkanlar mekaniği açısından bağımsız bir göz ilk kez bakıyor.

**Cevap neyi nasıl etkiler:**
- Eksikler listesi, Study 5'ten sonraki iş planını belirler (örneğin deney, üç boyutlu
  kontrol, GCI).

**Cevap:** (bekleniyor)

---

## E. Study 5 ve Faz 0b'nin doğurduğu yeni sorular

### M16. Dış döngü sayısında yakınsamayı nasıl göstermeliyiz?

**Soru:** Düşük Re'de 3 ve 5 dış döngü OSI uzunluğunda bir hücre farklı sonuç veriyor
(1 mm, Re_peak 0.42: 0.075 ve 0.050·D1, yakınsamış değer 0.050; 0.1 mm basamak: 0.025 ve 0;
0.5 mm basamak: 0.100 ve 0.075·D1; 0.8 mm dikişli, 2 ve 3 dış döngü: 0.075 ve 0.057·D1). Tepe
ters akış ise %1 ile 3 içinde aynı; sınıf bu örneklerin hiçbirinde değişmiyor (0.5 mm
basamakta ters akış ölçütü zaten açıkça aşılmış). Düz 0.1 mm tüpte üretim ayarının duvar
kayma gerilmesi tepe anında tam, akışın en hızlı değiştiği anda %2 (dikişli ayarda %3)
sapıyor. Aynı oranı üretim vakalarının verici bölgesinde hesaplayınca dikişli ve konik
ağlarda %4 ile 8 çıkıyor (0.1 mm dikişli: 0.965 ile 1.076; T/16000 ile 0.985 ile 1.027;
0.8 mm dikişlide 2 yerine 3 dış döngüyle 0.939 ile 1.096 yerine 0.957 ile 1.068). Üretim ayarı
3 dış döngü (dikişli ağda 2). Sabit
sayıda dış döngü yerine kalıntıya dayalı bir durdurma ölçütü mü kullanmalıyız? Atım boyunca
(yalnızca tepe anında değil) doğruluğu nasıl sınamalıyız: düz boruda anlık duvar kayma
gerilmesinin anlık Poiseuille değerine oranı yeterli bir test mi? Bu oranı her vaka için
kabul ölçütü olarak kullanabilir miyiz, hangi düzey (%1, %2, %5) yeterli sayılır?

**Neden soruyoruz:** Dikişli birleşimde "greft gerekmez" ile "sınırda" ayrımı atım içi ters
akışa dayanıyor ve tam bu ölçü, tepe dışındaki doğruluğa bağlı. Ayrıca OSI uzunluğu bazı
vakalarda eşiğe çok yakın (0.8 mm dikişli: bölge yalnızca en büyük OSI 0.108 olduğu için
var). Sınırdaki yedi dikişli vakayı T/16000 ile yeniden koştuk: Series B'de hiçbir sınıf
değişmedi, ama atım içindeki en uzun ters akış %4 ile 15 kısaldı, ters akışlı kayıt anı bir
azaldı, 0.8 mm'deki OSI bölgesi kayboldu, 0.7 mm'de tepe ters akışı %20 uzadı (0.14 →
0.17·D1) ve oran T/16000'de hâlâ %3 ile 7 sapıyor (0.6 mm: 0.975 ile 1.042). Yani dikişli
üretim değerleri zaman adımında yakınsamış değil. Bütün dikişli vakaları T/16000 ile mi
koşmalıyız, yoksa daha çok dış döngü mü daha verimli olur?

**Cevap neyi nasıl etkiler:**
- Kalıntıya dayalı ölçüt önerilirse: karar eşiğine yakın vakalar o ölçütle yeniden hesaplanır.
- 3 dış döngü yeterliyse: OSI uzunluklarını "bir hücre yukarı yanlı olabilir" notuyla
  veririz.

**Cevap:** (bekleniyor)

### M17. Eski koşulardaki duvar kayma gerilmesi sıçramaları fiziksel mi, sayısal mı?

**Soru:** Study 3'ün 1 mm dikişli koşularında (momentum tahmini açık, dikişli ağ) duvar kayma
gerilmesi bazı kayıt anlarında gerçek değerin 3 ile 30 katına sıçrıyor. Aynı vakalar yeni
ayarla sıçramasız çıkıyor; tepe ters akış ve tepe kayma hızı aynı kalıyor, ama OSI
uzunlukları yarıya iniyor ya da kayboluyor. Bu sıçramaların sayısal olduğunu düşünüyoruz.
Bunu kesinleştirmek için hangi testi yaparsınız? Zaman ortalamalı büyüklükleri (OSI, TAWSS)
böyle sıçramalardan korumak için ne önerirsiniz?

**Neden soruyoruz:** Study 3 ve Study 4'ün yayımlanan OSI sayıları buna bağlı; düzeltme notu
yazılacak.

**Cevap neyi nasıl etkiler:**
- Sayısal olduğu doğrulanırsa: Study 3 ve 4'ün dikişli OSI sayıları yeni değerlerle
  değiştirilir.
- Fiziksel olabileceği düşünülürse (örneğin ağın çözemediği bir kararsızlık): daha ince ağda
  ve üç boyutlu bir kontrol vakasında bakılır.

**Cevap:** (bekleniyor)

### M18. Dikiş hattındaki kayma hızını nasıl sunmalıyız?

**Soru:** Dikiş hattındaki tepe kayma hızı çapla neredeyse değişmiyor (0.1 ile 1 mm arasında
1270 ile 1470 1/s). Ama vericinin kendi Poiseuille değeri küçük çapta büyüyor (varsaydığımız
akış yasasıyla 1 mm'de 640, 0.1 mm'de 1120 1/s), yani dikiş hattının katkısı 2.3 kattan 1.2
kata düşüyor. Mutlak bir düzeyle mi (literatürde trombositler için sık geçen 1000 1/s),
oranla mı, yoksa kayma hızına maruz kalma süresiyle mi sunmalıyız? Keskin köşedeki değer ağa
bağlı olduğu için yalnızca yumuşak duvarlı vakalarda veriyoruz; bu doğru mu?

**Neden soruyoruz:** Küçük damarda ters akış ve OSI kayboluyor; geriye kalan tek fark kayma
hızı. Cerrah için "dikiş hattı her çapta sorun" ile "küçük damarda dikiş hattının etkisi
azalıyor" çok farklı mesajlar.

**Cevap:** (bekleniyor)

### M19. Dikişli ağda durağan çözüm neden yakınsamıyor?

**Soru:** Dikişli geometride `simpleFoam` ile durağan çözümde basınç kalıntısı 1e-3
düzeyinde periyodik salınarak duruyor (keskin basamakta 1e-11'e iniyor). Sonuç (ters akış
yok, tepe kayma hızı zamana bağlı çözümle %0.4 içinde) makul görünüyor. Bu, ağ çarpıklığının
(dikiş bölgesindeki eğik hücreler) bilinen bir etkisi mi; hangi ayar (gevşetme, ortogonal
olmayan düzeltme, sınırlayıcılar) yardımcı olur?

**Neden soruyoruz:** Durağan çözümleri zamana bağlı çözümün referansı olarak kullanmak
istiyoruz; yakınsamamış bir referans zayıf bir kanıt.

**Cevap:** (bekleniyor)

### M20. Sonucu çap yerine Reynolds sayısıyla vermek doğru mu?

**Soru:** Küçük damarlarda kan akışı ölçülmediği için "greft gerekmez" sınırını önce
Re_peak ile veriyoruz (Series B'nin dikişli 1:2 birleşimlerinde Re_peak yaklaşık 10'a, yani
Womersley sayısı 0.45'e kadar hiçbir kayıt anında ters akış yok), sonra farklı akış
varsayımları için çapa çeviriyoruz. İkiz vakalar ilk
bakışta tek bir Re sınırının taşınamadığını gösterdi: üretim zaman adımıyla 1 mm'lik ikizde
(Womersley 0.75) tepeden sonra kısa bir ters akış beliriyordu (Re_peak 9.9'da 0.14·D1),
0.6 mm'lik vakada hiçbir anda yoktu. İki vakayı T/16000 ile yineleyince ikizdeki ters akış
kayboldu; yani Re_peak 9.9'da iki çap da "greft gerekmez" ve sınır simüle edilen 9.9 ile 13
arasında. Re_peak 13'te ikisi de "sınırda", ama ters akışın zamanlaması farklı. 0.7 mm'deki duyarlılık
koşuları sınırın dikiş hattındaki daralmaya da bağlı olduğunu gösterdi (daralmasız: ters akış
yok; %25 daralma: 0.70·D1); akış yasasının üssü ise ters akışın boyunu değiştiriyor, sınıfı
değiştirmiyor. Dikiş geometrisi çapla değişirken (iğne payı küçülmüyor) sınırı nasıl
vermeliyiz: Re_peak ile birlikte Womersley sayısı ve dikiş geometrisi de mi eşleştirilmeli,
hangi ek eşleştirmeyi savunurdunuz?

**Neden soruyoruz:** Çalışmanın cerraha giden ana cümlesi bu sınır.

**Cevap:** (bekleniyor)
