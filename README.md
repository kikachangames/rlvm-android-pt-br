# O que é rlvm?

O rlvm (RealLive Virtual Machine) é uma reimplementação em código aberto da engine RealLive, usada nas visual novels da Key/VisualArt’s (Kanon, AIR, CLANNAD, Little Busters! etc).
Para maiores informações sobre as VNs suportadas e código fonte, acesse: https://github.com/eglaysher/rlvm.

# rlvm-android
Port do rlvm para Android. Maiores informações em: https://github.com/xyzz/rlvm-android.

# rlvm-android-pt-br
![AIR rodando no Android](img/air_tablet.jpg)

Modificação do port para facilitar a aplicação dos patches de tradução pt-br da [Zero Force Translations](https://zeroforcetranslations.wordpress.com/), [Taiyaki Club](https://taiyakiclub.wordpress.com/) e [Kikachan Games](https://kikachangames.github.io/projetos/).

## Implementações
- Um único apk para Kanon, AIR e CLANNAD: a fonte certa é escolhida de acordo com o jogo aberto.
- Fontes modificadas embutidas, para exibir a acentuação das traduções.
- Menu de volume dentro do jogo, com ajuste separado para música, vozes, efeitos sonoros e sons do sistema.
- Menus com visual escuro e laterais pretas.
- Janela de salvar/carregar em português: espaços vazios como "SEM DADOS", data no formato DD-MM-AA e numeração sem caracteres estranhos.
- Atualização de sdk (target 27) para rodar em versões mais atuais do Android.

## Jogos traduzidos suportados
- Kanon (Standard Edition - Tradução: Taiyaki Club)
- AIR (Standard Edition - Tradução: Kikachan Games)
- CLANNAD (Full Voice - Tradução: Zero Force Translations)

## Qual arquivo baixar?
Baixe o **`rlvm_target27_unico.apk`**. Ele roda as três VNs.

Se preferir um apk para cada jogo, também há versões dedicadas:

| Arquivo | Jogo |
|---|---|
| `rlvm_target27_unico.apk` | Kanon, AIR e CLANNAD |
| `rlvm_target27_kanon.apk` | Kanon |
| `rlvm_target27_air.apk` | AIR |
| `rlvm_target27_clannad.apk` | CLANNAD |

O Android só permite manter um desses apk instalado por vez.

## Como usar
- Instale o .apk.
- Nas configurações do Android, dê permissão para o rlvm acessar as pastas. Sem ela, o jogo pode não abrir ou não salvar.
- Abra o rlvm e selecione a pasta onde estão os arquivos do jogo com o patch previamente aplicado.

### Como ajustar o volume
1. Durante o jogo, abra o menu do sistema e toque em **Configurar volume** (o nome pode variar conforme o patch).
2. Escolha o que quer ajustar: Música, Vozes, Efeitos sonoros ou Sons do sistema.
3. Escolha o nível: Máximo, Alto, Médio, Baixo, Muito baixo, Mínimo ou Mudo.

## Compatibilidade
- Android 4.4 ou superior. A versão atual foi testada no Android 15.
- O rlvm é um aplicativo de 32 bits. Aparelhos que só aceitam aplicativos de 64 bits não conseguem rodá-lo.

## Observações
- Os saves ficam na pasta `.rlvm`, dentro da pasta de cada jogo. Antes de trocar de apk ou apagar os arquivos do jogo, faça uma cópia dela.
- Se o Android recusar a atualização por conflito com o aplicativo já instalado, desinstale a versão antiga do rlvm e instale a nova.

:warning: Abrir outras VNs com nossos apk modificados poderá ocasionar em erros nos textos, já que embutimos uma fonte com substituição de caracteres para suportar a acentuação em nossas traduções.

## Quero desenvolver minha própria versão do rlvm-android
Dê uma olhada em https://github.com/AndnixSH/APKToolGUI.
