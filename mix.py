import os
import sys
from pydub import AudioSegment
import librosa
import numpy as np

# Функция для безопасного пути
def get_file_path(prompt):
    path = input(prompt).strip().strip('"').strip("'")
    # убираем лишние обратные слэши
    path = path.replace("\\", "")
    if not os.path.isfile(path):
        print(f"❌ Файл не найден: {path}")
        sys.exit(1)
    return path

# Улучшенная генерация метронома с более точными щелчками
def generate_metronome(bpm, duration_ms, sample_rate=44100):
    # Более короткий и четкий щелчок (5 мс вместо 30 мс)
    click_duration = 0.005  # 5 миллисекунд
    freq = 800  # частота щелчка в Гц
    
    # Генерируем импульсный щелчок для лучшей точности
    samples_count = int(sample_rate * click_duration)
    t = np.linspace(0, click_duration, samples_count, False)
    
    # Создаем экспоненциально затухающий синусоидальный сигнал
    envelope = np.exp(-t * 1000)  # Быстрое затухание
    samples = (np.sin(2 * np.pi * freq * t) * envelope * 32767).astype(np.int16)
    
    click = AudioSegment(samples.tobytes(), frame_rate=sample_rate, sample_width=2, channels=1)
    
    # Точное вычисление интервала между ударами
    beat_interval_ms = 60000.0 / bpm
    
    # Создаем тихую дорожку нужной длительности
    track = AudioSegment.silent(duration=duration_ms, frame_rate=sample_rate)
    
    # Точная вставка щелчков в правильные позиции
    position = 0
    while position < duration_ms:
        if position + len(click) <= duration_ms:
            # Вставляем щелчок в точную позицию
            track = track.overlay(click, position=position)
        position += beat_interval_ms
    
    return track

# Улучшенное определение темпа с возможностью ручной коррекции
def get_bpm_with_fallback(audio_path):
    print("🎵 Определяю темп аудио...")
    
    # Загружаем аудио для анализа темпа
    y, sr = librosa.load(audio_path, duration=30)  # Анализируем первые 30 секунд для скорости
    
    # Пытаемся определить темп несколькими способами
    try:
        # Основное определение темпа с улучшенными параметрами
        tempo, beats = librosa.beat.beat_track(y=y, sr=sr, hop_length=512, start_bpm=120, tightness=100)
        
        # Преобразуем tempo в число, если это массив
        if hasattr(tempo, '__len__'):
            detected_bpm = float(tempo[0])
        else:
            detected_bpm = float(tempo)
            
        print(f"📊 Автоматически определённый темп: {detected_bpm:.2f} BPM")
        
        # Спрашиваем пользователя, хочет ли он использовать автоматическое определение
        use_auto = input("Использовать автоматически определённый темп? (Y/n): ").strip().lower()
        
        if use_auto == 'n' or use_auto == 'no':
            manual_bpm = float(input("Введите точный темп в BPM: "))
            print(f"✅ Используется ручной темп: {manual_bpm:.2f} BPM")
            return manual_bpm
        else:
            print(f"✅ Используется автоматически определённый темп: {detected_bpm:.2f} BPM")
            return detected_bpm
            
    except Exception as e:
        print(f"⚠️  Ошибка при автоматическом определении темпа: {e}")
        manual_bpm = float(input("Введите темп вручную (BPM): "))
        print(f"✅ Используется ручной темп: {manual_bpm:.2f} BPM")
        return manual_bpm

# Основной код
def main():
    # Путь к минусовке
    playback_path = get_file_path("Введите путь к файлу с минусовкой: ")
    
    # Формат вывода
    output_format = input("В каком формате сохранить (mp3 или wav)? ").strip().lower()
    if output_format not in ["mp3", "wav"]:
        print("Ошибка: можно выбрать только mp3 или wav")
        sys.exit(1)
    
    # Определяем BPM с улучшенной точностью
    bpm = get_bpm_with_fallback(playback_path)
    
    # Загружаем минусовку
    print("🔊 Загружаю минусовку...")
    playback = AudioSegment.from_file(playback_path).set_channels(1)
    duration_ms = len(playback)  # длина минусовки в миллисекундах
    sample_rate = playback.frame_rate  # получаем sample_rate исходной минусовки
    
    # Генерируем метроном с тем же sample_rate, что и исходная минусовка
    print("⏱️  Генерирую точный метроном...")
    metronome = generate_metronome(bpm, duration_ms, sample_rate)
    
    # Точное выравнивание по длине и sample_rate
    if len(metronome) != len(playback) or metronome.frame_rate != playback.frame_rate:
        # Обрезаем до минимальной длины
        min_length = min(len(playback), len(metronome))
        playback = playback[:min_length]
        metronome = metronome[:min_length]
        
        # Убеждаемся, что sample_rate совпадает
        if metronome.frame_rate != playback.frame_rate:
            metronome = metronome.set_frame_rate(playback.frame_rate)
    
    # Проверяем и выравниваем количество сэмплов вручную, если нужно
    playback_samples = playback.get_array_of_samples()
    metronome_samples = metronome.get_array_of_samples()
    
    if len(playback_samples) != len(metronome_samples):
        min_samples = min(len(playback_samples), len(metronome_samples))
        # Создаем новые аудиосегменты с одинаковым количеством сэмплов
        playback_samples = playback_samples[:min_samples]
        metronome_samples = metronome_samples[:min_samples]
        
        # Создаем новые аудиосегменты из выровненных сэмплов
        playback = AudioSegment(
            data=playback_samples.tobytes(),
            sample_width=playback.sample_width,
            frame_rate=playback.frame_rate,
            channels=1
        )
        metronome = AudioSegment(
            data=metronome_samples.tobytes(),
            sample_width=metronome.sample_width,
            frame_rate=metronome.frame_rate,
            channels=1
        )
    
    # Создаём стерео: Левый — минусовка, Правый — метроном
    print("🔄 Создаю стерео микс...")
    stereo_mix = AudioSegment.from_mono_audiosegments(playback, metronome)
    
    # Сохраняем с именем оригинального файла + "+click"
    original_filename = os.path.splitext(os.path.basename(playback_path))[0]
    output_path = f"{original_filename}+click.{output_format}"
    print(f"💾 Сохраняю файл как {output_path}...")
    stereo_mix.export(output_path, format=output_format)
    print(f"✅ Готово! Файл сохранён как {output_path}")

if __name__ == "__main__":
    main()
