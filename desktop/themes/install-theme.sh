#!/usr/bin/env bash
# Installe un pack d'icones + un theme GTK + des polices, puis les applique.
# Usage : bash install-theme.sh            (demande confirmation)
#         bash install-theme.sh --yes      (sans confirmation)
#         bash install-theme.sh --dry-run  (montre les commandes, n'installe rien)
set -uo pipefail

YES=0; DRY=0
for a in "$@"; do
  case "$a" in
    -y|--yes) YES=1 ;;
    -n|--dry-run) DRY=1 ;;
    -h|--help) sed -n '2,5p' "$0"; exit 0 ;;
  esac
done

have() { command -v "$1" >/dev/null 2>&1; }
run()  { if [ "$DRY" -eq 1 ]; then echo "  [dry-run] $*"; else "$@"; fi; }

# --- Choix esthetiques (modifie ici si tu veux autre chose) -----------------
ICON_THEME="Papirus-Dark"      # alternatives : Papirus, ePapirus, Papirus-Light
GTK_THEME="Arc-Dark"           # alternatives : Adwaita-dark, Materia-dark, Breeze-Dark
CURSOR_THEME="Adwaita"
UI_FONT="Inter 11"             # repli automatique si Inter est absente
MONO_FONT="JetBrains Mono 11"

# --- Detection --------------------------------------------------------------
pm=""
for c in apt-get dnf pacman zypper; do have "$c" && pm="$c" && break; done
de="$(printf '%s' "${XDG_CURRENT_DESKTOP:-${DESKTOP_SESSION:-}}" | tr '[:upper:]' '[:lower:]')"
echo "Gestionnaire de paquets : ${pm:-aucun detecte}"
echo "Bureau                  : ${de:-inconnu}"
echo

case "$pm" in
  apt-get) PKGS=(papirus-icon-theme arc-theme fonts-jetbrains-mono fonts-inter adwaita-icon-theme)
           INSTALL=(sudo apt-get install -y) ;;
  dnf)     PKGS=(papirus-icon-theme arc-theme jetbrains-mono-fonts rsms-inter-fonts)
           INSTALL=(sudo dnf install -y) ;;
  pacman)  PKGS=(papirus-icon-theme arc-gtk-theme ttf-jetbrains-mono inter-font)
           INSTALL=(sudo pacman -S --needed --noconfirm) ;;
  zypper)  PKGS=(papirus-icon-theme gtk3-metatheme-arc jetbrains-mono-fonts)
           INSTALL=(sudo zypper install -y) ;;
  *)       PKGS=(); INSTALL=() ;;
esac

if [ "${#PKGS[@]}" -gt 0 ]; then
  echo "Paquets a installer :"
  printf '  - %s\n' "${PKGS[@]}"
  echo
  if [ "$YES" -eq 0 ] && [ "$DRY" -eq 0 ]; then
    read -r -p "Continuer ? [o/N] " rep
    case "$rep" in o|O|y|Y) ;; *) echo "Annule."; exit 0 ;; esac
  fi
  # un par un : un paquet absent du depot ne fait pas echouer le reste
  for p in "${PKGS[@]}"; do
    echo "-> $p"
    run "${INSTALL[@]}" "$p" || echo "   (indisponible dans tes depots, ignore)"
  done
else
  echo "Gestionnaire de paquets non reconnu : installe a la main"
  echo "papirus-icon-theme, arc-theme et la police JetBrains Mono."
fi

# --- Repli de police si Inter est absente -----------------------------------
if have fc-list && ! fc-list | grep -qi "inter"; then
  UI_FONT="Cantarell 11"
fi

echo
echo "Application du theme..."

case "$de" in
  *gnome*|*unity*|*pop*|*ubuntu*|*budgie*|*cinnamon*|*mate*)
    schema="org.gnome.desktop.interface"
    case "$de" in *cinnamon*) schema="org.cinnamon.desktop.interface" ;; esac
    run gsettings set "$schema" icon-theme    "$ICON_THEME"
    run gsettings set "$schema" gtk-theme     "$GTK_THEME"
    run gsettings set "$schema" cursor-theme  "$CURSOR_THEME"
    run gsettings set "$schema" font-name     "$UI_FONT"
    run gsettings set "$schema" monospace-font-name "$MONO_FONT"
    run gsettings set "$schema" color-scheme  "prefer-dark"
    # GNOME 42+ : certaines applis suivent aussi cette cle
    run gsettings set org.gnome.desktop.wm.preferences theme "$GTK_THEME" 2>/dev/null
    ;;
  *xfce*)
    have xfconf-query || { echo "xfconf-query introuvable" >&2; exit 1; }
    run xfconf-query -c xsettings -p /Net/ThemeName     -s "$GTK_THEME"
    run xfconf-query -c xsettings -p /Net/IconThemeName -s "$ICON_THEME"
    run xfconf-query -c xsettings -p /Gtk/FontName      -s "$UI_FONT"
    run xfconf-query -c xsettings -p /Gtk/MonospaceFontName -s "$MONO_FONT"
    run xfconf-query -c xfwm4     -p /general/theme     -s "$GTK_THEME"
    ;;
  *kde*|*plasma*)
    if have kwriteconfig6; then kw=kwriteconfig6; elif have kwriteconfig5; then kw=kwriteconfig5; else kw=""; fi
    if [ -n "$kw" ]; then
      run "$kw" --file kdeglobals --group Icons --key Theme "$ICON_THEME"
      have plasma-apply-colorscheme && run plasma-apply-colorscheme BreezeDark
      echo "  (sous Plasma, le reste se regle dans Configuration > Apparence)"
    else
      echo "  kwriteconfig introuvable : passe par Configuration > Apparence."
    fi
    ;;
  *)
    echo "  Bureau non reconnu : ecriture directe dans ~/.config/gtk-3.0/settings.ini"
    if [ "$DRY" -eq 0 ]; then
      mkdir -p "$HOME/.config/gtk-3.0"
      cat > "$HOME/.config/gtk-3.0/settings.ini" <<INI
[Settings]
gtk-theme-name=$GTK_THEME
gtk-icon-theme-name=$ICON_THEME
gtk-cursor-theme-name=$CURSOR_THEME
gtk-font-name=$UI_FONT
gtk-application-prefer-dark-theme=1
INI
    fi
    ;;
esac

echo
echo "Termine. Si rien ne change, deconnecte-toi puis reconnecte-toi."
echo "Pour revenir en arriere : relance ce script en modifiant ICON_THEME / GTK_THEME en haut du fichier."
