<p align="center">
  <img src="../../custom_components/host_agent/brand/logo.png" alt="Host Agent" width="420">
</p>

# ha-host-agent
> <a href="https://elwinmage.github.io/elwintech/pl/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> Część [**ElwinTech**](https://elwinmage.github.io/elwintech/pl/) — cały dom w Home Assistant, z animowanym widokiem 3D: budynek, woda, akwarium, konserwacja i infrastruktura.

[![GH-release](https://img.shields.io/github/v/release/Elwinmage/ha-host-agent.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent/releases)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/ha-host-agent.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent/commits/main)
[![integration](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/integration.yml?branch=main&style=flat-square&label=integration)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/integration.yml)
[![agent](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/agent.yml?branch=main&style=flat-square&label=agent)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/agent.yml)
[![hassfest](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/hassfest.yml?branch=main&style=flat-square&label=hassfest)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/hassfest.yml)
[![HACS](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/hacs.yml?branch=main&style=flat-square&label=HACS)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/hacs.yml)
[![Marketplace Badge](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

**Dostępne języki:**
[<img src="https://flagcdn.com/48x36/fr.png" width="24" height="18" alt="Français" />](../fr/README.fr.md)
[<img src="https://flagcdn.com/48x36/gb.png" width="24" height="18" alt="English" />](../../README.md)
[<img src="https://flagcdn.com/48x36/es.png" width="24" height="18" alt="Español" />](../es/README.es.md)
[<img src="https://flagcdn.com/48x36/de.png" width="24" height="18" alt="Deutsch" />](../de/README.de.md)
[<img src="https://flagcdn.com/48x36/pl.png" width="24" height="18" alt="Polski" />](README.pl.md)
[<img src="https://flagcdn.com/48x36/pt.png" width="24" height="18" alt="Português" />](../pt/README.pt.md)
[<img src="https://flagcdn.com/48x36/it.png" width="24" height="18" alt="Italiano" />](../it/README.it.md)
[<img src="https://flagcdn.com/48x36/nl.png" width="24" height="18" alt="Nederlands" />](../nl/README.nl.md)

Monitorowanie hostów Linux (najpierw serwerów kopii zapasowych) w Home Assistant:

> Interfejs integracji, karty i agenta jest dostępny po angielsku i po francusku.
> Nazwy menu i encji są tu podane po angielsku, tak jak się wyświetlają.

- **agent** (`agent/`): agent w Pythonie na każdym hoście, który publikuje przez MQTT stan SMART
  dysków, zajętość systemów plików, kopie dirvish, aktualność
  zadań (rsync, skrypty...) i stan systemu;
- **blueprint** (`blueprints/`): automatyzacja alertów dla każdego problemu zgłoszonego przez agentów;
- **integracja** (`custom_components/host_agent/`): dodaje hosta na podstawie jego IP i danych
  logowania SSH, instaluje, konfiguruje i aktualizuje agenta (z automatycznym wycofaniem);
- **karta** (`card/`): dedykowana karta Lovelace, serwowana przez integrację (nie trzeba niczego
  deklarować w zasobach pulpitu).

<p align="center">
  <img src="../images/card.png" alt="Karta Host Agent: serwer kopii zapasowych z dyskami, systemami plików, kopiami i zadaniami, dane demonstracyjne" width="548">
</p>

## Stan prac

| Etap | Zawartość | Stan |
|---|---|---|
| 1 | Agent: SMART (+ zaplanowane autotesty), systemy plików, wykrywanie urządzeń, LWT, odświeżanie, sprzątanie po starszych wersjach; blueprint alertów | ✅ 0.1.2 |
| 2 | Agent: vaulty dirvish, zadania (pliki lub przesłane raporty), system, hooki push | ✅ 0.3.0 |
| 3 | Integracja: konfiguracja krok po kroku, bootstrap przez SSH, wdrożenie, encja aktualizacji, naprawy | ✅ 0.2.0 |
| 4 | Integracja: opcje (jeden formularz na kolektor, edytor zadań, YAML) | ✅ 0.3.0 |
| 5 | Karta serwowana przez integrację | ✅ 0.3.0 |
| 6 | GPU (NVIDIA, AMD), zasilanie Raspberry Pi, zegar, systemy plików tylko do odczytu, i-węzły, błędy w logu jądra, usługi systemd, RAID / ZFS, aktualizacje pakietów, spójność kopii | ✅ 0.4.0 |

## Integracja

### Instalacja

HACS → **Integrations** → wyszukaj *Host Agent* (dopóki nie ma jej na liście domyślnej: ⋮ → *Custom
repositories* → `https://github.com/Elwinmage/ha-host-agent`, typ *Integration*), zainstaluj,
uruchom ponownie Home Assistant, a potem **Ustawienia → Urządzenia oraz usługi → Dodaj integrację → Host Agent**.
MQTT musi być skonfigurowane.

HACS instaluje archiwum wydania `host_agent.zip`, które zawiera już agenta
(`custom_components/host_agent/agent/host-agent.pyz`): niczego nie trzeba budować.

### Dodawanie hosta

1. **Dostęp SSH**: host, port, konto z prawem do `sudo` (lub root), z hasłem
   albo niezaszyfrowanym kluczem prywatnym OpenSSH. Te dane są używane raz i nigdy nie są zapisywane.
2. **Tożsamość hosta**: wyświetlany jest odcisk klucza hosta SSH; po potwierdzeniu zostaje przypięty, a
   każda późniejsza zmiana jest odrzucana (zgłoszenie naprawy + ponowne uwierzytelnienie).
3. **Ustawienia agenta**: nazwa urządzenia, broker MQTT *widziany z hosta*, konto MQTT
   (najlepiej dedykowane), język, automatyczne aktualizacje.
4. Instalacja (≈ 1 min): integracja przygotowuje hosta, instaluje agenta i czeka,
   aż zgłosi się przez MQTT.

Istniejąca instalacja ręczna jest przejmowana: jej ustawienia `language` i `collectors` są
importowane, sekcja MQTT jest zapisywana od nowa.

### Co powstaje na hoście

| Element | Cel |
|---|---|
| konto systemowe `host-agent` | uruchamia agenta (bez powłoki, bez katalogu domowego) |
| konto `host-agent-admin` | używane przez Home Assistant; tylko klucz (hasło zablokowane), klucz ograniczony przez `restrict` |
| `/usr/local/lib/host-agent/host-agent-admin` | **jedyne** polecenie, które `host-agent-admin` może uruchomić przez sudo; sprawdza każdy argument, weryfikuje sha256 archiwum, wersję i konfigurację przed użyciem, odrzuca dowiązania |
| `/etc/sudoers.d/host-agent-admin` | powyższa reguła |
| `/etc/systemd/system/host-agent.service` | utwardzona jednostka (capabilities, `ProtectSystem=strict`) |
| `/opt/host-agent/versions/*`, `current` | zainstalowane wersje (zachowywane 3), wersja aktywna |
| `/etc/host-agent/config.yaml`, `mqtt.secret` | generowane przez Home Assistant, `root:host-agent 0640` |

Home Assistant przechowuje klucz hosta i własny klucz ed25519; przejęty Home Assistant może
zainstalować/zrestartować/usunąć agenta na hoście, ale nie ma powłoki ani prawa zapisu do kopii zapasowych.

### Aktualizacje agenta

Wersja agenta jest dołączona do integracji: aktualizacja integracji sprawia, że na urządzeniu każdego
hosta pojawia się encja aktualizacji **Agent** (albo instaluje go automatycznie, gdy opcja
jest włączona). Aktualizacja:

1. przesyła archiwum i konfigurację na ograniczone konto;
2. program pomocniczy sprawdza sha256, wersję i konfigurację, przełącza `current`, restartuje i
   sprawdza, czy usługa nadal działa — w przeciwnym razie przywraca poprzednią wersję i konfigurację;
3. Home Assistant czeka następnie, aż nowa wersja zgłosi się przez MQTT (2 min), i wycofuje zmianę,
   jeśli tak się nie stanie.

### Opcje

**Ustawienia → Urządzenia oraz usługi → Host Agent → Konfiguruj** otwiera menu:

| Menu | Ustawienia |
|---|---|
| General | język, automatyczne aktualizacje agenta, *przycisk restartu* (opcjonalny), *Wake-on-LAN*, gdy host jest offline, z *przyciskiem uśpienia* (opcjonalne, opcjonalny adres rozgłoszeniowy; niedostępne dla Raspberry Pi), *przycisk aktualizacji pakietów* (opcjonalny, hosty apt) |
| Disks | interwał odczytu SMART, progi temperatury, harmonogram autotestów (krótki / długi / okno czasowe / postęp), ignorowane dyski |
| Filesystems | punkty montowania, które muszą być zamontowane, punkty montowania do obserwowania, progi zajętego miejsca |
| dirvish backups | banki (domyślnie: `master.conf`), ignorowane vaulty, maksymalny wiek, długość osi czasu, obsługa kodu 24 rsync |
| Phones | telefony zapisywane przez [phone-backup](https://github.com/Elwinmage/phone-backup) na tym hoście: próg ostrzeżenia i krytyczny bez pełnej kopii (domyślnie: 3 i 7 dni), dane, które już nie docierają, ignorowane telefony |
| Jobs | dodawanie / edycja / usuwanie zadań: najnowszy plik pasujący do wzorca (+ opcjonalne wyrażenie regularne sukcesu) albo raport przesłany przez `host-agent report` |
| System | progi temperatury CPU i pamięci, zasilanie Raspberry Pi, synchronizacja zegara |
| RAID and ZFS | progi pojemności pul, maksymalny wiek scrubu |
| Graphics cards | progi temperatury i pamięci wideo, alerty spowolnienia |
| systemd services | usługi, które muszą działać, nieudane jednostki do zignorowania |
| Package updates | interwał sprawdzania, aktualizacje bezpieczeństwa jako ostrzeżenie |
| Kernel log | okno, dodatkowe wzorce, komunikaty do zignorowania |
| Kernel rules | usuwanie reguł dla kategorii utworzonych z karty (ignoruj / próg) |
| Advanced | cała sekcja `collectors` w YAML (składnia z [`config.example.yaml`](../../agent/packaging/config.example.yaml)) |

Każda zmiana jest wysyłana do hosta i sprawdzana przez samego agenta przed zapisaniem;
odrzucona konfiguracja nigdy nie jest stosowana, a formularz pokazuje komunikat agenta.

## Karta

Serwowana przez integrację i ładowana automatycznie: dodaj kartę, wybierz **Host Agent** i
hosta. YAML:

```yaml
type: custom:host-agent-card
device_id: 0123abcd...      # urządzenie hosta (edytor wizualny)
# node_id: bkup             # zamiast device_id, dla agenta zainstalowanego ręcznie
title: Serveur de sauvegarde  # domyślnie: nazwa urządzenia
days: 14                    # długość osi czasu kopii
show: [issues, system, disks, filesystems, storage, gpus, vaults, phones, jobs]   # domyślnie: wszystko
default_state: expanded     # expanded | collapsed po załadowaniu (strzałka przełącza, bez zapamiętywania)
auto_expand_critical: false # rozwiń automatycznie, gdy pojawi się problem krytyczny
show_restart: true          # przycisk restartu (wymaga opcji restartu w integracji)
show_suspend: true          # przycisk uśpienia (tworzony razem z Wake-on-LAN)
show_poweroff: true         # przycisk wyłączenia (gdy wybrany w opcjach hosta)
```

- widok zwinięty: kolorowy nagłówek (zielony / pomarańczowy / czerwony) i tylko alarmy;
- przycisk restartu (potwierdzenie): uruchamia `host-agent-admin reboot`; alert o stanie offline jest wyciszany
  podczas planowanego restartu (`planned` w danych zdarzenia blueprintu). Hosty zainstalowane przed
  tą wersją trzeba raz ponownie uwierzytelnić, aby dostały zaktualizowany program pomocniczy;
- hosty apt: przycisk odświeża listy pakietów (`apt-get update`, tworzony zawsze), a z
  opcją `allow_upgrade` przycisk aktualizacji (administratorzy, po potwierdzeniu) uruchamia `apt-get update`, a potem
  `apt-get upgrade` w tle na hoście. Bez nadzoru i zachowawczo: zmienione już pliki
  konfiguracyjne są zachowywane (`--force-confold`, wersja z pakietu zostaje jako `.dpkg-dist`), nie pada
  żadne pytanie i żaden pakiet nigdy nie jest usuwany (`upgrade`, nie `dist-upgrade`; wstrzymane pakiety
  pozostają oczekujące). Jest odrzucany, gdy trwa kopia dirvish i gdy trwa inna aktualizacja.
  Postęp i koniec logu są w atrybutach przycisku i w karcie; zdarzenie
  `host_agent_upgrade` (`node_id`, `device_name`, `result` ok/failed, `exit_code`) jest wysyłane po
  zakończeniu. Aktualizacja jądra lub biblioteki może zostawić « reboot required »: restart pozostaje osobną akcją.
  Hosty zainstalowane przed tą wersją trzeba raz ponownie uwierzytelnić, aby dostały zaktualizowany program pomocniczy;
- przycisk Wake-on-LAN, gdy host jest offline: magiczny pakiet wysyłany tylko z tego Home Assistant
  (ta sama sieć LAN; nie przejdzie przez VPN);
- przycisk uśpienia (potwierdzenie) na tych samych hostach: uruchamia `host-agent-admin suspend`
  (`systemctl suspend`), odrzucany podczas kopii dirvish lub aktualizacji pakietów. Alert o
  trybie offline pozostaje wyciszony tak długo, jak host śpi, a przycisk Wake-on-LAN go budzi.
  Hosty zainstalowane przed tą wersją muszą zostać raz ponownie uwierzytelnione, aby otrzymać
  zaktualizowany program pomocniczy;
- tryby wyłączania (opcje Ogólne, hosty z Wake-on-LAN): żaden, uśpienie, wyłączenie lub oba; każdy
  wybrany tryb tworzy własny przycisk. Przycisk wyłączenia (potwierdzenie) uruchamia
  `host-agent-admin poweroff` (`systemctl poweroff`), z tymi samymi odmowami, wyciszonym alertem
  offline i zapasowym alarmem budzenia co uśpienie. Ponowne włączenie wymaga Wake-on-LAN z S5
  w firmware;
- dyski: ikona autotestu prowadząca do przycisków testu krótkiego / długiego (długi test prosi
  o potwierdzenie);
- ostrzeżenia jądra (administratorzy): zignoruj kategorię albo ustaw próg dla hosta bezpośrednio z
  problemu; reguły są wymienione w karcie i w opcjach i można je usunąć w dowolnej chwili
  (usługa `host_agent.set_kernel_rule`).

- nagłówek: stan ogólny, wersja agenta, ostatnia aktualizacja, oczekująca aktualizacja agenta, przycisk odświeżania;
- bieżące problemy z ich komunikatem;
- wskaźniki systemu (temperatura CPU, obciążenie, pamięć, czas działania, oczekujący restart, zasilanie, zegar,
  aktualizacje, usługi, log jądra);
- dyski (model, rozmiar, godziny pracy, ostatni autotest, temperatura i pasek postępu
  podczas autotestu);
- systemy plików z paskiem zajętości i progami (tylko do odczytu jest oznaczane);
- macierze RAID i pule ZFS (stan, pojemność, ostatni scrub);
- karty graficzne (temperatura, moc, wentylator, paski obciążenia i pamięci wideo);
- vaulty dirvish z ostatnim sukcesem, rozmiarem i liczbą plików oraz osią czasu dzień po dniu (sukces / ostrzeżenie / błąd /
  w toku);
- telefony z ostatnią pełną kopią, rozmiarem, plikami do wysłania i tą samą osią czasu;
- zadania z ostatnim sukcesem.

Każdy wiersz otwiera odpowiednią encję. Kolory zależą od motywu (`--success-color`,
`--warning-color`, `--error-color`). Rozwój: `cd card && npm ci && npm run build`
zapisuje `custom_components/host_agent/frontend/host-agent-card.js` (ignorowany przez git, budowany przez
workflow wydania).

### Usuwanie

Usunięcie wpisu integracji zatrzymuje i usuwa agenta, jego konfigurację i dostęp Home
Assistant (regułę sudoers i klucz) oraz usuwa urządzenie MQTT. Oba konta
pozostają na miejscu (`userdel host-agent host-agent-admin`, aby je usunąć).

## Rozwój

```bash
pip install pre-commit && pre-commit install   # ruff, shellcheck, tsc, kontrole JSON/YAML...
scripts/bundle_agent.sh                        # osadza agenta w integracji
(cd card && npm ci && npm run build)           # buduje kartę serwowaną przez integrację
pytest agent/tests tests/integration           # + sudo pytest tests/remote (program pomocniczy, wymaga roota)
```

CI: `pre-commit`, `Validate with hassfest`, `Validate with HACS`, `Agent`, `Integration`.

## Wydawanie wersji

**Actions → Release → Run workflow**, wpisz wersję (`0.2.1` albo `0.3.0b1` z
zaznaczonym *pre-release*). Workflow:

1. uruchamia testy agenta, integracji i programu pomocniczego;
2. ustawia wersję w `agent/src/host_agent/__init__.py` i `manifest.json`, commituje,
   tworzy tag `vX.Y.Z` i wypycha;
3. buduje archiwum agenta w Pythonie 3.11 i osadza je w integracji;
4. publikuje wydanie na GitHubie z `host_agent.zip` (HACS), `host-agent.pyz` i jego sha256
   (instalacje ręczne), z wygenerowanymi informacjami o wydaniu.

Agent i integracja zawsze mają tę samą wersję: integracja instaluje
dokładnie tego agenta, którego zawiera. W kopii deweloperskiej `scripts/bundle_agent.sh` osadza
archiwum zbudowane lokalnie (ignorowane przez git).

`Validate` uruchamia kontrole HACS i hassfest potrzebne do listy domyślnej HACS (która wymaga też
ikony w [home-assistant/brands](https://github.com/home-assistant/brands)).

## Blueprint alertów

[![Import blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FElwinmage%2Fha-host-agent%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fhost_agent%2Fhost_agent_alert.yaml)

`blueprints/automation/host_agent/host_agent_alert.yaml`

- żadnej encji do wyboru: domyślnie obserwuje czujnik **Problem** każdego hosta, także hostów
  dodanych później (jeden alert na hosta, z listą wszystkich jego problemów); wybierz czujniki
  problemów (hosty, dyski, systemy plików, vaulty…), aby go zawęzić;
- alert po opóźnieniu potwierdzającym, gdy czujnik problemu się włącza, filtrowany według ważności;
- nowy alert, gdy pojawia się kolejny problem, a jeden jest już aktywny;
- alerty „powrót do normy” oraz „agent offline / znów online” (oparte na LWT);
- opcjonalne trwałe powiadomienie, aktualizowane na bieżąco i zamykane po rozwiązaniu problemu;
- własne akcje (aplikacja mobilna, Telegram, e-mail…) ze zmiennymi `title`, `message`,
  `severity`, `event`, `host`, `issues`;
- brak lawiny alertów po restarcie Home Assistant.

Integracja wysyła zdarzenie `host_agent_problem` przy każdej zmianie czujnika problemu,
którego można użyć także we własnych automatyzacjach:

| Pole | Zawartość |
|---|---|
| `transition` | `problem` (off → on), `new_issue` (problemy zmieniły się w stanie on), `resolved` (on → off), `offline` (→ niedostępny), `online` (niedostępny → znany) |
| `entity_id`, `name` | czujnik problemu |
| `host`, `node_id` | host |
| `host_sensor` | `true` dla czujnika Problem samego hosta, `false` dla dysku, systemu plików, vaultu… |
| `kind` | `host`, `disk`, `filesystem`, `vault`, `phone`, `job`, `system`, `gpu`… |
| `state`, `previous_state`, `issues`, `previous_issues` | nowe i poprzednie wartości |
| `elapsed` | sekundy spędzone w poprzednim stanie (dla `new_issue`: od początku problemu) |
| `since` | początek nowego stanu (ISO 8601) |

Przykładowa akcja:

```yaml
- action: notify.mobile_app_pixel
  data:
    title: "{{ title }}"
    message: "{{ message }}"
    data:
      priority: "{{ 'high' if severity == 'critical' else 'normal' }}"
```

Zobacz [agent/README.md](../../agent/README.md): instalacja, encje i kontrakt MQTT.
