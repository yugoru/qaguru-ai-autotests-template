#!/bin/sh
# Пересоздать симлинк .gigacode/skills -> ../.agents/skills (Claude Code читает скиллы только из .gigacode/skills).
# Нужно, если репозиторий скачан архивом или симлинк превратился в обычный файл.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/.gigacode"
if [ -L skills ]; then rm skills; elif [ -e skills ]; then echo "Убираю .gigacode/skills (не симлинк)"; rm -rf skills; fi
ln -s ../.agents/skills skills
echo "Готово: .gigacode/skills -> $(readlink skills)"
ls skills
