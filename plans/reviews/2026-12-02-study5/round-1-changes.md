# Tur 1: önerilen değişiklikler (gruplanmış)

Gözden geçirenler: Fable 5.2 (20 madde), Codex GPT-6.2-Sol (13), Ergo 1.0 (14), GLM 5 (8).
"Kontrol" satırı, koordinatörün kaynağında (veri, log, kod, makale) neyi doğruladığını söyler.

## Grup 1: Faz 0 doğruluğu ve 1 mm regresyonu (kritik)

- **D1** `analyze_phase0.py` içindeki basınç karşılaştırma hatasını (bug) düzelt: farkı yalnızca 2. ve 3. kalp atımında (t > 0.857 s) hesapla, ardından bulgular dosyasındaki tabloyu ve "%0.4 basınç farkı" cümlesini düzelt. Tür: kod + doküman. Kaynak: fable R1-3, codex R1-9.
  Kontrol: üç koşunun da ilk adımında basınç 13,372 Pa. 2. ve 3. atımdaki gerçek maksimum 162 Pa (referans), 257 Pa (eski ayar) ve 139 Pa (yeni ayar). Yani tablodaki %0.4-0.9 değerleri anlamsız. Öneri: uygula.
- **D2** Bulgular dosyasında doğruluk sayılarını yalnızca tepe anı için değil, tüm kalp atımı için de ver. 1 mm için evreye göre bir tablo ekle. Tür: doküman + script. Kaynak: fable R1-1, R1-2; codex R1-7.
  Kontrol: 1 mm'de dikrotik çentik (t = 1.2243 s) civarında ileri yönlü WSS referansta −0.189 Pa, yeni ayarda −0.063 Pa (%66 fark). Bu evrede zaman adımını Courant sayısı değil `maxDeltaT` 1 ms belirliyor; bu yüzden Courant 0.25 burada hiçbir şeyi değiştirmiyor. 0.1 mm düz boruda hata Courant 1'de %5.4, Courant 0.25'te %1.5. Öneri: uygula.
- **D3** Q9'a karar vermeden önce, mevcut dört adet 1 mm `step1` koşusu için yayınlanan ölçütleri (metrics) hesapla: geri akış uzunluğu, OSI > 0.1 uzunluğu, TAWSS ve RRT. Bunun için `paraview_post.py` ve `analyze.py` yeterli; yeni çözücü (solver) koşusu gerekmez. Tür: görev. Kaynak: codex R1-1, fable R1-2, ergo R1-7.
  Kontrol: Codex'in ölçtüğü geri akış uzunlukları: orijinal 1.64 mm, referans 1.56 mm, yeni ayar Courant 1'de 0.92 mm, Courant 0.25'te 1.40 mm. Orijinal değer Study 1'de yayınlanan 1.64 mm ile birebir aynı, yani Codex'in ölçüm yöntemi tutarlı. Diğer üç değeri ben ayrıca hesaplamadım. Öneri: uygula.
- **D4** Seri A'dan önce yeni bir "sayısal yeterlilik" (numerical qualification) adımı ekle (Faz 0b). Tür: plan değişikliği (sonradan koşu gerektirir). Kaynak: fable R1-1, R1-4, R1-5; ergo R1-6, R1-7; glm R1-1; codex R1-1, R1-7. İçeriği:
  - 1 mm'de iki çözücü ailesi için de daha ince bir zaman adımı seviyesi (Courant 0.0625, `maxDeltaT` 2.5e-4 s).
  - Momentum predictor kapalıyken dalga formuna bağlı bir `maxDeltaT` (örneğin T/4000) ve `nCorrectors 4` denemesi.
  - Ağ yakınsaması (mesh convergence): hücreler her iki yönde yarıya, bir kez düşük ve bir kez yüksek Re'de ve dikişli 0.1 mm vakasında.
  - Ani basamak vakası için Re ≤ 3'te basamak yakınında daha ince ağ (h/20) ve Oliveira 1998 Tablo 3 ile kıyaslama (oran 2'de Re 0.5 için x_R/h = 0.529).
  - Dikişli 1 mm vakası için Courant 0.25 referansı.
  Kontrol: Faz 0'da hiç ağ testi yok. Ani basamak arkasındaki girdap 0.53·h ≈ 3 hücre; 1 → 1.41 basamağında 1.5 hücre. Öneri: uygula.
