# Uso de IA

Quanto você já gastou do Claude Code e do Codex, sempre à vista. É um widget no KDE Plasma 6 e um aplicativo pequeno no Windows, no macOS e nos outros Linux.

![O widget abrindo e fechando com um clique](imagens/abrindo.gif)

Ele mostra os limites de 5 horas e semanal de cada um e quando eles renovam. Fechado, ocupa uma faixa pequena. Um clique abre o resto.

**Este projeto foi feito por IA, para IA.** Uma pessoa pediu, testou no próprio computador e disse o que estava ruim. Agentes escreveram o código, os testes e esta página. A instalação segue a mesma ideia: o seu agente lê o [AGENTS.md](AGENTS.md) e configura tudo.

## Instalar com o seu agente

Cole no Claude Code ou no Codex:

```
Clone https://github.com/Gabriel-Oliveira27/uso-ia em uma pasta fixa, leia o AGENTS.md e instale para mim.
```

Ele descobre o seu sistema, pergunta o que você prefere, instala e confere se os números chegaram.

## Instalar à mão

Precisa do Python. O instalador descobre o seu sistema e escolhe entre o widget e o aplicativo. Não precisa de `sudo` nem de administrador.

No Linux e no macOS:

```
git clone https://github.com/Gabriel-Oliveira27/uso-ia
cd uso-ia
python3 instalar.py --na-mesa --na-barra
```

No Windows:

```
git clone https://github.com/Gabriel-Oliveira27/uso-ia
cd uso-ia
py instalar.py --abrir-junto
```

| Opção | O que faz |
|---|---|
| `--na-mesa` | Plasma 6: põe o widget na área de trabalho |
| `--na-barra` | Plasma 6: põe o widget na barra |
| `--abrir-junto` | Aplicativo: abre junto com o sistema |
| `--aplicativo` | Usa o aplicativo mesmo no Plasma 6 |
| `--so-coletor` | Instala só o leitor e a linha de status do Claude Code |
| `--sem-recarregar` | Não recarrega o Plasma nem abre o aplicativo |
| `--remover` | Desfaz a instalação |

Para atualizar, rode `git pull` e o instalador de novo.

## Onde funciona

| Sistema | O que você recebe | Python |
|---|---|---|
| Linux com KDE Plasma 6 | Widget na área de trabalho e na barra | 3.9 |
| Windows 10 e 11 | Aplicativo em janela própria | 3.10 |
| macOS 14.4 ou mais novo | Aplicativo em janela própria | 3.10 |
| GNOME, Cinnamon, XFCE, Hyprland, Plasma 5 | Aplicativo em janela própria | 3.10 |

O aplicativo usa os mesmos arquivos de tela do widget. Um clique abre e fecha, arrastar move, puxar a borda direita muda a largura e o botão direito mostra as opções. Na primeira instalação, ele baixa cerca de 100 MB do Qt.

![O aplicativo no Windows: aberto, fechado no tema escuro e estreito](imagens/aplicativo.png)

O widget foi testado no CachyOS com o Plasma 6.8. O aplicativo é novo: passa nos testes automáticos em Windows, macOS e Ubuntu, mas ainda foi pouco usado no dia a dia.

- **Wayland:** o sistema decide onde a janela abre, então ela não volta para o lugar em que você deixou.
- **GNOME:** o ícone ao lado do relógio só aparece com a extensão AppIndicator. O botão direito na janela mostra as mesmas opções.

## Ele se ajusta ao lugar

![Fechado, aberto, estreito, com um serviço só e na barra](imagens/widget.png)

- **Largo ou estreito:** os serviços ficam lado a lado ou empilhados, conforme a largura.
- **Barra do Plasma:** mostra barrinhas com a porcentagem e abre o painel ao clicar. Há versões para barra fina e vertical.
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
aplicativo/        a janela para os outros sistemas, que usa a mesma interface
instalar.py        instala, atualiza e remove
testes/            coletor, instalador, interface e aplicativo
```

A `main` só muda por pull request. Para a sua própria versão, faça um fork e mude à vontade: a licença permite.

```
python3 testes/test_projeto.py
QT_QPA_PLATFORM=offscreen /usr/lib/qt6/bin/qmltestrunner -input testes/tst_uso.qml
python3 testes/test_aplicativo.py
```

O caminho do `qmltestrunner` muda conforme a distribuição, e o teste do aplicativo precisa do pacote `PySide6-Essentials`. As regras do projeto estão no [AGENTS.md](AGENTS.md).

## In English

Shows your Claude Code and Codex 5-hour and weekly usage limits: a widget on KDE Plasma 6, a small desktop app on Windows, macOS and other Linux desktops. Everything is read locally. Built by AI, for AI: ask your agent to clone this repository, read `AGENTS.md` and install it. The interface is in Brazilian Portuguese.

## Licença

[MIT](LICENSE). Os ícones vêm do [lobe-icons](https://github.com/lobehub/lobe-icons), também MIT.

Projeto independente, sem ligação com a Anthropic ou a OpenAI. Claude e Codex são marcas das respectivas empresas.
