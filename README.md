# pygitstats

**Русский** | [English](./README.en.md)

> инструмент для мейнтейнеров опенсорса. метрики репозитория одной командой.

## что это

ты мейнтейнишь опенсорс? знаешь эти вопросы:

- кто реально тащит проект, а кто разово зашёл?
- если Вася пропадёт — проект встанет?
- какой PR висит дольше всех?

**pygitstats** отвечает на них. быстро и без лишней магии.

## установка

```bash
pip install pygitstats
```

или из сорсов:

```bash
git clone https://github.com/minam67889-bit/pygitstats.git
cd pygitstats
pip install -e ".[dev]"
```

## быстрый старт

```bash
cd ~/projects/твой-репозиторий
pygitstats scan
```

увидишь:

```
  коммитов        1,247
  контрибьюторов    23
  активных (30д)     5
  bus factor         2    ← если двое уйдут — проект встанет
  коммитов/день     4.2
  самый активный   @ivanov (340 коммитов, 27.3%)
```

## команды

| команда | что даёт |
|---------|----------|
| `pygitstats scan` | полный анализ |
| `pygitstats bus-factor` | bus factor — кто держит проект |
| `pygitstats changelog` | changelog из conventional commits |
| `pygitstats report --fmt html` | красивый HTML-отчёт |
| `pygitstats report --fmt json` | для CI/CD |

## для codex for oss

проект написан для участия в программе
[OpenAI Codex for OSS](https://openai.com/ru-RU/form/codex-for-oss).

мейнтейнеры заслуживают хорошие инструменты. pygitstats — один из них.

MIT.
