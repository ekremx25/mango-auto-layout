#!/usr/bin/env python3
"""
MangoWC Auto Display Layout
Dynamically calculates the X-coordinates for connected monitors in MangoWC 
based on their width and scale, ensuring no gaps or overlaps are 
present when passing pointers between displays.
"""

import subprocess
import re
import math
import os
import sys

# Default Mango config path
CONFIG_PATH = os.path.expanduser("~/.config/mango/config.conf")

def get_monitors():
    try:
        out = subprocess.check_output(['wlr-randr']).decode('utf-8')
    except Exception as e:
        print(f"Error running wlr-randr: {e}")
        sys.exit(1)
        
    monitors = []
    current_mon = None
    
    for line in out.splitlines():
        if line and not line.startswith(' '):
            if current_mon:
                monitors.append(current_mon)
            name = line.split(' ')[0]
            current_mon = {'name': name, 'res': '1920x1080', 'width': 1920, 'hz': 60, 'scale': 1.0}
        elif current_mon and 'current' in line and 'px' in line:
            # Example parsing: "    3840x2160 px, 160.001007 Hz (current)"
            m = re.search(r'(\d+)x(\d+)\s+px,\s+([\d.]+)\s+Hz', line)
            if m:
                current_mon['res'] = f"{m.group(1)}x{m.group(2)}"
                current_mon['width'] = int(m.group(1))
                current_mon['hz'] = float(m.group(3))
        elif current_mon and line.strip().startswith('Scale:'):
            current_mon['scale'] = float(line.split(':')[1].strip())
            
    if current_mon:
        monitors.append(current_mon)
        
    return monitors

def update_config(monitors):
    if not os.path.exists(CONFIG_PATH):
        print(f"Mango config not found at: {CONFIG_PATH}")
        sys.exit(1)
        
    with open(CONFIG_PATH, 'r') as f:
        lines = f.readlines()
        
    # Remove old monitor rules so they can be neatly replaced
    stripped_lines = [l for l in lines if not l.startswith('monitorrule=')]
    
    # Sort monitors alphabetically by name (DP-1, DP-2, HDMI-A-1, etc.)
    # You can customize this sorting logic if you prefer primary monitors first.
    monitors.sort(key=lambda m: m['name'])
    
    rules = []
    current_x = 0
    for m in monitors:
        # Create a new monitorrule string for MangoWC
        r = f"monitorrule=name:{m['name']},width:{m['res'].split('x')[0]},height:{m['res'].split('x')[1]},refresh:{int(m['hz'])},x:{current_x},y:0,scale:{m['scale']}\n"
        rules.append(r)
        
        # Calculate the next X position: effective width = real width / scale
        current_x += math.floor(m['width'] / m['scale'])
        
    # Inject lines into the config under "# Monitor Rules" comment
    new_lines = []
    inserted = False
    for line in stripped_lines:
        new_lines.append(line)
        if line.strip() == '# Monitor Rules':
            for r in rules:
                new_lines.append(r)
            inserted = True
            
    # If there was no "# Monitor Rules" placeholder in the config, put it at the bottom
    if not inserted:
        new_lines.append('\n# Monitor Rules\n')
        for r in rules:
            new_lines.append(r)

    with open(CONFIG_PATH, 'w') as f:
        f.writelines(new_lines)

    print("Updated Mango config with new monitor rules dynamically.")

if __name__ == '__main__':
    print("Fetching monitor information...")
    mons = get_monitors()
    if mons:
        update_config(mons)
        print("Reloading Mango config...")
        subprocess.run(['mmsg', '-d', 'reload_config'])
        print("Success! Monitors are now aligned seamlessly.")
    else:
        print("No monitors found or wlr-randr returned an empty output.")
