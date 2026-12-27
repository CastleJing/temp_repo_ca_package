#!/bin/sh
#
# 用 native/linux-x64/SDL2.so 覆盖引擎 bin 目录里的 SDL2.so。
#
# 原因：引擎的原生 SDL2 由 NuGet 包 OpenRA-SDL2-CS 提供，每次构建都会被拷贝到
# engine/bin/SDL2.so；而那份预编译件没有编译 ibus/fcitx 的 D-Bus 输入法后端，
# 同时 SDL 2.32 见到 XMODIFIERS 里的 "@im=ibus"/"@im=fcitx" 就会主动关闭 XIM
# （见 src/video/x11/SDL_x11keyboard.c），结果输入法完全收不到按键、中文打不出来。
# 详见 native/README.md。
#
# 由根 Makefile 的 all 目标在编译结束后调用，也由 launch-game.sh 在启动前校正
# （启动路径带 -q：只在真正发生替换时输出一行）。也可以手动执行。
set -o errexit || exit $?

QUIET=0
case "${1:-}" in
	-q | --quiet)
		QUIET=1
		;;
esac

say() {
	if [ "${QUIET}" != "1" ]; then
		echo "$@"
	fi
}

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)

case "$(uname -s)-$(uname -m)" in
	Linux-x86_64) ;;
	*)
		say "apply-sdl2-ime: 跳过（$(uname -s)/$(uname -m) 没有对应的预编译 SDL2）"
		exit 0
		;;
esac

SRC="${ROOT}/native/linux-x64/SDL2.so"
if [ ! -f "${SRC}" ]; then
	say "apply-sdl2-ime: 找不到 ${SRC}，保持引擎自带 SDL2 不变。"
	exit 0
fi

# 与 Makefile 相同的取值顺序：user.config 优先于 mod.config
ENGINE_DIR=$(cat "${ROOT}/user.config" "${ROOT}/mod.config" 2> /dev/null \
	| awk -F= '/^ENGINE_DIRECTORY/ { gsub(/"/, "", $2); print $2; exit }')
[ -n "${ENGINE_DIR}" ] || ENGINE_DIR="./engine"

DST="${ROOT}/${ENGINE_DIR}/bin/SDL2.so"

if [ -f "${DST}" ] && cmp -s "${SRC}" "${DST}"; then
	say "apply-sdl2-ime: ${DST} 已经是带 ibus D-Bus 后端的版本，无需替换。"
	exit 0
fi

mkdir -p "$(dirname -- "${DST}")"
cp "${SRC}" "${DST}"
echo "apply-sdl2-ime: 已用 native/linux-x64/SDL2.so 替换 ${DST}"
