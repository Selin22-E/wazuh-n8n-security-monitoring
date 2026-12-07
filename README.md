# Wazuh ve n8n ile Güvenlik Olaylarının İzlenmesi ve Otomasyonu

Bu proje, Windows 11 ortamında **Docker Desktop** ve **WSL2** üzerinde tek düğümlü **Wazuh (4.14.1)** SIEM ortamının kurulmasını, **Sysmon** ve **WMI** olay kanallarından veri toplanmasını, MITRE ATT&CK ile ilişkilendirilen `92654` alarmının analiz edilmesini ve **n8n** webhook entegrasyon altyapısının hazırlanmasını kapsayan bir laboratuvar çalışmasıdır.

> **Durum ve Şeffaflık Notu:** Yerel izleme altyapısı, Windows Agent bağlantısı, Sysmon/WMI olay toplama ve `92654` alarm üretimi gözlemlenmiş/doğrulanmıştır. Wazuh'tan n8n webhook'una uçtan uca alarm aktarımı ve otomatik vaka yönetimi adımları ise test ve doğrulama aşamasında kalmış olup geliştirme önerileriyle birlikte açıkça belgelenmiştir.

---

## Sistem Mimarisi ve Veri Akışı

- **Uç Nokta Katmanı (`Windows-PC` - Windows 11):** Wazuh Agent (ID: `001`), `Microsoft-Windows-Sysmon/Operational` ve `Microsoft-Windows-WMI-Activity/Operational` kanallarından olay kaydı toplar.
- **SIEM Katmanı (Docker - `single-node`):**
  - `wazuh-manager:4.14.1` (`1514`, `1515`, `514/UDP`, `55000`) — olayları kurallarla analiz eder ve `/var/ossec/logs/alerts/alerts.json` dosyasına alarm yazar.
  - `wazuh-indexer:4.14.1` (`9200`) — indeksleme ve arama altyapısı.
  - `wazuh-dashboard:4.14.1` (host `443` -> konteyner `5601`) — olay ve alarm görselleştirme/analiz arayüzü.
- **Otomasyon Katmanı (Docker - `n8n`):** `n8nio/n8n:latest` (`5678`), `single-node_default` ağına bağlanarak `http://n8n:5678/webhook/wazuh-alert` adresi üzerinden tetiklenecek iş akışı için tasarlanmıştır.

---

## Öne Çıkan Bulgular: Kural `92654` Analizi

Wazuh Dashboard **Discover** ekranında süreç oluşturma (`Process Create`) ve WMI kayıtları incelenmiş, sistem bilgisi keşfiyle ilişkili `92654` numaralı alarm kaydı analiz edilmiştir:

- **Kural ID & Açıklama:** `92654` — *WMI query for System Information Discovery.*
- **Alarm Seviyesi:** `6`
- **Kaynak Kanal / Event ID:** `Microsoft-Windows-WMI-Activity/Operational` / `5857`
- **MITRE ATT&CK Teknikleri:** `T1082` (System Information Discovery), `T1047` (Windows Management Instrumentation)
- **Analitik Değerlendirme:** WMI sorgularına dayalı keşif alarmları yönetim veya envanter işlemlerinden de kaynaklanabildiğinden, tek başına saldırı kesinliği yerine bağlam içinde incelenmesi gereken bir güvenlik sinyali olarak ele alınmıştır.

---

## Doğrulama ve Test Matrisi

| Test / Bileşen | Durum | Gözlem ve Teknik Not |
| :--- | :--- | :--- |
| Docker konteynerleri (`Manager`, `Indexer`, `Dashboard`, `n8n`) | Gözlemlendi | Konteynerler `Up` durumunda çalıştırıldı; WSL2/Docker motorunda zaman zaman `500` bağlantı hatası görüldü (`wsl --shutdown` ile deneme yapıldı). |
| Windows Agent bağlantısı | Gözlemlendi | `Windows-PC` (ID `001`) Dashboard üzerinde `active` durumda görüldü. |
| Sysmon ve WMI olay toplama | Gözlemlendi | `Process Create` ve WMI kanal olayları Discover ekranında incelendi. |
| `92654` alarmının üretilmesi | Doğrulandı | `alerts.json` ve Dashboard üzerinde kural eşleşmesi doğrulandı. |
| Manager -> n8n HTTP erişimi | Kısmi / Bir aşamada doğrulandı | `curl -I http://n8n:5678` komutuyla bir aşamada `HTTP/1.1 200 OK` yanıtı alındı. |
| Uçtan uca alarm aktarımı ve vaka yönetimi | Doğrulanmadı / Geliştirme aşamasında | n8n `Executions` ekranında başarılı alarm yürütmesi doğrulanmadı; manuel JSON denemesinde `422 Failed to parse request body` hatası görüldü. |

---

## Kullanılan Teknolojiler ve Araçlar

- **Güvenlik İzleme & SIEM:** Wazuh (`4.14.1`), Wazuh Agent, Sysmon, WMI, MITRE ATT&CK
- **Otomasyon:** n8n (Webhook)
- **Ortam & Sanallaştırma:** Docker Desktop, WSL2, Windows 11
- **Betik & Komut Ortamı:** Python (`requests`, `json`, `sys`), PowerShell, Bash

---

## Depo Yapısı

- `README.md` — Proje özeti, mimari, test matrisi ve geliştirme planı.
- `docs/analiz-notlari.md` — Kurulum, olay toplama, alarm analizi ve entegrasyon denemelerine ait detaylı teknik notlar.
- `wazuh/ossec-agent-localfile.xml` — Sysmon ve WMI olay kanalları için Agent yapılandırma bloğu.
- `wazuh/custom-n8n.py` — Alarm JSON verisini webhook hedefine gönderen Python betiği.
- `evidence/sample-alert-92654.json` — `92654` numaralı kurala ait örnek alarm alanları.

---

## İyileştirme ve Geliştirme Yol Haritası

1. `custom-n8n.py` betiğine HTTP durum kodu kontrolü, hata loglaması ve yeniden deneme (`retry`) mekanizması eklemek.
2. n8n webhook'una geçerli JSON yüküyle test göndererek `Executions` kaydını uçtan uca doğrulamak.
3. Alarm alanlarını (`rule.id`, `rule.level`, `agent.name`, `timestamp`) ayrıştırıp vaka/kayıt iş akışına bağlamak ve WSL2/Docker çalışma kararlılığını izlemek.
