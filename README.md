# MangoWC Auto Display Layout

A simple, dynamic Python script for the **Mango Wayland Compositor (MangoWC)** (MangoWC) that automatically calculates and applies X-coordinates for connected monitors. It prevents mouse pointer clipping by ensuring monitors are laid out seamlessly back-to-back, taking into account their respective resolutions and `scale` values.

When you hotplug a new monitor (HDMI/DisplayPort), Mango may default new screens to the `(0, 0)` coordinate, causing overlapping displays. This script reads your active screens via `wlr-randr`, computes the effective widths, updates `~/.config/mango/config.conf`, and reloads the compositor on the fly.

## Usage

1. **Prerequisites**: Ensure you have `wlr-randr` installed to fetch the active monitor data, and `python3` to run the script.
2. Clone or download this script:
    ```bash
    git clone https://github.com/yourusername/mango-auto-layout.git
    cd mango-auto-layout
    chmod +x mango_auto_layout.py
    ```
3. Run the script manually whenever you plug in a new monitor:
    ```bash
    ./mango_auto_layout.py
    ```

## Automating (Optional)

You can map this script to a custom keybinding in your `~/.config/mango/config.conf` to easily snap monitors into place:

```ini
# Add this under Key Bindings
bind=SUPER,p,spawn,/path/to/mango-auto-layout/mango_auto_layout.py
```

Or you can run it on startup by adding it to `~/.config/mango/autostart.sh`:

```bash
# Auto-align monitors on boot
python3 /path/to/mango-auto-layout/mango_auto_layout.py &
```

## How it works

The script parses `wlr-randr` for the names (e.g. `DP-1`, `DP-2`), resolutions, and scale factors. It sorts them alphabetically by default, then places the first monitor at X=0. The second monitor is placed at `X = width / scale` of the first monitor, ensuring pixel-perfect transitions given Wayland's scaling logic.
