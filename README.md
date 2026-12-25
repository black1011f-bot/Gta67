# Gta67 — Android project

Это проект мобильной адаптации SanAndreasUnity для Gta67.

## Исходная основа

Игровой Unity-проект подключён как Git submodule:
- Upstream: https://github.com/in0finite/SanAndreasUnity
- Branch snapshot: dev
- Unity Editor: 2020.3.26f1
- License: MIT (оригинальный LICENSE находится внутри папки SanAndreasUnity)

Исходный проект уже содержит Android touch controls и UI scaling для мобильных экранов. В этом репозитории добавлены мобильные настройки Gta67 и сборочный сценарий Android.

## Получение проекта

Клонировать репозиторий с подмодулями:

```bash
git clone --recurse-submodules https://github.com/black1011f-bot/Gta67.git
```

Открыть папку `SanAndreasUnity` в Unity Hub с редактором **2020.3.26f1** и Android Build Support (SDK/NDK + OpenJDK).

## Android build

В GitHub Actions запустить workflow **Build Gta67 Android APK**. Для сборки требуется Unity Personal/Pro license. В настройках репозитория открой **Settings → Secrets and variables → Actions** и добавь секреты `UNITY_LICENSE`, `UNITY_EMAIL` и `UNITY_PASSWORD` (данные аккаунта Unity вводи только в GitHub Secrets, не отправляй их в чат). Инструкция GameCI: https://game.ci/docs/github/activation/. После успешной сборки APK появится в Artifacts и в GitHub Release.

Локально:
1. Клонировать с `--recurse-submodules`.
2. Выполнить `python ci/prepare_android.py`.
3. Открыть `SanAndreasUnity` в Unity 2020.3.26f1.
4. В Unity выбрать меню **Gta67 → Build Android APK**.

## Важно

- Это **игровой клиент/движок**, а не комплект оригинальных данных GTA: San Andreas.
- Оригинальные игровые файлы не входят в репозиторий и APK. Для запуска нужно самостоятельно использовать законно полученную копию GTA:SA и следовать инструкции upstream.
- Первая Android-сборка считается тестовой. Установка и производительность на Android 16 должны быть проверены на реальном устройстве.
- Мобильная версия ориентируется на горизонтальный экран, ARM64 и профиль производительности для среднего Android-устройства.

## Структура

- `SanAndreasUnity/` — upstream Unity project (submodule).
- `ci/prepare_android.py` — применение Gta67 Android settings перед сборкой.
- `.github/workflows/android.yml` — облачная сборка APK и публикация в GitHub Release.
