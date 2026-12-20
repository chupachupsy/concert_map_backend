#!/bin/sh
# Печатает адрес этой машины для других устройств сети: на macOS — имя .local
# (не меняется вместе с IP), иначе IPv4; без сети — localhost.
# Имя в нижнем регистре: таким браузер передаёт его в Origin.
if command -v scutil >/dev/null 2>&1; then
  name=$(scutil --get LocalHostName 2>/dev/null | tr '[:upper:]' '[:lower:]')
  [ -n "$name" ] && { echo "$name.local"; exit 0; }
fi
ip=""
if command -v ipconfig >/dev/null 2>&1; then
  iface=$(route -n get default 2>/dev/null | awk '/interface:/{print $2}')
  # При включённом VPN маршрут по умолчанию идёт через utun без адреса в LAN.
  for i in $iface en0 en1; do
    ip=$(ipconfig getifaddr "$i" 2>/dev/null) && [ -n "$ip" ] && break
  done
elif command -v ip >/dev/null 2>&1; then
  ip=$(ip -4 route get 1.1.1.1 2>/dev/null | sed -n 's/.* src \([0-9.]*\).*/\1/p')
fi
echo "${ip:-localhost}"
