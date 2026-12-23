# dotfiles

Конфигурация рабочего окружения niri для Wayland-десктопа.

## Содержимое

- `niri/config.kdl` — конфигурация [niri](https://github.com/niri-wm/niri):
  раскладка `us,ru`, бинды, правила окон, анимации, автозапуск
- `waybar/config_niri.json`, `waybar/style.css` — панель Waybar
- `waybar/weather-openmeteo.py` — модуль погоды через Open-Meteo
- `alacritty/alacritty.toml` — настройки терминала
- `fuzzel/fuzzel.ini` — настройки лаунчера
- `swaync/config.json`, `swaync/style.css` — центр уведомлений

## Требования

- niri 26.04+
- Для панели и погоды: `waybar` (с поддержкой Niri), `python3`, `fuzzel`, шрифты
  `JetBrainsMono Nerd Font` и `Font Awesome 7 Free`
- Утилиты для автозапуска и биндов: `alacritty`, `swaylock`, `swaync`,
  `brightnessctl`, `playerctl`, `wireplumber`, `wl-clipboard`, `cliphist`,
  `swww`, `xwayland-satellite`, `gnome-keyring`
- `xwayland-satellite` нужен только для X11-приложений: niri 25.08+ запускает
  его сам, отдельный `spawn-at-startup`/systemd-юнит включать не нужно

## Установка

```sh
git clone https://github.com/kosar33/dotfiles.git ~/dotfiles
mkdir -p ~/.config/niri ~/.config/waybar
ln -sf ~/dotfiles/niri/config.kdl ~/.config/niri/config.kdl
ln -sf ~/dotfiles/waybar/config_niri.json ~/.config/waybar/config_niri.json
ln -sf ~/dotfiles/waybar/style.css ~/.config/waybar/style.css
ln -sf ~/dotfiles/waybar/weather-openmeteo.py ~/.config/waybar/weather-openmeteo.py
mkdir -p ~/.config/alacritty ~/.config/fuzzel ~/.config/swaync
ln -sf ~/dotfiles/alacritty/alacritty.toml ~/.config/alacritty/alacritty.toml
ln -sf ~/dotfiles/fuzzel/fuzzel.ini ~/.config/fuzzel/fuzzel.ini
ln -sf ~/dotfiles/swaync/config.json ~/.config/swaync/config.json
ln -sf ~/dotfiles/swaync/style.css ~/.config/swaync/style.css
niri validate
```

## Применение

Niri перечитывает конфигурацию при сохранении файла. Перезагрузить вручную:

```sh
niri msg action load-config-file
```

Waybar перезапустить:

```sh
pkill waybar; waybar -c ~/.config/waybar/config_niri.json &
```

## Подсказка по горячим клавишам

- Открыть: `Super+Shift+/` (`Mod+Shift+Slash`, `Mod` = `Super`)
- Из терминала: `niri msg action show-hotkey-overlay`
- Закрывается любым нажатием клавиши, кликом мыши или прокруткой

Подписи задаются свойством `hotkey-overlay-title="..."` на биндах в
`niri/config.kdl`; `hotkey-overlay-title=null` скрывает действие из подсказки.

## Погода

Модуль Waybar `custom/weather` получает текущую погоду с Open-Meteo. Город
в репозитории не задан: при первом запуске отображается `Город`, нажмите по
нему (или ПКМ), введите название города и выберите вариант из `fuzzel`.
Координаты сохраняются локально в `~/.config/waybar/open-meteo-location.json`
с правами 600. Данные обновляются каждые 5 минут, при отсутствии сети
показываются сохранённые данные. Требуется доступ в интернет.
