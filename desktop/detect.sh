#!/usr/bin/env bash
# Affiche tout ce qu'il faut savoir sur ton bureau pour choisir les bons paquets.
# Usage : bash detect.sh
set -uo pipefail

line() { printf '%-22s %s\n' "$1" "${2:-?}"; }
have() { command -v "$1" >/dev/null 2>&1; }

echo "=== Systeme ==================================================="
if [ -r /etc/os-release ]; then
  . /etc/os-release
  line "Distribution" "${PRETTY_NAME:-$NAME}"
  line "Famille" "${ID_LIKE:-$ID}"
fi
line "Noyau" "$(uname -r)"
line "Architecture" "$(uname -m)"

pm=""
for c in apt dnf pacman zypper apk xbps-install eopkg; do
  have "$c" && pm="$c" && break
done
line "Gestionnaire paquets" "${pm:-inconnu}"
have flatpak && line "Flatpak" "$(flatpak --version 2>/dev/null)"

echo
echo "=== Bureau ===================================================="
line "XDG_CURRENT_DESKTOP" "${XDG_CURRENT_DESKTOP:-non defini}"
line "DESKTOP_SESSION" "${DESKTOP_SESSION:-non defini}"
line "Serveur d'affichage" "${XDG_SESSION_TYPE:-${WAYLAND_DISPLAY:+wayland}}"
line "Gestionnaire fenetres" "${XDG_SESSION_DESKTOP:-?}"

for v in gnome-shell plasmashell xfce4-session cinnamon mate-session lxqt-session \
         sway Hyprland i3 bspwm openbox budgie-desktop; do
  if have "$v"; then
    ver="$("$v" --version 2>/dev/null | head -1)"
    line "  $v" "${ver:-installe}"
  fi
done

echo
echo "=== Ecran(s) =================================================="
if have xrandr && [ "${XDG_SESSION_TYPE:-}" = "x11" ]; then
  xrandr --query 2>/dev/null | grep ' connected' | sed 's/^/  /'
elif have wlr-randr; then
  wlr-randr 2>/dev/null | sed 's/^/  /'
elif have swaymsg; then
  swaymsg -t get_outputs 2>/dev/null | grep -E '"name"|"current_mode"|"width"|"height"' | sed 's/^/  /'
else
  for m in /sys/class/drm/*/modes; do
    [ -r "$m" ] || continue
    out="$(dirname "$m")"
    printf '  %-18s %s\n' "$(basename "$out")" "$(head -1 "$m" 2>/dev/null)"
  done
fi

echo
echo "=== Theme actuel =============================================="
if have gsettings; then
  for k in gtk-theme icon-theme cursor-theme font-name color-scheme; do
    line "  $k" "$(gsettings get org.gnome.desktop.interface "$k" 2>/dev/null | tr -d \')"
  done
fi
if have xfconf-query; then
  line "  XFCE theme" "$(xfconf-query -c xsettings -p /Net/ThemeName 2>/dev/null)"
  line "  XFCE icones" "$(xfconf-query -c xsettings -p /Net/IconThemeName 2>/dev/null)"
fi
[ -r "$HOME/.config/kdeglobals" ] && \
  line "  KDE look&feel" "$(grep -m1 '^LookAndFeelPackage' "$HOME/.config/kdeglobals" | cut -d= -f2)"

echo
echo "=== Dossiers d'installation ==================================="
for d in "$HOME/.themes" "$HOME/.icons" "$HOME/.local/share/themes" \
         "$HOME/.local/share/icons" "$HOME/.local/share/fonts"; do
  if [ -d "$d" ]; then
    line "  $d" "$(find "$d" -maxdepth 1 -mindepth 1 2>/dev/null | wc -l) entree(s)"
  else
    line "  $d" "absent"
  fi
done

echo
echo "Copie-colle cette sortie dans la conversation : j'adapte les commandes a ton setup."
