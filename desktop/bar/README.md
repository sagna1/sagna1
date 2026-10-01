# Barre et widgets

Les commandes dépendent de ton environnement de bureau. Lance d'abord
`bash ../detect.sh` pour savoir lequel tu as, puis va à la section correspondante.

---

## GNOME

GNOME n'a pas de barre configurable nativement : tout passe par les extensions.

```bash
sudo apt install gnome-shell-extension-manager   # Debian/Ubuntu
sudo dnf install gnome-extensions-app            # Fedora
```

Ensuite ouvre **Extension Manager** et installe depuis l'onglet *Browse* :

| Extension | Ce que ça fait |
|---|---|
| **Dash to Dock** | transforme le dash en vrai dock permanent (position, taille, auto-masquage) |
| **Dash to Panel** | fusionne dash + barre du haut en une barre unique façon Windows |
| **Blur my Shell** | flou sur la barre, le dash et l'aperçu des activités |
| **Vitals** | CPU, RAM, température, réseau directement dans la barre |
| **Just Perfection** | masquer/réduire chaque élément de l'interface |
| **Clipboard Indicator** | historique du presse-papiers |

Widgets sur le bureau : **Conky** reste la référence.

```bash
sudo apt install conky-all
conky -c ~/.config/conky/conky.conf &
```

---

## KDE Plasma

Tout est intégré, rien à installer.

- **Barre** : clic droit sur le panneau → *Modifier le panneau* → hauteur, position,
  auto-masquage, « flotter ».
- **Widgets** : clic droit sur le bureau → *Ajouter des composants graphiques* →
  *Obtenir de nouveaux composants* (moniteur système, météo, notes, lecteur audio…).
- **Dock** : installe **Latte Dock** si tu veux un dock façon macOS, ou configure un
  second panneau en mode « dock » (Plasma 6 le fait nativement).

```bash
sudo apt install plasma-widgets-addons
```

---

## XFCE

```bash
sudo apt install xfce4-goodies     # tous les plugins de panneau d'un coup
```

Clic droit sur le panneau → *Panneau* → *Préférences du panneau* → onglet *Éléments*
pour ajouter : moniteur système, météo, notes, lanceurs, corbeille, presse-papiers.

Pour un dock séparé : **Plank**.

```bash
sudo apt install plank && plank &
```

---

## Cinnamon / MATE

- Cinnamon : clic droit sur le panneau → *Applets* → onglet *Télécharger*.
  Les « Desklets » (clic droit bureau → *Ajouter des desklets*) donnent les widgets
  horloge, météo, CPU posés sur le bureau.
- MATE : clic droit sur le tableau de bord → *Ajouter au tableau de bord*.

---

## Sway / Hyprland / i3 (gestionnaires de fenêtres en mosaïque)

| Besoin | Wayland (Sway, Hyprland) | X11 (i3, bspwm) |
|---|---|---|
| Barre | `waybar` | `polybar` |
| Lanceur | `wofi` / `rofi -show drun` | `rofi` |
| Notifications | `mako` / `dunst` | `dunst` |
| Fond d'écran | `swww` / `hyprpaper` | `feh` |
| Verrouillage | `swaylock` | `i3lock` |

```bash
# Arch
sudo pacman -S waybar wofi mako swww
# Debian/Ubuntu
sudo apt install waybar wofi mako-notifier
```

Waybar se configure dans `~/.config/waybar/config` (modules JSON) et
`~/.config/waybar/style.css` (apparence CSS — polices, couleurs, coins arrondis).

> Dis-moi lequel tu utilises et je t'écris un `config` + `style.css` complets,
> assortis à la palette du fond d'écran que tu auras choisi.

---

## Polices à installer dans tous les cas

Les barres et widgets affichent des icônes qui viennent d'une **Nerd Font**.
Sans elle, tu vois des carrés vides.

```bash
mkdir -p ~/.local/share/fonts && cd ~/.local/share/fonts
curl -fLO https://github.com/ryanoasis/nerd-fonts/releases/latest/download/JetBrainsMono.zip
unzip -o JetBrainsMono.zip && rm JetBrainsMono.zip
fc-cache -fv
```
