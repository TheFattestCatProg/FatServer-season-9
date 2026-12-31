# syntax=docker/dockerfile:1
FROM sutrira/openjdk-jre:25

# Git для бекапов
RUN apk add --no-cache git git-lfs

WORKDIR /minecraft

# Создание пользователя и подготовка директорий
RUN addgroup -S minecraft \
    && adduser -S -G minecraft -h /minecraft minecraft \
    && mkdir -p /data \
    && chown -R minecraft:minecraft /minecraft /data

# Инициализация файлов сервера
COPY --chown=minecraft:minecraft launcher.jar .
COPY --chown=minecraft:minecraft mods mods

USER minecraft
RUN java -jar launcher.jar --initSettings && rm -r EasyAuth

# Все остальные файлы
COPY --exclude=mods --exclude=launcher.jar --chown=minecraft:minecraft . .

# Чтобы гарантировано содержал eula=true
RUN printf 'eula=true\n' > eula.txt

EXPOSE 25565/tcp 25565/udp 25575/tcp
CMD [ "sh", "/minecraft/start.sh" ]
