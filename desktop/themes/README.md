# Icônes et thèmes

Le script `install-theme.sh` fait l'essentiel automatiquement. Ce fichier sert si
tu veux choisir toi-même, ou installer des thèmes absents des dépôts.

```bash
bash install-theme.sh --dry-run   # montre ce qui serait fait, sans rien installer
bash install-theme.sh             # installe et applique, avec confirmation
```

Les préférences se changent en haut du script (`ICON_THEME`, `GTK_THEME`, `UI_FONT`…).

---

## Où vivent les thèmes

| Dossier | Contenu |
|---|---|
| `~/.local/share/icons/` ou `~/.icons/` | packs d'icônes et curseurs (utilisateur) |
| `~/.local/share/themes/` ou `~/.themes/` | thèmes GTK / fenêtres (utilisateur) |
| `/usr/share/icons/`, `/usr/share/themes/` | installés par le gestionnaire de paquets |

Un thème installé dans ton dossier personnel apparaît dans les réglages sans sudo.

---

## Packs d'icônes

| Pack | Style | Installation |
|---|---|---|
| **Papirus** | coloré, très complet (le plus sûr) | `sudo apt install papirus-icon-theme` |
| **Tela** | rond, aplati, nombreuses variantes de couleur | depuis GitHub (ci-dessous) |
| **WhiteSur** | reproduction de macOS Big Sur | depuis GitHub |
| **Colloid** | épuré, proche de Material | depuis GitHub |
| **Numix Circle** | cercles colorés | `sudo apt install numix-icon-theme-circle` |

Installation d'un pack GitHub (exemple Tela) :

```bash
git clone --depth=1 https://github.com/vinceliuice/Tela-icon-theme.git
cd Tela-icon-theme && ./install.sh -a    # -a = toutes les couleurs
```

**Astuce Papirus** : la couleur des dossiers se change sans réinstaller.

```bash
sudo apt install papirus-folders
papirus-folders -C teal --theme Papirus-Dark   # bleu, brown, cyan, green, grey,
                                               # indigo, magenta, orange, pink,
                                               # red, teal, violet, yellow
```

---

## Thèmes GTK (l'habillage des fenêtres)

| Thème | Style | Installation |
|---|---|---|
| **Arc** / Arc-Dark | sobre, valeur sûre | `sudo apt install arc-theme` |
| **Materia** | Material Design | `sudo apt install materia-gtk-theme` |
| **Orchis** | arrondi, moderne | GitHub `vinceliuice/Orchis-theme` |
| **WhiteSur** | macOS | GitHub `vinceliuice/WhiteSur-gtk-theme` |
| **Catppuccin** | pastel, assorti à la palette `catppuccin` du générateur | GitHub `catppuccin/gtk` |
| **Nordic** | assorti à la palette `nord` | GitHub `EliverLara/Nordic` |

```bash
git clone --depth=1 https://github.com/vinceliuice/Orchis-theme.git
cd Orchis-theme && ./install.sh -c dark -t purple
```

> Pour un bureau cohérent : prends le thème GTK de la **même famille** que ta palette
> de fond d'écran. `nord` → Nordic, `catppuccin` → Catppuccin, `gruvbox` → Gruvbox GTK.

---

## Curseurs

```bash
sudo apt install bibata-cursor-theme      # sinon : GitHub ful1e5/Bibata_Cursor
gsettings set org.gnome.desktop.interface cursor-theme 'Bibata-Modern-Classic'
gsettings set org.gnome.desktop.interface cursor-size 24
```

---

## Deux pièges fréquents

**1. Les applications Flatpak ignorent ton thème.** Elles tournent isolées et ne
voient pas `~/.themes`. Solution :

```bash
sudo flatpak override --filesystem=$HOME/.themes:ro
sudo flatpak override --filesystem=$HOME/.icons:ro
sudo flatpak override --env=GTK_THEME=Arc-Dark
```

**2. Les applications GTK4 / libadwaita** (les apps GNOME récentes) n'acceptent plus
les thèmes GTK3. Elles suivent uniquement `color-scheme` :

```bash
gsettings set org.gnome.desktop.interface color-scheme 'prefer-dark'
```

Pour aller plus loin il faut passer par `~/.config/gtk-4.0/gtk.css` — les thèmes
Catppuccin et Orchis fournissent les fichiers qui vont bien.
