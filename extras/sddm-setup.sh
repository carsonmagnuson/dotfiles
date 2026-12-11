#!/bin/bash
# One-time login-screen setup (run: sudo ./extras/sddm-setup.sh). Afterwards `rice apply` re-themes the
# login screen itself (colours + each monitor's wallpaper) with no sudo: the theme lives in
# /var/lib/rice-sddm, owned by you, and /usr/share/sddm/themes/rice points at it.
# Needs: yay -S catppuccin-sddm-theme-macchiato
set -e
[ "$EUID" -eq 0 ] || { echo "run with sudo"; exit 1; }
user=${SUDO_USER:?run with sudo from your own account}
theme=$(ls /usr/share/sddm/themes | grep -i 'catppuccin.*macchiato' | grep -m1 mauve || ls /usr/share/sddm/themes | grep -m1 -i 'catppuccin.*macchiato') || { echo "catppuccin sddm theme not installed"; exit 1; }
base=/var/lib/rice-sddm
mkdir -p "$base"
rm -rf "$base/src"; cp -r "/usr/share/sddm/themes/$theme" "$base/src"
sed -i 's/^Name=.*/Name=rice (3 monitors)/' "$base/src/metadata.desktop"
chown -R "$user:" "$base"; chmod 755 "$base"
ln -sfn "$base/theme" /usr/share/sddm/themes/rice
rm -rf /usr/share/sddm/themes/catppuccin-gojo          # old copy from the first version of this script
# rotate the portrait monitors on the login screen too (same xrandr line as i3's display_setup.sh)
cat > /usr/share/sddm/scripts/Xsetup <<'XS'
#!/bin/sh
# Xsetup - run as root before the login dialog appears
xrandr \
  --output DP-0   --primary --mode 3440x1440 --rate 180 --pos 1080x0 --rotate normal \
  --output HDMI-0 --mode 1920x1080 --rate 100 --rotate left --pos 0x0 \
  --output DP-2   --mode 1920x1080 --rate 74.97 --rotate left --pos 4520x0
XS
chmod 755 /usr/share/sddm/scripts/Xsetup
mkdir -p /etc/sddm.conf.d
printf '[Theme]\nCurrent=rice\nCursorTheme=Bibata-Modern-Ice\n' > /etc/sddm.conf.d/theme.conf
sudo -u "$user" env HOME="$(getent passwd "$user" | cut -d: -f6)" "$(getent passwd "$user" | cut -d: -f6)/.local/bin/rice" sddm
echo "Login screen now follows rice. Test without logging out: sddm-greeter-qt6 --test-mode --theme $base/theme"
