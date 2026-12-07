# Teknik Analiz ve Laboratuvar Notları: Wazuh & n8n

Bu doküman, Windows 11 üzerinde Docker Desktop ve WSL2 kullanılarak kurulan tek düğümlü **Wazuh (4.14.1)** SIEM ortamı, **Sysmon** ve **WMI** olay toplama ayarları, `92654` kuralı incelemesi ve **n8n** webhook entegrasyon denemelerine ait teknik notları özetler.

## 1. Ortam ve Konteyner Yapısı

- **İşletim Sistemi:** Windows 11 Home Single Language (`10.0.22000`)
- **Konteyner Altyapısı:** Docker Desktop + WSL2 (`C:\wazuh\wazuh-docker\single-node`)
- **Çalıştırılan Bileşenler:**
  - `wazuh-manager:4.14.1` (`1514`, `1515`, `514/UDP`, `55000`)
  - `wazuh-indexer:4.14.1` (`9200`)
  - `wazuh-dashboard:4.14.1` (host `443` -> konteyner `5601`)
  - `n8nio/n8n:latest` (`5678`, erişim: `http://localhost:5678`)

## 2. Uç Nokta İzleme (Wazuh Agent, Sysmon ve WMI)

Wazuh Agent (`Windows-PC`, ID: `001`) Dashboard üzerinde `active` durumda doğrulanmıştır. `C:\Program Files (x86)\ossec-agent\ossec.conf` dosyasına aşağıdaki olay kanalları eklenmiştir:

```xml
<localfile>
  <location>Microsoft-Windows-Sysmon/Operational</location>
  <log_format>eventchannel</log_format>
</localfile>

<localfile>
  <location>Microsoft-Windows-WMI-Activity/Operational</location>
  <log_format>eventchannel</log_format>
</localfile>
