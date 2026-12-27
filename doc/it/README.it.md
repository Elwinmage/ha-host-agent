<p align="center">
  <img src="../../custom_components/host_agent/brand/logo.png" alt="Host Agent" width="420">
</p>

# ha-host-agent
> <a href="https://elwinmage.github.io/elwintech/it/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> Fa parte di [**ElwinTech**](https://elwinmage.github.io/elwintech/it/) — tutta la casa in Home Assistant, con la sua vista 3D animata: edificio, acqua, acquario, manutenzione e infrastruttura.

[![GH-release](https://img.shields.io/github/v/release/Elwinmage/ha-host-agent.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent/releases)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/ha-host-agent.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent/commits/main)
[![integration](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/integration.yml?branch=main&style=flat-square&label=integration)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/integration.yml)
[![agent](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/agent.yml?branch=main&style=flat-square&label=agent)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/agent.yml)
[![hassfest](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/hassfest.yml?branch=main&style=flat-square&label=hassfest)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/hassfest.yml)
[![HACS](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/hacs.yml?branch=main&style=flat-square&label=HACS)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/hacs.yml)
[![Marketplace Badge](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

**Lingue disponibili:**
[<img src="https://flagcdn.com/48x36/fr.png" width="24" height="18" alt="Français" />](../fr/README.fr.md)
[<img src="https://flagcdn.com/48x36/gb.png" width="24" height="18" alt="English" />](../../README.md)
[<img src="https://flagcdn.com/48x36/es.png" width="24" height="18" alt="Español" />](../es/README.es.md)
[<img src="https://flagcdn.com/48x36/de.png" width="24" height="18" alt="Deutsch" />](../de/README.de.md)
[<img src="https://flagcdn.com/48x36/pl.png" width="24" height="18" alt="Polski" />](../pl/README.pl.md)
[<img src="https://flagcdn.com/48x36/pt.png" width="24" height="18" alt="Português" />](../pt/README.pt.md)
[<img src="https://flagcdn.com/48x36/it.png" width="24" height="18" alt="Italiano" />](README.it.md)
[<img src="https://flagcdn.com/48x36/nl.png" width="24" height="18" alt="Nederlands" />](../nl/README.nl.md)

Monitoraggio di host Linux (prima di tutto i server di backup) in Home Assistant:

> L'interfaccia dell'integrazione, della scheda e dell'agente esiste in inglese e in francese.
> I nomi dei menu e delle entità sono citati qui in inglese, così come compaiono.

- **agente** (`agent/`): agente Python su ogni host, che pubblica via MQTT lo stato SMART
  dei dischi, l'occupazione dei filesystem, i backup dirvish, l'aggiornamento dei
  job (rsync, script...) e lo stato del sistema;
- **blueprint** (`blueprints/`): automazione di allarme per qualsiasi problema segnalato dagli agenti;
- **integrazione** (`custom_components/host_agent/`): aggiunge un host a partire dal suo IP e dalle
  credenziali SSH, installa, configura e aggiorna l'agente (con ripristino automatico);
- **scheda** (`card/`): scheda Lovelace dedicata, servita dall'integrazione (nulla da
  dichiarare nelle risorse della plancia).

<p align="center">
  <img src="../images/card.png" alt="La scheda Host Agent: un server di backup con i suoi dischi, filesystem, backup e job, dati dimostrativi" width="548">
</p>

## Stato

| Fase | Contenuto | Stato |
|---|---|---|
| 1 | Agente: SMART (+ autotest pianificati), filesystem, rilevamento dei dispositivi, LWT, aggiornamento, pulizia del vecchio; blueprint di allarme | ✅ 0.1.2 |
| 2 | Agente: vault dirvish, job (file o rapporti inviati), sistema, hook di invio | ✅ 0.3.0 |
| 3 | Integrazione: flusso di configurazione, avvio via SSH, distribuzione, entità di aggiornamento, riparazioni | ✅ 0.2.0 |
| 4 | Integrazione: flusso delle opzioni (un modulo per collettore, editor dei job, YAML) | ✅ 0.3.0 |
| 5 | Scheda servita dall'integrazione | ✅ 0.3.0 |
| 6 | GPU (NVIDIA, AMD), alimentazione del Raspberry Pi, orologio, filesystem in sola lettura, inode, errori del log del kernel, servizi systemd, RAID / ZFS, aggiornamenti dei pacchetti, coerenza dei backup | ✅ 0.4.0 |

## Integrazione

### Installazione

HACS → **Integrations** → cercare *Host Agent* (finché non è nell'elenco predefinito: ⋮ → *Custom
repositories* → `https://github.com/Elwinmage/ha-host-agent`, tipo *Integration*), installare,
riavviare Home Assistant, poi **Impostazioni → Dispositivi e servizi → Aggiungi integrazione → Host Agent**.
MQTT deve essere configurato.

HACS installa l'archivio della release `host_agent.zip`, che contiene già l'agente
(`custom_components/host_agent/agent/host-agent.pyz`): nulla da compilare.

### Aggiungere un host

1. **Accesso SSH**: host, porta, un account autorizzato a usare `sudo` (o root), con una password
   o una chiave privata OpenSSH non cifrata. Queste credenziali sono usate una sola volta e mai memorizzate.
2. **Identità dell'host**: viene mostrata l'impronta della chiave host SSH; una volta confermata è fissata e
   ogni modifica successiva viene rifiutata (segnalazione di riparazione + riautenticazione).
3. **Impostazioni dell'agente**: nome del dispositivo, broker MQTT *visto dall'host*, account MQTT
   (preferibilmente dedicato), lingua, aggiornamenti automatici.
4. Installazione (≈ 1 min): l'integrazione prepara l'host, installa l'agente e attende
   che si annunci via MQTT.

Un'installazione manuale esistente viene ripresa: le sue impostazioni `language` e `collectors` sono
importate, la sezione MQTT viene riscritta.

### Che cosa viene creato sull'host

| Elemento | Scopo |
|---|---|
| account di sistema `host-agent` | esegue l'agente (nessuna shell, nessuna home) |
| account `host-agent-admin` | usato da Home Assistant; solo chiave (password bloccata), chiave limitata con `restrict` |
| `/usr/local/lib/host-agent/host-agent-admin` | l'**unico** comando che `host-agent-admin` può eseguire con sudo; convalida ogni argomento, controlla lo sha256 dell'archivio, la versione e la configurazione prima dell'uso, rifiuta i link |
| `/etc/sudoers.d/host-agent-admin` | la regola qui sopra |
| `/etc/systemd/system/host-agent.service` | unità rinforzata (capability, `ProtectSystem=strict`) |
| `/opt/host-agent/versions/*`, `current` | versioni installate (3 conservate), quella attiva |
| `/etc/host-agent/config.yaml`, `mqtt.secret` | generati da Home Assistant, `root:host-agent 0640` |

Home Assistant conserva la chiave host e la propria chiave ed25519; un Home Assistant compromesso può
installare/riavviare/rimuovere l'agente sull'host ma non ha shell né accesso in scrittura ai backup.

### Aggiornamenti dell'agente

La versione dell'agente è inclusa nell'integrazione: aggiornando l'integrazione compare un'entità
di aggiornamento **Agent** sul dispositivo di ogni host (oppure viene installata automaticamente quando
l'opzione è attiva). Un aggiornamento:

1. carica l'archivio e la configurazione sull'account limitato;
2. il programma di supporto controlla sha256, versione e configurazione, commuta `current`, riavvia e
   verifica che il servizio resti attivo — altrimenti ripristina la versione e la configurazione precedenti;
3. Home Assistant attende poi che la nuova versione si annunci via MQTT (2 min) e torna indietro
   se non lo fa.

### Opzioni

**Impostazioni → Dispositivi e servizi → Host Agent → Configura** apre un menu:

| Menu | Impostazioni |
|---|---|
| General | lingua, aggiornamenti automatici dell'agente, *pulsante di riavvio* (facoltativo), *Wake-on-LAN* quando è offline, con un *pulsante di sospensione* (facoltativo, indirizzo di broadcast opzionale; non proposto per Raspberry Pi), *pulsante di aggiornamento dei pacchetti* (facoltativo, host apt) |
| Disks | intervallo di lettura SMART, soglie di temperatura, pianificazione degli autotest (breve / lungo / fascia oraria / avanzamento), dischi ignorati |
| Filesystems | punti di mount che devono essere montati, punti di mount da sorvegliare, soglie di spazio usato |
| dirvish backups | bank (predefinito: `master.conf`), vault ignorati, età massima, lunghezza della cronologia, gestione del codice 24 di rsync |
| Phones | telefoni salvati da [phone-backup](https://github.com/Elwinmage/phone-backup) su questo host: termine di avviso e critico senza backup completo (predefinito: 3 e 7 giorni), dati non più ricevuti, telefoni ignorati |
| Jobs | aggiungere / modificare / eliminare job: il file più recente che corrisponde a un modello (+ regex di successo opzionale), oppure un rapporto inviato con `host-agent report` |
| System | soglie di temperatura CPU e di memoria, alimentazione del Raspberry Pi, sincronizzazione dell'orologio |
| RAID and ZFS | soglie di capacità dei pool, età massima dello scrub |
| Graphics cards | soglie di temperatura e di memoria video, avvisi di rallentamento |
| systemd services | servizi che devono essere in esecuzione, unità fallite da ignorare |
| Package updates | intervallo di controllo, aggiornamenti di sicurezza come avviso |
| Kernel log | finestra, modelli aggiuntivi, messaggi da ignorare |
| Kernel rules | rimuovere le regole per categoria create dalla scheda (ignora / soglia) |
| Advanced | l'intera sezione `collectors` in YAML (sintassi di [`config.example.yaml`](../../agent/packaging/config.example.yaml)) |

Ogni modifica viene inviata all'host e convalidata dall'agente stesso prima di essere salvata; una
configurazione rifiutata non viene mai applicata e il modulo mostra il messaggio dell'agente.

## Scheda

Servita dall'integrazione e caricata automaticamente: aggiungere una scheda, scegliere **Host Agent** e
l'host. YAML:

```yaml
type: custom:host-agent-card
device_id: 0123abcd...      # il dispositivo dell'host (editor visuale)
# node_id: bkup             # al posto di device_id, per un agente installato a mano
title: Serveur de sauvegarde  # predefinito: nome del dispositivo
days: 14                    # lunghezza della cronologia dei backup
show: [issues, system, disks, filesystems, storage, gpus, vaults, phones, jobs]   # predefinito: tutto
default_state: expanded     # expanded | collapsed al caricamento (la freccia commuta, non viene memorizzato)
auto_expand_critical: false # aprire automaticamente quando compare un problema critico
show_restart: true          # pulsante di riavvio (richiede l'opzione di riavvio dell'integrazione)
show_suspend: true          # pulsante di sospensione (creato con il Wake-on-LAN)
show_poweroff: true         # pulsante di spegnimento (se scelto nelle opzioni dell'host)
```

- vista compressa: intestazione colorata (verde / arancione / rosso) e soltanto gli allarmi;
- pulsante di riavvio (conferma): esegue `host-agent-admin reboot`; l'allarme di offline è silenziato
  durante un riavvio previsto (`planned` nei dati dell'evento del blueprint). Gli host installati prima di
  questa versione vanno riautenticati una volta per ricevere il programma di supporto aggiornato;
- host apt: un pulsante aggiorna gli elenchi dei pacchetti (`apt-get update`, sempre creato) e, con
  l'opzione `allow_upgrade`, un pulsante di aggiornamento (amministratori, dopo una conferma) esegue `apt-get update` e poi
  `apt-get upgrade` in background sull'host. Non presidiato e prudente: i file di configurazione
  già modificati vengono conservati (`--force-confold`, la versione del pacchetto resta come `.dpkg-dist`), non viene
  posta alcuna domanda e nessun pacchetto viene mai rimosso (`upgrade`, non `dist-upgrade`; i pacchetti trattenuti
  restano in sospeso). Viene rifiutato mentre è in corso un backup dirvish e mentre è in corso un altro aggiornamento.
  L'avanzamento e la fine del log sono negli attributi del pulsante e nella scheda; l'evento
  `host_agent_upgrade` (`node_id`, `device_name`, `result` ok/failed, `exit_code`) viene emesso al
  termine. Un aggiornamento del kernel o di una libreria può lasciare « reboot required »: il riavvio resta un'azione separata.
  Gli host installati prima di questa versione vanno riautenticati una volta per ricevere il programma di supporto aggiornato;
- pulsante Wake-on-LAN quando l'host è offline: magic packet inviato soltanto da questo Home Assistant
  (stessa LAN; non può attraversare una VPN);
- pulsante di sospensione (conferma) sugli stessi host: esegue `host-agent-admin suspend`
  (`systemctl suspend`), rifiutato durante un backup dirvish o un aggiornamento dei pacchetti.
  L'avviso di host offline resta silenziato per tutto il tempo in cui l'host dorme, e il pulsante
  Wake-on-LAN lo risveglia. Gli host installati prima di questa versione devono essere
  riautenticati una volta per ricevere l'helper aggiornato;
- modalità di spegnimento (opzioni Generale, host con Wake-on-LAN): nessuna, sospensione,
  spegnimento o entrambe; ogni modalità scelta crea il proprio pulsante. Il pulsante di spegnimento
  (conferma) esegue `host-agent-admin poweroff` (`systemctl poweroff`), con gli stessi rifiuti, lo
  stesso avviso offline silenziato e la stessa sveglia di riserva della sospensione. La riaccensione
  richiede il Wake-on-LAN da S5 nel firmware;
- dischi: icona dell'autotest che porta ai pulsanti di test breve / lungo (il test lungo chiede
  conferma);
- avvisi del kernel (utenti amministratori): ignorare una categoria o impostare una soglia per host a partire dal
  problema; le regole sono elencate nella scheda e nelle opzioni, e possono essere rimosse in qualsiasi momento
  (servizio `host_agent.set_kernel_rule`).

- intestazione: stato complessivo, versione dell'agente, ultimo aggiornamento, aggiornamento dell'agente in sospeso, pulsante di aggiornamento;
- problemi in corso con il loro messaggio;
- indicatori di sistema (temperatura CPU, carico, memoria, tempo di attività, riavvio in sospeso, alimentazione, orologio,
  aggiornamenti, servizi, log del kernel);
- dischi (modello, dimensione, ore di funzionamento, ultimo autotest, temperatura e una
  barra di avanzamento durante un autotest);
- filesystem con barra di occupazione e soglie (sola lettura segnalata);
- array RAID e pool ZFS (stato, capacità, ultimo scrub);
- schede grafiche (temperatura, potenza, ventola, barre di carico e di memoria video);
- vault dirvish con ultimo successo, dimensione e numero di file, e una cronologia per giorno (successo / avviso / errore /
  in corso);
- telefoni con ultimo backup completo, dimensione, file ancora da inviare e la stessa cronologia;
- job con ultimo successo.

Ogni riga apre l'entità corrispondente. I colori seguono il tema (`--success-color`,
`--warning-color`, `--error-color`). Sviluppo: `cd card && npm ci && npm run build`
scrive `custom_components/host_agent/frontend/host-agent-card.js` (ignorato da git, compilato dal
workflow di release).

### Rimozione

Eliminare la voce dell'integrazione arresta e rimuove l'agente, la sua configurazione e l'accesso di Home
Assistant (regola sudoers e chiave), ed elimina il dispositivo MQTT. I due account vengono
lasciati al loro posto (`userdel host-agent host-agent-admin` per rimuoverli).

## Sviluppo

```bash
pip install pre-commit && pre-commit install   # ruff, shellcheck, tsc, controlli JSON/YAML...
scripts/bundle_agent.sh                        # incorpora l'agente nell'integrazione
(cd card && npm ci && npm run build)           # compila la scheda servita dall'integrazione
pytest agent/tests tests/integration           # + sudo pytest tests/remote (programma di supporto, richiede root)
```

CI: `pre-commit`, `Validate with hassfest`, `Validate with HACS`, `Agent`, `Integration`.

## Pubblicare una versione

**Actions → Release → Run workflow**, inserire la versione (`0.2.1`, oppure `0.3.0b1` con
*pre-release* selezionato). Il workflow:

1. esegue i test dell'agente, dell'integrazione e del programma di supporto;
2. imposta la versione in `agent/src/host_agent/__init__.py` e `manifest.json`, fa il commit,
   crea il tag `vX.Y.Z` e fa il push;
3. compila l'archivio dell'agente con Python 3.11 e lo incorpora nell'integrazione;
4. pubblica la release GitHub con `host_agent.zip` (HACS), `host-agent.pyz` e il suo sha256
   (installazioni manuali), con note di rilascio generate.

L'agente e l'integrazione condividono sempre la stessa versione: l'integrazione installa
esattamente l'agente che contiene. In una copia di sviluppo, `scripts/bundle_agent.sh` incorpora un
archivio compilato in locale (ignorato da git).

`Validate` esegue i controlli HACS e hassfest necessari per l'elenco predefinito di HACS (che richiede
anche l'icona in [home-assistant/brands](https://github.com/home-assistant/brands)).

## Blueprint di allarme

[![Import blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FElwinmage%2Fha-host-agent%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fhost_agent%2Fhost_agent_alert.yaml)

`blueprints/automation/host_agent/host_agent_alert.yaml`

- nessuna entità da scegliere: per impostazione predefinita sorveglia il sensore **Problem** di ogni host, compresi
  gli host aggiunti in seguito (un allarme per host, che elenca tutti i suoi problemi); selezionare dei sensori
  di problema (host, dischi, filesystem, vault…) per restringerlo;
- allarme dopo un ritardo di conferma quando un sensore di problema si attiva, filtrato per gravità;
- nuovo allarme quando compare un altro problema mentre uno è attivo;
- allarmi di «ritorno alla normalità» e di «agente offline / di nuovo online» (basati sul LWT);
- notifica persistente facoltativa, tenuta aggiornata e chiusa alla risoluzione;
- le proprie azioni (app mobile, Telegram, e-mail…) con le variabili `title`, `message`,
  `severity`, `event`, `host`, `issues`;
- nessuna raffica di allarmi quando Home Assistant si riavvia.

L'integrazione emette un evento `host_agent_problem` a ogni cambiamento di un sensore di problema,
utilizzabile anche nelle proprie automazioni:

| Campo | Contenuto |
|---|---|
| `transition` | `problem` (off → on), `new_issue` (i problemi cambiano mentre è on), `resolved` (on → off), `offline` (→ non disponibile), `online` (non disponibile → noto) |
| `entity_id`, `name` | sensore di problema |
| `host`, `node_id` | host |
| `host_sensor` | `true` per il sensore Problem dell'host stesso, `false` per un disco, un filesystem, un vault… |
| `kind` | `host`, `disk`, `filesystem`, `vault`, `phone`, `job`, `system`, `gpu`… |
| `state`, `previous_state`, `issues`, `previous_issues` | valori nuovi e precedenti |
| `elapsed` | secondi trascorsi nello stato precedente (per `new_issue`: dall'inizio del problema) |
| `since` | inizio del nuovo stato (ISO 8601) |

Esempio di azione:

```yaml
- action: notify.mobile_app_pixel
  data:
    title: "{{ title }}"
    message: "{{ message }}"
    data:
      priority: "{{ 'high' if severity == 'critical' else 'normal' }}"
```

Vedere [agent/README.md](../../agent/README.md) per l'installazione, le entità e il contratto MQTT.
