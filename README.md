# dotfiles

Мои конфигурационные файлы для Linux-десктопа.

## Содержимое

- `niri/config.kdl` — конфигурация тайлового Wayland-компоситора [niri](https://github.com/niri-wm/niri):
  ввод и раскладка (`us,ru`, переключение `Win+Space`), бинды, правила окон,
  анимации, автозапуск. Проверено на niri 26.04.

## Требования

- niri 26.04+ (`niri --version`), сессия Wayland
- Утилиты из автозапуска/биндов (нужны только те, что вы реально используете):
  `alacritty`, `fuzzel`, `swaylock`, `swaync`, `waybar`, `brightnessctl`,
  `playerctl`, `wireplumber` (`wpctl`), `wl-clipboard` (`wl-paste`),
  `cliphist`, `swww`, `xwayland-satellite`, `gnome-keyring`
- Для `waybar` нужен отдельный файл `~/.config/waybar/config_niri.json` —
  он в этот репозиторий не входит
- Обложка `~/Pictures/wp.png` для `swww img` (если файла нет — уберите строку
  из автозапуска)
- Строка `output "VGA-1" { ... }` в начале `config.kdl` — под конкретный
  монитор; на другой машине её нужно убрать или заменить под своё железо

## Установка

```sh
git clone https://github.com/kosar33/dotfiles.git ~/dotfiles
mkdir -p ~/.config/niri
ln -sf ~/dotfiles/niri/config.kdl ~/.config/niri/config.kdl
```

Проверка синтаксиса:

```sh
niri validate
```

Должно вывести `config is valid`.

## Как применить

Niri перечитывает конфиг автоматически при сохранении файла. Вручную
перезагрузить его можно так:

```sh
niri msg action load-config-file
```

Часть изменений (например, `prefer-no-csd` или переменные окружения)
применяется только к заново запущенным приложениям, а некоторые — после
перезапуска сессии: выйти из niri (`Super+Shift+E`) и войти снова.

## Подсказка по горячим клавишам (hotkey overlay)

- Открыть/показать: `Super+Shift+/` (в конфиге `Mod+Shift+Slash`, где
  `Mod` = `Super` = клавиша Windows).
- Из терминала: `niri msg action show-hotkey-overlay`
- Закрывается любым нажатием клавиши, кликом мыши или прокруткой.
- Автопоказ при старте отключён опцией `hotkey-overlay { skip-at-startup }`.

Содержимое подсказки:

- Подписи на русском задаются свойством `hotkey-overlay-title="..."` на бинде
  в `config.kdl`, например:
  `Mod+Q hotkey-overlay-title="Закрыть окно" { close-window; }`
- `hotkey-overlay-title=null` скрывает действие из подсказки.
- `hotkey-overlay { hide-not-bound }` скрывает действия, не привязанные
  ни к одной клавише.

В niri 26.04 подсказка рисуется в один столбец; поддержки двух столбцов
нет. Чтобы список помещался по высоте на одном мониторе 1280x1024, в
`config.kdl` скрыты 8 мониторных биндов (`focus-monitor-*`,
`move-column-to-monitor-*`, `hotkey-overlay-title=null`). При подключении
второго монитора можно вернуть им подписи вместо `null`.

Отдельный файл `hotkey-overlay.kdl` niri не читает — на подсказку он не
влияет (из репозитория он убран).
