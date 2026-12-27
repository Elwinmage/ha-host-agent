<p align="center">
  <img src="../../custom_components/host_agent/brand/logo.png" alt="Host Agent" width="420">
</p>

# ha-host-agent
> <a href="https://elwinmage.github.io/elwintech/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> Fait partie d'[**ElwinTech**](https://elwinmage.github.io/elwintech/) — toute la maison dans Home Assistant, avec sa vue 3D animée : bâtiment, eau, aquarium, entretien et infrastructure.

[![GH-release](https://img.shields.io/github/v/release/Elwinmage/ha-host-agent.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent/releases)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/ha-host-agent.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent/commits/main)
[![integration](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/integration.yml?branch=main&style=flat-square&label=integration)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/integration.yml)
[![agent](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/agent.yml?branch=main&style=flat-square&label=agent)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/agent.yml)
[![hassfest](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/hassfest.yml?branch=main&style=flat-square&label=hassfest)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/hassfest.yml)
[![HACS](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/hacs.yml?branch=main&style=flat-square&label=HACS)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/hacs.yml)
[![Marketplace Badge](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

**Langues disponibles :**
[<img src="https://flagcdn.com/48x36/fr.png" width="24" height="18" alt="Français" />](README.fr.md)
[<img src="https://flagcdn.com/48x36/gb.png" width="24" height="18" alt="English" />](../../README.md)
[<img src="https://flagcdn.com/48x36/es.png" width="24" height="18" alt="Español" />](../es/README.es.md)
[<img src="https://flagcdn.com/48x36/de.png" width="24" height="18" alt="Deutsch" />](../de/README.de.md)
[<img src="https://flagcdn.com/48x36/pl.png" width="24" height="18" alt="Polski" />](../pl/README.pl.md)
[<img src="https://flagcdn.com/48x36/pt.png" width="24" height="18" alt="Português" />](../pt/README.pt.md)
[<img src="https://flagcdn.com/48x36/it.png" width="24" height="18" alt="Italiano" />](../it/README.it.md)
[<img src="https://flagcdn.com/48x36/nl.png" width="24" height="18" alt="Nederlands" />](../nl/README.nl.md)

Surveillance d'hôtes Linux (les serveurs de sauvegarde d'abord) dans Home Assistant :

- **agent** (`agent/`) : agent Python sur chaque hôte, qui publie par MQTT la santé SMART
  des disques, l'occupation des systèmes de fichiers, les sauvegardes dirvish, la fraîcheur
  des tâches (rsync, scripts...) et la santé du système ;
- **blueprint** (`blueprints/`) : automatisation d'alerte pour tout problème signalé par les agents ;
- **intégration** (`custom_components/host_agent/`) : ajoute un hôte à partir de son IP et
  d'identifiants SSH, installe, configure et met à jour l'agent (avec retour arrière automatique) ;
- **carte** (`card/`) : carte Lovelace dédiée, servie par l'intégration (rien à
  déclarer dans les ressources du tableau de bord).

<p align="center">
  <img src="../images/card_fr.png" alt="La carte Host Agent : un serveur de sauvegarde avec ses disques, ses systèmes de fichiers, ses sauvegardes et ses tâches, données de démonstration" width="548">
</p>

## État d'avancement

| Étape | Contenu | État |
|---|---|---|
| 1 | Agent : SMART (+ auto-tests planifiés), systèmes de fichiers, découverte des appareils, LWT, rafraîchissement, nettoyage de l'ancien ; blueprint d'alerte | ✅ 0.1.2 |
| 2 | Agent : coffres dirvish, tâches (fichiers ou rapports poussés), système, hooks de push | ✅ 0.3.0 |
| 3 | Intégration : flux de configuration, amorçage SSH, déploiement, entité de mise à jour, réparations | ✅ 0.2.0 |
| 4 | Intégration : flux d'options (un formulaire par collecteur, éditeur de tâches, YAML) | ✅ 0.3.0 |
| 5 | Carte servie par l'intégration | ✅ 0.3.0 |
| 6 | GPU (NVIDIA, AMD), alimentation du Raspberry Pi, horloge, systèmes de fichiers en lecture seule, inodes, erreurs du journal du noyau, services systemd, RAID / ZFS, mises à jour des paquets, cohérence des sauvegardes | ✅ 0.4.0 |

## Intégration

### Installation

HACS → **Intégrations** → chercher *Host Agent* (tant qu'elle n'est pas dans la liste par défaut : ⋮ → *Dépôts
personnalisés* → `https://github.com/Elwinmage/ha-host-agent`, type *Intégration*), installer,
redémarrer Home Assistant, puis **Paramètres → Appareils et services → Ajouter une intégration → Host Agent**.
MQTT doit être configuré.

HACS installe l'archive de la release `host_agent.zip`, qui contient déjà l'agent
(`custom_components/host_agent/agent/host-agent.pyz`) : rien à construire.

### Ajouter un hôte

1. **Accès SSH** : hôte, port, un compte autorisé à utiliser `sudo` (ou root), avec un mot de passe
   ou une clé privée OpenSSH non chiffrée. Ces identifiants servent une seule fois et ne sont jamais stockés.
2. **Identité de l'hôte** : l'empreinte de la clé d'hôte SSH est affichée ; une fois confirmée elle est épinglée et
   tout changement ultérieur est refusé (ticket de réparation + réauthentification).
3. **Réglages de l'agent** : nom de l'appareil, broker MQTT *vu depuis l'hôte*, compte MQTT
   (dédié de préférence), langue, mises à jour automatiques.
4. Installation (≈ 1 min) : l'intégration prépare l'hôte, installe l'agent et attend
   qu'il se signale par MQTT.

Une installation manuelle existante est reprise : ses réglages `language` et `collectors` sont
importés, la section MQTT est réécrite.

### Ce qui est créé sur l'hôte

| Élément | Rôle |
|---|---|
| compte système `host-agent` | exécute l'agent (pas de shell, pas de répertoire personnel) |
| compte `host-agent-admin` | utilisé par Home Assistant ; clé seulement (mot de passe verrouillé), clé restreinte par `restrict` |
| `/usr/local/lib/host-agent/host-agent-admin` | la **seule** commande que `host-agent-admin` peut lancer avec sudo ; valide chaque argument, vérifie le sha256 de l'archive, la version et la configuration avant usage, refuse les liens |
| `/etc/sudoers.d/host-agent-admin` | la règle ci-dessus |
| `/etc/systemd/system/host-agent.service` | unité durcie (capacités, `ProtectSystem=strict`) |
| `/opt/host-agent/versions/*`, `current` | versions installées (3 conservées), version active |
| `/etc/host-agent/config.yaml`, `mqtt.secret` | générés par Home Assistant, `root:host-agent 0640` |

Home Assistant conserve la clé d'hôte et sa propre clé ed25519 ; un Home Assistant compromis peut
installer/redémarrer/supprimer l'agent sur l'hôte mais n'a ni shell ni accès en écriture aux sauvegardes.

### Mises à jour de l'agent

La version de l'agent est livrée avec l'intégration : mettre à jour l'intégration fait apparaître une
entité de mise à jour **Agent** sur l'appareil de chaque hôte (ou l'installe automatiquement quand
l'option est activée). Une mise à jour :

1. envoie l'archive et la configuration au compte restreint ;
2. l'outil d'aide vérifie le sha256, la version et la configuration, bascule `current`, redémarre et
   vérifie que le service reste actif — sinon il restaure la version et la configuration précédentes ;
3. Home Assistant attend ensuite que la nouvelle version se signale par MQTT (2 min) et revient en arrière
   si ce n'est pas le cas.

### Options

**Paramètres → Appareils et services → Host Agent → Configurer** ouvre un menu :

| Menu | Réglages |
|---|---|
| Général | langue, mises à jour automatiques de l'agent, *bouton de redémarrage* (à activer), *Wake-on-LAN* quand l'hôte est hors ligne, avec des boutons de *mise en veille* et/ou d'*extinction* (à activer : aucun, l'un ou les deux ; adresse de diffusion et délai de réveil de secours optionnels ; pas proposé pour un Raspberry Pi), *bouton de mise à niveau des paquets* (à activer, hôtes apt) |
| Disques | intervalle de lecture SMART, seuils de température, planification des auto-tests (court / long / plage horaire / avancement), disques ignorés |
| Systèmes de fichiers | points de montage qui doivent être montés, points de montage à surveiller, seuils d'espace utilisé |
| Sauvegardes dirvish | banques (par défaut : `master.conf`), coffres ignorés, âge maximal, longueur de la frise, traitement du code 24 de rsync |
| Téléphones | téléphones sauvegardés par [phone-backup](https://github.com/Elwinmage/phone-backup) sur cet hôte : délai d'avertissement et critique sans sauvegarde complète (par défaut : 3 et 7 jours), données qui ne sont plus reçues, téléphones ignorés |
| Tâches | ajouter / modifier / supprimer des tâches : fichier le plus récent correspondant à un motif (+ regex de succès optionnelle), ou rapport poussé avec `host-agent report` |
| Système | seuils de température CPU et de mémoire, alimentation du Raspberry Pi, synchronisation de l'horloge |
| RAID et ZFS | seuils de capacité des pools, âge maximal du scrub |
| Cartes graphiques | seuils de température et de mémoire vidéo, alertes de ralentissement |
| Services systemd | services qui doivent tourner, unités en échec à ignorer |
| Mises à jour des paquets | intervalle de vérification, mises à jour de sécurité en avertissement |
| Journal du noyau | fenêtre, motifs supplémentaires, messages à ignorer |
| Règles du journal du noyau | supprimer les règles par catégorie créées depuis la carte (ignorer / seuil) |
| Avancé | toute la section `collectors` en YAML (syntaxe de [`config.example.yaml`](../../agent/packaging/config.example.yaml)) |

Chaque changement est envoyé à l'hôte et validé par l'agent lui-même avant d'être enregistré ; une
configuration refusée n'est jamais appliquée et le formulaire affiche le message de l'agent.

## Carte

Servie par l'intégration et chargée automatiquement : ajoutez une carte, choisissez **Host Agent** et
l'hôte. YAML :

```yaml
type: custom:host-agent-card
device_id: 0123abcd...      # l'appareil de l'hôte (éditeur visuel)
# node_id: bkup             # à la place de device_id, pour un agent installé à la main
title: Serveur de sauvegarde  # par défaut : nom de l'appareil
days: 14                    # longueur de la frise des sauvegardes
show: [issues, system, disks, filesystems, storage, gpus, vaults, phones, jobs]   # par défaut : tout
default_state: expanded     # expanded | collapsed au chargement (le chevron bascule, non mémorisé)
auto_expand_critical: false # déplier automatiquement quand un problème critique apparaît
show_restart: true          # bouton de redémarrage (demande l'option de redémarrage de l'intégration)
show_suspend: true          # bouton de mise en veille (créé avec le Wake-on-LAN)
show_poweroff: true         # bouton d'extinction (s'il est choisi dans les options de l'hôte)
```

- vue repliée : en-tête coloré (vert / orange / rouge) et seulement les alarmes ;
- bouton de redémarrage (confirmation) : lance `host-agent-admin reboot` ; l'alerte hors ligne est mise en sourdine
  pendant un redémarrage prévu (`planned` dans les données d'événement du blueprint). Les hôtes installés avant
  cette version doivent être réauthentifiés une fois pour recevoir l'outil d'aide à jour ;
- hôtes apt : un bouton rafraîchit les listes de paquets (`apt-get update`, toujours créé) et, avec
  l'option `allow_upgrade`, un bouton de mise à niveau (administrateurs, après confirmation) lance `apt-get update` puis
  `apt-get upgrade` en arrière-plan sur l'hôte. Sans surveillance et prudent : les fichiers de configuration
  déjà modifiés sont conservés (`--force-confold`, la version du paquet est laissée en `.dpkg-dist`), aucune
  question n'est posée, et aucun paquet n'est jamais supprimé (`upgrade`, pas `dist-upgrade` ; les paquets
  retenus restent en attente). Il est refusé pendant une sauvegarde dirvish et pendant une autre mise à niveau.
  L'avancement et la fin du journal sont dans les attributs du bouton et dans la carte ; l'événement
  `host_agent_upgrade` (`node_id`, `device_name`, `result` ok/failed, `exit_code`) est émis à la
  fin. Une mise à niveau du noyau ou d'une bibliothèque peut laisser « redémarrage requis » : le redémarrage reste une action séparée.
  Les hôtes installés avant cette version doivent être réauthentifiés une fois pour recevoir l'outil d'aide à jour ;
- bouton Wake-on-LAN quand l'hôte est hors ligne : paquet magique envoyé depuis ce Home Assistant
  seulement (même réseau local ; il ne traverse pas un VPN) ;
- bouton de mise en veille (confirmation) sur les mêmes hôtes : lance `host-agent-admin suspend`
  (`systemctl suspend`), refusé pendant une sauvegarde dirvish ou une mise à niveau de paquets.
  L'alerte hors ligne reste en sourdine aussi longtemps que l'hôte dort, et le bouton Wake-on-LAN
  le réveille. Les hôtes installés avant cette version doivent être réauthentifiés une fois pour
  recevoir l'outil d'aide à jour ;
- modes de mise hors tension (options Général, hôtes Wake-on-LAN) : aucun, mise en veille, extinction
  ou les deux ; chaque mode choisi crée son propre bouton. Le bouton d'extinction (confirmation) lance
  `host-agent-admin poweroff` (`systemctl poweroff`), avec les mêmes refus, la même mise en sourdine
  de l'alerte hors ligne et la même alarme de réveil de secours que la mise en veille. Le retour
  demande que le firmware autorise le Wake-on-LAN depuis S5 (et, pour l'alarme de secours, le réveil
  par l'horloge depuis l'état éteint). Les hôtes configurés avant ce choix gardent seulement le bouton
  de mise en veille ; les hôtes installés avant cette version doivent être réauthentifiés une fois
  pour recevoir l'outil d'aide à jour ;
- disques : icône d'auto-test menant aux boutons de test court / long (le test long demande
  une confirmation) ;
- avertissements du noyau (administrateurs) : ignorer une catégorie ou fixer un seuil par hôte depuis le
  problème ; les règles sont listées dans la carte et dans les options, et peuvent être supprimées à tout moment
  (service `host_agent.set_kernel_rule`).

- en-tête : état global, version de l'agent, dernière mise à jour, mise à jour de l'agent en attente, bouton de rafraîchissement ;
- problèmes en cours avec leur message ;
- pastilles système (température CPU, charge, mémoire, durée de fonctionnement, redémarrage en attente, alimentation, horloge,
  mises à jour, services, journal du noyau) ;
- disques (modèle, taille, heures de fonctionnement, dernier auto-test, température,
  et une barre d'avancement pendant un auto-test) ;
- systèmes de fichiers avec barre d'occupation et seuils (lecture seule signalée) ;
- grappes RAID et pools ZFS (état, capacité, dernier scrub) ;
- cartes graphiques (température, puissance, ventilateur, barres de charge et de mémoire vidéo) ;
- coffres dirvish avec dernier succès, taille et nombre de fichiers, et une frise par jour (succès / avertissement / échec /
  en cours) ;
- téléphones avec dernière sauvegarde complète, taille, fichiers restant à envoyer et la même frise ;
- tâches avec dernier succès.

Chaque ligne ouvre l'entité correspondante. Les couleurs suivent le thème (`--success-color`,
`--warning-color`, `--error-color`). Développement : `cd card && npm ci && npm run build`
écrit `custom_components/host_agent/frontend/host-agent-card.js` (ignoré par git, construit par
le workflow de release).

### Suppression

Supprimer l'entrée de l'intégration arrête et supprime l'agent, sa configuration et l'accès de Home
Assistant (règle sudoers et clé), et supprime l'appareil MQTT. Les deux comptes sont
laissés en place (`userdel host-agent host-agent-admin` pour les supprimer).

## Développement

```bash
pip install pre-commit && pre-commit install   # ruff, shellcheck, tsc, contrôles JSON/YAML...
scripts/bundle_agent.sh                        # embarque l'agent dans l'intégration
(cd card && npm ci && npm run build)           # construit la carte servie par l'intégration
pytest agent/tests tests/integration           # + sudo pytest tests/remote (outil d'aide, demande root)
```

CI : `pre-commit`, `Validate with hassfest`, `Validate with HACS`, `Agent`, `Integration`.

## Publier une version

**Actions → Release → Run workflow**, saisir la version (`0.2.1`, ou `0.3.0b1` avec
*pre-release* coché). Le workflow :

1. lance les tests de l'agent, de l'intégration et de l'outil d'aide ;
2. inscrit la version dans `agent/src/host_agent/__init__.py` et `manifest.json`, commite,
   pose le tag `vX.Y.Z` et pousse ;
3. construit l'archive de l'agent avec Python 3.11 et l'embarque dans l'intégration ;
4. publie la release GitHub avec `host_agent.zip` (HACS), `host-agent.pyz` et son sha256
   (installations manuelles), avec des notes de version générées.

L'agent et l'intégration partagent toujours la même version : l'intégration installe
exactement l'agent qu'elle embarque. Dans une copie de développement, `scripts/bundle_agent.sh` embarque une
archive construite localement (ignorée par git).

`Validate` lance les contrôles HACS et hassfest nécessaires pour la liste par défaut de HACS (qui demande
aussi l'icône dans [home-assistant/brands](https://github.com/home-assistant/brands)).

## Blueprint d'alerte

[![Import blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FElwinmage%2Fha-host-agent%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fhost_agent%2Fhost_agent_alert.yaml)

`blueprints/automation/host_agent/host_agent_alert.yaml`

- aucune entité à choisir : par défaut il surveille le capteur **Problème** de chaque hôte, y compris
  les hôtes ajoutés plus tard (une alerte par hôte, qui liste tous ses problèmes) ; sélectionnez des capteurs
  de problème (hôtes, disques, systèmes de fichiers, coffres…) pour le restreindre ;
- alerte après un délai de confirmation quand un capteur de problème s'allume, filtrée par gravité ;
- nouvelle alerte quand un autre problème apparaît pendant qu'un problème est actif ;
- alertes « retour à la normale » et « agent hors ligne / de nouveau en ligne » (basées sur le LWT) ;
- notification persistante optionnelle, tenue à jour et fermée à la résolution ;
- vos propres actions (application mobile, Telegram, e-mail…) avec les variables `title`, `message`,
  `severity`, `event`, `host`, `issues` ;
- pas d'avalanche d'alertes au redémarrage de Home Assistant.

L'intégration émet un événement `host_agent_problem` à chaque changement d'un capteur de problème,
utilisable aussi dans vos propres automatisations :

| Champ | Contenu |
|---|---|
| `transition` | `problem` (off → on), `new_issue` (problèmes modifiés pendant on), `resolved` (on → off), `offline` (→ indisponible), `online` (indisponible → connu) |
| `entity_id`, `name` | capteur de problème |
| `host`, `node_id` | hôte |
| `host_sensor` | `true` pour le capteur Problème de l'hôte lui-même, `false` pour un disque, un système de fichiers, un coffre… |
| `kind` | `host`, `disk`, `filesystem`, `vault`, `phone`, `job`, `system`, `gpu`… |
| `state`, `previous_state`, `issues`, `previous_issues` | nouvelles et anciennes valeurs |
| `elapsed` | secondes passées dans l'état précédent (pour `new_issue` : depuis le début du problème) |
| `since` | début du nouvel état (ISO 8601) |

Exemple d'action :

```yaml
- action: notify.mobile_app_pixel
  data:
    title: "{{ title }}"
    message: "{{ message }}"
    data:
      priority: "{{ 'high' if severity == 'critical' else 'normal' }}"
```

Voir [agent/README.md](../../agent/README.md) pour l'installation, les entités et le contrat MQTT.
