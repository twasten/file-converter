# File Converter

Конвертер файлов, который работает прямо на вашем устройстве. Файлы **никуда не загружаются**:
вся конвертация идёт в браузере с помощью WebAssembly.

Его можно установить как приложение (PWA) на Windows, macOS, Linux, Android и iPhone.
После первого запуска он работает без интернета.

## Возможности
- Читает около **350 форматов**, сохраняет примерно в **210**.
- Перед сохранением показывает, как файл выглядит в каждом формате.
- Несколько файлов за раз; результат с несколькими файлами сохраняется в zip.
- Если прямого пути между форматами нет, конвертирует через промежуточный (например, HEIC → PNG → PDF).

| Тип | Примеры |
|---|---|
| Документы | PDF, DOCX, ODT, RTF, EPUB, FB2, HTML, Markdown, TXT (DOC — только чтение) |
| Таблицы | XLSX, ODS, CSV, TSV |
| Презентации | PPTX (PPT, ODP — только чтение) |
| Изображения | JPG, PNG, WebP, AVIF, GIF, TIFF, SVG, PSD, ICO; чтение HEIC и RAW камер |
| Аудио | MP3, WAV, FLAC, M4A, OGG, Opus, AIFF |
| Видео | MP4, WebM, MOV, MKV, AVI |
| 3D и CAD | STL, OBJ, GLB/glTF, 3MF, PLY, USDZ; чтение STEP, IGES, IFC, FBX, DAE, 3DS |
| Данные | JSON, YAML, TOML, XML, SQLite, Parquet |
| Карты | GeoJSON, GPX, KML/KMZ, TopoJSON |
| Прочее | шрифты (TTF, OTF, WOFF2), архивы (ZIP, 7z, TAR…), субтитры (SRT, VTT), контакты и календари (VCF, ICS) |

Полный список — кнопка «All file types» в приложении.

## Запуск локально
Нужен Python 3:
```bash
python tools/serve.py
```
Откройте http://localhost:8765. Открыть `index.html` двойным кликом не получится: браузеры
не разрешают страницам с `file://` загружать модули и фоновые потоки.

## Выкладка
Папка `web/` — готовый статический сайт без сборки. Его можно разместить на любом хостинге
статики с HTTPS: Vercel, Netlify, Cloudflare Pages, GitHub Pages.

**Vercel:** Add New → Project → выбрать репозиторий → Framework Preset: **Other**,
Root Directory: **web**, Build Command оставить пустым → Deploy.
Настройки заголовков кэширования уже лежат в `web/vercel.json`.

## Установка как приложения
- **Компьютер:** Chrome или Edge → значок «Установить» в адресной строке.
- **Android:** Chrome → ⋮ → «Установить приложение».
- **iPhone / iPad:** Safari → «Поделиться» → «На экран Домой».

Без интернета доступны форматы, которые уже хотя бы раз использовались онлайн:
тяжёлые части конвертеров скачиваются только при первом обращении к ним.

## Структура
```
web/
  index.html            страница
  ui.js                 интерфейс
  core.js               список форматов, определение типа файла, выбор пути конвертации
  worker.js             фоновый поток, в котором выполняется конвертация
  e/*.js                конвертеры по типам (pdf, docs, sheets, av, cad, …)
  a/**                  WebAssembly-модули и шрифты (FFmpeg, ImageMagick, OpenCascade, …)
  s/                    файлы-примеры
  sw.js                 service worker: офлайн-режим
  manifest.webmanifest  описание приложения для установки
  vercel.json           заголовки для Vercel
tools/
  serve.py              локальный сервер для разработки
  make_icons.py         генерация иконок
```

## Разработка
После изменения файлов в `web/` увеличьте `VERSION` в `web/sw.js` (например, `v2` → `v3`),
иначе установленные копии приложения продолжат показывать старую версию.

## Лицензии
Конвертация построена на открытых библиотеках: FFmpeg, ImageMagick, pdf.js, pdf-lib, SheetJS,
mammoth, three.js, OpenCascade (occt-import-js), sql.js, libarchive и других.
Версии, авторы и тексты их лицензий — в [`web/notices.txt`](web/notices.txt).
При распространении приложения этот файл нужно сохранять.
