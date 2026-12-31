# Deskmon 💻🐾

Deskmon is an interactive desktop Pokemon engine (Desktop Pets) developed in Python using the native `Tkinter` interface, now accompanied by **Deskmon Mobile**, a lightweight native Android overlay app. Both versions let Pokemon roam freely over your screen with crisp pixel-art sprites.

## Desktop Version (Windows)

The desktop program generates autonomous Pokemon that interact with your screen boundaries, simulating a living ecosystem over your Windows applications.

### Structural Features of the Pokemon Ecosystem

- **Physics & Locomotion Engine:** Dynamic collisions with the Windows taskbar. Pokemon can walk, remain idle, be grabbed and dragged, or fly with smooth oscillation depending on their biology.
- **Massive Roster & Alternate Forms:** **1,455 Pokemon & forms** included — featuring base species, regional/alternate forms, **Mega Evolutions**, and **Gigantamax** forms — with **1,441 Shiny** sprite sets.
- **Type-Specific Mechanics (All 18 Types):** Custom autonomous behaviors and visual effects for every Pokemon type (`mechanics/types/`): Bug, Dark, Dragon, Electric, Fairy, Fighting, Fire, Flying, Ghost, Grass, Ground, Ice, Normal, Poison, Psychic, Rock, Steel, and Water.
- **Legendary & Mythical Signature Events:** Dedicated behaviors for legendary/mythical Pokemon and iconic duo encounters (`mechanics/legendaries/`), including Arceus, Dialga, Palkia, Giratina, Rayquaza, Groudon, Kyogre, Deoxys, Mew, Mewtwo, Zygarde, Necrozma, Zacian, Zamazenta, Koraidon, Miraidon, Terapagos, Ultra Beasts, Kitakami trio, Lake Trio, Legendary Birds/Beasts/Regis/Genies, and duo events (Kyogre & Groudon, Rayquaza & Deoxys).
- **Desktop Trainer Avatar:** Autonomous boy/girl trainer sprite (`entities/trainer.py`) that enters from the side and walks along the Windows taskbar.
- **Bill's PC (State Manager):** Centralized interface to store your captures, spawn up to 6 simultaneous Pokemon onto the desktop, and manage your team.
- **RPG Progression & Evolution Trees:** Asynchronous experience (XP) gain based on active screen time (strict Lv.100 cap). Reaching the required level triggers evolution into the next stage.
- **Genetics & Nature Mechanics:**
  - **Wild Encounters:** Procedural wild Pokemon spawning from tall grass or clouds and despawning if not caught in time.
  - **Shiny Genotype:** 1% base probability calculated upon generation, with exclusive sound effects.
  - **Breeding:** Fully evolved Pokemon can lay Eggs that hatch into the base stage after a randomized timer, with an increased 20% Shiny inheritance rate.
- **Item Management:** Equip an *Everstone* from the PC to lock any species' evolution.
- **Discord Rich Presence:** Optional Discord status integration (`core/discord_rpc.py`).

### Desktop Environment Requirements

- Python 3.10 or higher
- `Pillow` (PIL): `pip install Pillow`
- `pygame`: `pip install pygame`
- *(Optional)* `PyInstaller` to compile the Windows executable: `pip install pyinstaller`

### Build Pipeline (Windows)

To generate a clean Windows executable:

1. Open a terminal in the root directory.
2. Run: `python build_game.py`
3. The script injects the native icon (`game_env/ui/icon.ico`), packages the app into `Deskmon.exe`, and cleans temporary build artifacts automatically.

### Trainer Controls (Desktop)

- **Right Click (Wild Pokemon):** Throws a Pokéball to attempt capturing the wild Pokemon into your PC.
- **Right Click (Owned Pokemon):** Recalls your Pokemon back to the PC box.
- **Double Left Click:** Opens the PC and auto-selects the clicked Pokemon to manage its options (e.g., *Everstone*).
- **Left Click & Drag:** Picks up and moves any Pokemon across the screen.

