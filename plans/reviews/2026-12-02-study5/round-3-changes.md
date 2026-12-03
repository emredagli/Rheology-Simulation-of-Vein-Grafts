# Tur 3: önerilen değişiklikler (gruplanmış)

Gözden geçirenler: Fable 5.2 (7 yeni madde, itiraz yok), Codex (5 itiraz + 2 yeni), Ergo 1.0 (5 yeni; 2. turdaki itirazını geri çekti), GLM 5 (yalnızca onay).

## Grup 1: Sayısal ayar ve Faz 0b (önemli)

- **F1** Viskoz sınır D1² ile ölçeklensin ve ani basamak ile greft vakalarına da konsun. Formül: `maxDeltaT = min(1 ms, 3.5·(Δr·D1)²/ν)`. Bugün `make_cases.py` bu sınırı yalnızca konik geçiş (taper) vakalarında koyuyor. Tür: plan. Kaynak: fable R3-1.
  Kontrol: `make_cases.py` satır 666, sınır `if smooth_case:` bloğunun içinde. Öneri: uygula.
- **F2** Ölçekleme yöntemi: `blockMeshDict` başlığı 1 mm birimlerinde kalsın. `analyze.load()` koordinatları bir kez D1'e bölsün, çıkan uzunluklar da raporlanırken D1 ile çarpılsın. Böylece mevcut mm pencereleri değişmeden çalışır. Bu yöntem, 2. turdaki "başlık fiziksel uzunlukları yazsın" önerisinden (E17) daha basit. Tür: plan. Kaynak: fable R3-1, codex R2-1. Öneri: uygula.
- **F3** Analiz kodunun sabit değerleri vaka parametresi olsun:
  - `verify_length_rule.py` içindeki `PEAK_OVER_MEAN = 4.75` (perforatör nabzında Re'yi 2.3 kat fazla hesaplar),
  - `analyze.py` içindeki `Q_MEAN`, `ratio = D2/1.0` ve etiketler.

  Toparlanma uzunluğu ölçümü kısa greftlerde de değer versin: alıcı damara geçişteki son dikiş hattından sonra ölçülsün ve gerekirse "giriş akışı gelişmemiş" diye işaretlensin. Bir de uçtan uca test eklensin: ölçeklenmiş bir 0.5 mm vakası, 1 mm'nin boyutsuz ölçütlerini yeniden üretmeli. Tür: plan (sonra kod). Kaynak: ergo R3-4, R3-5; fable R3-5.
  Kontrol: üç sabit de kodda var; `recovery_points` içinde 4.0 mm ve 1.0 mm koşulları doğrulandı. Öneri: uygula.
- **F4** A24 (vaka tipine göre ayar) ve Q9 "Faz 0b adım 2 geçene kadar geçici" olarak işaretlensin. 0.1 mm'de ani basamak ve konik geçiş henüz koşulmadı. Konik geçiş salınıma (oscillation) girerse dikişli vakalarla aynı sınıfa alınır. Tür: plan. Kaynak: ergo R3-3, codex R1-6. Öneri: uygula.
- **F5** Faz 0b'deki yeterlilik testleri. Tür: plan. Kaynak: fable R3-3, R3-4; codex R1-1. Öneri: uygula.
  - Predictor kapalı ayar 1 mm'de bağımsız bir referansla test edilsin: `step1_direct_D2-2.0mm` üzerinde T/4000 zaman adımıyla, `nCorrectors 4` ile ve onsuz. "İki ayarla da koşulan vakalar" açıkça adlandırılsın: bu vaka ve 0.1 mm ani basamak.
  - Dikişli 1 mm vakası üç zaman adımı seviyesinde koşulsun.
  - Dikişsiz ağ testinde ters sıra izlensin: kaba ağ, ince ağın zaman adımıyla koşulsun. Aksi halde viskoz sayı 15'e çıkar.
  - Yeterlilik testine bir de keskin greft eklensin (Re 1'deki nöbetçi vaka kullanılabilir).
- **F6** RRT > 50 1/Pa uzunluğu kaldırılsın. Bu eşik boyutlu: aynı Re'de 1 mm ile 0.1 mm'nin gelişmiş akış RRT değerleri 100 kat farklı (538 ve 5.4 1/Pa). Ayrıca plandaki "önce mevcut veride test et" kuralından geçmedi. Studies 1-4'teki gibi yalnızca alıcı damardaki RRT raporlansın. Tür: plan. Kaynak: codex R3-1, ergo R3-2. Öneri: uygula.

## Grup 2: "Greft gerekmez" kuralı

- **F7** Kural tek yönlü olsun ve hücre boyuna değil fiziksel eşiklere bağlansın. Önerilen eşikler: geri akış, sürünme akışı değerinin en fazla %15 üstünde (ya da bir hücre); OSI > 0.1 uzunluğu 0.1·D1'den kısa (ya da bir hücre). Tür: plan + yeni soru. Kaynak: fable R3-2, codex R3-2. Öneri: uygula.
  - Ani basamaklar için kıyaslama "üst sınır" olarak kullanılsın. Konik geçiş ve dikişli dikişler kendi greftli eşleriyle karşılaştırılsın; greftin anlamlı bir fayda getirmediği durumlar da raporlansın.
  - Uzunluklar her zaman D1 cinsinden ve µm olarak da yazılsın.
  - Eşiklerin büyüklüğü klinik bir karar; Ahmet'e yeni bir soru (Q10) olarak sorulsun.

## Grup 3: Q(t) ve benzerlik

- **F8** Perforatör nabzı Kehrer'in ölçtüğü direnç indeksine (RI 0.70) bağlansın: s = 0.43, peak/mean 2.6. Şu anki 2.05 değeri RI 0.58'e karşılık geliyor. Bu değişiklik Re_peak'i %27 artırır: 1 mm'de 24, 0.1 mm'de 0.42. Seri A'nın Re değerleri ve ikiz vakalar da kayar. Tür: plan. Kaynak: fable R3-6.
  Kontrol: hesap doğrulandı (s = 0.434, RI 0.71). Öneri: **senin kararın**. Ben uygulanmasını öneririm, çünkü değer ölçülmüş bir sayıya dayanıyor.
- **F9** "Daha yüksek debili damar kendi Re'sinde okunur" iddiası daraltılsın: yalnızca doğrulanmış dalga formu, geometri ve Re aralığında geçerli. Billig'in doğrulanmamış debisi bölüm 11'deki sayısal aralıktan çıkarılsın. Düşük Re ikiz vakasının yalnızca ani basamak için olduğu (ya da 3·D1 greftle ayrı bir ikiz eklendiği) ve iki noktanın aradaki değerleri kanıtlamadığı yazılsın. Tür: plan. Kaynak: codex R1-4, R1-5. Öneri: uygula.

## Grup 4: Sayılar, süreler ve ifadeler

- **F10** Vaka sayılarını düzelt. Tür: plan. Kaynak: ergo R3-1, fable R3-7. Öneri: uygula.
  - Faz 0b için adım adım bir tablo: en az 38, Study 3/4'ün tamamı yeniden koşulursa 49.
  - Seri A'da D3 = 1.41 uzun kontrolü iki kez sayılmış (33 vaka).
  - Yeni toplamla süreler güncellensin:
    - 0.1 mm basamak vakası yaklaşık 6 CPU-saat;
    - 0.1 mm konik geçiş yaklaşık 40 saat; bu vakalar ilk başlatılsın;
    - konik geçiş 0.5 mm'de yaklaşık 1.7 CPU-saat;
    - duyarlılık (sensitivity) vakaları toplam yaklaşık 30 CPU-saat.
- **F11** Bulgular dosyasındaki ifadeleri düzelt. Tür: doküman. Kaynak: codex R1-6, fable R3-7. Öneri: uygula.
  - Dikişli bölümde "eski hataları açıklıyor" yerine "makul bir mekanizma".
  - Öneri bölümüne, 0.1 mm'de test edilen tek dikişsiz geometrinin düz boru olduğu yazılsın.
  - "Basamak vakaları dakikalar sürer" ifadesi viskoz sınırla artık doğru değil; düzeltilsin.
- **F12** `analyze_phase0.py` ön kontrolü altı 1 mm koşusunun hepsini (dikişli olanlar dahil) kapsasın; kalan iki `if True:` bloğu temizlensin. Tür: kod. Kaynak: codex R1-9, fable R3-7.5. Öneri: uygula.

## Reddedilen veya işlem önerilmeyen

- glm R3-1 ile R3-4: onay, işlem yok.
- ergo, 2. turdaki R1-3 itirazını kendisi geri çekti (profil faktörü).
