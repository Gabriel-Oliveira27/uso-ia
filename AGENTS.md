# Guia para o agente

Este projeto foi feito por IA, para IA: a instalação foi pensada para você conduzir. É um widget do KDE Plasma 6 que mostra os limites de 5 horas e semanal do Claude Code e do Codex.

Se a pessoa pediu para instalar, siga os passos abaixo. Responda no idioma dela.

## Instalar

1. Confira os requisitos: `plasmashell --version` precisa ser 6 ou maior, e `kpackagetool6` e `python3` precisam existir. Se faltar algo, avise e pare.
2. Pergunte onde a pessoa quer o widget: área de trabalho, barra ou os dois.
3. Avise que a barra pode piscar uma vez, sem fechar janelas.
4. Rode na raiz do projeto, só com as opções escolhidas:

   ```
   python3 instalar.py --na-mesa --na-barra
   ```

5. Confira com `python3 ~/.local/bin/uso-ia ler`. Cada serviço em uso deve ter `atualizado` com um número.
6. Conte o que mudou: o widget em `~/.local/share/plasma/plasmoids/local.uso-ia`, o coletor em `~/.local/bin/uso-ia` e a `statusLine` em `~/.claude/settings.json`, com cópia em `settings.json.antes-uso-ia`.

Rodar o instalador de novo é seguro: ele atualiza e não duplica o widget.

## Se algo não aparecer

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| Claude sem leitura | Nenhuma resposta desde a instalação | Mandar uma mensagem no Claude Code e esperar 30 segundos |
| Claude continua sem leitura | Conta por chave de API, que não informa limites | Explicar que não há o que mostrar |
| Codex sem leitura | Nenhuma sessão em `~/.codex/sessions` | Usar o Codex uma vez |
| Widget antigo depois de atualizar | O Plasma guarda o QML na memória | `systemctl --user restart plasma-plasmashell.service` |
| Erro no widget | QML | `journalctl --user -b -o cat \| grep uso-ia` |

## Remover

`python3 instalar.py --remover` tira tudo e devolve a linha de status anterior.

## Regras

- Não leia `auth.json`, token, senha nem o conteúdo das conversas.
- Não edite `settings.json` à mão se o instalador resolver. Se o arquivo estiver com erro, mostre o erro e pergunte antes de consertar.
- Não use `sudo`. Nada aqui precisa dele.

## Se for mexer no código

- `coletor/uso-ia` lê os limites. Uma sessão parada não pode trocar um número novo por um antigo.
- `plasmoide/contents/ui/Completo.qml` é o cartão, `Compacto.qml` é a barra, `Rosca.qml` e `Barra.qml` são os medidores e `formato.js` cuida dos textos.
- Nada de processo ligado o tempo todo nem animação contínua.
- As animações param quando a pessoa desliga os efeitos no sistema.
- Rode os dois testes do README antes de entregar.
