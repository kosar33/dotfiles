# dotfiles

Мои конфигурационные файлы для Linux-десктопа.

## Содержимое

- `niri/` — конфигурация тайлового Wayland-компоситора [niri](https://github.com/YaLTeR/niri)
  - `config.kdl` — основной конфиг (раскладка, бинды, правила окон, анимации, автозапуск)
  - `hotkey-overlay.kdl` — русская справка по горячим клавишам для оверлея

## Установка

```sh
ln -sf ~/dotfiles/niri/config.kdl ~/.config/niri/config.kdl
ln -sf ~/dotfiles/niri/hotkey-overlay.kdl ~/.config/niri/hotkey-overlay.kdl
```

Файлы очищены от персональных данных (пути, имена хостов, токены и т.п.).