- **D5** Q9'u yeniden yaz: "Courant 0.25 her yerde" bir karar değil, bir aday. Doğru ölçüt, her vakanın karşılaması gereken açık bir hata toleransı. Bu toleransı sağladığı sürece 2. seçenek (0.5 mm üstünde eski ayar) da kabul edilebilir. Tür: plan değişikliği. Kaynak: fable R1-2, codex R1-12, glm R1-3. Öneri: uygula.
- **D6** "ν·Δt/Δr² ≈ 5'in üstünde salınım" ifadesini yumuşat: düz ağda 3.7'de kararlı (stable), 39'dan çok önce kararsız; dikişli ağ 3.5'te bile kararsız. "0.5 mm'nin altında" sınırını kaldır, çünkü test edilmedi. Tür: doküman. Kaynak: fable R1-13, codex R1-6, ergo R1-14.
  Kontrol: `tube_piso_co` logunda 13. adımda Δt = 1.07e-4 s, bu da ν·Δt/Δr² ≈ 39 demek. Öneri: uygula.
- **D7** Durum ve iddiaları ölçülen sonuçlara göre düzelt. Tür: doküman. Kaynak: fable R1-15, R1-17; codex R1-7, R1-12; ergo R1-11.
  - "134 kat" ifadesini "yaklaşık 100 kat (5 ms'den ekstrapolasyon)" yap.
  - Durağan (steady) koşu yakınsama ölçütüne ulaşmadı (5000 iterasyonda durdu), yine de tepe değerlerine %0.5 uyuyor.
  - Courant 0.25 ile 1 saat hedefi karşılanmadı (4.2 saat).
  - 20 seviyeli durağan tarama yapılmadı; tek tepe noktası koşuldu.
  - Regresyon yalnızca ağ için yapıldı; `step2_graft` hiç kontrol edilmedi.
  - Faz 0 vaka sayısı 8 değil 23.
  Kontrol: `sut_steady` logunda "converged" satırı yok. Öneri: uygula.
- **D8** Study 3 yan bulgusunu güncelle. Tür: plan ve doküman. Kaynak: fable R1-14, ergo R1-14, glm R1-4, codex.
  - Sıçramalar sanıldığından büyük: kalp atımı başına 35 yazma anının yaklaşık 30'unda var, sistol çıkışında da görülüyor, basınç 306 Pa'ya karşı 138 Pa.
  - Mekanizma düz borudaki salınımdan ayrı; büyük olasılıkla dikişli ağa özgü.
  - Study 3 ve 4'ün dikişli vakalarının yeniden kontrolünü Seri B'den **önce** yapılacak açık bir adım yap (Courant 0.25 referansıyla).
  - Sayılar değişirse Study 3'e kısa bir düzeltme notu gerekir. Bu, "Study 1-4 değişmeden kalır" kararınıza dokunduğu için **sizin kararınız**.
  Öneri: uygula; düzeltme notu konusu senin kararın.

## Grup 2: Fiziksel beklentiler (önemli)

- **D9** Üç farklı uzunluğu birbirinden ayır:
  - yeniden bağlanma uzunluğu (reattachment, x_R): tabanı 0.45-0.6·h;
  - toparlanma uzunluğu (recovery): Study 1 fitindeki, WSS'nin %10 içine döndüğü mesafe;
  - L_min: toparlanma uzunluğunun 2 katı.
  Toparlanma uzunluğunun tabanı büyük olasılıkla alıcı damarın yarıçapıyla ölçekleniyor, bu yüzden fit formunu önceden sabitleme; iki formu da dene. Tür: plan. Kaynak: fable R1-6, codex R1-2.
  Kontrol: `verify_length_rule.py` toparlanma uzunluğunu WSS'nin %10 içine dönmesi olarak tanımlıyor; 0.143 sabiti h başına. Öneri: uygula.
- **D10** D3 = √(D1·D2) gerekçesini düzelt. Sürünme akışında (creeping flow) h1 + h2 = (D2 − D1)/2 sabit olduğu için düz (flat) bir optimum bekleniyor. Optimumu hangi ölçütün belirleyeceğini yaz. D3 çiftini Re 1'e ek olarak Re 10'da da koş. Tür: plan + 2 vaka. Kaynak: fable R1-7, codex R1-3, ergo R1-8. Öneri: uygula.
- **D11** Düşük Re'de anlamlı kalan bir ölçüt ekle: düşük TAWSS'li duvar uzunluğu ya da ek basınç kaybı. Düşük Re'de OSI tamamen sıfıra iner. "Geçerli" kriterini "%15 ya da bir hücre, hangisi büyükse" yap ve %15'in gerekçesini düzelt (Study 1 fitinde maksimum sapma %36, RMS %12). Tür: plan. Kaynak: fable R1-8, ergo R1-13, codex R1-3.
  Kontrol: `results/length_rule.md` ilk satırında "max deviation 36 %" yazıyor. Öneri: uygula.
- **D12** "0.5 mm'nin altında neredeyse sürünme akışı" ifadesini "yaklaşık 0.3 mm'nin altında" yap. Re 5'te geri akış kabarcığı sürünme akışındakinden %40 daha uzun. Tür: plan. Kaynak: fable R1-19.5, codex R1-4. Öneri: uygula.

