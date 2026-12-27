# native/ — 引擎原生库替换件

这里存放需要在编译后覆盖引擎自带版本的原生库（目前只有 Linux 的 SDL2）。

## linux-x64/SDL2.so

**为什么需要替换**

引擎的原生 SDL2 来自 NuGet 包 `OpenRA-SDL2-CS`（`native/linux-x64/SDL2.so`），
构建时会被拷贝到 `engine/bin/SDL2.so`。那份上游预编译件**没有编译 ibus/fcitx 的
D-Bus 输入法后端**：二进制里没有 `SDL_ibus.c` / `SDL_fcitx.c` 的任何符号，也没有
链接 libdbus（`readelf -d` 只有 libm/libdl/libpthread/libc）。

而 SDL 2.32 的 `src/video/x11/SDL_x11keyboard.c` 中有一段逻辑：

```c
/* IBus resends some key events that were filtered by XFilterEvents
   when it is used via XIM which causes issues. Prevent this by forcing
   @im=none if XMODIFIERS contains @im=ibus. IBus can still be used via
   the DBus implementation, which also has support for pre-editing. */
if (env_xmods && SDL_strstr(env_xmods, "@im=ibus") != NULL)
    has_dbus_ime_support = SDL_TRUE;
if (env_xmods && SDL_strstr(env_xmods, "@im=fcitx") != NULL)
    has_dbus_ime_support = SDL_TRUE;
if (has_dbus_ime_support || !xkb_repeat)
    new_xmods = "@im=none";
X11_XSetLocaleModifiers(new_xmods);
```

也就是：只要 `XMODIFIERS` 含 `@im=ibus` 或 `@im=fcitx`，就**主动关闭 XIM**，
改由内置的 D-Bus 后端接管。上游那份 SDL2.so 恰好缺这个后端，于是
**XIM 被关闭 + D-Bus 后端不存在 = 没有任何输入法接收按键**：
游戏内输入框里拼音只会以英文字母原样显示，中文永远不上屏。

**这份文件是什么**

Debian `libsdl2-2.0-0` 2.32.4+dfsg-1 的 `libSDL2-2.0.so.0`，编入了
`SDL_DBUS` / `SDL_IBUS` 后端（含 `org.freedesktop.IBus`、
`org.freedesktop.IBus.InputContext`、`org.freedesktop.portal.IBus`、
`UpdatePreeditText`、`CommitText`、`SDL_IM_MODULE`）。效果：

- ibus 通过 D-Bus 直接与 SDL 通信：`CommitText → SDL_TEXTINPUT`、
  `UpdatePreeditText → SDL_TEXTEDITING`，预编辑串直接显示在输入框内（由
  `TextFieldWidget` 高亮绘制），不再依赖 ibus 自己的小窗；
- `SDL_IME_ProcessKeyEvent` 只在 `SDL_GetEventState(SDL_TEXTINPUT) == SDL_ENABLE`
  时被调用，而 `SDL_StartTextInput` / `SDL_StopTextInput` 恰好开关该状态 ——
  即**只有聚焦输入框时输入法才接管按键，离开输入框完全不吃键**。

```
md5     05ebe898d23debf600af2d9202b7a2f4
source  /usr/lib/x86_64-linux-gnu/libSDL2-2.0.so.0.3200.4
```

**谁来替换**

- 根 `Makefile` 的 `all` 目标在编译完成后调用 `./apply-sdl2-ime.sh`；
- `launch-game.sh` 在启动前再校正一次（带 `--quiet`，无变更时不输出），
  这样即使只用 `dotnet build` 而没走 `make`，也不会把 IME 弄坏。

两者都把本文件覆盖到 `engine/bin/SDL2.so`（`engine/bin` 被 gitignore，属于构建产物）。
脚本也支持手动执行：`./apply-sdl2-ime.sh [-q]`。

**恢复引擎原状**

```sh
cp -p ~/.nuget/packages/openra-sdl2-cs/1.0.42/native/linux-x64/SDL2.so engine/bin/SDL2.so
```

版本号跟随 `OpenRA.Mods.CA` 所在解决方案对 `OpenRA-SDL2-CS` 的引用
（见 `engine/OpenRA.Platforms.Default/OpenRA.Platforms.Default.csproj`）。

**更新这份文件**（例如系统 SDL2 升级后）

```sh
cp -pL /usr/lib/x86_64-linux-gnu/libSDL2-2.0.so.0 native/linux-x64/SDL2.so
```

**Windows / macOS**

本目录只覆盖 Linux x64。Windows 的 `SDL2.dll` 走系统 IME（不依赖这里的
D-Bus 后端），macOS 输入法由 SDL 的 Cocoa 后端处理，均无需替换。