---

## Deskmon Mobile (Android) 📱

A minimal, battery-friendly native **Kotlin** floating overlay app (`deskmon_android/`) that lets a **single chosen Pokemon** walk or fly over your Android home screen and apps — with no wild encounters, battles, or extra game mechanics.

### Mobile Features

- **Single Active Overlay (`SYSTEM_ALERT_WINDOW`):** Always keeps at most one Pokemon on screen at a time.
- **Power ON / OFF Switch:**
  - **ON:** Starts the lightweight foreground service and the selected Pokemon enters from a screen side.
  - **OFF:** The Pokemon walks or flies off to the nearest edge and shuts down the service (`stopSelf()`) completely once off-screen (**0% background usage**).
- **Smooth Same-Side Switching:** Selecting another Pokemon (or toggling Shiny) makes the current one exit to the nearest edge, then brings the new one in from that **same side**.
- **All 1,455 Pokemon + 1,441 Shinies:** Packed via `tools/pack_assets.py` into compact 4×3 nearest-neighbor spritesheets (**~9.4 MB** total).
- **Retro Pixel-Art Menu:** Dark pixel-bordered UI with monospace typography, crisp double-pixel panels, and pixel heart/star icons.
- **Favorites & Search Filter:** Tap the **pixel heart** beside any Pokemon to save it to Favorites, and tap **FAVS** next to the search bar to show only favorites (combinable with text search).
- **Real-Time Adjustments:**
  - **Shiny Mode** toggle.
  - **Fly Height** slider (`0%–100%`) for flying species, spanning from bottom to top of the screen with gentle bobbing.
  - **Size** slider (`10%–100%`, where `50%` equals the default `1.0x` scale).
  - **Ground Offset** slider (`-100 dp` to `+120 dp`) to align walking Pokemon with any phone's navigation bar.
- **Grab & Drag:** Touch the Pokemon to pick it up and drag it anywhere (outside touches pass straight through to the app underneath). Ground Pokemon fall back down with gravity when released.
- **Low Battery Footprint:** Pauses the animation loop automatically when the screen turns off (`ACTION_SCREEN_OFF`).
- **Adaptive Launcher Icon:** Built from the PC version's `game_env/ui/icon.ico` for crisp display across modern Android launchers.

### Mobile Build Pipeline (Android)

1. *(Optional, to regenerate sprites from `game_env/pets`)*:
   ```bash
   python deskmon_android/tools/pack_assets.py
   ```
2. Build the APK from `deskmon_android/`:
   ```bash
   gradlew assembleDebug
   ```
   Output APK: `deskmon_android/app/build/outputs/apk/debug/deskmon mobile installer.apk`

> **Note on Lock Screen:** For security, Android 8+ blocks standard floating overlays (`TYPE_APPLICATION_OVERLAY`) on the lock screen and quick settings shade.

---

## Directory Architecture

    /deskmon
      ├── core/                 # Engine loop, overlays, save system, Discord RPC
      ├── entities/             # Pet, Animator, Trainer, Interactables
      ├── mechanics/
      │    ├── types/           # All 18 type-specific behaviors
      │    └── legendaries/     # Legendary, Mythical & Duo signature events
      ├── ui/                   # PC & desktop menus
      ├── game_env/
      │    ├── pets/            # 1,455 species/forms (config.json, sprites, /shiny)
      │    ├── sounds/          # Global sound effects (.wav)
      │    ├── trainer_sprites_boy/ & trainer_sprites_girl/
      │    └── ui/              # Static UI assets & icon.ico
      ├── deskmon_android/      # Native Kotlin Android overlay app
      │    ├── tools/pack_assets.py
      │    └── app/src/main/    # Kotlin code, pixel-art resources, packed sprites
      ├── build_game.py         # Windows executable builder
      └── main.py               # Desktop entry point
