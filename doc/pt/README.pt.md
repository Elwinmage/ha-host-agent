<p align="center">
  <img src="../../custom_components/host_agent/brand/logo.png" alt="Host Agent" width="420">
</p>

# ha-host-agent
> <a href="https://elwinmage.github.io/elwintech/pt/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> Faz parte do [**ElwinTech**](https://elwinmage.github.io/elwintech/pt/) — toda a casa no Home Assistant, com a sua vista 3D animada: edifício, água, aquário, manutenção e infraestrutura.

[![GH-release](https://img.shields.io/github/v/release/Elwinmage/ha-host-agent.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent/releases)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/ha-host-agent.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent/commits/main)
[![integration](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/integration.yml?branch=main&style=flat-square&label=integration)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/integration.yml)
[![agent](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/agent.yml?branch=main&style=flat-square&label=agent)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/agent.yml)
[![hassfest](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/hassfest.yml?branch=main&style=flat-square&label=hassfest)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/hassfest.yml)
[![HACS](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-host-agent/hacs.yml?branch=main&style=flat-square&label=HACS)](https://github.com/Elwinmage/ha-host-agent/actions/workflows/hacs.yml)
[![Marketplace Badge](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg?style=flat-square)](https://github.com/Elwinmage/ha-host-agent)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

**Idiomas disponíveis:**
[<img src="https://flagcdn.com/48x36/fr.png" width="24" height="18" alt="Français" />](../fr/README.fr.md)
[<img src="https://flagcdn.com/48x36/gb.png" width="24" height="18" alt="English" />](../../README.md)
[<img src="https://flagcdn.com/48x36/es.png" width="24" height="18" alt="Español" />](../es/README.es.md)
[<img src="https://flagcdn.com/48x36/de.png" width="24" height="18" alt="Deutsch" />](../de/README.de.md)
[<img src="https://flagcdn.com/48x36/pl.png" width="24" height="18" alt="Polski" />](../pl/README.pl.md)
[<img src="https://flagcdn.com/48x36/pt.png" width="24" height="18" alt="Português" />](README.pt.md)
[<img src="https://flagcdn.com/48x36/it.png" width="24" height="18" alt="Italiano" />](../it/README.it.md)
[<img src="https://flagcdn.com/48x36/nl.png" width="24" height="18" alt="Nederlands" />](../nl/README.nl.md)

Monitorização de máquinas Linux (primeiro os servidores de cópias de segurança) no Home Assistant:

> A interface da integração, do cartão e do agente existe em inglês e em francês.
> Os nomes dos menus e das entidades são citados aqui em inglês, tal como aparecem.

- **agente** (`agent/`): agente Python em cada máquina, que publica por MQTT o estado SMART
  dos discos, a ocupação dos sistemas de ficheiros, as cópias dirvish, a atualidade das
  tarefas (rsync, scripts...) e o estado do sistema;
- **blueprint** (`blueprints/`): automatização de alerta para qualquer problema comunicado pelos agentes;
- **integração** (`custom_components/host_agent/`): adiciona uma máquina a partir do seu IP e das
  credenciais SSH, instala, configura e atualiza o agente (com reversão automática);
- **cartão** (`card/`): cartão Lovelace dedicado, servido pela integração (nada a
  declarar nos recursos do painel).

<p align="center">
  <img src="../images/card.png" alt="O cartão Host Agent: um servidor de cópias de segurança com os seus discos, sistemas de ficheiros, cópias e tarefas, dados de demonstração" width="548">
</p>

## Estado

| Etapa | Conteúdo | Estado |
|---|---|---|
| 1 | Agente: SMART (+ autotestes agendados), sistemas de ficheiros, descoberta de dispositivos, LWT, atualização, limpeza do antigo; blueprint de alerta | ✅ 0.1.2 |
| 2 | Agente: vaults do dirvish, tarefas (ficheiros ou relatórios enviados), sistema, hooks de envio | ✅ 0.3.0 |
| 3 | Integração: fluxo de configuração, arranque por SSH, implementação, entidade de atualização, reparações | ✅ 0.2.0 |
| 4 | Integração: fluxo de opções (um formulário por coletor, editor de tarefas, YAML) | ✅ 0.3.0 |
| 5 | Cartão servido pela integração | ✅ 0.3.0 |
| 6 | GPU (NVIDIA, AMD), alimentação do Raspberry Pi, relógio, sistemas de ficheiros só de leitura, inodes, erros do registo do kernel, serviços systemd, RAID / ZFS, atualizações de pacotes, coerência das cópias | ✅ 0.4.0 |

## Integração

### Instalação

HACS → **Integrations** → procure *Host Agent* (enquanto não estiver na lista predefinida: ⋮ → *Custom
repositories* → `https://github.com/Elwinmage/ha-host-agent`, tipo *Integration*), instale,
reinicie o Home Assistant e depois **Configuração → Dispositivos & serviços → Adicionar integração → Host Agent**.
O MQTT tem de estar configurado.

O HACS instala o arquivo da versão `host_agent.zip`, que já contém o agente
(`custom_components/host_agent/agent/host-agent.pyz`): nada a compilar.

### Adicionar uma máquina

1. **Acesso SSH**: máquina, porta, uma conta autorizada a usar `sudo` (ou root), com uma palavra-passe
   ou uma chave privada OpenSSH não cifrada. Estas credenciais são usadas uma única vez e nunca são guardadas.
2. **Identidade da máquina**: é mostrada a impressão digital da chave de host SSH; depois de confirmada fica fixada e
   qualquer alteração posterior é recusada (aviso de reparação + reautenticação).
3. **Definições do agente**: nome do dispositivo, broker MQTT *visto a partir da máquina*, conta MQTT
   (de preferência dedicada), idioma, atualizações automáticas.
4. Instalação (≈ 1 min): a integração prepara a máquina, instala o agente e espera
   que ele se anuncie por MQTT.

Uma instalação manual existente é retomada: as suas definições `language` e `collectors` são
importadas, a secção MQTT é reescrita.

### O que é criado na máquina

| Elemento | Finalidade |
|---|---|
| conta de sistema `host-agent` | executa o agente (sem shell, sem diretório pessoal) |
| conta `host-agent-admin` | usada pelo Home Assistant; só chave (palavra-passe bloqueada), chave restringida com `restrict` |
| `/usr/local/lib/host-agent/host-agent-admin` | o **único** comando que `host-agent-admin` pode executar com sudo; valida cada argumento, verifica o sha256 do arquivo, a versão e a configuração antes de os usar, recusa ligações |
| `/etc/sudoers.d/host-agent-admin` | a regra acima |
| `/etc/systemd/system/host-agent.service` | unidade reforçada (capacidades, `ProtectSystem=strict`) |
| `/opt/host-agent/versions/*`, `current` | versões instaladas (3 mantidas), a ativa |
| `/etc/host-agent/config.yaml`, `mqtt.secret` | gerados pelo Home Assistant, `root:host-agent 0640` |

O Home Assistant guarda a chave de host e a sua própria chave ed25519; um Home Assistant comprometido pode
instalar/reiniciar/remover o agente na máquina, mas não tem shell nem acesso de escrita às cópias.

### Atualizações do agente

A versão do agente vem incluída na integração: atualizar a integração faz aparecer uma entidade
de atualização **Agent** no dispositivo de cada máquina (ou instala-a automaticamente quando a
opção está ativada). Uma atualização:

1. envia o arquivo e a configuração para a conta restrita;
2. o programa auxiliar verifica o sha256, a versão e a configuração, comuta `current`, reinicia e
   verifica que o serviço se mantém ativo — caso contrário repõe a versão e a configuração anteriores;
3. o Home Assistant espera então que a nova versão se anuncie por MQTT (2 min) e reverte
   se isso não acontecer.

### Opções

**Configuração → Dispositivos & serviços → Host Agent → Configurar** abre um menu:

| Menu | Definições |
|---|---|
| General | idioma, atualizações automáticas do agente, *botão de reinício* (opcional), *Wake-on-LAN* quando está offline, com um *botão de suspensão* (opcional, endereço de difusão opcional; não proposto para Raspberry Pi), *botão de atualização de pacotes* (opcional, máquinas apt) |
| Disks | intervalo de leitura SMART, limiares de temperatura, agendamento dos autotestes (curto / longo / janela horária / progresso), discos ignorados |
| Filesystems | pontos de montagem que têm de estar montados, pontos de montagem a vigiar, limiares de espaço usado |
| dirvish backups | bancos (predefinição: `master.conf`), vaults ignorados, idade máxima, comprimento da linha temporal, tratamento do código 24 do rsync |
| Phones | telefones guardados pelo [phone-backup](https://github.com/Elwinmage/phone-backup) neste host: prazo de aviso e crítico sem cópia completa (predefinição: 3 e 7 dias), dados que já não são recebidos, telefones ignorados |
| Jobs | adicionar / editar / eliminar tarefas: ficheiro mais recente que corresponde a um padrão (+ regex de sucesso opcional), ou um relatório enviado com `host-agent report` |
| System | limiares de temperatura do CPU e de memória, alimentação do Raspberry Pi, sincronização do relógio |
| RAID and ZFS | limiares de capacidade dos pools, idade máxima do scrub |
| Graphics cards | limiares de temperatura e de memória de vídeo, alertas de abrandamento |
| systemd services | serviços que têm de estar a correr, unidades falhadas a ignorar |
| Package updates | intervalo de verificação, atualizações de segurança como aviso |
| Kernel log | janela, padrões adicionais, mensagens a ignorar |
| Kernel rules | remover as regras por categoria criadas a partir do cartão (ignorar / limiar) |
| Advanced | toda a secção `collectors` em YAML (sintaxe de [`config.example.yaml`](../../agent/packaging/config.example.yaml)) |

Cada alteração é enviada para a máquina e validada pelo próprio agente antes de ser guardada; uma
configuração recusada nunca é aplicada e o formulário mostra a mensagem do agente.

## Cartão

Servido pela integração e carregado automaticamente: adicione um cartão, escolha **Host Agent** e
a máquina. YAML:

```yaml
type: custom:host-agent-card
device_id: 0123abcd...      # o dispositivo da máquina (editor visual)
# node_id: bkup             # em vez de device_id, para um agente instalado à mão
title: Serveur de sauvegarde  # predefinição: nome do dispositivo
days: 14                    # comprimento da linha temporal das cópias
show: [issues, system, disks, filesystems, storage, gpus, vaults, phones, jobs]   # predefinição: tudo
default_state: expanded     # expanded | collapsed ao carregar (a seta alterna, não é guardado)
auto_expand_critical: false # expandir automaticamente quando surge um problema crítico
show_restart: true          # botão de reinício (requer a opção de reinício da integração)
show_suspend: true          # botão de suspensão (criado com o Wake-on-LAN)
show_poweroff: true         # botão de desligar (se escolhido nas opções da máquina)
```

- vista recolhida: cabeçalho colorido (verde / laranja / vermelho) e apenas os alarmes;
- botão de reinício (confirmação): executa `host-agent-admin reboot`; o alerta de offline é silenciado
  durante um reinício planeado (`planned` nos dados do evento do blueprint). As máquinas instaladas antes
  desta versão têm de ser reautenticadas uma vez para receberem o programa auxiliar atualizado;
- máquinas apt: um botão atualiza as listas de pacotes (`apt-get update`, sempre criado) e, com a
  opção `allow_upgrade`, um botão de atualização (administradores, após confirmação) executa `apt-get update` e depois
  `apt-get upgrade` em segundo plano na máquina. Sem supervisão e conservador: os ficheiros de configuração
  já modificados são mantidos (`--force-confold`, a versão do pacote fica como `.dpkg-dist`), não é feita
  nenhuma pergunta e nenhum pacote é alguma vez removido (`upgrade`, não `dist-upgrade`; os pacotes retidos
  ficam pendentes). É recusado enquanto corre uma cópia dirvish e enquanto corre outra atualização.
  O progresso e o fim do registo estão nos atributos do botão e no cartão; o evento
  `host_agent_upgrade` (`node_id`, `device_name`, `result` ok/failed, `exit_code`) é emitido no
  fim. Uma atualização do kernel ou de uma biblioteca pode deixar « reboot required »: o reinício continua a ser uma ação separada.
  As máquinas instaladas antes desta versão têm de ser reautenticadas uma vez para receberem o programa auxiliar atualizado;
- botão Wake-on-LAN quando a máquina está offline: pacote mágico enviado apenas a partir deste Home Assistant
  (mesma LAN; não atravessa uma VPN);
- botão de suspensão (confirmação) nas mesmas máquinas: executa `host-agent-admin suspend`
  (`systemctl suspend`), recusado durante uma cópia dirvish ou uma atualização de pacotes. O
  alerta de offline permanece silenciado durante todo o tempo em que a máquina dorme, e o botão
  Wake-on-LAN acorda-a. As máquinas instaladas antes desta versão devem ser reautenticadas uma
  vez para receber o auxiliar atualizado;
- modos de desligamento (opções Geral, máquinas com Wake-on-LAN): nenhum, suspensão, desligar ou
  ambos; cada modo escolhido cria o seu próprio botão. O botão de desligar (confirmação) executa
  `host-agent-admin poweroff` (`systemctl poweroff`), com as mesmas recusas, o mesmo alerta offline
  silenciado e o mesmo alarme de despertar de reserva da suspensão. Voltar a ligar exige
  Wake-on-LAN a partir de S5 no firmware;
- discos: ícone de autoteste que leva aos botões de teste curto / longo (o teste longo pede
  confirmação);
- avisos do kernel (utilizadores administradores): ignorar uma categoria ou definir um limiar por máquina a partir do
  problema; as regras estão listadas no cartão e nas opções, e podem ser removidas em qualquer altura
  (serviço `host_agent.set_kernel_rule`).

- cabeçalho: estado global, versão do agente, última atualização, atualização do agente pendente, botão de atualizar;
- problemas atuais com a respetiva mensagem;
- indicadores do sistema (temperatura do CPU, carga, memória, tempo de atividade, reinício pendente, alimentação, relógio,
  atualizações, serviços, registo do kernel);
- discos (modelo, tamanho, horas de funcionamento, último autoteste, temperatura e uma
  barra de progresso durante um autoteste);
- sistemas de ficheiros com barra de ocupação e limiares (só de leitura assinalado);
- matrizes RAID e pools ZFS (estado, capacidade, último scrub);
- placas gráficas (temperatura, potência, ventoinha, barras de carga e de memória de vídeo);
- vaults do dirvish com último sucesso, tamanho e número de ficheiros, e uma linha temporal por dia (sucesso / aviso / falha /
  em curso);
- telefones com última cópia completa, tamanho, ficheiros por enviar e a mesma linha temporal;
- tarefas com último sucesso.

Cada linha abre a entidade correspondente. As cores seguem o tema (`--success-color`,
`--warning-color`, `--error-color`). Desenvolvimento: `cd card && npm ci && npm run build`
escreve `custom_components/host_agent/frontend/host-agent-card.js` (ignorado pelo git, compilado pelo
workflow de release).

### Remoção

Eliminar a entrada da integração para e remove o agente, a sua configuração e o acesso do Home
Assistant (regra de sudoers e chave), e elimina o dispositivo MQTT. As duas contas são
deixadas no lugar (`userdel host-agent host-agent-admin` para as remover).

## Desenvolvimento

```bash
pip install pre-commit && pre-commit install   # ruff, shellcheck, tsc, verificações JSON/YAML...
scripts/bundle_agent.sh                        # incorpora o agente na integração
(cd card && npm ci && npm run build)           # compila o cartão servido pela integração
pytest agent/tests tests/integration           # + sudo pytest tests/remote (programa auxiliar, requer root)
```

CI: `pre-commit`, `Validate with hassfest`, `Validate with HACS`, `Agent`, `Integration`.

## Publicar uma versão

**Actions → Release → Run workflow**, introduza a versão (`0.2.1`, ou `0.3.0b1` com
*pre-release* assinalado). O workflow:

1. executa os testes do agente, da integração e do programa auxiliar;
2. define a versão em `agent/src/host_agent/__init__.py` e `manifest.json`, faz o commit,
   cria a tag `vX.Y.Z` e faz o push;
3. compila o arquivo do agente com Python 3.11 e incorpora-o na integração;
4. publica a release do GitHub com `host_agent.zip` (HACS), `host-agent.pyz` e o seu sha256
   (instalações manuais), com notas de versão geradas.

O agente e a integração partilham sempre a mesma versão: a integração instala
exatamente o agente que traz. Numa cópia de desenvolvimento, `scripts/bundle_agent.sh` incorpora um
arquivo compilado localmente (ignorado pelo git).

`Validate` executa as verificações do HACS e do hassfest necessárias para a lista predefinida do HACS (que exige
também o ícone em [home-assistant/brands](https://github.com/home-assistant/brands)).

## Blueprint de alerta

[![Import blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FElwinmage%2Fha-host-agent%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fhost_agent%2Fhost_agent_alert.yaml)

`blueprints/automation/host_agent/host_agent_alert.yaml`

- nenhuma entidade a escolher: por omissão vigia o sensor **Problem** de cada máquina, incluindo as
  máquinas adicionadas mais tarde (um alerta por máquina, que lista todos os seus problemas); selecione sensores
  de problema (máquinas, discos, sistemas de ficheiros, vaults…) para o restringir;
- alerta após um atraso de confirmação quando um sensor de problema liga, filtrado por gravidade;
- novo alerta quando surge outro problema enquanto um está ativo;
- alertas de «regresso ao normal» e de «agente offline / de novo online» (baseados no LWT);
- notificação persistente opcional, mantida atualizada e fechada quando o problema é resolvido;
- as suas próprias ações (aplicação móvel, Telegram, e-mail…) com as variáveis `title`, `message`,
  `severity`, `event`, `host`, `issues`;
- sem avalanche de alertas quando o Home Assistant reinicia.

A integração emite um evento `host_agent_problem` a cada alteração de um sensor de problema,
utilizável também nas suas próprias automatizações:

| Campo | Conteúdo |
|---|---|
| `transition` | `problem` (off → on), `new_issue` (os problemas mudam enquanto on), `resolved` (on → off), `offline` (→ indisponível), `online` (indisponível → conhecido) |
| `entity_id`, `name` | sensor de problema |
| `host`, `node_id` | máquina |
| `host_sensor` | `true` para o sensor Problem da própria máquina, `false` para um disco, um sistema de ficheiros, um vault… |
| `kind` | `host`, `disk`, `filesystem`, `vault`, `phone`, `job`, `system`, `gpu`… |
| `state`, `previous_state`, `issues`, `previous_issues` | valores novos e anteriores |
| `elapsed` | segundos passados no estado anterior (para `new_issue`: desde o início do problema) |
| `since` | início do novo estado (ISO 8601) |

Exemplo de ação:

```yaml
- action: notify.mobile_app_pixel
  data:
    title: "{{ title }}"
    message: "{{ message }}"
    data:
      priority: "{{ 'high' if severity == 'critical' else 'normal' }}"
```

Consulte [agent/README.md](../../agent/README.md) para a instalação, as entidades e o contrato MQTT.