## Grup 3: Deney tasarımı (KISS)

- **D13** Seri A'yı netleştir: D1 = 1 mm sabit, debi `FLOW_FACTOR` ile ölçekleniyor, tek dalga formu (M = 1.3), tek çözücü ayarı, vaka sayısının açık dökümü. Re 44 noktasını aynı dalga formuyla yeniden koş. Mevcut Re 44 ve 88 vakaları yalnızca tarihsel bağlam olarak kalsın; Re 88'de zaten tam bir geometri ailesi yok. Tür: plan. Kaynak: fable R1-9, ergo R1-1, R1-2; codex R1-4; glm R1-7. Öneri: uygula.
- **D14** Aynı Re'de iki "ikiz" vaka ekle: Re 0.2'de 1 mm'ye karşı 0.1 mm ve Re yaklaşık 10'da 1 mm'ye karşı 0.7 mm. Bunlar benzerlik (similarity) varsayımını ve tüm ölçekli iş akışını test eder. Tür: plan + 2 vaka. Kaynak: fable R1-10, ergo R1-2, codex R1-4. Öneri: uygula.
- **D15** Vaka matrisini sadeleştir. Tür: plan. Kaynak: fable R1-10, codex R1-12. Öneri: **senin kararın** (seçenek a veya b).
  - a) Re ≤ 3'te üç greft uzunluğu yerine tek gerçekçi uzunluk.
  - b) 7° konik geçiş (taper) yalnızca 0.5 ve 0.9 mm'de; daha düşük Re yalnızca daha zararsız olabilir.
  - c) 1 mm referans vakası ile Seri A'nın Re 20 noktası birleşsin.
  - d) Elastik duvar, Carreau ve video pilot sonuçlarına bağlansın; Carreau'nun hangi çapta koşacağı yazılsın (0.9 mm).
  Benim önerim: a, c ve d'yi uygula; b'yi senin kararına bırak. "Her çapta her Study'den bir vaka" demiştin; b bunu yalnızca 7° konik geçiş için kırıyor.
- **D16** Dikişli greft uzunluğunu L = max(L_kural, dikiş bölgelerinin toplamı ≈ 1.9·D1) yap. Düşük Re'de formülden çıkan uzunluk dikilebilir en kısa greftten kısa kalıyor. Tür: plan. Kaynak: ergo R1-5, fable R1-10.
  Kontrol: `make_cases.py`'deki yorum: "suture zones take about 1.9 mm". Öneri: uygula.
- **D17** Benzerliği tam yap: geometriyi 1 mm'de üret ve `blockMeshDict` içine `scale <D1>` yaz. Bu, `real()` içindeki 0.01 mm yuvarlamasından gelen %5 farkı da kapatır ve Faz 0'ın 1. adımını basitleştirir. Tür: plan + kod (sonraki adım). Kaynak: fable R1-16, ergo R1-9.
  Kontrol: 0.1 mm'de toplama (gather) uzunluğu kodda 0.07 mm çıkıyor, tam ölçeklenmiş değer 0.0668 mm. Öneri: uygula.
- **D18** Girişteki ayrık (discrete) profilin taşıdığı debiyi hedef Q'ya normalize et ya da elde edilen Q'yu kontrol et. Tür: plan (sonraki kod). Kaynak: codex R1-10. Öneri: uygula.

## Grup 4: Q(t) modeli

- **D19** M(D) = 1.3·√D formülünü kaldır ve yerine iki senaryo koy: "perforatör" (her çapta M = 1.3) ve "dijital arter" (tam karotis nabzı), alt sınır olarak da durağan akış. Q3'ü buna göre yeniden yaz. Tür: plan. Kaynak: fable R1-11, ergo R1-4, codex R1-5.
  Kontrol: formül 1.65 mm'de 1.67, 0.01-0.06 mm'de 0.13-0.32 veriyor; yani iki dayanak noktasından da geçmiyor. Dijital arter verisi (Billig 2024) peak/mean için 3-5 veriyor. Öneri: uygula. Bu, Q3'e verdiğin cevabı etkiler, o yüzden **senin onayın gerekli**.
