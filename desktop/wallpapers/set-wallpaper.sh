#!/usr/bin/env bash
# Applique un fond d'ecran, quel que soit l'environnement de bureau.
# Usage : bash set-wallpaper.sh /chemin/vers/image.png
set -euo pipefail

img="${1:-}"
if [ -z "$img" ] || [ ! -f "$img" ]; then
  echo "Usage : bash set-wallpaper.sh /chemin/vers/image.png" >&2
  exit 1
fi
img="$(readlink -f "$img")"
uri="file://$img"
have() { command -v "$1" >/dev/null 2>&1; }

de="$(printf '%s' "${XDG_CURRENT_DESKTOP:-${DESKTOP_SESSION:-}}" | tr '[:upper:]' '[:lower:]')"
echo "Bureau detecte : ${de:-inconnu}"

case "$de" in
  *gnome*|*unity*|*pop*|*ubuntu*)
    gsettings set org.gnome.desktop.background picture-uri "$uri"
    gsettings set org.gnome.desktop.background picture-uri-dark "$uri" 2>/dev/null || true
    gsettings set org.gnome.desktop.background picture-options 'zoom'
    gsettings set org.gnome.desktop.screensaver picture-uri "$uri" 2>/dev/null || true
    ;;
  *cinnamon*)
    gsettings set org.cinnamon.desktop.background picture-uri "$uri"
    gsettings set org.cinnamon.desktop.background picture-options 'zoom'
    ;;
  *mate*)
    gsettings set org.mate.background picture-filename "$img"
    gsettings set org.mate.background picture-options 'zoom'
    ;;
  *budgie*)
    gsettings set org.gnome.desktop.background picture-uri "$uri"
    gsettings set com.solus-project.budgie-panel.wallpaper picture-uri "$uri" 2>/dev/null || true
    ;;
  *kde*|*plasma*)
    qb=""
    for c in qdbus qdbus6 qdbus-qt6 qdbus-qt5; do have "$c" && qb="$c" && break; done
    [ -n "$qb" ] || { echo "qdbus introuvable (paquet qt6-tools / qttools5-dev-tools)" >&2; exit 1; }
    "$qb" org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "
      var ds = desktops();
      for (var i = 0; i < ds.length; i++) {
        ds[i].wallpaperPlugin = 'org.kde.image';
        ds[i].currentConfigGroup = Array('Wallpaper', 'org.kde.image', 'General');
        ds[i].writeConfig('Image', '$uri');
        ds[i].writeConfig('FillMode', 2);
      }"
    ;;
  *xfce*)
    have xfconf-query || { echo "xfconf-query introuvable" >&2; exit 1; }
    found=0
    while IFS= read -r p; do
      xfconf-query -c xfce4-desktop -p "$p" -s "$img" && found=1
    done < <(xfconf-query -c xfce4-desktop -l | grep -E 'last-image$' || true)
    if [ "$found" -eq 0 ]; then
      # aucun moniteur encore configure : on cree la propriete
      xfconf-query -c xfce4-desktop -p /backdrop/screen0/monitor0/workspace0/last-image \
                   -n -t string -s "$img"
    fi
    xfdesktop --reload 2>/dev/null || true
    ;;
  *lxqt*)
    have pcmanfm-qt && pcmanfm-qt --set-wallpaper="$img" --wallpaper-mode=stretch
    ;;
  *lxde*)
    have pcmanfm && pcmanfm --set-wallpaper="$img" --wallpaper-mode=stretch
    ;;
  *hyprland*)
    if have hyprctl && pgrep -x hyprpaper >/dev/null; then
      hyprctl hyprpaper preload "$img"
      hyprctl hyprpaper wallpaper ",$img"
    elif have swww; then
      swww img "$img" --transition-type any
    else
      echo "Installe hyprpaper ou swww, puis relance." >&2; exit 1
    fi
    ;;
  *sway*)
    if have swaymsg; then
      swaymsg output '*' bg "$img" fill
    elif have swaybg; then
      pkill swaybg 2>/dev/null || true
      swaybg -i "$img" -m fill &
    fi
    ;;
  *)
    # i3, bspwm, openbox, dwm... ou variable non definie
    if have feh; then
      feh --bg-fill "$img"
    elif have nitrogen; then
      nitrogen --set-zoom-fill --save "$img"
    elif have gsettings; then
      gsettings set org.gnome.desktop.background picture-uri "$uri"
      gsettings set org.gnome.desktop.background picture-uri-dark "$uri" 2>/dev/null || true
    else
      echo "Bureau non reconnu. Installe feh : il marche partout sous X11." >&2
      exit 1
    fi
    ;;
esac

echo "Fond d'ecran applique : $img"
