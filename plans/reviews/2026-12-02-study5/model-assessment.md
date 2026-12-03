# Model değerlendirmesi: study5-plan-phase0 (3 tur, 2 Aralık 2026)

Sayılar koordinatörün kendi kararlarından (verdict) geliyor, modellerin kendi değerlendirmelerinden değil. "Madde" sayısına itirazlar (karşı çıkılan cevaplar) da dahil; yalnızca onay veren notlar "işlem yok" olarak ayrıca sayıldı.

| Model | Madde (3 tur) | Kabul / kısmen / red / işlem yok | Yanlış olgusal iddia | Özgün değerli bulgular | Süre (tur 1) | Maliyet (3 tur) |
|---|---|---|---|---|---|---|
| Claude Fable 5.2 | 36 | 34 / 1 / 1 / 0 | 0 (kendi 2. tur önerisini 3. turda kendisi düzeltti) | basınç karşılaştırmasındaki hata (bug), yavaş evrede `maxDeltaT` etkisi, max RRT'nin ölçüm yanılgısı olması, düşük TAWSS ölçütünün başarısız olması, vaka tipine göre çözücü ayarı, basamaklarda viskoz sınırın hiç olmaması, nabzın ölçülen RI'ya bağlanması | yaklaşık 30 dk (güven sorusunu bekleme dahil) | ek $0 (Claude planı); API karşılığı $29.04 |
| Codex GPT-6.2-Sol (medium) | 32 | 30 / 1 / 1 / 0 | 0 | ikili alan dosyalarını çözerek 1 mm geri akış uzunluklarını ölçmesi, hatanın öne geçme olduğu (gecikme değil), başlık geometrisi ile `scale` uyumsuzluğu, boyutlu RRT eşiği, tüm çıktıları bayt bayt yeniden üretmesi | yaklaşık 6 dk | ek $0 (ChatGPT kotası, yaklaşık 294K token); API karşılığı yaklaşık $1 |
| Ergo 1.0 | 29 | 26 / 2 / 1 / 0 | 1 (Kehrer debisinde profil faktörünü atlamış; 3. turda kendisi geri çekti) | dikilebilir en kısa greftin suture bölgelerinden kısa olması, 306 Pa yerine 334 Pa, `PEAK_OVER_MEAN` ve `Q_MEAN` sabitleri, vaka sayısı hataları, Oliveira tablosunda 1:1.41 oranının bulunmaması | yaklaşık 5 dk | $2.10 |
| GLM 5 | 17 | 3 / 1 / 1 / 12 | 0 (Riva değerinden şüphelendi, değer doğru çıktı) | yok (ağ yakınsaması maddesi başka modellerde de vardı) | yaklaşık 1.5 dk | $1.51 |

**Claude Fable 5.2:** En derin inceleme bu modelden geldi. Çalıştırma çıktılarını ve verileri kendisi yeniden analiz etti ve 1. turdaki kritik iki maddeyle tavsiyeyi değiştirdi. Uydurma bir iddiası olmadı. Mekanizma açıklamalarını "doğrulanmadı" diye işaretledi; 3. turda da kendi önceki önerisindeki hatayı kendisi düzeltti. Plan kullanımında en pahalı model. Bu tür sayısal ve fiziksel incelemeler için mutlaka kullanılmalı.

**Codex:** Hızlı ve titiz çalıştı. İkili (binary) OpenFOAM alanlarını kendisi çözerek geri akış uzunluklarını ölçtü; bu ölçümler daha sonra `analyze.py` ile birebir doğrulandı. Hatanın yönünü (öne geçme) doğru yakaladı ve doğrulama mantığına odaklandı. Metni bazen yoğun ve soyut; yine de ek maliyeti yok. Kesinlikle tutulmalı.

**Ergo 1.0:** Bedrock modelleri arasında fiyatına göre en verimli olanı. Kodla ilgili somut sorunlar ve sayı tutarsızlıkları buldu. Tek yanlış iddiasını (profil faktörü) kendisi geri çekti. Fable ve Codex'in kapsadığı alanla kısmen örtüşse de özgün bulguları var. Tutulmalı.

**GLM 5:** İlk gerçek kullanımı. Ucuz ve çok hızlı, ama yüzeysel kaldı. 1. turda tek bir esaslı madde getirdi (ağ yakınsaması), o da başka modellerde zaten vardı. 2. ve 3. turda yalnızca onay verdi. Bu tür incelemelerde değer katmıyor; yalnızca başka model çalışmadığında yedek olarak kullanılmalı.

**Bir sonraki benzer inceleme için öneri:** Fable, Codex ve Ergo yeterli. 3. tur hâlâ uygulamada sonucu bozabilecek açıklar buldu (viskoz sınır, sabit kodlanmış değerler), bu yüzden plan büyük ölçüde değiştiyse 3 tur yerinde.
