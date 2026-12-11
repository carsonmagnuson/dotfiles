#!/bin/bash
# VPN shield for waybar (NordVPN / OpenVPN / WireGuard interfaces)
if ip -o link show up 2>/dev/null | grep -qE ': (tun[0-9]|nordlynx|wg[0-9])'; then
  echo '{"text": "󰦝 vpn", "class": "on", "tooltip": "VPN connected"}'
else
  echo '{"text": "󰦞 vpn", "class": "off", "tooltip": "VPN off"}'
fi
