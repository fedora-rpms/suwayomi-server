#!/bin/sh
if [ "${1:-}" = "--open-webui" ]; then
    exec xdg-open http://127.0.0.1:4567/
fi

libexecdir='@LIBEXECDIR@'
export LD_PRELOAD="$libexecdir/catch_abort.so${LD_PRELOAD:+:$LD_PRELOAD}"
exec '@JAVA@' "$@" \
    -cp "$libexecdir/Suwayomi-Server.jar:$libexecdir/cron4j.jar" \
    suwayomi.tachidesk.MainKt
