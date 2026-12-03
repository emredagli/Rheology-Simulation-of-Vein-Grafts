# Tur 2: önerilen değişiklikler (gruplanmış)

Gözden geçirenler: Fable 5.2 (4 itiraz + 5 yeni madde), Codex (10 itiraz + 2 yeni), Ergo 1.0 (3 itiraz + 7 yeni), GLM 5 (işlem gerektirmeyen 5 not).

## Grup 1: Çözücü ayarı ve Faz 0b (önemli)

- **E1** Q9'u ağ (mesh) tipine göre yeniden kur. Tür: plan. Kaynak: fable R2-1. Öneri: uygula.
  - **Dikişsiz vakalar** (basamak, greft, 7° konik geçiş ve Seri A'nın tamamı): her çapta Study 1-4 ayarı + viskoz sınır.
  - **Dikişli vakalar:** predictor kapalı ayar, her çapta (1 mm dahil) Faz 0b'de yeterliliği gösterilecek.
  - Faz 0b'ye eklenecekler: 0.1 mm'de Study 1-4 ayarıyla bir ani basamak ve bir 7° konik geçiş; ayrıca iki ayarın kesiştiği yerde ikisiyle birden koşulan bir vaka.
  - Kontrol: düz ağda bu ayar 0.1 mm'de kararlı (stable) ve Faz 0'ın en doğru koşusu (`tube_visc`, tüm koşu boyunca %0.05). Dikişsiz tüm Seri B vakalarının tahmini maliyeti yaklaşık 80 CPU-saat.
- **E2** Faz 0b'ye somut kurallar koy. Tür: plan. Kaynak: fable R2-2, ergo R2-6, codex R1-1, R1-7.
  - Tolerans şimdiden yazılsın: uzunluklarda %5 ya da bir hücre, TAWSS'de %5.
  - Dikişli 0.1 mm vaka için mutlak referans: dört anın debisiyle, yakınsamış (converged) durağan çözümler.
  - Ağ testi, kaba ağın zaman adımıyla bir kez daha koşulsun.
  - Re 3'te iki ağla koşulan bir örtüşme vakası.
  - Ardışık kalp atımları karşılaştırılsın.
  - Tepe anında tam zamanında alan (field) yazılsın.
  - Study 3/4 yeniden kontrolü önce üç ana vakayla başlasın, sonuçlar değişirse genişletilsin; aday ayarlar açıkça yazılsın.
  - Faz 0b vaka sayısı güncellensin.
  - Öneri: uygula.
- **E3** Max RRT'yi çözücü karşılaştırmasından ve toleranstan çıkar. Yerine ortalama yeniden bağlanma noktası ve RRT eşiğinin üstündeki duvar uzunluğu kullanılsın. Q9 ve bulgular dosyasındaki "max RRT neredeyse iki katı" ifadesi düzeltilsin. Tür: plan + doküman. Kaynak: fable R1-2.
  - Kontrol: RRT, ortalama WSS'nin işaret değiştirdiği noktada sonsuza gidiyor; yarım hücrelik kayma değeri ikiye katlıyor. Matematiksel olarak doğru.
  - Öneri: uygula.
- **E4** Oliveira kıyaslaması 1:1.41 yerine 1:1.5 oranıyla yapılsın (x_R/h = 0.603, 0.615, 0.642, 0.736). Tür: plan. Kaynak: ergo R2-3, fable R1-5, codex R1-2.
  - Kontrol: Oliveira Tablo 3'te 1.41 oranı yok; 1.5 en küçük oran.
  - Öneri: uygula.

## Grup 2: Ölçütler ve karar kuralı (önemli)

- **E5** Düşük TAWSS ölçütünü kaldır. Yerine toparlanma (recovery) uzunluğunu kullan (vaka başına en büyük değer) ve "greft gerekmez" kuralına sayı ver. Tür: plan. Kaynak: fable R1-8, codex R2-2.
  - Önerilen kural: direkt dikişin geri akış uzunluğu, o oran için sürünme akışı değerinin bir hücre yakınında olsun **ve** OSI > 0.1 uzunluğu sıfır olsun.
  - Yeni bir ölçüt eklenecekse önce mevcut 1 mm verisiyle test edilsin.
  - Kontrol: mevcut verilerle ben de hesapladım. Uzunluk 1:1.5, 1:2 ve 1:3 için 0.56, 0.56 ve 0.48 mm; greftte 0.72-1.04 mm. Yani ölçüt uyumsuzlukla büyümüyor ve grefti direkt dikişten kötü gösteriyor.
  - Öneri: uygula.
- **E6** D3 testini netleştir: üç çap aynı ve yeterince uzun greft uzunluğunda karşılaştırılsın; sıralama ve eşitlik kuralı yazılsın; sonuç yalnızca denenen noktalar için iddia edilsin. Tür: plan. Kaynak: codex R1-3. Öneri: uygula.
- **E7** Düşük Re'deki greft uzunluğu için bir "nöbetçi" (sentinel) vaka ekle: Re 1'de tahmin edilen uzunluk ile uzun bir kontrol greftini karşılaştır. Tür: plan + 1 vaka. Kaynak: codex R1-2. Öneri: uygula.

## Grup 3: Doğruluk ve ifade düzeltmeleri

- **E8** Study 3 için "ilk bakış" ifadesini düzelt: "tepe anında uyuşuyor; dikiş hattı yakınında zaman ortalamalı WSS farklı (işaret değişimi 5 yerine 2, yeniden bağlanma noktası 0.46 mm kaymış); Faz 0b'ye kadar açık soru". Tür: plan + doküman. Kaynak: fable R1-14, codex R1-1. Öneri: uygula.
- **E9** "Study 1-4 sonuçları sağlam" ifadesini "Study 1'in basamak vakası sağlam" olarak daralt. Tür: plan + doküman. Kaynak: ergo R2-2, fable R2-5.2, codex R1-1. Öneri: uygula.
- **E10** Bulgular dosyasındaki 306 Pa değerini 334 Pa olarak düzelt. Tür: doküman. Kaynak: ergo R2-4.
  - Kontrol: script ile yeniden hesapladım; 2. ve 3. atımdaki maksimum 333.6 Pa.
  - Öneri: uygula.
- **E11** Zaman hatasının tanımını düzelt. Tür: plan + doküman + docstring. Kaynak: codex R1-7, fable R2-3. Öneri: uygula.
  - Ölçülen aralık "kalp atımının tamamı" değil, 0.05-0.3 s.
  - Hatanın işareti gecikme (lag) değil, öne geçme (lead). Akış artarken WSS fazla, azalırken eksik çıkıyor. Bir gecikme bunun tersini verirdi.
  - Değerler sönümlenmiş nabızla (peak/mean 1.33) ölçüldü; bu açıkça yazılsın.
  - Faz 0b'deki boru testi perforatör ve dijital nabzın ikisiyle de yapılsın.
- **E12** Nedensellik ifadesini yumuşat: "asıl neden" yerine "makul bir mekanizmanın yeniden üretilmesi". Eski koşuların ayarları kayıtlı değil. Tür: plan + doküman. Kaynak: codex R1-6. Öneri: uygula.
- **E13** Bölüm 3'teki "yaklaşık 30 kat" ifadesini düzelt: ölçülen koşulara göre yaklaşık 86 kat (269,000 adıma karşı 3,134). Tepe anı değerlerinin tam tepe anında değil, ona en yakın yazma anında alındığını da belirt (1.8609 s ile 1.8711 s). Tür: plan + doküman. Kaynak: fable R2-5.1, codex R1-1. Öneri: uygula.

## Grup 4: Q(t) senaryoları

- **E14** Dijital senaryoyu "ortak ortalama debide yüksek nabız (dijitale benzer)" olarak tanımla. Gerçek dijital arter debisinin daha yüksek olduğunu ve dijital Re değerlerinin bu yüzden alt tahmin olduğunu yaz. "2 ila 4 kat" ifadesini düzelt. Tür: plan. Kaynak: fable R2-4, ergo R2-1, codex R1-5.
  - Kontrol: Osterloh'ta 2-2.5 kat, Billig'de 8-13 kat yüksek. Billig'in çap değerleri özette tutarsız.
  - Final tablo Re'ye göre verileceği ve tam nabızlı mevcut vakalar Re 88'e çıktığı için ek vaka önerilmiyor.
  - Öneri: uygula.
- **E15** Kehrer'den debi tahmininin hesabını açıkça göster. Tür: plan. Kaynak: ergo R1-3, codex R1-5.
  - Hesap: PSV merkez hat hızıdır. Peak/mean 2 ise zaman ortalamalı maksimum hız 8.5 cm/s; Poiseuille profilinde kesit ortalaması bunun yarısı, 4.25 cm/s. Q = 0.0214 cm² × 4.25 cm/s × 60 ≈ 5.5 mL/min.
  - Ergo'nun bulduğu "tutarsızlık" profil faktörünün (×½) atlanmasından geliyor; varsayımları yazınca çözülüyor.
  - Santisakultarm'ın %43 değerindeki "secondary" etiketini kaldır, bu değer makalenin sonuçlarında yer alıyor.
  - Öneri: uygula.
- **E16** Debi üssü için iki yönlü aralık kullan: düşük debi tarafı için n = 3 de duyarlılık (sensitivity) vakası olarak kalsın; n = 2.5 ile 3 arasında. Q2'yi güncelle. Tür: plan + 4 vaka. Kaynak: ergo R2-7. Öneri: uygula.

## Grup 5: Uygulama ayrıntıları

- **E17** `scale <D1>` kullanıldığında analiz, `blockMeshDict` başlığındaki mm değerlerini okuduğu için yanlış yeri ölçer. Ya başlık fiziksel uzunlukları yazsın ya da ölçek tek bir yerde uygulansın; ilk 0.1 mm vakasında uçtan uca kontrol yapılsın. Tür: plan. Kaynak: codex R2-1.
  - Kontrol: `analyze.pieces()` geometriyi başlık yorumlarından okuyor; doğrulandı.
  - Öneri: uygula.
- **E18** İkiz vakalar aynı çözücü ayarıyla koşulsun ve kesme gerilmesi boyutsuz karşılaştırılsın. Sonuç yalnızca denenen noktalar için iddia edilsin. E1 ile bu zaten büyük ölçüde sağlanıyor. Tür: plan. Kaynak: ergo R1-2, codex R1-4. Öneri: uygula.
- **E19** Elastik duvar için verilen "0.85 kat" ifadesini daralt: bu yalnızca bir debi ölçeği, ölçütler için bir çarpan değil. Tür: plan. Kaynak: codex R1-11. Öneri: uygula.
- **E20** `analyze_phase0.py` sessiz kalmasın: bir 1 mm koşusu ya da dışa aktarım eksikse hata versin; zaman kapsamını kontrol etsin. Tür: kod. Kaynak: codex R1-9, fable R2-5.3. Öneri: uygula.
- **E21** 1 mm'deki 3 dikişli ve konik geçiş vakasını vaka listesine açıkça yaz ve toplamı güncelle. Tür: plan. Kaynak: ergo R2-5. Öneri: uygula.

## Reddedilen veya işlem önerilmeyen

- ergo R1-7 (süreç kısmı) ve codex R1-12 (D8: Study 3/4'e düzeltme notu, "Study 1-4 değişmez" kararıyla çelişiyor): D8'i kullanıcı tur 1'de açıkça onayladı. Not yalnızca sayılar değişirse eklenecek ve eski sonuçlar silinmeyecek. Reddedildi (kullanıcı kararı).
- ergo R2-1, yeni ortalama debi çarpanı vakaları (×2, ×8): E14'teki ifade düzeltmesi yeterli; sonuçlar Re'ye göre verildiği için ek vaka yok. Kısmen kabul.
- glm R2-1 ile R2-5: işlem gerektirmeyen onaylar.
