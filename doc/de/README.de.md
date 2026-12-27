<p align="center">
  <img src="../../custom_components/host_agent/brand/logo.png" alt="Host Agent" width="420">
</p>

# ha-host-agent
> <a href="https://elwinmage.github.io/elwintech/de/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> Teil von [**ElwinTech**](https://elwinmage.github.io/elwintech/de/) — das ganze Haus in Home Assistant, mit seiner animierten 3D-Ansicht: Gebäude, Wasser, Aquarium, Wartung und Infrastruktur.

[![GH-release](https://img.shields.io/github/v/release/Elwinmage/ha-host-agent.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent/releases)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/ha-host-agent.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent/commits/main)
[![integration](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/integration.yml?branch=main&style=flat-square&label=integration)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/integration.yml)
[![agent](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/agent.yml?branch=main&style=flat-square&label=agent)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/agent.yml)
[![hassfest](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/hassfest.yml?branch=main&style=flat-square&label=hassfest)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/hassfest.yml)
[![HACS](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/hacs.yml?branch=main&style=flat-square&label=HACS)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/hacs.yml)
[![Marketplace Badge](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

**Verfügbare Sprachen:**
[<img src="https://flagcdn.com/48x36/fr.png" width="24" height="18" alt="Français" />](../fr/README.fr.md)
[<img src="https://flagcdn.com/48x36/gb.png" width="24" height="18" alt="English" />](../../README.md)
[<img src="https://flagcdn.com/48x36/es.png" width="24" height="18" alt="Español" />](../es/README.es.md)
[<img src="https://flagcdn.com/48x36/de.png" width="24" height="18" alt="Deutsch" />](README.de.md)
[<img src="https://flagcdn.com/48x36/pl.png" width="24" height="18" alt="Polski" />](../pl/README.pl.md)
[<img src="https://flagcdn.com/48x36/pt.png" width="24" height="18" alt="Português" />](../pt/README.pt.md)
[<img src="https://flagcdn.com/48x36/it.png" width="24" height="18" alt="Italiano" />](../it/README.it.md)
[<img src="https://flagcdn.com/48x36/nl.png" width="24" height="18" alt="Nederlands" />](../nl/README.nl.md)

Überwachung von Linux-Hosts (zuerst Backup-Server) in Home Assistant:

> Die Oberfläche der Integration, der Karte und des Agenten gibt es auf Englisch und Französisch.
> Menü- und Entitätsnamen stehen hier auf Englisch, so wie sie angezeigt werden.

- **Agent** (`agent/`): Python-Agent auf jedem Host, der per MQTT den SMART-Zustand
  der Festplatten, die Belegung der Dateisysteme, die dirvish-Backups, die Aktualität von
  Jobs (rsync, Skripte...) und den Systemzustand veröffentlicht;
- **Blueprint** (`blueprints/`): Alarm-Automatisierung für jedes Problem, das die Agenten melden;
- **Integration** (`custom_components/host_agent/`): fügt einen Host anhand seiner IP und seiner
  SSH-Zugangsdaten hinzu, installiert, konfiguriert und aktualisiert den Agenten (mit automatischem Rollback);
- **Karte** (`card/`): eigene Lovelace-Karte, von der Integration ausgeliefert (in den
  Dashboard-Ressourcen ist nichts einzutragen).

<p align="center">
  <img src="../images/card.png" alt="Die Host-Agent-Karte: ein Backup-Server mit seinen Festplatten, Dateisystemen, Backups und Jobs, Demonstrationsdaten" width="548">
</p>

## Stand

| Schritt | Inhalt | Stand |
|---|---|---|
| 1 | Agent: SMART (+ geplante Selbsttests), Dateisysteme, Geräteerkennung, LWT, Aktualisierung, Aufräumen von Altlasten; Alarm-Blueprint | ✅ 0.1.2 |
| 2 | Agent: dirvish-Vaults, Jobs (Dateien oder gesendete Berichte), System, Push-Hooks | ✅ 0.3.0 |
| 3 | Integration: Konfigurationsablauf, SSH-Bootstrap, Bereitstellung, Update-Entität, Reparaturen | ✅ 0.2.0 |
| 4 | Integration: Optionsablauf (ein Formular je Kollektor, Job-Editor, YAML) | ✅ 0.3.0 |
| 5 | Karte, von der Integration ausgeliefert | ✅ 0.3.0 |
| 6 | GPU (NVIDIA, AMD), Stromversorgung des Raspberry Pi, Uhr, schreibgeschützte Dateisysteme, Inodes, Fehler im Kernel-Log, systemd-Dienste, RAID / ZFS, Paketaktualisierungen, Konsistenz der Backups | ✅ 0.4.0 |

## Integration

### Installation

HACS → **Integrations** → *Host Agent* suchen (solange sie nicht in der Standardliste ist: ⋮ → *Custom
repositories* → `https://github.com/Elwinmage/ha-host-agent`, Typ *Integration*), installieren,
Home Assistant neu starten, dann **Einstellungen → Geräte & Dienste → Integration hinzufügen → Host Agent**.
MQTT muss eingerichtet sein.

HACS installiert das Release-Archiv `host_agent.zip`, das den Agenten bereits enthält
(`custom_components/host_agent/agent/host-agent.pyz`): Es ist nichts zu bauen.

### Einen Host hinzufügen

1. **SSH-Zugang**: Host, Port, ein Konto, das `sudo` verwenden darf (oder root), mit einem Passwort
   oder einem unverschlüsselten privaten OpenSSH-Schlüssel. Diese Zugangsdaten werden einmal verwendet und nie gespeichert.
2. **Identität des Hosts**: Der Fingerabdruck des SSH-Hostschlüssels wird angezeigt; nach der Bestätigung ist er festgeschrieben, und
   jede spätere Änderung wird abgelehnt (Reparaturhinweis + erneute Authentifizierung).
3. **Einstellungen des Agenten**: Gerätename, MQTT-Broker *aus Sicht des Hosts*, MQTT-Konto
   (am besten ein eigenes), Sprache, automatische Aktualisierungen.
4. Installation (≈ 1 min): Die Integration bereitet den Host vor, installiert den Agenten und wartet,
   bis er sich über MQTT meldet.

Eine vorhandene manuelle Installation wird übernommen: Ihre Einstellungen `language` und `collectors` werden
importiert, der MQTT-Abschnitt wird neu geschrieben.

### Was auf dem Host angelegt wird

| Element | Zweck |
|---|---|
| Systemkonto `host-agent` | führt den Agenten aus (keine Shell, kein Home-Verzeichnis) |
| Konto `host-agent-admin` | von Home Assistant verwendet; nur Schlüssel (Passwort gesperrt), mit `restrict` eingeschränkter Schlüssel |
| `/usr/local/lib/host-agent/host-agent-admin` | der **einzige** Befehl, den `host-agent-admin` mit sudo ausführen darf; prüft jedes Argument, kontrolliert sha256 des Archivs, Version und Konfiguration vor der Verwendung, lehnt Links ab |
| `/etc/sudoers.d/host-agent-admin` | die Regel dazu |
| `/etc/systemd/system/host-agent.service` | gehärtete Unit (Capabilities, `ProtectSystem=strict`) |
| `/opt/host-agent/versions/*`, `current` | installierte Versionen (3 werden behalten), die aktive |
| `/etc/host-agent/config.yaml`, `mqtt.secret` | von Home Assistant erzeugt, `root:host-agent 0640` |

Home Assistant speichert den Hostschlüssel und seinen eigenen ed25519-Schlüssel; ein kompromittiertes Home Assistant kann
den Agenten auf dem Host installieren/neu starten/entfernen, hat aber keine Shell und keinen Schreibzugriff auf die Backups.

### Aktualisierungen des Agenten

Die Version des Agenten wird mit der Integration geliefert: Wird die Integration aktualisiert, erscheint auf
dem Gerät jedes Hosts eine Update-Entität **Agent** (oder er wird automatisch installiert, wenn die
Option aktiviert ist). Eine Aktualisierung:

1. lädt das Archiv und die Konfiguration in das eingeschränkte Konto hoch;
2. das Hilfsprogramm prüft sha256, Version und Konfiguration, schaltet `current` um, startet neu und
   prüft, ob der Dienst weiterläuft — andernfalls stellt es die vorherige Version und Konfiguration wieder her;
3. Home Assistant wartet dann, bis sich die neue Version über MQTT meldet (2 min), und macht die Änderung rückgängig,
   wenn sie es nicht tut.

### Optionen

**Einstellungen → Geräte & Dienste → Host Agent → Konfigurieren** öffnet ein Menü:

| Menü | Einstellungen |
|---|---|
| General | Sprache, automatische Aktualisierungen des Agenten, *Neustart-Schaltfläche* (optional), *Wake-on-LAN* bei Offline-Host, mit einer *Schaltfläche für den Ruhezustand* (optional, optionale Broadcast-Adresse; nicht für Raspberry Pi angeboten), *Schaltfläche für Paket-Upgrades* (optional, apt-Hosts) |
| Disks | SMART-Leseintervall, Temperaturschwellen, Zeitplan der Selbsttests (kurz / lang / Zeitfenster / Fortschritt), ignorierte Festplatten |
| Filesystems | Einhängepunkte, die eingehängt sein müssen, zu überwachende Einhängepunkte, Schwellen für belegten Platz |
| dirvish backups | Banks (Standard: `master.conf`), ignorierte Vaults, Höchstalter, Länge der Zeitleiste, Behandlung von rsync-Code 24 |
| Phones | von [phone-backup](https://github.com/Elwinmage/phone-backup) auf diesem Host gesicherte Telefone: Warn- und kritische Frist ohne vollständige Sicherung (Standard: 3 und 7 Tage), nicht mehr empfangene Daten, ignorierte Telefone |
| Jobs | Jobs hinzufügen / bearbeiten / löschen: neueste Datei, die auf ein Muster passt (+ optionaler Erfolgs-Regex), oder ein mit `host-agent report` gesendeter Bericht |
| System | Schwellen für CPU-Temperatur und Arbeitsspeicher, Stromversorgung des Raspberry Pi, Uhrensynchronisation |
| RAID and ZFS | Schwellen für die Pool-Kapazität, Höchstalter des Scrubs |
| Graphics cards | Schwellen für Temperatur und Videospeicher, Drosselungsalarme |
| systemd services | Dienste, die laufen müssen, zu ignorierende fehlgeschlagene Units |
| Package updates | Prüfintervall, Sicherheitsupdates als Warnung |
| Kernel log | Zeitfenster, zusätzliche Muster, zu ignorierende Meldungen |
| Kernel rules | die in der Karte angelegten Regeln je Kategorie entfernen (ignorieren / Schwelle) |
| Advanced | der gesamte Abschnitt `collectors` als YAML (Syntax von [`config.example.yaml`](../../agent/packaging/config.example.yaml)) |

Jede Änderung wird an den Host gesendet und vom Agenten selbst geprüft, bevor sie gespeichert wird; eine
abgelehnte Konfiguration wird nie angewendet, und das Formular zeigt die Meldung des Agenten.

## Karte

Von der Integration ausgeliefert und automatisch geladen: eine Karte hinzufügen, **Host Agent** und
den Host wählen. YAML:

```yaml
type: custom:host-agent-card
device_id: 0123abcd...      # das Gerät des Hosts (visueller Editor)
# node_id: bkup             # statt device_id, für einen von Hand installierten Agenten
title: Serveur de sauvegarde  # Standard: Gerätename
days: 14                    # Länge der Backup-Zeitleiste
show: [issues, system, disks, filesystems, storage, gpus, vaults, phones, jobs]   # Standard: alles
default_state: expanded     # expanded | collapsed beim Laden (der Pfeil schaltet um, wird nicht gespeichert)
auto_expand_critical: false # automatisch aufklappen, wenn ein kritisches Problem auftritt
show_restart: true          # Neustart-Schaltfläche (braucht die Neustart-Option der Integration)
show_suspend: true          # Schaltfläche für den Ruhezustand (wird mit Wake-on-LAN erstellt)
show_poweroff: true         # Schaltfläche zum Ausschalten (wenn in den Host-Optionen gewählt)
```

- eingeklappte Ansicht: farbige Kopfzeile (grün / orange / rot) und nur die Alarme;
- Neustart-Schaltfläche (Bestätigung): führt `host-agent-admin reboot` aus; der Offline-Alarm wird während eines
  geplanten Neustarts stummgeschaltet (`planned` in den Ereignisdaten des Blueprints). Hosts, die vor
  dieser Version installiert wurden, müssen einmal neu authentifiziert werden, um das aktualisierte Hilfsprogramm zu erhalten;
- apt-Hosts: Eine Schaltfläche aktualisiert die Paketlisten (`apt-get update`, immer vorhanden), und mit der
  Option `allow_upgrade` führt eine Upgrade-Schaltfläche (Administratoren, nach einer Bestätigung) `apt-get update` und dann
  `apt-get upgrade` im Hintergrund auf dem Host aus. Unbeaufsichtigt und zurückhaltend: Bereits geänderte
  Konfigurationsdateien bleiben erhalten (`--force-confold`, die Paketversion bleibt als `.dpkg-dist` liegen), es wird
  keine Frage gestellt, und es wird nie ein Paket entfernt (`upgrade`, nicht `dist-upgrade`; zurückgehaltene
  Pakete bleiben ausstehend). Es wird abgelehnt, solange ein dirvish-Backup läuft oder ein anderes Upgrade läuft.
  Der Fortschritt und das Ende des Logs stehen in den Attributen der Schaltfläche und in der Karte; das Ereignis
  `host_agent_upgrade` (`node_id`, `device_name`, `result` ok/failed, `exit_code`) wird am Ende
  ausgelöst. Ein Kernel- oder Bibliotheks-Upgrade kann « reboot required » hinterlassen: Der Neustart bleibt eine eigene Aktion.
  Hosts, die vor dieser Version installiert wurden, müssen einmal neu authentifiziert werden, um das aktualisierte Hilfsprogramm zu erhalten;
- Wake-on-LAN-Schaltfläche, wenn der Host offline ist: Magic Packet, das nur von diesem Home Assistant gesendet wird
  (gleiches LAN; es kann kein VPN durchqueren);
- Schaltfläche für den Ruhezustand (Bestätigung) auf denselben Hosts: führt `host-agent-admin suspend`
  aus (`systemctl suspend`), abgelehnt während einer dirvish-Sicherung oder eines Paket-Upgrades.
  Die Offline-Warnung bleibt stummgeschaltet, solange der Host schläft, und die Wake-on-LAN-
  Schaltfläche weckt ihn. Hosts, die vor dieser Version installiert wurden, müssen einmal neu
  authentifiziert werden, um das aktualisierte Hilfsprogramm zu erhalten;
- Abschaltmodi (Optionen „Allgemein“, Wake-on-LAN-Hosts): keiner, Ruhezustand, Ausschalten oder
  beides; jeder gewählte Modus erstellt seine eigene Schaltfläche. Die Schaltfläche zum Ausschalten
  (Bestätigung) führt `host-agent-admin poweroff` aus (`systemctl poweroff`), mit denselben
  Ablehnungen, demselben stummgeschalteten Offline-Alarm und demselben Notfall-Weckalarm wie der
  Ruhezustand. Das Wiedereinschalten erfordert Wake-on-LAN aus S5 in der Firmware;
- Festplatten: Selbsttest-Symbol, das zu den Schaltflächen für den kurzen / langen Test führt (der lange Test fragt
  nach einer Bestätigung);
- Kernel-Warnungen (Administratoren): eine Kategorie ignorieren oder je Host eine Schwelle setzen, direkt am
  Problem; die Regeln sind in der Karte und in den Optionen aufgeführt und lassen sich jederzeit entfernen
  (Dienst `host_agent.set_kernel_rule`).

- Kopfzeile: Gesamtstatus, Version des Agenten, letzte Aktualisierung, ausstehendes Agenten-Update, Aktualisieren-Schaltfläche;
- aktuelle Probleme mit ihrer Meldung;
- System-Chips (CPU-Temperatur, Last, Arbeitsspeicher, Laufzeit, ausstehender Neustart, Stromversorgung, Uhr,
  Aktualisierungen, Dienste, Kernel-Log);
- Festplatten (Modell, Größe, Betriebsstunden, letzter Selbsttest, Temperatur und ein
  Fortschrittsbalken während eines Selbsttests);
- Dateisysteme mit Belegungsbalken und Schwellen (schreibgeschützt wird markiert);
- RAID-Arrays und ZFS-Pools (Zustand, Kapazität, letzter Scrub);
- Grafikkarten (Temperatur, Leistung, Lüfter, Balken für Last und Videospeicher);
- dirvish-Vaults mit letztem Erfolg, Größe und Dateianzahl sowie einer Zeitleiste je Tag (Erfolg / Warnung / Fehler /
  läuft);
- Telefone mit letzter vollständiger Sicherung, Größe, noch zu sendenden Dateien und derselben Zeitleiste;
- Jobs mit letztem Erfolg.

Jede Zeile öffnet die zugehörige Entität. Die Farben folgen dem Theme (`--success-color`,
`--warning-color`, `--error-color`). Entwicklung: `cd card && npm ci && npm run build`
schreibt `custom_components/host_agent/frontend/host-agent-card.js` (von git ignoriert, vom
Release-Workflow gebaut).

### Entfernen

Das Löschen des Integrationseintrags stoppt und entfernt den Agenten, seine Konfiguration und den Zugang von Home
Assistant (sudoers-Regel und Schlüssel) und löscht das MQTT-Gerät. Die beiden Konten bleiben
bestehen (`userdel host-agent host-agent-admin`, um sie zu entfernen).

## Entwicklung

```bash
pip install pre-commit && pre-commit install   # ruff, shellcheck, tsc, JSON/YAML-Prüfungen...
scripts/bundle_agent.sh                        # bettet den Agenten in die Integration ein
(cd card && npm ci && npm run build)           # baut die von der Integration ausgelieferte Karte
pytest agent/tests tests/integration           # + sudo pytest tests/remote (Hilfsprogramm, braucht root)
```

CI: `pre-commit`, `Validate with hassfest`, `Validate with HACS`, `Agent`, `Integration`.

## Veröffentlichen

**Actions → Release → Run workflow**, die Version eingeben (`0.2.1`, oder `0.3.0b1` mit
angekreuztem *pre-release*). Der Workflow:

1. führt die Tests des Agenten, der Integration und des Hilfsprogramms aus;
2. setzt die Version in `agent/src/host_agent/__init__.py` und `manifest.json`, committet,
   setzt das Tag `vX.Y.Z` und pusht;
3. baut das Archiv des Agenten mit Python 3.11 und bettet es in die Integration ein;
4. veröffentlicht das GitHub-Release mit `host_agent.zip` (HACS), `host-agent.pyz` und dessen sha256
   (manuelle Installationen), mit erzeugten Release-Notes.

Agent und Integration haben immer dieselbe Version: Die Integration installiert
genau den Agenten, den sie mitbringt. In einem Entwicklungs-Checkout bettet `scripts/bundle_agent.sh` ein
lokal gebautes Archiv ein (von git ignoriert).

`Validate` führt die HACS- und hassfest-Prüfungen aus, die für die HACS-Standardliste nötig sind (die außerdem
das Icon in [home-assistant/brands](https://github.com/home-assistant/brands) verlangt).

## Alarm-Blueprint

[![Import blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FElwinmage%2Fha-host-agent%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fhost_agent%2Fhost_agent_alert.yaml)

`blueprints/automation/host_agent/host_agent_alert.yaml`

- keine Entität auszuwählen: Standardmäßig überwacht er den Sensor **Problem** jedes Hosts, auch der
  später hinzugefügten (ein Alarm je Host, der alle seine Probleme auflistet); wählen Sie Problemsensoren
  (Hosts, Festplatten, Dateisysteme, Vaults…), um ihn einzuschränken;
- Alarm nach einer Bestätigungsverzögerung, wenn ein Problemsensor angeht, nach Schweregrad gefiltert;
- neuer Alarm, wenn ein weiteres Problem auftritt, während eines aktiv ist;
- Alarme „wieder normal“ und „Agent offline / wieder online“ (auf LWT-Basis);
- optionale dauerhafte Benachrichtigung, die aktuell gehalten und bei Behebung geschlossen wird;
- Ihre eigenen Aktionen (Mobil-App, Telegram, E-Mail…) mit den Variablen `title`, `message`,
  `severity`, `event`, `host`, `issues`;
- keine Alarmflut, wenn Home Assistant neu startet.

Die Integration löst bei jeder Änderung eines Problemsensors ein Ereignis `host_agent_problem` aus,
das sich auch in Ihren eigenen Automatisierungen nutzen lässt:

| Feld | Inhalt |
|---|---|
| `transition` | `problem` (off → on), `new_issue` (Probleme ändern sich während on), `resolved` (on → off), `offline` (→ nicht verfügbar), `online` (nicht verfügbar → bekannt) |
| `entity_id`, `name` | Problemsensor |
| `host`, `node_id` | Host |
| `host_sensor` | `true` für den Sensor Problem des Hosts selbst, `false` für eine Festplatte, ein Dateisystem, ein Vault… |
| `kind` | `host`, `disk`, `filesystem`, `vault`, `phone`, `job`, `system`, `gpu`… |
| `state`, `previous_state`, `issues`, `previous_issues` | neue und vorherige Werte |
| `elapsed` | Sekunden im vorherigen Zustand (bei `new_issue`: seit Beginn des Problems) |
| `since` | Beginn des neuen Zustands (ISO 8601) |

Beispielaktion:

```yaml
- action: notify.mobile_app_pixel
  data:
    title: "{{ title }}"
    message: "{{ message }}"
    data:
      priority: "{{ 'high' if severity == 'critical' else 'normal' }}"
```

Siehe [agent/README.md](../../agent/README.md) für Installation, Entitäten und den MQTT-Vertrag.
