# Установка на macOS

## Шаг 1: Установка ffmpeg

Откройте терминал и выполните команду:

```bash
brew install ffmpeg
```

Если у вас не установлен Homebrew, сначала установите его:

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

## Шаг 2: Клонирование репозитория

```bash
git clone https://github.com/MoteoDimassi/playback-metronome-generator.git
cd playback-metronome-generator
```

## Шаг 3: Установка Python зависимостей

```bash
pip3 install -r requirements.txt
```

## Шаг 4: Запуск приложения

```bash
python3 mix.py
```

## Советы по использованию

- Для ввода пути к файлу перетащите аудиофайл в окно терминала
- Приложение поддерживает форматы: mp3, wav, flac, m4a и другие популярные аудиоформаты
- Темп определяется автоматически, но вы можете ввести точное значение вручную
