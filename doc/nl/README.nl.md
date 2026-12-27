<p align="center">
  <img src="../../custom_components/host_agent/brand/logo.png" alt="Host Agent" width="420">
</p>

# ha-host-agent
> <a href="https://elwinmage.github.io/elwintech/nl/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> Onderdeel van [**ElwinTech**](https://elwinmage.github.io/elwintech/nl/) — het hele huis in Home Assistant, met zijn geanimeerde 3D-weergave: gebouw, water, aquarium, onderhoud en infrastructuur.

[![GH-release](https://img.shields.io/github/v/release/Elwinmage/ha-host-agent.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent/releases)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/ha-host-agent.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent/commits/main)
[![integration](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/integration.yml?branch=main&style=flat-square&label=integration)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/integration.yml)
[![agent](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/agent.yml?branch=main&style=flat-square&label=agent)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/agent.yml)
[![hassfest](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/hassfest.yml?branch=main&style=flat-square&label=hassfest)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/hassfest.yml)
[![HACS](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/hacs.yml?branch=main&style=flat-square&label=HACS)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/hacs.yml)
[![Marketplace Badge](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

**Beschikbare talen:**
[<img src="https://flagcdn.com/48x36/fr.png" width="24" height="18" alt="Français" />](../fr/README.fr.md)
[<img src="https://flagcdn.com/48x36/gb.png" width="24" height="18" alt="English" />](../../README.md)
[<img src="https://flagcdn.com/48x36/es.png" width="24" height="18" alt="Español" />](../es/README.es.md)
[<img src="https://flagcdn.com/48x36/de.png" width="24" height="18" alt="Deutsch" />](../de/README.de.md)
[<img src="https://flagcdn.com/48x36/pl.png" width="24" height="18" alt="Polski" />](../pl/README.pl.md)
[<img src="https://flagcdn.com/48x36/pt.png" width="24" height="18" alt="Português" />](../pt/README.pt.md)
[<img src="https://flagcdn.com/48x36/it.png" width="24" height="18" alt="Italiano" />](../it/README.it.md)
[<img src="https://flagcdn.com/48x36/nl.png" width="24" height="18" alt="Nederlands" />](README.nl.md)

Bewaking van Linux-hosts (eerst back-upservers) in Home Assistant:

> De interface van de integratie, de kaart en de agent bestaat in het Engels en het Frans.
> De namen van menu's en entiteiten staan hier in het Engels, zoals ze verschijnen.

- **agent** (`agent/`): Python-agent op elke host, die via MQTT de SMART-gezondheid
  van de schijven, het gebruik van de bestandssystemen, de dirvish-back-ups, de versheid van
  jobs (rsync, scripts...) en de gezondheid van het systeem publiceert;
- **blueprint** (`blueprints/`): waarschuwingsautomatisering voor elk probleem dat de agents melden;
- **integratie** (`custom_components/host_agent/`): voegt een host toe op basis van zijn IP en
  SSH-inloggegevens, installeert, configureert en werkt de agent bij (met automatische rollback);
- **kaart** (`card/`): eigen Lovelace-kaart, geserveerd door de integratie (niets te
  declareren in de bronnen van het dashboard).

<p align="center">
  <img src="../images/card.png" alt="De Host Agent-kaart: een back-upserver met zijn schijven, bestandssystemen, back-ups en jobs, demonstratiegegevens" width="548">
</p>

## Stand van zaken

| Stap | Inhoud | Stand |
|---|---|---|
| 1 | Agent: SMART (+ geplande zelftests), bestandssystemen, apparaatdetectie, LWT, verversen, opruimen van het oude; waarschuwingsblueprint | ✅ 0.1.2 |
| 2 | Agent: dirvish-vaults, jobs (bestanden of gepushte rapporten), systeem, push-hooks | ✅ 0.3.0 |
| 3 | Integratie: configuratiestroom, SSH-bootstrap, uitrol, update-entiteit, reparaties | ✅ 0.2.0 |
| 4 | Integratie: optiestroom (één formulier per collector, job-editor, YAML) | ✅ 0.3.0 |
| 5 | Kaart geserveerd door de integratie | ✅ 0.3.0 |
| 6 | GPU (NVIDIA, AMD), voeding van de Raspberry Pi, klok, alleen-lezen bestandssystemen, inodes, fouten in het kernellog, systemd-services, RAID / ZFS, pakketupdates, consistentie van de back-ups | ✅ 0.4.0 |

## Integratie

### Installatie

HACS → **Integrations** → zoek *Host Agent* (zolang ze niet in de standaardlijst staat: ⋮ → *Custom
repositories* → `https://github.com/Elwinmage/ha-host-agent`, type *Integration*), installeer,
herstart Home Assistant, en daarna **Instellingen → Apparaten en diensten → Integratie toevoegen → Host Agent**.
MQTT moet ingesteld zijn.

HACS installeert het release-archief `host_agent.zip`, dat de agent al bevat
(`custom_components/host_agent/agent/host-agent.pyz`): er valt niets te bouwen.

### Een host toevoegen

1. **SSH-toegang**: host, poort, een account dat `sudo` mag gebruiken (of root), met een wachtwoord
   of een niet-versleutelde OpenSSH-privésleutel. Deze inloggegevens worden één keer gebruikt en nooit opgeslagen.
2. **Identiteit van de host**: de vingerafdruk van de SSH-hostsleutel wordt getoond; na bevestiging ligt ze vast en
   wordt elke latere wijziging geweigerd (reparatiemelding + opnieuw authenticeren).
3. **Instellingen van de agent**: apparaatnaam, MQTT-broker *zoals gezien vanaf de host*, MQTT-account
   (bij voorkeur een eigen account), taal, automatische updates.
4. Installatie (≈ 1 min): de integratie bereidt de host voor, installeert de agent en wacht
   tot hij zich via MQTT meldt.

Een bestaande handmatige installatie wordt overgenomen: de instellingen `language` en `collectors` worden
geïmporteerd, de MQTT-sectie wordt herschreven.

### Wat er op de host wordt aangemaakt

| Onderdeel | Doel |
|---|---|
| systeemaccount `host-agent` | voert de agent uit (geen shell, geen home) |
| account `host-agent-admin` | gebruikt door Home Assistant; alleen sleutel (wachtwoord vergrendeld), sleutel beperkt met `restrict` |
| `/usr/local/lib/host-agent/host-agent-admin` | het **enige** commando dat `host-agent-admin` met sudo mag uitvoeren; valideert elk argument, controleert de sha256 van het archief, de versie en de configuratie vóór gebruik, weigert links |
| `/etc/sudoers.d/host-agent-admin` | de regel hierboven |
| `/etc/systemd/system/host-agent.service` | geharde unit (capabilities, `ProtectSystem=strict`) |
| `/opt/host-agent/versions/*`, `current` | geïnstalleerde versies (3 bewaard), de actieve |
| `/etc/host-agent/config.yaml`, `mqtt.secret` | gegenereerd door Home Assistant, `root:host-agent 0640` |

Home Assistant bewaart de hostsleutel en zijn eigen ed25519-sleutel; een gecompromitteerde Home Assistant kan
de agent op de host installeren/herstarten/verwijderen, maar heeft geen shell en geen schrijftoegang tot de back-ups.

### Updates van de agent

De versie van de agent zit in de integratie: door de integratie bij te werken verschijnt er een
update-entiteit **Agent** op het apparaat van elke host (of wordt hij automatisch geïnstalleerd als de
optie aan staat). Een update:

1. uploadt het archief en de configuratie naar het beperkte account;
2. het hulpprogramma controleert sha256, versie en configuratie, schakelt `current` om, herstart en
   controleert of de service blijft draaien — anders zet het de vorige versie en configuratie terug;
3. Home Assistant wacht daarna tot de nieuwe versie zich via MQTT meldt (2 min) en draait de update terug
   als dat niet gebeurt.

### Opties

**Instellingen → Apparaten en diensten → Host Agent → Configureren** opent een menu:

| Menu | Instellingen |
|---|---|
| General | taal, automatische updates van de agent, *herstartknop* (optioneel), *Wake-on-LAN* wanneer de host offline is, met een *slaapstandknop* (optioneel, optioneel broadcastadres; niet aangeboden voor Raspberry Pi), *knop voor pakketupgrades* (optioneel, apt-hosts) |
| Disks | SMART-leesinterval, temperatuurdrempels, planning van de zelftests (kort / lang / tijdvenster / voortgang), genegeerde schijven |
| Filesystems | koppelpunten die gekoppeld moeten zijn, te bewaken koppelpunten, drempels voor gebruikte ruimte |
| dirvish backups | banks (standaard: `master.conf`), genegeerde vaults, maximale leeftijd, lengte van de tijdlijn, afhandeling van rsync-code 24 |
| Phones | telefoons die [phone-backup](https://github.com/Elwinmage/phone-backup) op deze host opslaat: termijn voor waarschuwing en kritiek zonder volledige back-up (standaard: 3 en 7 dagen), gegevens die niet meer binnenkomen, genegeerde telefoons |
| Jobs | jobs toevoegen / bewerken / verwijderen: nieuwste bestand dat op een patroon past (+ optionele succes-regex), of een rapport gepusht met `host-agent report` |
| System | drempels voor CPU-temperatuur en geheugen, voeding van de Raspberry Pi, kloksynchronisatie |
| RAID and ZFS | drempels voor de capaciteit van de pools, maximale leeftijd van de scrub |
| Graphics cards | drempels voor temperatuur en videogeheugen, waarschuwingen bij vertraging |
| systemd services | services die moeten draaien, mislukte units om te negeren |
| Package updates | controle-interval, beveiligingsupdates als waarschuwing |
| Kernel log | venster, extra patronen, te negeren meldingen |
| Kernel rules | de regels per categorie verwijderen die vanuit de kaart zijn aangemaakt (negeren / drempel) |
| Advanced | de hele sectie `collectors` in YAML (syntaxis van [`config.example.yaml`](../../agent/packaging/config.example.yaml)) |

Elke wijziging wordt naar de host gestuurd en door de agent zelf gevalideerd voordat ze wordt opgeslagen; een
geweigerde configuratie wordt nooit toegepast en het formulier toont de melding van de agent.

## Kaart

Geserveerd door de integratie en automatisch geladen: voeg een kaart toe, kies **Host Agent** en
de host. YAML:

```yaml
type: custom:host-agent-card
device_id: 0123abcd...      # het apparaat van de host (visuele editor)
# node_id: bkup             # in plaats van device_id, voor een met de hand geïnstalleerde agent
title: Serveur de sauvegarde  # standaard: apparaatnaam
days: 14                    # lengte van de back-uptijdlijn
show: [issues, system, disks, filesystems, storage, gpus, vaults, phones, jobs]   # standaard: alles
default_state: expanded     # expanded | collapsed bij het laden (de pijl schakelt om, wordt niet onthouden)
auto_expand_critical: false # automatisch uitklappen wanneer er een kritiek probleem opduikt
show_restart: true          # herstartknop (vereist de herstartoptie van de integratie)
show_suspend: true          # slaapstandknop (wordt met Wake-on-LAN aangemaakt)
show_poweroff: true         # uitschakelknop (als gekozen in de hostopties)
```

- ingeklapte weergave: gekleurde kop (groen / oranje / rood) en alleen de alarmen;
- herstartknop (bevestiging): voert `host-agent-admin reboot` uit; de offline-waarschuwing wordt gedempt
  tijdens een geplande herstart (`planned` in de gebeurtenisgegevens van de blueprint). Hosts die vóór
  deze versie zijn geïnstalleerd, moeten één keer opnieuw worden geauthenticeerd om het bijgewerkte hulpprogramma te krijgen;
- apt-hosts: een knop ververst de pakketlijsten (`apt-get update`, altijd aangemaakt) en, met de
  optie `allow_upgrade`, voert een upgradeknop (beheerders, na een bevestiging) `apt-get update` en daarna
  `apt-get upgrade` op de achtergrond uit op de host. Onbewaakt en behoudend: al gewijzigde
  configuratiebestanden blijven behouden (`--force-confold`, de pakketversie blijft achter als `.dpkg-dist`), er wordt
  geen vraag gesteld, en er wordt nooit een pakket verwijderd (`upgrade`, niet `dist-upgrade`; tegengehouden
  pakketten blijven in afwachting). Het wordt geweigerd terwijl er een dirvish-back-up loopt en terwijl er een andere upgrade loopt.
  De voortgang en het einde van het log staan in de attributen van de knop en in de kaart; de gebeurtenis
  `host_agent_upgrade` (`node_id`, `device_name`, `result` ok/failed, `exit_code`) wordt aan het einde
  verstuurd. Een upgrade van de kernel of van een bibliotheek kan « reboot required » achterlaten: de herstart blijft een aparte actie.
  Hosts die vóór deze versie zijn geïnstalleerd, moeten één keer opnieuw worden geauthenticeerd om het bijgewerkte hulpprogramma te krijgen;
- Wake-on-LAN-knop wanneer de host offline is: magic packet dat alleen vanaf deze Home Assistant wordt verstuurd
  (zelfde LAN; het kan niet door een VPN);
- slaapstandknop (bevestiging) op dezelfde hosts: voert `host-agent-admin suspend` uit
  (`systemctl suspend`), geweigerd tijdens een dirvish-back-up of een pakketupgrade. De
  offlinemelding blijft onderdrukt zolang de host slaapt, en de Wake-on-LAN-knop wekt hem.
  Hosts die voor deze versie zijn geïnstalleerd, moeten eenmaal opnieuw worden geauthenticeerd
  om de bijgewerkte helper te krijgen;
- uitschakelmodi (opties Algemeen, Wake-on-LAN-hosts): geen, slaapstand, uitschakelen of beide;
  elke gekozen modus maakt een eigen knop aan. De uitschakelknop (bevestiging) voert
  `host-agent-admin poweroff` uit (`systemctl poweroff`), met dezelfde weigeringen, dezelfde
  gedempte offline-melding en hetzelfde reservewekalarm als de slaapstand. Weer aanzetten vereist
  Wake-on-LAN vanuit S5 in de firmware;
- schijven: zelftestpictogram dat naar de knoppen voor de korte / lange test leidt (de lange test vraagt om
  bevestiging);
- kernelwaarschuwingen (beheerders): een categorie negeren of per host een drempel instellen vanuit het
  probleem; de regels staan in de kaart en in de opties, en kunnen op elk moment worden verwijderd
  (service `host_agent.set_kernel_rule`).

- kop: algemene status, versie van de agent, laatste update, wachtende agentupdate, verversknop;
- huidige problemen met hun melding;
- systeemchips (CPU-temperatuur, belasting, geheugen, uptime, wachtende herstart, voeding, klok,
  updates, services, kernellog);
- schijven (model, grootte, bedrijfsuren, laatste zelftest, temperatuur en een
  voortgangsbalk tijdens een zelftest);
- bestandssystemen met gebruiksbalk en drempels (alleen-lezen wordt gemarkeerd);
- RAID-arrays en ZFS-pools (toestand, capaciteit, laatste scrub);
- grafische kaarten (temperatuur, vermogen, ventilator, balken voor belasting en videogeheugen);
- dirvish-vaults met laatste succes, grootte en aantal bestanden, en een tijdlijn per dag (succes / waarschuwing / mislukt /
  bezig);
- telefoons met laatste volledige back-up, grootte, nog te verzenden bestanden en dezelfde tijdlijn;
- jobs met laatste succes.

Elke rij opent de bijbehorende entiteit. De kleuren volgen het thema (`--success-color`,
`--warning-color`, `--error-color`). Ontwikkeling: `cd card && npm ci && npm run build`
schrijft `custom_components/host_agent/frontend/host-agent-card.js` (door git genegeerd, gebouwd door
de release-workflow).

### Verwijderen

Het integratie-item verwijderen stopt en verwijdert de agent, zijn configuratie en de toegang van Home
Assistant (sudoers-regel en sleutel), en verwijdert het MQTT-apparaat. De twee accounts blijven
staan (`userdel host-agent host-agent-admin` om ze te verwijderen).

## Ontwikkeling

```bash
pip install pre-commit && pre-commit install   # ruff, shellcheck, tsc, JSON/YAML-controles...
scripts/bundle_agent.sh                        # bouwt de agent in de integratie in
(cd card && npm ci && npm run build)           # bouwt de kaart die de integratie serveert
pytest agent/tests tests/integration           # + sudo pytest tests/remote (hulpprogramma, vereist root)
```

CI: `pre-commit`, `Validate with hassfest`, `Validate with HACS`, `Agent`, `Integration`.

## Een release maken

**Actions → Release → Run workflow**, vul de versie in (`0.2.1`, of `0.3.0b1` met
*pre-release* aangevinkt). De workflow:

1. voert de tests van de agent, de integratie en het hulpprogramma uit;
2. zet de versie in `agent/src/host_agent/__init__.py` en `manifest.json`, commit,
   zet de tag `vX.Y.Z` en pusht;
3. bouwt het archief van de agent met Python 3.11 en bouwt het in de integratie in;
4. publiceert de GitHub-release met `host_agent.zip` (HACS), `host-agent.pyz` en de sha256 ervan
   (handmatige installaties), met gegenereerde release-notes.

De agent en de integratie hebben altijd dezelfde versie: de integratie installeert
precies de agent die ze meebrengt. In een ontwikkelkopie bouwt `scripts/bundle_agent.sh` een
lokaal gebouwd archief in (door git genegeerd).

`Validate` voert de HACS- en hassfest-controles uit die nodig zijn voor de standaardlijst van HACS (die ook
het pictogram in [home-assistant/brands](https://github.com/home-assistant/brands) vereist).

## Waarschuwingsblueprint

[![Import blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FElwinmage%2Fha-host-agent%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fhost_agent%2Fhost_agent_alert.yaml)

`blueprints/automation/host_agent/host_agent_alert.yaml`

- geen entiteit te kiezen: standaard bewaakt hij de sensor **Problem** van elke host, ook van hosts
  die later worden toegevoegd (één waarschuwing per host, met al zijn problemen); selecteer probleemsensoren
  (hosts, schijven, bestandssystemen, vaults…) om hem te beperken;
- waarschuwing na een bevestigingsvertraging wanneer een probleemsensor aan gaat, gefilterd op ernst;
- nieuwe waarschuwing wanneer er een ander probleem opduikt terwijl er een actief is;
- waarschuwingen "weer normaal" en "agent offline / weer online" (op basis van de LWT);
- optionele blijvende melding, die actueel wordt gehouden en gesloten wordt bij oplossing;
- je eigen acties (mobiele app, Telegram, e-mail…) met de variabelen `title`, `message`,
  `severity`, `event`, `host`, `issues`;
- geen stortvloed aan waarschuwingen wanneer Home Assistant herstart.

De integratie verstuurt een gebeurtenis `host_agent_problem` bij elke wijziging van een probleemsensor,
ook bruikbaar in je eigen automatiseringen:

| Veld | Inhoud |
|---|---|
| `transition` | `problem` (off → on), `new_issue` (problemen gewijzigd terwijl on), `resolved` (on → off), `offline` (→ niet beschikbaar), `online` (niet beschikbaar → bekend) |
| `entity_id`, `name` | probleemsensor |
| `host`, `node_id` | host |
| `host_sensor` | `true` voor de sensor Problem van de host zelf, `false` voor een schijf, een bestandssysteem, een vault… |
| `kind` | `host`, `disk`, `filesystem`, `vault`, `phone`, `job`, `system`, `gpu`… |
| `state`, `previous_state`, `issues`, `previous_issues` | nieuwe en vorige waarden |
| `elapsed` | seconden in de vorige toestand (bij `new_issue`: sinds het begin van het probleem) |
| `since` | begin van de nieuwe toestand (ISO 8601) |

Voorbeeldactie:

```yaml
- action: notify.mobile_app_pixel
  data:
    title: "{{ title }}"
    message: "{{ message }}"
    data:
      priority: "{{ 'high' if severity == 'critical' else 'normal' }}"
```

Zie [agent/README.md](../../agent/README.md) voor de installatie, de entiteiten en het MQTT-contract.
