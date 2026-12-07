# Wazuh ve n8n ile Güvenlik Olaylarının İzlenmesi ve Otomasyonu

Windows 11 ortamında **Docker Desktop** ve **WSL2** üzerinde tek düğümlü **Wazuh (4.14.1)** SIEM altyapısının kurulması, **Sysmon** ve **WMI** olay kanallarının toplanması, MITRE ATT&CK ile ilişkilendirilen alarmların analiz edilmesi ve **n8n** tabanlı webhook entegrasyon altyapısının hazırlanmasına yönelik laboratuvar çalışması.

> **Kapsam ve Durum Notu:** Bu proje; yerel izleme altyapısının kurulması, Windows uç nokta olaylarının toplanması ve `92654` numaralı kural alarmının üretilmesini kapsar. Wazuh'tan n8n webhook'una uçtan uca alarm aktarımı ve otomatik vaka yönetimi adımları test/doğrulama aşamasında kalmış olup geliştirme önerileriyle birlikte şeffaf şekilde belgelenmiştir.

---

## Mimari ve Veri Akışı

- **Uç Nokta (Windows 11):** Wazuh Agent (`Windows-PC`), `Microsoft-Windows-Sysmon/Operational` ve `Microsoft-Windows-WMI-Activity/Operational` kanallarından kayıt toplar.
- **SIEM Katmanı (Docker - `single-node`):**
  - `wazuh-manager:4.14.1` (portlar: `1514`, `1515`, `514/UDP`, `55000`)
  - `wazuh-indexer:4.14.1` (port: `9200`)
  - `wazuh-dashboard:4.14.1` (host `443` -> konteyner `5601`)
- **Otomasyon Katmanı (Docker - `n8n`):** `n8nio/n8n:latest` (port: `5678`), `single-node_default` ağına bağlanarak `http://n8n:5678/webhook/wazuh-alert` hedefi için tasarlandı.

---

## Öne Çıkan Bulgular ve Test Özeti

| Bileşen / Test Adımı | Durum | Özet Not |
| :--- | :--- | :--- |
| Docker konteynerleri (`Manager`, `Indexer`, `Dashboard`, `n8n`) | Gözlemlendi | Konteynerler `Up` durumunda çalıştırıldı; WSL2/Docker motorunda zaman zaman `500` bağlantı hataları görüldü. |
| Windows Agent bağlantısı | Gözlemlendi | `Windows-PC` (ID `001`) Dashboard üzerinde `active` durumda doğrulandı. |
| Sysmon ve WMI olay toplama | Gözlemlendi | `Process Create` ve WMI kanal kayıtları Discover ekranında incelendi. |
| `92654` numaralı kural alarmı | Doğrulandı | *WMI query for System Information Discovery.* (Seviye `6`, Event ID `5857`, MITRE ATT&CK: `T1082`, `T1047`). |
| Manager -> n8n HTTP erişimi | Kısmi / Bir aşamada doğrulandı | `curl -I http://n8n:5678` ile `HTTP/1.1 200 OK` yanıtı alındı. |
| Uçtan uca alarm aktarımı ve vaka yönetimi | Doğrulanmadı / Geliştirme aşamasında | n8n `Executions` ekranında başarılı alarm yürütmesi doğrulanmadı; manuel JSON denemesinde `422 Failed to parse request body` hatası gözlemlendi. |

---

## Kullanılan Teknolojiler

- **SIEM / Güvenlik İzleme:** Wazuh (Manager, Indexer, Dashboard, Agent), Sysmon, WMI, MITRE ATT&CK
- **Otomasyon:** n8n (Webhook)
- **Sanallaştırma ve Ortam:** Docker Desktop, WSL2, Windows 11
- **Betik / Araçlar:** Python (`requests`, `json`, `sys`), PowerShell, Bash

---

## Repo İçeriği

- `docs/` — Proje raporu (`PDF`).
- `wazuh/` — Agent `localfile` tanımları, Manager `<integration>` bloğu ve `custom-n8n.py` dosyaları.
- `evidence/` — `92654` numaralı kurala ait örnek alarm JSON alanları.

---

## Sonraki Geliştirme Adımları

1. `custom-n8n.py` betiğine HTTP durum kodu kontrolü, ayrıntılı hata loglaması ve yeniden deneme mantığı eklemek.
2. n8n webhook'una geçerli JSON gövdesi göndererek `Executions` kaydını uçtan uca doğrulamak.
3. Docker Desktop ve WSL2 çalışma kararlılığını izlemek ve alarm alanlarını (`rule.id`, `rule.level`, `agent.name`, `timestamp`) ayrıştırıp vaka/kayıt akışına bağlamak.
