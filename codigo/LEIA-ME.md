# Código das mudanças do rlvm PT-BR

As mudanças são aplicadas direto na `libapplication.so` dos APKs que já estavam no repositório. O rlvm não é recompilado do zero.

## Gerar os APKs
Precisa de Linux com `gcc`, `python3`, `openssl`, `unzip`, `readelf` e Zig 0.13.0 (https://ziglang.org/download/).

```bash
ZIG=/caminho/para/zig ./compilar.sh
```

O resultado fica em `saida/`.

## O que há aqui
- `hook_unico/`: código do APK único (menu de volume, visual escuro e escolha da fonte).
- `hook_separados/`: código dos três APKs separados (sem a escolha da fonte).
  - `hook.c`: as funções novas. `patch.py`: liga essas funções à biblioteca. `t.c`: teste no PC.
- `skin/`: imagens originais e escuras dos menus.
- `AndroidManifest.xml`: manifesto com as laterais pretas; `theme.py` é o script que o gerou.
- `montar.py`: monta cada APK (nome, fonte e manifesto). `assinar.py`: assina.
- `info.py`, `off.py`: leitura do nome do app e conferência do alinhamento.
- `originais/`: os APKs do repositório usados como base.
- `chave/`: chave de teste pública do Android (AOSP). Qualquer pessoa tem acesso a ela, então a assinatura não comprova a autoria.
- `emulacao/`: ferramentas de análise e simulação (Ghidra 12.2). Não são necessárias para gerar os APKs. A simulação da fonte usa cópias dos arquivos `GAMEEXE.INI` com os nomes `g_kanon.ini`, `g_air.ini` e `g_clannad.ini`, que não estão incluídas.

## Atenção
Os endereços em `hook.c` e `patch.py` valem só para esta `libapplication.so`. Com outra versão do rlvm, os scripts param com erro em vez de gerar um APK quebrado.

## Licença e código do rlvm
O rlvm usa a licença GPL; veja `LICENSE`. O código do rlvm em si não está nesta pasta:
- https://github.com/eglaysher/rlvm
- https://github.com/xyzz/rlvm-android
