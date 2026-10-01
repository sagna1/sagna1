# Kit de personnalisation du bureau (Linux)

Fonds d'écran générés, thème et icônes, barre et widgets — à appliquer sur ta machine.

```
desktop/
├── detect.sh                  → identifie ton environnement (à lancer en premier)
├── wallpapers/
│   ├── generate.py            → génère des fonds d'écran à ta résolution
│   ├── set-wallpaper.sh       → applique un fond, quel que soit le bureau
│   └── samples/               → aperçus des 5 styles
├── themes/
│   ├── install-theme.sh       → installe et applique icônes + thème + polices
│   └── README.md              → catalogue des packs d'icônes et thèmes
└── bar/
    └── README.md              → barres, docks et widgets, bureau par bureau
```

## Démarrage

```bash
git clone https://github.com/sagna1/sagna1.git
cd sagna1/desktop

bash detect.sh                 # 1. quel bureau, quelle résolution ?
```

Colle la sortie de `detect.sh` dans la conversation : j'adapte tout le reste à ton setup exact.

```bash
# 2. fonds d'écran (nécessite python3, pillow, numpy)
pip install --user pillow numpy
cd wallpapers
python3 generate.py --style aurora --palette tokyo --size 1920x1080
bash set-wallpaper.sh aurora-tokyo-1920x1080-*.png

# 3. icônes, thème et polices
cd ../themes
bash install-theme.sh --dry-run    # d'abord voir ce que ça ferait
bash install-theme.sh              # puis appliquer
```

---

## Les cinq styles de fond d'écran

| | |
|:--:|:--:|
| ![aurora](wallpapers/samples/aurora-tokyo-9.jpg) | ![aurora](wallpapers/samples/aurora-teranga-41.jpg) |
| **aurora** · palette `tokyo` | **aurora** · palette `teranga` |
| ![waves](wallpapers/samples/waves-nord-101.jpg) | ![waves](wallpapers/samples/waves-sakura-23.jpg) |
| **waves** · palette `nord` | **waves** · palette `sakura` |
| ![lowpoly](wallpapers/samples/lowpoly-catppuccin-77.jpg) | ![lowpoly](wallpapers/samples/lowpoly-gruvbox-12.jpg) |
| **lowpoly** · palette `catppuccin` | **lowpoly** · palette `gruvbox` |
| ![ridges](wallpapers/samples/ridges-forest-55.jpg) | ![grid](wallpapers/samples/grid-mono-8.jpg) |
| **ridges** · palette `forest` | **grid** · palette `mono` |

Les aperçus sont en JPEG 1280×720 pour ne pas alourdir le dépôt : le script produit
du PNG pleine résolution.

**8 palettes** : `nord`, `catppuccin`, `tokyo`, `gruvbox`, `forest`, `sakura`, `mono`,
`teranga` (ocre, rouge et or).

### Options du générateur

```bash
python3 generate.py                              # les 5 styles × 8 palettes, en 1080p
python3 generate.py --style ridges --palette forest
python3 generate.py --size 4k --count 3          # 3 variantes en 3840×2160
python3 generate.py --size 3440x1440             # n'importe quelle taille
python3 generate.py --seed 42                    # résultat reproductible
python3 generate.py --out ~/Images/Fonds         # dossier de sortie
```

Tailles reconnues : `hd`, `1080p`, `1440p`, `4k`, `uw` (3440×1440), `uw2` (2560×1080),
ou `LARGEURxHAUTEUR`.

Le nom de fichier contient toujours la graine (`aurora-tokyo-1920x1080-9.png`) :
tu peux donc regénérer exactement la même image en plus grand.

```bash
python3 generate.py --style aurora --palette tokyo --seed 9 --size 4k
```

### Ajouter ta propre palette

Dans `generate.py`, ajoute une entrée au dictionnaire `PALETTES` : sept couleurs
hexadécimales, de la plus sombre à la plus claire.

```python
"ma_palette": ["#11131A", "#1C2030", "#2E3550", "#4A6FA5", "#6FA8DC", "#A8D0F0", "#E8F1FA"],
```

---

## Pour quoi faire selon le bureau

| | Fond d'écran | Thème et icônes | Barre et widgets |
|---|---|---|---|
| **GNOME** | `set-wallpaper.sh` | `install-theme.sh` | extensions (voir `bar/`) |
| **KDE Plasma** | `set-wallpaper.sh` | partiellement — le reste dans Configuration | intégré |
| **XFCE** | `set-wallpaper.sh` | `install-theme.sh` | `xfce4-goodies` |
| **Cinnamon / MATE** | `set-wallpaper.sh` | `install-theme.sh` | applets et desklets |
| **Sway / Hyprland** | `swww`, `hyprpaper` | `~/.config/gtk-3.0` | `waybar` |
| **i3 / bspwm** | `feh` | `~/.config/gtk-3.0` | `polybar` |

Détails dans `themes/README.md` et `bar/README.md`.

---

## Revenir en arrière

```bash
# fond d'écran et thème par défaut (GNOME)
gsettings reset-recursively org.gnome.desktop.background
gsettings reset org.gnome.desktop.interface icon-theme
gsettings reset org.gnome.desktop.interface gtk-theme
```

Les scripts ne modifient que tes réglages d'apparence et n'écrivent jamais en dehors
de ton dossier personnel, hormis l'installation de paquets (qui demande confirmation).
