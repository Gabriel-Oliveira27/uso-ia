# Uso de IA

Quanto você já gastou do Claude Code e do Codex, na área de trabalho do KDE Plasma 6.

![O widget abrindo e fechando com um clique](imagens/abrindo.gif)

Ele mostra os limites de 5 horas e semanal de cada um e quando eles renovam. Fechado, ocupa uma faixa pequena. Um clique abre o resto.

**Este projeto foi feito por IA, para IA.** Uma pessoa pediu, testou no próprio computador e disse o que estava ruim. Agentes escreveram o código, os testes e esta página. A instalação segue a mesma ideia: o seu agente lê o [AGENTS.md](AGENTS.md) e configura tudo.

## Instalar com o seu agente

Cole no Claude Code ou no Codex:

```
Clone https://github.com/Gabriel-Oliveira27/uso-ia em uma pasta fixa, leia o AGENTS.md e instale o widget para mim.
```

Ele pergunta onde você quer o widget, instala e confere se os números chegaram.

## Instalar à mão

Precisa de KDE Plasma 6 e Python 3.9 ou mais novo. Não precisa de `sudo`.

```
git clone https://github.com/Gabriel-Oliveira27/uso-ia
cd uso-ia
python3 instalar.py --na-mesa --na-barra
```

| Opção | O que faz |
|---|---|
| `--na-mesa` | Põe o widget na área de trabalho |
| `--na-barra` | Põe o widget na barra |
| `--sem-recarregar` | Não mexe no Plasma que está aberto |
| `--remover` | Desfaz a instalação |

Sem opções, ele só instala, e você adiciona "Uso de IA" pelo menu de widgets. Para atualizar, rode `git pull` e o instalador de novo.

## Onde funciona

O que conta é o ambiente gráfico, não a distribuição.

| Sistema | Funciona? |
|---|---|
| Linux com KDE Plasma 6 | Sim. Testado no CachyOS com o Plasma 6.8 |
| Plasma 6 sem systemd | Instala, mas você adiciona o widget pelo menu e recarrega o Plasma |
| Linux com Plasma 5 | Não |
| GNOME, Cinnamon, XFCE, Hyprland | Não |
| Windows e macOS | Não |

## Ele se ajusta ao lugar

![Fechado, aberto, estreito, com um serviço só e na barra](imagens/widget.png)

- **Largo ou estreito:** os serviços ficam lado a lado ou empilhados, conforme a largura.
- **Barra:** mostra barrinhas com a porcentagem e abre o painel ao clicar. Há versões para barra fina e vertical.
- **Só um dos dois:** o serviço sem leitura não aparece.
- **Cores:** segue o seu tema. Laranja a partir de 70%, vermelho a partir de 90%.

## De onde vêm os números

| Serviço | Origem |
|---|---|
| Claude Code | A linha de status, que recebe os limites a cada resposta |
| Codex | Os registros de sessão em `~/.codex/sessions` |

Tudo é lido no seu computador. O widget não abre senha, token nem `auth.json`, e não envia nada para a internet.

Para receber os limites do Claude Code, o instalador ajusta a `statusLine` em `~/.claude/settings.json`. Ele guarda uma cópia do arquivo antes, e a linha de status que você já usava continua aparecendo.

## O que ele não faz

- O número só muda quando chega uma resposta no Claude Code ou no Codex deste computador. O gasto pelo site ou celular aparece na resposta seguinte.
- O Claude Code só informa os limites em contas por assinatura. Com chave de API, ele fica sem leitura.
- Quando um limite renova, aparece "n/d" até a próxima resposta.

## Mexer no código

```
coletor/uso-ia     lê os limites e guarda a última leitura
plasmoide/         o widget, em QML
instalar.py        instala, atualiza e remove
testes/            coletor, instalador e interface
```

```
python3 testes/test_projeto.py
QT_QPA_PLATFORM=offscreen /usr/lib/qt6/bin/qmltestrunner -input testes/tst_uso.qml
```

O caminho do `qmltestrunner` muda conforme a distribuição. As regras do projeto estão no [AGENTS.md](AGENTS.md).

## In English

A KDE Plasma 6 widget that shows your Claude Code and Codex 5-hour and weekly usage limits. Everything is read locally. Built by AI, for AI: ask your agent to clone this repository, read `AGENTS.md` and install it. The interface is in Brazilian Portuguese.

## Licença

[MIT](LICENSE). Os ícones vêm do [lobe-icons](https://github.com/lobehub/lobe-icons), também MIT.

Projeto independente, sem ligação com a Anthropic ou a OpenAI. Claude e Codex são marcas das respectivas empresas.