- **D20** Kehrer'den alınan "5-6 mL/min" ve "peak/mean yaklaşık 2" değerlerini "PSV ve EDV'den bizim tahminimiz" olarak işaretle. Santisakultarm'ın 0.43 değerinin farelerde merkez hat RBC hızı modülasyonu olduğunu yaz. Tür: plan. Kaynak: ergo R1-3, codex R1-5, fable R1-11. Öneri: uygula.
- **D21** Duyarlılık (sensitivity) vakasını n = 3 yerine n = 2.5 yap (0.1 mm'de daha fazla debi; kaynakların gösterdiği yön bu). Bölüm 5 ile bölüm 11 arasındaki çelişkiyi de düzelt. Q2'yi güncelle. Tür: plan. Kaynak: fable R1-12, codex R1-5.
  Kontrol: Riva 2.76 ± 0.16 ve Mayrovitz 3.01 değerlerini Fable ve Codex PubMed'de doğruladı; Mayrovitz'in mutlak debisi doğrulanmadı. Öneri: uygula.
- **D22** Pries viskozite duyarlılık vakasını 3.0 yerine yaklaşık 2.7 mPa·s yap ve "%15" ifadesini "%24" olarak düzelt. Tür: plan. Kaynak: ergo R1-10, fable R1-19.4, codex R1-11.
  Kontrol: 3.5 × 0.76 = 2.66. Öneri: uygula.

## Grup 5: Script'ler

- **D23** `analyze_phase0.py` sağlamlaştırma. Tür: kod + doküman. Kaynak: fable R1-17, R1-18; codex R1-8, R1-9, R1-10. Öneri: uygula.
  - WSS dosyası köşeli parantezler temizlenip boşluktan bölünerek okunsun.
  - "nan" kelime sınırıyla aransın.
  - Zaman serileri zaman damgasına göre eşleştirilsin.
  - Yalnızca istenen yama (patch) okunsun ve değer sayısı kontrol edilsin.
  - Ters akış uzunluğuna "eksenel izdüşüm" (axial projection) adı verilsin.
  - Regresyondaki metin değiştirme, eşleşme bulamazsa hata versin.
  - Tepe anı ve evre tabloları script'te üretilsin.
  - "How to reproduce" bölümünde tüm koşular listelensin.

## Grup 6: Küçük düzeltmeler

- **D24** Plandaki sayı tutarsızlıklarını düzelt. Tür: plan. Kaynak: fable R1-19.1-3. Öneri: uygula.
  - 0.1 mm için Re üç farklı yerde 0.1-0.2, 0.44 ve 0.21; her tabloya hangi giriş varsayımıyla hesaplandığı yazılsın.
  - Bölüm 2'deki 0.6 değeri, bölüm 5'teki 0.7 ile aynı olsun.
  - "9,400 adım, 5 dk" yerine ölçülen değer yazılsın: 3,134 adım, 266 s.
- **D25** LVA bölümü: Δp yaklaşık 0.0075 mmHg (0.003 değil) ve "300-500 kat" (1000 değil). Pulslu akışta Re_peak yaklaşık 9'a kadar çıkabiliyor. Bölümü kısaltıp Study 6 planına bırak. Tür: plan. Kaynak: fable R1-19.7, ergo R1-12, codex R1-13.
  Kontrol: 128·μ·L·Q/(π·D⁴) = 1.0 Pa (μ = 1.1 mPa·s). Öneri: uygula.
- **D26** [L1] kaynağının başlığını PubMed'deki gerçek başlıkla düzelt ("Intrinsic contractility of leg lymphatics in man. Preliminary communication"). Uygularken PubMed'de doğrulanacak. Kaynak: fable R1-19.6. Öneri: uygula.
- **D27** Metinde hiç atıf yapılmayan 20 kaynağı "Further reading" altına taşı. Kaynak: fable R1-19.8. Öneri: uygula.
- **D28** Q1, Q7 ve Q8 zaten kararlaştırıldı; bunları "Decisions" bölümüne taşı ve A21'i güncelle. Kaynak: codex R1-12, fable R1-19.9. Öneri: uygula.
- **D29** Klinik ifade: sonuçlar "model tabanlı hidrodinamik karşılaştırma"dır; geri akış olmaması tek başına açıklığı (patency) garanti etmez. Kaynak: codex R1-3, R1-11. Öneri: uygula.

## Reddedilen veya işlem önerilmeyen

- glm R1-2 (Riva 2.76 doğrulanmamış): Fable ve Codex PubMed'de 2.76 ± 0.16 değerini doğruladı. Reddedildi.
- glm R1-5 (Womersley hesabı): hata yok, maddenin kendisi de bunu söylüyor. İşlem yok.
- glm R1-6 (√D için fiziksel gerekçe): D19 formülü zaten kaldırıyor.
- glm R1-8 (WSS işareti): Poiseuille karşılaştırması işaretin doğru olduğunu gösteriyor. İşlem yok.
- fable R1-20 (≤ 0.3 mm'de tek kalp atımı): fable de bunu "yalnızca makine süresi sınır olursa" diye öneriyor ve yeni bir kod yolu ekliyor. Şimdilik atlanacak.
- codex R1-11 (tek tek dikişlerden doğan 3B yapı): zaten "Limitations" bölümünde var. İşlem yok.
