#!/bin/bash
# Show a shield when a VPN interface (NordVPN / OpenVPN / WireGuard) is up
if ip -o link show up 2>/dev/null | grep -qE ': (tun[0-9]|nordlynx|wg[0-9])'; then
  echo "%{F#A6DA95}󰦝%{F-} vpn"
else
  echo "%{F#6E738D}󰦞 vpn%{F-}"
fi
