# Guia para o agente

Este projeto foi feito por IA, para IA: a instalação foi pensada para você conduzir. Ele mostra os limites de 5 horas e semanal do Claude Code e do Codex. No KDE Plasma 6 é um widget. No Windows, no macOS e nos outros Linux é um aplicativo em janela própria.

Se a pessoa pediu para instalar, siga os passos abaixo. Responda no idioma dela.

## Instalar

1. Descubra o caminho:

   | Sistema | Caminho | Requisitos |
   |---|---|---|
   | Linux com `plasmashell --version` 6 ou maior | Widget | `kpackagetool6` e Python 3.9 |
   | Windows, macOS ou outro Linux | Aplicativo | Python 3.10. No Debian e no Ubuntu, também o `python3-venv` |

   Se faltar algo, avise e pare.
2. Pergunte a preferência. No widget: área de trabalho, barra ou os dois. No aplicativo: se ele deve abrir junto com o sistema.
3. Avise o que vai acontecer. No widget, a barra pode piscar uma vez. No aplicativo, ele baixa cerca de 100 MB na primeira vez.
4. Rode na raiz do projeto, só com as opções escolhidas:

   ```
   python3 instalar.py --na-mesa --na-barra     # Plasma 6
   python3 instalar.py --abrir-junto            # macOS e outros Linux
   py instalar.py --abrir-junto                 # Windows
   ```

5. Confira com `python3 ~/.local/bin/uso-ia ler`. No Windows, use `~/.local/bin/uso-ia.cmd ler`. Cada serviço em uso deve ter `atualizado` com um número.
6. Conte o que mudou:
   - o coletor em `~/.local/bin/uso-ia`;
   - a `statusLine` em `~/.claude/settings.json`, com cópia em `settings.json.antes-uso-ia`;
   - o widget em `~/.local/share/plasma/plasmoids/local.uso-ia`, ou o aplicativo na pasta que o instalador mostrou.

Rodar o instalador de novo é seguro: ele atualiza e não duplica o widget.

## Se algo não aparecer

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| Claude sem leitura | Nenhuma resposta desde a instalação | Mandar uma mensagem no Claude Code e esperar 30 segundos |
| Claude continua sem leitura | Conta por chave de API, que não informa limites | Explicar que não há o que mostrar |
| Codex sem leitura | Nenhuma sessão em `~/.codex/sessions` | Usar o Codex uma vez |
| Widget antigo depois de atualizar | O Plasma guarda o QML na memória | `systemctl --user restart plasma-plasmashell.service` |
| Erro no widget | QML | `journalctl --user -b -o cat \| grep uso-ia` |
| Aplicativo não abre | Erro ao iniciar | Rodar `aplicativo/uso_ia.py` com o Python da pasta `venv`, na pasta de instalação, e ler o erro |
| Sem ícone ao lado do relógio | O GNOME não mostra ícones sem extensão | Usar o botão direito na janela |

## Remover

`python3 instalar.py --remover` tira tudo e devolve a linha de status anterior.

## Regras

- Não leia `auth.json`, token, senha nem o conteúdo das conversas.
- Não edite `settings.json` à mão se o instalador resolver. Se o arquivo estiver com erro, mostre o erro e pergunte antes de consertar.
- Não use `sudo`. Nada aqui precisa dele.

## Se for mexer no código

- `coletor/uso-ia` lê os limites. Uma sessão parada não pode trocar um número novo por um antigo.
- `plasmoide/contents/ui/Completo.qml` é o cartão, `Compacto.qml` é a barra, `Rosca.qml` e `Barra.qml` são os medidores e `formato.js` cuida dos textos.
- `aplicativo/` abre o mesmo `Completo.qml`. A pasta `pecas` imita só as partes do Plasma que ele usa: se usar uma parte nova, acrescente lá.
- O widget não pode ter processo ligado o tempo todo. Nada de animação contínua em nenhum dos dois.
- No Windows, a linha de status pode rodar no Git Bash ou no PowerShell. O comando precisa servir nos dois.
- No widget, as animações param quando a pessoa desliga os efeitos do Plasma.
- Rode os testes do README antes de entregar. O GitHub repete em Windows, macOS e Ubuntu.
- A `main` só muda por pull request, e quem aceita é o dono do projeto.
