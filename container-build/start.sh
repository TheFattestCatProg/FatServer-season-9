#!/bin/sh

FILES="banned-ips.json banned-players.json ops.json whitelist.json jvm.options server-props.overload"
DIRS="world logs EasyAuth"

umask 000

# Инициализация структуры в /data
cd /data
for i in $FILES; do [ -e "$i" ] || touch    "$i"; done
for i in $DIRS ; do [ -d "$i" ] || mkdir -p "$i"; done

# Очистка сначала того, что есть
cd /minecraft
for i in $FILES $DIRS; do rm -rf "$i"; done

# Создание symlinks
cd /minecraft
for i in $FILES $DIRS; do ln -s "/data/$i" "$i"; done

# Запуск
cd /minecraft
sh update-server-props.sh

exec java @jvm.options -jar launcher.jar --nogui
