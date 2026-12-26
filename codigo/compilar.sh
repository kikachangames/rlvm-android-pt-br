#!/usr/bin/env bash
# uso: ZIG=/caminho/zig ./compilar.sh     (gera tudo em saida/)
set -eu
cd "$(dirname "$0")"; ZIG="${ZIG:-zig}"; D=$PWD
test ! -e saida || { echo "Apague ou renomeie a pasta saida/ antes de gerar de novo."; exit 1; }
for v in unico separados; do
  O=$D/saida/lib_$v; mkdir -p "$O/in"
  (cd hook_$v && gcc -g -fsanitize=address,undefined -Wno-attributes t.c -o "$O/t" && cd "$O" && ./t | tail -1)
  "$ZIG" cc -target thumb-linux-musleabi -mcpu=cortex_a8 -mfloat-abi=soft -Os -fPIC -ffreestanding -fno-builtin -fno-stack-protector -fno-sanitize=undefined -fno-unwind-tables -fno-asynchronous-unwind-tables -fvisibility=hidden -Wall -c hook_$v/hook.c -o "$O/hook.o"
  "$ZIG" ld.lld -T hook_$v/l.ld -e h_std_ui --no-dynamic-linker "$O/hook.o" -o "$O/hook.elf"
  if readelf -SW "$O/hook.elf" | grep -qE '\.bad|\.rel'; then echo "secao proibida no hook"; exit 1; fi
  "$ZIG" objcopy -O binary "$O/hook.elf" "$O/hook.bin"
  unzip -p originais/rlvm_target_27_air.apk lib/armeabi-v7a/libapplication.so > "$O/in/libapplication.so"
  H=$(readelf -sW "$O/hook.elf" | awk '{v[$8]=$2}END{print v["h_std_ui"],v["h_receive"],v["h_main_menu"],v["h_white"],v["h_font"]}')
  (cd "$O" && python3 "$D/hook_$v/patch.py" $H)
done
for g in unico kanon air clannad; do echo "== $g"; python3 montar.py $g; python3 off.py saida/rlvm_target27_$g.apk; done
