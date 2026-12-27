<p align="center">
  <img src="../../custom_components/host_agent/brand/logo.png" alt="Host Agent" width="420">
</p>

# ha-host-agent
> <a href="https://elwinmage.github.io/elwintech/es/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> Forma parte de [**ElwinTech**](https://elwinmage.github.io/elwintech/es/) — toda la casa en Home Assistant, con su vista 3D animada: edificio, agua, acuario, mantenimiento e infraestructura.

[![GH-release](https://img.shields.io/github/v/release/Elwinmage/ha-host-agent.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent/releases)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/ha-host-agent.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent/commits/main)
[![integration](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/integration.yml?branch=main&style=flat-square&label=integration)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/integration.yml)
[![agent](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/agent.yml?branch=main&style=flat-square&label=agent)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/agent.yml)
[![hassfest](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/hassfest.yml?branch=main&style=flat-square&label=hassfest)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/hassfest.yml)
[![HACS](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/hacs.yml?branch=main&style=flat-square&label=HACS)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/hacs.yml)
[![Marketplace Badge](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

**Idiomas disponibles:**
[<img src="https://flagcdn.com/48x36/fr.png" width="24" height="18" alt="Français" />](../fr/README.fr.md)
[<img src="https://flagcdn.com/48x36/gb.png" width="24" height="18" alt="English" />](../../README.md)
[<img src="https://flagcdn.com/48x36/es.png" width="24" height="18" alt="Español" />](README.es.md)
[<img src="https://flagcdn.com/48x36/de.png" width="24" height="18" alt="Deutsch" />](../de/README.de.md)
[<img src="https://flagcdn.com/48x36/pl.png" width="24" height="18" alt="Polski" />](../pl/README.pl.md)
[<img src="https://flagcdn.com/48x36/pt.png" width="24" height="18" alt="Português" />](../pt/README.pt.md)
[<img src="https://flagcdn.com/48x36/it.png" width="24" height="18" alt="Italiano" />](../it/README.it.md)
[<img src="https://flagcdn.com/48x36/nl.png" width="24" height="18" alt="Nederlands" />](../nl/README.nl.md)

Supervisión de equipos Linux (primero los servidores de copias de seguridad) en Home Assistant:

> La interfaz de la integración, de la tarjeta y del agente existe en inglés y en francés.
> Los nombres de menús y de entidades se citan aquí en inglés, tal como aparecen.

- **agente** (`agent/`): agente Python en cada equipo, que publica por MQTT la salud SMART
  de los discos, el uso de los sistemas de archivos, las copias dirvish, la frescura de las
  tareas (rsync, scripts...) y la salud del sistema;
- **blueprint** (`blueprints/`): automatización de alerta para cualquier problema que señalen los agentes;
- **integración** (`custom_components/host_agent/`): añade un equipo a partir de su IP y de sus
  credenciales SSH, instala, configura y actualiza el agente (con vuelta atrás automática);
- **tarjeta** (`card/`): tarjeta Lovelace dedicada, servida por la integración (no hay nada que
  declarar en los recursos del panel).

<p align="center">
  <img src="../images/card.png" alt="La tarjeta Host Agent: un servidor de copias de seguridad con sus discos, sistemas de archivos, copias y tareas, datos de demostración" width="548">
</p>

## Estado

| Etapa | Contenido | Estado |
|---|---|---|
| 1 | Agente: SMART (+ autotests programados), sistemas de archivos, descubrimiento de dispositivos, LWT, actualización, limpieza de lo antiguo; blueprint de alerta | ✅ 0.1.2 |
| 2 | Agente: vaults de dirvish, tareas (archivos o informes enviados), sistema, hooks de envío | ✅ 0.3.0 |
| 3 | Integración: flujo de configuración, arranque por SSH, despliegue, entidad de actualización, reparaciones | ✅ 0.2.0 |
| 4 | Integración: flujo de opciones (un formulario por colector, editor de tareas, YAML) | ✅ 0.3.0 |
| 5 | Tarjeta servida por la integración | ✅ 0.3.0 |
| 6 | GPU (NVIDIA, AMD), alimentación de la Raspberry Pi, reloj, sistemas de archivos en solo lectura, inodos, errores del registro del kernel, servicios systemd, RAID / ZFS, actualizaciones de paquetes, coherencia de las copias | ✅ 0.4.0 |

## Integración

### Instalación

HACS → **Integrations** → busque *Host Agent* (mientras no esté en la lista por defecto: ⋮ → *Custom
repositories* → `https://github.com/Elwinmage/ha-host-agent`, tipo *Integration*), instale,
reinicie Home Assistant y después **Configuración → Dispositivos y servicios → Añadir integración → Host Agent**.
MQTT debe estar configurado.

HACS instala el archivo de la versión `host_agent.zip`, que ya contiene el agente
(`custom_components/host_agent/agent/host-agent.pyz`): no hay nada que compilar.

### Añadir un equipo

1. **Acceso SSH**: equipo, puerto, una cuenta autorizada a usar `sudo` (o root), con una contraseña
   o una clave privada OpenSSH sin cifrar. Estas credenciales se usan una sola vez y nunca se guardan.
2. **Identidad del equipo**: se muestra la huella de la clave de host SSH; una vez confirmada queda fijada y
   cualquier cambio posterior se rechaza (incidencia de reparación + reautenticación).
3. **Ajustes del agente**: nombre del dispositivo, broker MQTT *tal como se ve desde el equipo*, cuenta MQTT
   (preferiblemente dedicada), idioma, actualizaciones automáticas.
4. Instalación (≈ 1 min): la integración prepara el equipo, instala el agente y espera
   a que se anuncie por MQTT.

Una instalación manual existente se retoma: sus ajustes `language` y `collectors` se
importan, la sección MQTT se reescribe.

### Qué se crea en el equipo

| Elemento | Finalidad |
|---|---|
| cuenta de sistema `host-agent` | ejecuta el agente (sin shell, sin directorio personal) |
| cuenta `host-agent-admin` | usada por Home Assistant; solo clave (contraseña bloqueada), clave restringida con `restrict` |
| `/usr/local/lib/host-agent/host-agent-admin` | el **único** comando que `host-agent-admin` puede ejecutar con sudo; valida cada argumento, comprueba el sha256 del archivo, la versión y la configuración antes de usarlos, rechaza los enlaces |
| `/etc/sudoers.d/host-agent-admin` | la regla anterior |
| `/etc/systemd/system/host-agent.service` | unidad reforzada (capacidades, `ProtectSystem=strict`) |
| `/opt/host-agent/versions/*`, `current` | versiones instaladas (se conservan 3), la activa |
| `/etc/host-agent/config.yaml`, `mqtt.secret` | generados por Home Assistant, `root:host-agent 0640` |

Home Assistant guarda la clave de host y su propia clave ed25519; un Home Assistant comprometido puede
instalar/reiniciar/eliminar el agente en el equipo, pero no tiene shell ni acceso de escritura a las copias.

### Actualizaciones del agente

La versión del agente va incluida en la integración: al actualizar la integración aparece una
entidad de actualización **Agent** en el dispositivo de cada equipo (o se instala automáticamente cuando
la opción está activada). Una actualización:

1. sube el archivo y la configuración a la cuenta restringida;
2. el ayudante comprueba el sha256, la versión y la configuración, cambia `current`, reinicia y
   comprueba que el servicio sigue en marcha — si no, restaura la versión y la configuración anteriores;
3. Home Assistant espera entonces a que la nueva versión se anuncie por MQTT (2 min) y vuelve atrás
   si no lo hace.

### Opciones

**Configuración → Dispositivos y servicios → Host Agent → Configurar** abre un menú:

| Menú | Ajustes |
|---|---|
| General | idioma, actualizaciones automáticas del agente, *botón de reinicio* (opcional), *Wake-on-LAN* cuando está fuera de línea, con un *botón de suspensión* (opcional, dirección de difusión opcional; no se ofrece para Raspberry Pi), *botón de actualización de paquetes* (opcional, equipos apt) |
| Disks | intervalo de lectura SMART, umbrales de temperatura, programación de los autotests (corto / largo / franja horaria / progreso), discos ignorados |
| Filesystems | puntos de montaje que deben estar montados, puntos de montaje que vigilar, umbrales de espacio usado |
| dirvish backups | bancos (por defecto: `master.conf`), vaults ignorados, antigüedad máxima, longitud de la línea de tiempo, tratamiento del código 24 de rsync |
| Phones | teléfonos guardados por [phone-backup](https://github.com/Elwinmage/phone-backup) en este host: plazo de aviso y crítico sin copia completa (por defecto: 3 y 7 días), datos que ya no se reciben, teléfonos ignorados |
| Jobs | añadir / editar / eliminar tareas: archivo más reciente que coincide con un patrón (+ regex de éxito opcional), o un informe enviado con `host-agent report` |
| System | umbrales de temperatura de CPU y de memoria, alimentación de la Raspberry Pi, sincronización del reloj |
| RAID and ZFS | umbrales de capacidad de los pools, antigüedad máxima del scrub |
| Graphics cards | umbrales de temperatura y de memoria de vídeo, alertas de ralentización |
| systemd services | servicios que deben estar en marcha, unidades fallidas que ignorar |
| Package updates | intervalo de comprobación, actualizaciones de seguridad como advertencia |
| Kernel log | ventana, patrones adicionales, mensajes que ignorar |
| Kernel rules | eliminar las reglas por categoría creadas desde la tarjeta (ignorar / umbral) |
| Advanced | toda la sección `collectors` en YAML (sintaxis de [`config.example.yaml`](../../agent/packaging/config.example.yaml)) |

Cada cambio se envía al equipo y lo valida el propio agente antes de guardarse; una
configuración rechazada nunca se aplica y el formulario muestra el mensaje del agente.

## Tarjeta

Servida por la integración y cargada automáticamente: añada una tarjeta, elija **Host Agent** y
el equipo. YAML:

```yaml
type: custom:host-agent-card
device_id: 0123abcd...      # el dispositivo del equipo (editor visual)
# node_id: bkup             # en lugar de device_id, para un agente instalado a mano
title: Serveur de sauvegarde  # por defecto: nombre del dispositivo
days: 14                    # longitud de la línea de tiempo de las copias
show: [issues, system, disks, filesystems, storage, gpus, vaults, phones, jobs]   # por defecto: todo
default_state: expanded     # expanded | collapsed al cargar (el chevrón alterna, no se guarda)
auto_expand_critical: false # desplegar automáticamente cuando aparece un problema crítico
show_restart: true          # botón de reinicio (requiere la opción de reinicio de la integración)
show_suspend: true          # botón de suspensión (creado con Wake-on-LAN)
show_poweroff: true         # botón de apagado (si se elige en las opciones del equipo)
```

- vista plegada: cabecera de color (verde / naranja / rojo) y solo las alarmas;
- botón de reinicio (confirmación): ejecuta `host-agent-admin reboot`; la alerta de fuera de línea se silencia
  durante un reinicio previsto (`planned` en los datos del evento del blueprint). Los equipos instalados antes de
  esta versión deben reautenticarse una vez para recibir el ayudante actualizado;
- equipos apt: un botón actualiza las listas de paquetes (`apt-get update`, siempre creado) y, con la
  opción `allow_upgrade`, un botón de actualización (administradores, tras una confirmación) ejecuta `apt-get update` y luego
  `apt-get upgrade` en segundo plano en el equipo. Desatendido y conservador: los archivos de configuración
  ya modificados se conservan (`--force-confold`, la versión del paquete queda como `.dpkg-dist`), no se hace
  ninguna pregunta y nunca se elimina ningún paquete (`upgrade`, no `dist-upgrade`; los paquetes retenidos
  quedan pendientes). Se rechaza mientras corre una copia dirvish y mientras corre otra actualización.
  El progreso y el final del registro están en los atributos del botón y en la tarjeta; el evento
  `host_agent_upgrade` (`node_id`, `device_name`, `result` ok/failed, `exit_code`) se emite al
  terminar. Una actualización del kernel o de una biblioteca puede dejar « reboot required »: el reinicio sigue siendo una acción aparte.
  Los equipos instalados antes de esta versión deben reautenticarse una vez para recibir el ayudante actualizado;
- botón Wake-on-LAN cuando el equipo está fuera de línea: paquete mágico enviado solo desde este Home Assistant
  (misma LAN; no puede atravesar una VPN);
- botón de suspensión (confirmación) en los mismos equipos: ejecuta `host-agent-admin suspend`
  (`systemctl suspend`), rechazado mientras se ejecuta una copia dirvish o una actualización de
  paquetes. La alerta de fuera de línea permanece silenciada todo el tiempo que el equipo duerme,
  y el botón Wake-on-LAN lo despierta. Los equipos instalados antes de esta versión deben volver
  a autenticarse una vez para recibir el ayudante actualizado;
- modos de apagado (opciones General, equipos con Wake-on-LAN): ninguno, suspensión, apagado o
  ambos; cada modo elegido crea su propio botón. El botón de apagado (confirmación) ejecuta
  `host-agent-admin poweroff` (`systemctl poweroff`), con los mismos rechazos, la misma alerta
  silenciada y la misma alarma de despertar de respaldo que la suspensión. Volver a encenderlo
  requiere Wake-on-LAN desde S5 en el firmware;
- discos: icono de autotest que lleva a los botones de test corto / largo (el test largo pide
  confirmación);
- advertencias del kernel (usuarios administradores): ignorar una categoría o fijar un umbral por equipo desde el
  problema; las reglas se listan en la tarjeta y en las opciones, y pueden eliminarse en cualquier momento
  (servicio `host_agent.set_kernel_rule`).

- cabecera: estado global, versión del agente, última actualización, actualización del agente pendiente, botón de refresco;
- problemas actuales con su mensaje;
- indicadores del sistema (temperatura de CPU, carga, memoria, tiempo en marcha, reinicio pendiente, alimentación, reloj,
  actualizaciones, servicios, registro del kernel);
- discos (modelo, tamaño, horas de funcionamiento, último autotest, temperatura y una
  barra de progreso mientras se ejecuta un autotest);
- sistemas de archivos con barra de uso y umbrales (solo lectura señalado);
- matrices RAID y pools ZFS (estado, capacidad, último scrub);
- tarjetas gráficas (temperatura, potencia, ventilador, barras de carga y de memoria de vídeo);
- vaults de dirvish con último éxito, tamaño y número de archivos, y una línea de tiempo por día (éxito / advertencia / fallo /
  en curso);
- teléfonos con última copia completa, tamaño, archivos por enviar y la misma línea de tiempo;
- tareas con último éxito.

Cada fila abre la entidad correspondiente. Los colores siguen el tema (`--success-color`,
`--warning-color`, `--error-color`). Desarrollo: `cd card && npm ci && npm run build`
escribe `custom_components/host_agent/frontend/host-agent-card.js` (ignorado por git, compilado por
el workflow de release).

### Eliminación

Eliminar la entrada de la integración detiene y elimina el agente, su configuración y el acceso de Home
Assistant (regla de sudoers y clave), y borra el dispositivo MQTT. Las dos cuentas se
dejan en su sitio (`userdel host-agent host-agent-admin` para eliminarlas).

## Desarrollo

```bash
pip install pre-commit && pre-commit install   # ruff, shellcheck, tsc, comprobaciones JSON/YAML...
scripts/bundle_agent.sh                        # incluye el agente en la integración
(cd card && npm ci && npm run build)           # compila la tarjeta servida por la integración
pytest agent/tests tests/integration           # + sudo pytest tests/remote (ayudante, requiere root)
```

CI: `pre-commit`, `Validate with hassfest`, `Validate with HACS`, `Agent`, `Integration`.

## Publicar una versión

**Actions → Release → Run workflow**, introduzca la versión (`0.2.1`, o `0.3.0b1` con
*pre-release* marcado). El workflow:

1. ejecuta las pruebas del agente, de la integración y del ayudante;
2. escribe la versión en `agent/src/host_agent/__init__.py` y `manifest.json`, hace el commit,
   pone la etiqueta `vX.Y.Z` y hace push;
3. compila el archivo del agente con Python 3.11 y lo incluye en la integración;
4. publica la release de GitHub con `host_agent.zip` (HACS), `host-agent.pyz` y su sha256
   (instalaciones manuales), con notas de versión generadas.

El agente y la integración comparten siempre la misma versión: la integración instala
exactamente el agente que incluye. En una copia de desarrollo, `scripts/bundle_agent.sh` incluye un
archivo compilado localmente (ignorado por git).

`Validate` ejecuta las comprobaciones de HACS y hassfest necesarias para la lista por defecto de HACS (que también
exige el icono en [home-assistant/brands](https://github.com/home-assistant/brands)).

## Blueprint de alerta

[![Import blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FElwinmage%2Fha-host-agent%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fhost_agent%2Fhost_agent_alert.yaml)

`blueprints/automation/host_agent/host_agent_alert.yaml`

- ninguna entidad que elegir: por defecto vigila el sensor **Problem** de cada equipo, incluidos los
  equipos añadidos más tarde (una alerta por equipo, con la lista de todos sus problemas); seleccione sensores
  de problema (equipos, discos, sistemas de archivos, vaults…) para restringirlo;
- alerta tras un retardo de confirmación cuando un sensor de problema se activa, filtrada por gravedad;
- nueva alerta cuando aparece otro problema mientras hay uno activo;
- alertas de «vuelta a la normalidad» y de «agente fuera de línea / de nuevo en línea» (basadas en el LWT);
- notificación persistente opcional, mantenida al día y cerrada al resolverse;
- sus propias acciones (aplicación móvil, Telegram, correo…) con las variables `title`, `message`,
  `severity`, `event`, `host`, `issues`;
- sin avalancha de alertas cuando Home Assistant se reinicia.

La integración emite un evento `host_agent_problem` en cada cambio de un sensor de problema,
utilizable también en sus propias automatizaciones:

| Campo | Contenido |
|---|---|
| `transition` | `problem` (off → on), `new_issue` (los problemas cambian estando on), `resolved` (on → off), `offline` (→ no disponible), `online` (no disponible → conocido) |
| `entity_id`, `name` | sensor de problema |
| `host`, `node_id` | equipo |
| `host_sensor` | `true` para el sensor Problem del propio equipo, `false` para un disco, un sistema de archivos, un vault… |
| `kind` | `host`, `disk`, `filesystem`, `vault`, `phone`, `job`, `system`, `gpu`… |
| `state`, `previous_state`, `issues`, `previous_issues` | valores nuevos y anteriores |
| `elapsed` | segundos pasados en el estado anterior (para `new_issue`: desde que empezó el problema) |
| `since` | inicio del nuevo estado (ISO 8601) |

Ejemplo de acción:

```yaml
- action: notify.mobile_app_pixel
  data:
    title: "{{ title }}"
    message: "{{ message }}"
    data:
      priority: "{{ 'high' if severity == 'critical' else 'normal' }}"
```

Consulte [agent/README.md](../../agent/README.md) para la instalación, las entidades y el contrato MQTT.
