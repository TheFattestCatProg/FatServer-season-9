#!/bin/sh

tmp="server.properties.tmp"

awk '
FILENAME == ARGV[1] {
    if ($0 ~ /^[[:space:]]*[#!]/) next
    p = index($0, "=")
    if (p) {
        key = substr($0, 1, p-1)
        sub(/^[[:space:]]+/, "", key)
        sub(/[[:space:]]+$/, "", key)
        overrides[key] = substr($0, p+1)
    }
    next
}
{
    p = index($0, "=")
    if (p) {
        key = substr($0, 1, p-1)
        sub(/^[[:space:]]+/, "", key)
        sub(/[[:space:]]+$/, "", key)
        if (key in overrides) {
            print substr($0, 1, p) overrides[key]
            next
        }
    }
    print
}
' server-props.overload server.properties > "$tmp"

mv "$tmp" server.properties
