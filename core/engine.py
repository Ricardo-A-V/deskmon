import os
import sys
import json
import uuid
import random
import tkinter as tk
from tkinter import ttk, messagebox
from core.save_system import SaveManager
from core.discord_rpc import DiscordRPC
from core.pokemon_names import display_species_name
from entities.pet import DesktopPet
from entities.interactables import InteractiveBerry, InteractivePokeball, InteractiveMegastone
from ui.menus import StarterSelectionWindow
from entities.trainer import DesktopTrainer

class GameController:
    def __init__(self):
        self.save_mgr = SaveManager()
        self.active_instances = [] 
        self.wild_instances = []
        self.overflow_instances = [] 
        self.active_berries = [] 
        self.active_megastones = []
        
        base_dir = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.pets_directory = os.path.join(base_dir, "game_env", "pets")
        
        self.root = tk.Tk()
        self.root.title("Bill's PC")
        self.root.overrideredirect(True)
        self.root.attributes('-topmost', True)
        
        # Increased height to accommodate search bar, fly slider, mega row, and bottom buttons
        w, h = 280, 256 
        screen_w = self.root.winfo_screenwidth()
        self.root.geometry(f"{w}x{h}+{screen_w - w - 20}+20")

        bg_main = "#ECF0F1"       
        bg_header = "#2C3E50"     
        fg_header = "#FFFFFF"     
        
        self.root.config(bg=bg_header)

        header_frame = tk.Frame(self.root, bg=bg_header, height=25)
        header_frame.pack(fill=tk.X, side=tk.TOP)
        header_frame.pack_propagate(False) 
        
        self._drag_data = {"x": 0, "y": 0}
        def drag_start(event):
            self._drag_data["x"] = event.x
            self._drag_data["y"] = event.y
            self.root.focus_force()
        def drag_motion(event):
            delta_x = event.x - self._drag_data["x"]
            delta_y = event.y - self._drag_data["y"]
            x = self.root.winfo_x() + delta_x
            y = self.root.winfo_y() + delta_y
            self.root.geometry(f"+{x}+{y}")
            
        header_frame.bind("<ButtonPress-1>", drag_start)
        header_frame.bind("<B1-Motion>", drag_motion)
        
        lbl_title = tk.Label(header_frame, text="Bill's PC", font=("Segoe UI", 9, "bold"), bg=bg_header, fg=fg_header)
        lbl_title.pack(side=tk.LEFT, padx=10)
        lbl_title.bind("<ButtonPress-1>", drag_start)
        lbl_title.bind("<B1-Motion>", drag_motion)
        
        btn_power = tk.Button(header_frame, text="X", font=("Segoe UI", 8, "bold"), bg="#C0392B", fg="white", bd=0, width=3, command=self.exit_game)
        btn_power.pack(side=tk.RIGHT, padx=(0,0))
        
        btn_hide = tk.Button(header_frame, text="—", font=("Segoe UI", 8, "bold"), bg="#7F8C8D", fg="white", bd=0, width=3, command=self.hide_pc_ui)
        btn_hide.pack(side=tk.RIGHT, padx=(0,2))
        
        btn_settings = tk.Button(header_frame, text="⚙", font=("Segoe UI", 8, "bold"), bg="#7F8C8D", fg="white", bd=0, width=3, command=self.open_settings_menu)
        btn_settings.pack(side=tk.RIGHT, padx=(0,2))

        btn_inventory = tk.Button(header_frame, text="🎒", font=("Segoe UI", 8, "bold"), bg="#7F8C8D", fg="white", bd=0, width=3, command=self.open_inventory_menu)
        btn_inventory.pack(side=tk.RIGHT, padx=(0,2))

        self.empty_frame = tk.Frame(self.root, bg=bg_main)
        btn_new_adv = tk.Button(self.empty_frame, text="Start New Adventure", font=("Segoe UI", 12, "bold"), bg="#E74C3C", fg="white", bd=0, pady=10, command=self.confirm_reset)
        btn_new_adv.pack(expand=True, fill=tk.BOTH, padx=20, pady=40)

        self.content_frame = tk.Frame(self.root, bg=bg_main)
        self.content_frame.pack_propagate(False)
        self.content_frame.pack(fill=tk.BOTH, expand=True)
        search_row = tk.Frame(self.content_frame, bg=bg_main)
        search_row.pack(fill=tk.X, padx=10, pady=(8, 0))
        
        tk.Label(search_row, text="🔍", bg=bg_main, fg="#7F8C8D").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self.filter_pc_list)
        self.entry_search = tk.Entry(search_row, textvariable=self.search_var, relief=tk.FLAT)
        self.entry_search.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        
        # FIX: Text editor bindings for overrideredirect window
        def handle_ctrl_backspace(e):
            idx = self.entry_search.index(tk.INSERT)
            text = self.entry_search.get()[:idx]
            if not text: return "break"
            words = text.rstrip().split()
            if words:
                last_word_len = len(words[-1]) + (len(text) - len(text.rstrip()))
                self.entry_search.delete(idx - last_word_len, idx)
            else:
                self.entry_search.delete(0, idx)
            return "break"
            
        def handle_select_all(e):
            self.entry_search.select_range(0, tk.END)
            self.entry_search.icursor(tk.END)
            return "break"
            
        self.entry_search.bind("<Control-BackSpace>", handle_ctrl_backspace)
        self.entry_search.bind("<Control-a>", handle_select_all)
        def handle_ctrl_delete(e):
            idx = self.entry_search.index(tk.INSERT)
            text = self.entry_search.get()[idx:]
            if not text: return "break"
            words = text.lstrip().split()
            if words:
                first_word_len = len(words[0]) + (len(text) - len(text.lstrip()))
                self.entry_search.delete(idx, idx + first_word_len)
            else:
                self.entry_search.delete(idx, tk.END)
            return "break"
        self.entry_search.bind("<Control-Delete>", handle_ctrl_delete)
        self.entry_search.bind("<Button-1>", lambda e: self.entry_search.focus_set())

        top_row = tk.Frame(self.content_frame, bg=bg_main)
        top_row.pack(fill=tk.X, padx=10, pady=(4, 4))
        
        self.combo_var = tk.StringVar()
        self.combo = ttk.Combobox(top_row, textvariable=self.combo_var, state="readonly", justify="center")
        self.combo.pack(fill=tk.X, expand=True)

        mid_row = tk.Frame(self.content_frame, bg=bg_main)
        mid_row.pack(fill=tk.X, padx=10, pady=(0, 2))
        
        self.everstone_var = tk.BooleanVar()
        self.chk_everstone = tk.Checkbutton(mid_row, text="Everstone", font=("Segoe UI", 8), variable=self.everstone_var, bg=bg_main, command=self.on_everstone_toggle)
        self.chk_everstone.pack(side=tk.LEFT, padx=(20, 0))
        
        self.pet_preview_lbl = tk.Label(mid_row, bg=bg_main)
        self.pet_preview_lbl.pack(side=tk.RIGHT, padx=(0, 20))

        self.fly_wrapper = tk.Frame(self.content_frame, bg=bg_main)
        self.fly_wrapper.pack(fill=tk.X, padx=10, pady=(0, 4))
        
        self.fly_row = tk.Frame(self.fly_wrapper, bg=bg_main)
        tk.Label(self.fly_row, text="Fly Alt.", font=("Segoe UI", 8), bg=bg_main).pack(side=tk.LEFT)
        
        self.fly_height_var = tk.DoubleVar(value=3.0)
        self.slider_fly = ttk.Scale(self.fly_row, from_=0, to=100, variable=self.fly_height_var, orient=tk.HORIZONTAL, command=self.sync_fly_height)
        self.slider_fly.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 5))
        
        btn_reset_fly = tk.Button(self.fly_row, text="R", font=("Segoe UI", 7, "bold"), bg="#95A5A6", fg="white", bd=0, width=2, command=self.reset_fly_height)
        btn_reset_fly.pack(side=tk.RIGHT)

        bottom_row = tk.Frame(self.content_frame, bg=bg_main)
        bottom_row.pack(fill=tk.X, padx=10, pady=(5, 5), side=tk.BOTTOM)
        
        btn_spawn = tk.Button(bottom_row, text="Spawn", font=("Segoe UI", 8, "bold"), bg="#27AE60", fg="white", bd=0, pady=2, command=self.spawn_from_pc)
        btn_spawn.pack(side=tk.TOP, fill=tk.X, expand=True, pady=(0, 2))
        
        bottom_subrow = tk.Frame(bottom_row, bg=bg_main)
        bottom_subrow.pack(side=tk.TOP, fill=tk.X, expand=True)

        btn_release = tk.Button(bottom_subrow, text="Release", font=("Segoe UI", 8, "bold"), bg="#8E44AD", fg="white", bd=0, pady=2, command=self.release_from_pc)
        btn_release.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 1))
        
        self.btn_toy = tk.Button(bottom_subrow, text="Toy", font=("Segoe UI", 8, "bold"), bg="#E67E22", fg="white", bd=0, pady=2, command=self.toggle_toy_ball)
        self.btn_toy.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(1, 0))

        # Re-initialize trainer if selected previously
        saved_trainer = self.save_mgr.data.get("settings", {}).get("trainer_selection", "None")
        self.trainer = None
        if saved_trainer != "None":
            self._spawn_new_trainer(saved_trainer, spawn_from_side=True)

        self.discord_rpc = DiscordRPC("1517136709039685685") 
        self.discord_rpc.update_loop(self.root)

        self.build_spawn_pool()
        self.revert_all_megas_to_base()
        self.combo.bind("<<ComboboxSelected>>", self.on_combo_select)
        self.update_pc_ui()
        self.restore_active_pets()
        
        self.root.after(15000, self.wild_spawner_loop)
        self.root.after(10000, self.xp_tick_loop)
        self.root.after(600000, self.egg_laying_loop) 
        self.root.after(120000, self.berry_spawner_loop) 
        self.root.after(90000, self.megastone_spawner_loop)
        self.root.mainloop()

    def spawn_megastone(self, spawn_from_sky=False):
        base_dir = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        def remove_stone(s):
            if s in self.active_megastones:
                self.active_megastones.remove(s)
        stone = InteractiveMegastone(
            self.root, base_dir, self.get_all_pets, None,
            game_controller_ref=self, spawn_from_sky=spawn_from_sky
        )
        stone.on_destroy = lambda: remove_stone(stone)
        self.active_megastones.append(stone)

    def megastone_spawner_loop(self):
        self.active_megastones = [m for m in self.active_megastones if m.current_state != 'exiting']
        if len(self.active_megastones) == 0 and random.randint(1, 100) <= 15:
            self.spawn_megastone(spawn_from_sky=False)
        self.root.after(random.randint(180000, 360000), self.megastone_spawner_loop)

    def berry_spawner_loop(self):
        if not self.save_mgr.data.get("settings", {}).get("allow_berries", True):
            self.root.after(random.randint(120000, 240000), self.berry_spawner_loop)
            return
        self.active_berries = [b for b in self.active_berries if b.current_state != 'exiting']
        if random.randint(1, 100) <= 25: 
            base_dir = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            def remove_berry(b):
                if b in self.active_berries: self.active_berries.remove(b)
            berry = InteractiveBerry(self.root, base_dir, self.get_all_pets, None)
            berry.on_destroy = lambda: remove_berry(berry)
            self.active_berries.append(berry)
        self.root.after(random.randint(120000, 240000), self.berry_spawner_loop)

    def toggle_toy_ball(self):
        if hasattr(self, 'active_toy') and self.active_toy:
            self.active_toy.destroy()
        else:
            base_dir = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            start_coords = (self.trainer.x, self.trainer.y) if self.trainer else None
            self.active_toy = InteractivePokeball(self.root, base_dir, self.get_all_pets, self.clear_toy, start_coords=start_coords)
            if self.trainer:
                self.active_toy.x = self.trainer.x
                self.active_toy.y = self.trainer.y
                self.active_toy.v_x_velocity = random.choice([-15, 15])
                self.active_toy.v_y_velocity = -20
            self.btn_toy.config(text="Remove Toy", bg="#E74C3C")
            
    def clear_toy(self):
        self.active_toy = None
        if hasattr(self, 'btn_toy') and self.btn_toy.winfo_exists():
            self.btn_toy.config(text="Toy (Pokéball)", bg="#E67E22")

    def on_trainer_select(self, event=None):
        selection = self.trainer_var.get()
        if "settings" not in self.save_mgr.data: self.save_mgr.data["settings"] = {}
        self.save_mgr.data["settings"]["trainer_selection"] = selection
        self.save_mgr.save_data()
        
        if self.trainer:
            self.trainer.walk_away_and_destroy(lambda: self._spawn_new_trainer(selection, spawn_from_side=True))
        else:
            self._spawn_new_trainer(selection, spawn_from_side=True)
            
    def _spawn_new_trainer(self, selection, spawn_from_side=False):
        if selection == "Boy":
            self.trainer = DesktopTrainer(self, "boy", spawn_from_side=spawn_from_side)
        elif selection == "Girl":
            self.trainer = DesktopTrainer(self, "girl", spawn_from_side=spawn_from_side)
        else:
            self.trainer = None

    def get_all_pets(self):
        return self.active_instances + self.wild_instances + self.overflow_instances

    def sync_settings(self):
        if "settings" not in self.save_mgr.data:
            self.save_mgr.data["settings"] = {}
        if hasattr(self, 'allow_wild_var'):
            self.save_mgr.data["settings"]["allow_wild"] = self.allow_wild_var.get()
        if hasattr(self, 'allow_breed_var'):
            self.save_mgr.data["settings"]["allow_breeding"] = self.allow_breed_var.get()
        if hasattr(self, 'allow_moves_var'):
            self.save_mgr.data["settings"]["allow_moves"] = self.allow_moves_var.get()
        if hasattr(self, 'allow_berries_var'):
            self.save_mgr.data["settings"]["allow_berries"] = self.allow_berries_var.get()
        if hasattr(self, 'leg_slider') and self.leg_slider.winfo_exists():
            self.save_mgr.data["settings"]["legendary_cooldown"] = int(self.leg_slider.get())
        if hasattr(self, 'type_slider') and self.type_slider.winfo_exists():
            self.save_mgr.data["settings"]["type_cooldown"] = int(self.type_slider.get())
        self.save_mgr.save_data()

    def sync_fly_height(self, event=None):
        pet = self.get_selected_pet()
        if not pet: return
        
        pct = self.fly_height_var.get()
        
        pet["flying_height_pct"] = pct
        for p in self.save_mgr.data["inventory"]:
            if p["id"] == pet["id"]:
                p["flying_height_pct"] = pct
                break
        self.save_mgr.save_data()
        
        for instance in self.active_instances + getattr(self, 'overflow_instances', []):
            if instance.pet_data["id"] == pet["id"]:
                instance.recalculate_floor(pct)
                break

    def reset_fly_height(self):
        self.fly_height_var.set(3.0)
        self.sync_fly_height()

    def build_spawn_pool(self):
        self.spawn_pool_species = []
        self.spawn_pool_weights = []
        self.evo_parents = {}
        self.species_flying_status = {}
        self.mega_forms = {}
        self.mega_to_base = {}
        
        all_available = [d for d in os.listdir(self.pets_directory) if os.path.isdir(os.path.join(self.pets_directory, d))]
        
        for species in sorted(all_available):
            if species.endswith("_mega"):
                base_sp = species[:-5]
                self.mega_forms.setdefault(base_sp, []).append(species)
                self.mega_to_base[species] = base_sp
            elif "_mega_" in species:
                base_sp = species.split("_mega_")[0]
                self.mega_forms.setdefault(base_sp, []).append(species)
                self.mega_to_base[species] = base_sp
            config_path = os.path.join(self.pets_directory, species, "config.json")
            try:
                with open(config_path, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
                
                physics = cfg.get("physics", {})
                self.species_flying_status[species] = physics.get("is_flying", False)
                
                rpg_data = cfg.get("rpg_data", {})
                weight = rpg_data.get("spawn_rate", 10)
                
                self.spawn_pool_species.append(species)
                self.spawn_pool_weights.append(weight)

                evolves_to = rpg_data.get("evolves_to", [])
                if evolves_to and evolves_to[0] != "none":
                    for evo in evolves_to:
                        self.evo_parents[evo] = species

            except Exception as e:
                print(f"[!] Error reading config for {species}: {e}")

    def get_base_form(self, species):
        current = self.mega_to_base.get(species, species)
        visited = set()
        while current in self.evo_parents and current not in visited:
            visited.add(current)
            current = self.evo_parents[current]
        return current

    def revert_all_megas_to_base(self):
        changed = False
        for p in self.save_mgr.data.get("inventory", []):
            sp = p.get("species")
            if sp in self.mega_to_base:
                p["species"] = self.mega_to_base[sp]
                changed = True
        if changed:
            self.save_mgr.save_data()

    def add_megastone_to_inventory(self, delta=1):
        items = self.save_mgr.data.setdefault("items", {"megastones": 0})
        items["megastones"] = max(0, items.get("megastones", 0) + delta)
        self.save_mgr.save_data()
        self.refresh_inventory_ui()

    def refresh_inventory_ui(self):
        if hasattr(self, 'inv_count_lbl') and self.inv_count_lbl.winfo_exists():
            count = self.save_mgr.data.get("items", {}).get("megastones", 0)
            self.inv_count_lbl.config(text=f"Megastone x{count}")
        if hasattr(self, 'inv_stone_btn') and self.inv_stone_btn.winfo_exists():
            count = self.save_mgr.data.get("items", {}).get("megastones", 0)
            self.inv_stone_btn.config(state=tk.NORMAL if count > 0 else tk.DISABLED)

    def use_megastone_from_inventory(self):
        count = self.save_mgr.data.get("items", {}).get("megastones", 0)
        if count <= 0:
            return
        self.add_megastone_to_inventory(-1)
        self.spawn_megastone(spawn_from_sky=True)

    def open_inventory_menu(self):
        if hasattr(self, 'inventory_window') and self.inventory_window.winfo_exists():
            self.inventory_window.focus()
            self.refresh_inventory_ui()
            return

        self.inventory_window = tk.Toplevel(self.root)
        self.inventory_window.title("Inventory")
        self.inventory_window.geometry("210x140")
        self.inventory_window.attributes('-topmost', True)
        self.inventory_window.config(bg="#ECF0F1")

        container = tk.Frame(self.inventory_window, bg="#ECF0F1")
        container.pack(fill=tk.BOTH, expand=True, padx=15, pady=12)

        base_dir = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        stone_path = os.path.join(base_dir, "game_env", "ui", "Megastone.png")
        try:
            from PIL import Image, ImageTk
            raw = Image.open(stone_path).convert("RGBA").resize((48, 48), Image.Resampling.NEAREST)
            self.inv_stone_img = ImageTk.PhotoImage(raw)
            self.inv_stone_btn = tk.Button(
                container, image=self.inv_stone_img, bg="#FFFFFF", bd=1, relief=tk.RAISED,
                cursor="hand2", command=self.use_megastone_from_inventory
            )
        except Exception:
            self.inv_stone_btn = tk.Button(
                container, text="Megastone", bg="#9B59B6", fg="white", bd=0, pady=6,
                command=self.use_megastone_from_inventory
            )
        self.inv_stone_btn.pack(pady=(4, 6))

        self.inv_count_lbl = tk.Label(container, text="", font=("Segoe UI", 9, "bold"), bg="#ECF0F1", fg="#2C3E50")
        self.inv_count_lbl.pack()
        tk.Label(container, text="(Click to drop on screen)", font=("Segoe UI", 7), bg="#ECF0F1", fg="#7F8C8D").pack()
        self.refresh_inventory_ui()

    def has_mega_form(self, species):
        return species in getattr(self, 'mega_forms', {})

    def hide_pc_ui(self):
        if len(self.active_instances) == 0 and len(self.wild_instances) == 0:
            import tkinter.messagebox as mb
            mb.showwarning("Security", "You cannot hide the PC if there are no Pokémon on screen.\nYou would have no way to open it again.")
            return
        self.root.withdraw()

    def show_pc_ui(self, preselect_pet_data=None):
        self.root.deiconify()
        
        if preselect_pet_data:
            shiny_tag = " ★" if preselect_pet_data.get("is_shiny", False) else ""
            species_name = display_species_name(preselect_pet_data["species"])
            target_str = f"{species_name}{shiny_tag} - lvl.{preselect_pet_data['level']}"
            
            for idx, val in enumerate(self.combo['values']):
                if val.startswith(target_str):
                    self.combo.current(idx)
                    self.on_combo_select()
                    break

    def get_selected_pet(self):
        selection = self.combo_var.get()
        if selection == "(Empty)" or not selection: return None
        base_str = selection.split(" (x")[0]
        parts = base_str.split(" - lvl.")
        raw_species = parts[0]
        is_shiny_spawn = "★" in raw_species
        species_label = raw_species.replace(" ★", "")
        target_species = next(
            (
                p["species"]
                for p in self.save_mgr.data["inventory"]
                if display_species_name(p["species"]) == species_label
            ),
            None,
        )
        if target_species is None:
            return None
        target_level = int(parts[1])
        
        matches = [p for p in self.save_mgr.data["inventory"] if p["species"] == target_species and p["level"] == target_level and p.get("is_shiny", False) == is_shiny_spawn and not p.get("is_egg", False)]
        if not matches:
            return None
        active_ids = {inst.pet_data["id"] for inst in self.active_instances + self.overflow_instances}
        matches.sort(key=lambda p: (p["id"] in active_ids, p.get("mega_unlocked", False)), reverse=True)
        return matches[0]

    def on_combo_select(self, event=None):
        pet = self.get_selected_pet()
        
        # Strict cleanup: Destroy the previous button if it exists
        if hasattr(self, 'btn_alter') and self.btn_alter:
            self.btn_alter.pack_forget()
            self.btn_alter.destroy()
            self.btn_alter = None

        new_mega_key = (pet["id"], pet["species"], pet.get("mega_unlocked", False)) if pet else None
        if getattr(self, '_mega_row_key', None) != new_mega_key:
            if hasattr(self, 'mega_row') and self.mega_row:
                self.mega_row.pack_forget()
                self.mega_row.destroy()
                self.mega_row = None
            self._mega_row_key = None

        if pet:
            from PIL import Image, ImageTk
            import os
            pet_dir = os.path.join(self.pets_directory, pet["species"])
            if pet.get("is_shiny", False):
                img_path = os.path.join(pet_dir, "shiny", "idle_0.png")
                if not os.path.exists(img_path):
                    img_path = os.path.join(pet_dir, "idle_0.png")
            else:
                img_path = os.path.join(pet_dir, "idle_0.png")
            
            if os.path.exists(img_path):
                try:
                    raw_img = Image.open(img_path).convert("RGBA")
                    # Clean alpha
                    r, g, b, a = raw_img.split()
                    a = a.point(lambda p: 255 if p > 127 else 0)
                    raw_img = Image.merge("RGBA", (r, g, b, a))
                    
                    raw_img = raw_img.resize((48, 48), Image.Resampling.NEAREST)
                    self.preview_img = ImageTk.PhotoImage(raw_img)
                    self.pet_preview_lbl.config(image=self.preview_img)
                except Exception as e:
                    print("Error loading preview:", e)
                    self.pet_preview_lbl.config(image="")
            else:
                self.pet_preview_lbl.config(image="")
                
            self.everstone_var.set(pet.get("everstone", False))
            
            is_fly = self.species_flying_status.get(pet["species"], False)
            if is_fly:
                self.fly_row.pack(fill=tk.X)
                self.fly_height_var.set(pet.get("flying_height_pct", 3.0))
            else:
                self.fly_row.pack_forget()

            if pet.get("mega_unlocked", False) and getattr(self, '_mega_row_key', None) != new_mega_key:
                sp = pet["species"]
                if sp in self.mega_to_base:
                    self._mega_row_key = new_mega_key
                    self.mega_row = tk.Frame(self.fly_wrapper, bg="#ECF0F1")
                    self.mega_row.pack(fill=tk.X, pady=(2, 0))
                    tk.Button(
                        self.mega_row, text="Revert Mega", font=("Segoe UI", 8, "bold"),
                        bg="#E74C3C", fg="white", bd=0, pady=2,
                        command=lambda pid=pet["id"]: self.trigger_mega_evolution(pid, None)
                    ).pack(fill=tk.X, expand=True)
                elif sp in self.mega_forms:
                    self._mega_row_key = new_mega_key
                    megas = self.mega_forms[sp]
                    self.mega_row = tk.Frame(self.fly_wrapper, bg="#ECF0F1")
                    self.mega_row.pack(fill=tk.X, pady=(2, 0))
                    for idx, m_sp in enumerate(megas):
                        if len(megas) == 1:
                            lbl = "Mega Evolve"
                        elif sp == "lucario":
                            lbl = "Mega" if idx == 0 else "Mega Z"
                        else:
                            lbl = "Mega X" if idx == 0 else "Mega Y"
                        tk.Button(
                            self.mega_row, text=lbl, font=("Segoe UI", 8, "bold"),
                            bg="#9B59B6", fg="white", bd=0, pady=2,
                            command=lambda pid=pet["id"], target=m_sp: self.trigger_mega_evolution(pid, target)
                        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0 if idx == 0 else 2, 0))

        else:
            if hasattr(self, 'pet_preview_lbl'):
                self.pet_preview_lbl.config(image="")
            self.everstone_var.set(False)
            self.fly_row.pack_forget()

    def trigger_mega_evolution(self, pet_id, target_mega_species=None):
        pet_data = next((p for p in self.save_mgr.data["inventory"] if p["id"] == pet_id), None)
        if not pet_data:
            return

        active_pet = next((p for p in self.active_instances + self.overflow_instances if p.pet_data["id"] == pet_id), None)
        if active_pet and getattr(active_pet, 'is_dynamaxed', False):
            import tkinter.messagebox as mb
            mb.showwarning("Mega Evolution", "You cannot Mega Evolve this Pokémon while it is in Dynamax/Gigantamax.")
            return

        current_sp = pet_data["species"]
        if target_mega_species is None:
            if current_sp not in self.mega_to_base:
                return
            target_sp = self.mega_to_base[current_sp]
        else:
            target_sp = target_mega_species
            for other in self.save_mgr.data["inventory"]:
                if other["id"] != pet_id and other["species"] in self.mega_to_base:
                    other_base = self.mega_to_base[other["species"]]
                    other_inst = next((p for p in self.active_instances + self.overflow_instances if p.pet_data["id"] == other["id"]), None)
                    if other_inst:
                        other_inst.swap_form_generic(other_base, ["#FF4DFF", "#00E5FF", "#FFD700", "#FFFFFF"])
                    else:
                        other["species"] = other_base

        def finish_mega_ui():
            self.save_mgr.save_data()
            self.update_pc_ui()

            shiny_tag = " ★" if pet_data.get("is_shiny", False) else ""
            species_name = display_species_name(pet_data["species"])
            target_str = f"{species_name}{shiny_tag} - lvl.{pet_data['level']}"
            found = False
            for idx, val in enumerate(self.combo['values']):
                if val.startswith(target_str):
                    self.combo.current(idx)
                    self.on_combo_select()
                    found = True
                    break
            if not found and self.search_var.get().strip():
                self.search_var.set("")
                for idx, val in enumerate(self.combo['values']):
                    if val.startswith(target_str):
                        self.combo.current(idx)
                        self.on_combo_select()
                        break

        if active_pet:
            if target_mega_species is not None:
                if getattr(active_pet, '_mega_animating', False):
                    return
                active_pet.animate_mega_evolution(target_sp, on_complete=finish_mega_ui)
                return
            active_pet.swap_form_generic(target_sp, ["#FF4DFF", "#00E5FF", "#FFD700", "#FFFFFF"])
        else:
            pet_data["species"] = target_sp

        finish_mega_ui()

    def trigger_alter_form(self, pet_id):
        active_pet = next((p for p in self.active_instances if p.pet_data["id"] == pet_id), None)
        
        if active_pet:
            active_pet.manual_alter_form()
            
            # 3. CRITICAL: Save structural change to disk
            self.save_mgr.save_data()
            
            # 4. Refresh UI to prevent dropdown crashes
            self.update_pc_ui()
            
            new_name = display_species_name(active_pet.pet_data["species"])
            for idx, val in enumerate(self.combo['values']):
                if val.lower().startswith(new_name.lower()):
                    self.combo.current(idx)
                    self.on_combo_select()
                    break
        else:
            import tkinter.messagebox as mb
            mb.showwarning("Alternate Form", "Giratina must be outside the PC (Spawn) to change its form.")

    def on_everstone_toggle(self):
        pet = self.get_selected_pet()
        if pet:
            selection = self.combo_var.get()
            base_str = selection.split(" (x")[0]
            parts = base_str.split(" - lvl.")
            raw_species = parts[0]
            is_shiny_spawn = "★" in raw_species
            target_species = raw_species.replace(" ★", "").lower()
            target_level = int(parts[1])
            new_state = self.everstone_var.get()
            
            for p in self.save_mgr.data["inventory"]:
                if p["species"] == target_species and p["level"] == target_level and p.get("is_shiny", False) == is_shiny_spawn and not p.get("is_egg", False):
                    p["everstone"] = new_state
                    
            # LOGICAL FIX: Replaced load_save() (which deleted RAM data) with save_data()
            self.save_mgr.save_data()
            
            if not new_state:
                for active_pet in self.active_instances:
                    if active_pet.pet_data["species"] == target_species and active_pet.pet_data["level"] == target_level and active_pet.pet_data.get("is_shiny", False) == is_shiny_spawn:
                        active_pet.check_evolution()

    def confirm_reset(self):
        if messagebox.askyesno("Restart", "WARNING: This action will delete all your pokémon and reset the game data.\n\nProceed?"):
            StarterSelectionWindow(self.root, self.pets_directory, self.execute_reset)

    def execute_reset(self, chosen_species):
        if hasattr(self, 'active_toy') and self.active_toy:
            self.active_toy.destroy()
            
        for pet in self.active_instances + self.wild_instances:
            pet.window.destroy()
        self.active_instances.clear()
        self.wild_instances.clear()
        
        self.save_mgr.reset_save(chosen_species)
        
        self.update_pc_ui()
        self.restore_active_pets() 
        self.show_pc_ui()

    def update_pc_ui(self):
        if not self.save_mgr.data["inventory"]:
            self.content_frame.pack_forget()
            self.empty_frame.pack(fill=tk.BOTH, expand=True)
            self.full_display_list = ["(Empty)"]
            self.filter_pc_list()
            return
        else:
            self.empty_frame.pack_forget()
            self.content_frame.pack(fill=tk.BOTH, expand=True)
            
        if not self.save_mgr.data["inventory"]:
            self.full_display_list = ["(Empty)"]
        else:
            formatted_list = []
            for p in self.save_mgr.data["inventory"]:
                if p.get("is_egg", False): continue
                
                shiny_tag = " ★" if p.get("is_shiny", False) else ""
                species_name = display_species_name(p["species"])
                formatted_list.append(f"{species_name}{shiny_tag} - lvl.{p['level']}")
            
            if not formatted_list:
                self.full_display_list = ["(Empty)"]
            else:
                unique_owned = sorted(list(set(formatted_list)))
                display_list = []
                for p_str in unique_owned:
                    count = formatted_list.count(p_str)
                    if count > 1: 
                        display_list.append(f"{p_str} (x{count})")
                    else: 
                        display_list.append(p_str)
                self.full_display_list = display_list
                
        self.filter_pc_list()

    def filter_pc_list(self, *args):
        search_query = self.search_var.get().lower().strip()
        current_selection = self.combo_var.get()
        
        if not hasattr(self, 'full_display_list'):
            return

        if not search_query:
            filtered = self.full_display_list
        else:
            filtered = [item for item in self.full_display_list if search_query in item.lower()]
            
        if not filtered:
            filtered = ["(No results)"]
            
        self.combo['values'] = filtered
        
        if current_selection in filtered:
            self.combo.set(current_selection)
        else:
            self.combo.current(0)
            
        self.on_combo_select()

    def spawn_from_pc(self):
        selection = self.combo_var.get()
        if selection == "(Empty)" or not selection: return
        
        active_pets_only = len([p for p in self.active_instances if not getattr(p, 'is_egg', False)])
        if active_pets_only >= 6:
            import tkinter.messagebox as mb
            mb.showwarning("Team Limit", "You cannot have more than 6 Pokémon outside the PC at the same time.")
            return

        base_str = selection.split(" (x")[0]
        parts = base_str.split(" - lvl.")
        raw_species = parts[0]
        
        is_shiny_spawn = "★" in raw_species
        species_label = raw_species.replace(" ★", "")
        target_species = next(
            (
                p["species"]
                for p in self.save_mgr.data["inventory"]
                if display_species_name(p["species"]) == species_label
            ),
            None,
        )
        if target_species is None:
            return
        target_level = int(parts[1])
        
        owned_matches = [p for p in self.save_mgr.data["inventory"] if p["species"] == target_species and p["level"] == target_level and p.get("is_shiny", False) == is_shiny_spawn and not p.get("is_egg", False)]
        active_ids = [pet.pet_data["id"] for pet in self.active_instances]
        
        available_pet = next((p for p in owned_matches if p["id"] not in active_ids), None)
        
        if available_pet:
            if self.trainer:
                target_x = random.randint(100, self.root.winfo_screenwidth() - 100)
                floor_y = self.trainer.default_floor_y + self.trainer.size_h - self.trainer.offset_y
                target_y = floor_y - 24
                def on_reach(pb_file=None):
                    try:
                        import pygame
                        snd_path = os.path.join(self.trainer.base_dir, "game_env", "sounds", "return.wav")
                        if os.path.exists(snd_path):
                            snd = pygame.mixer.Sound(snd_path)
                            snd.set_volume(0.01)
                            snd.play()
                    except: pass
                    self.spawn_entity(available_pet, is_wild=False, coords=(target_x, "floor"))
                self.trainer.spawn_pokeball_to(target_x, target_y, on_reach)
            else:
                self.spawn_entity(available_pet, is_wild=False)
        else:
            print(f"[!] You already have all your {target_species} (lvl.{target_level}) on screen.")

    def release_from_pc(self):
        pet_to_release = self.get_selected_pet()
        if not pet_to_release: return
        
        active_ids = [pet.pet_data["id"] for pet in self.active_instances]
        if pet_to_release["id"] in active_ids:
            import tkinter.messagebox as mb
            mb.showwarning("Operation Denied", "You must store this Pokémon in the PC before releasing it.")
            return

        species_name = display_species_name(pet_to_release["species"])
        if messagebox.askyesno("Release Entity", f"Are you sure you want to release this {species_name}?\nThis action will destroy its data forever."):
            self.save_mgr.data["inventory"] = [p for p in self.save_mgr.data["inventory"] if p["id"] != pet_to_release["id"]]
            self.save_mgr.save_data()
            self.update_pc_ui()
            print(f"[+] Entity {species_name} removed from local database.")

    def restore_active_pets(self):
        active_ids = self.save_mgr.data.get("active_pets", [])
        active_pets_data = []
        
        for pid in active_ids:
            pet_data = next((p for p in self.save_mgr.data["inventory"] if p["id"] == pid), None)
            if pet_data:
                active_pets_data.append(pet_data)
                
        active_pets_data.sort(key=lambda x: x.get("is_egg", False))
        self._chain_spawn(active_pets_data, 0)

    def _chain_spawn(self, pet_list, current_index):
        if current_index >= len(pet_list):
            return
            
        self.spawn_entity(pet_list[current_index], is_wild=False)
        self.root.after(500, lambda: self._chain_spawn(pet_list, current_index + 1))

    def spawn_entity(self, pet_data, is_wild, coords=None, is_mid_evo=False, evo_channel=None, is_overflow=False):
        pet_dir = os.path.join(self.pets_directory, pet_data["species"])
        if not os.path.exists(os.path.join(pet_dir, "config.json")):
            print(f"Error: No assets exist for {pet_data['species']}")
            return
            
        pet = DesktopPet(
            self.root, pet_data, is_wild, self.on_pet_removed, self.on_pet_caught, 
            self.show_pc_ui, self.on_pet_evolve, coords, is_mid_evo, evo_channel, 
            is_overflow=is_overflow, get_all_pets_callback=self.get_all_pets, game_controller_ref=self
        )
        
        if is_wild: 
            self.wild_instances.append(pet)
        elif is_overflow: 
            self.overflow_instances.append(pet)
        else: 
            self.active_instances.append(pet)
            self.sync_save_state()
            # FIX: The last Pokémon from the PC captures Discord's attention
            if hasattr(self, 'discord_rpc'):
                self.discord_rpc.set_target(pet)

    def wild_spawner_loop(self):
        if self.save_mgr.data.get("settings", {}).get("allow_wild", True):
            if len(self.wild_instances) < 4:
                spawn_probability = random.randint(1, 100)
                
                if spawn_probability <= 20:
                    if self.spawn_pool_species:
                        target = random.choices(
                            population=self.spawn_pool_species, 
                            weights=self.spawn_pool_weights, 
                            k=1
                        )[0]
                        
                        is_shiny_roll = random.randint(1, 100) == 1
                        lvl = random.randint(1, 10)
                        
                        wild_data = {
                            "id": str(uuid.uuid4()), "species": target, "level": lvl, 
                            "xp": 0, "is_shiny": is_shiny_roll, "last_evolution_level": lvl,
                            "flying_height_pct": 3.0, "xp_boost_expiry": 0
                        }
                        self.spawn_entity(wild_data, is_wild=True)
                        
        next_interval = random.randint(45000, 75000)
        self.root.after(next_interval, self.wild_spawner_loop)

    def xp_tick_loop(self):
        for pet in self.active_instances:
            if not pet.is_wild:
                if getattr(pet, 'is_egg', False):
                    rem = pet.pet_data.get("hatch_time_remaining", random.randint(900000, 1800000))
                    rem -= 10000 
                    pet.pet_data["hatch_time_remaining"] = rem
                    
                    if rem <= 0 and pet.current_state not in ['evolving_start', 'evolving_finish', 'exiting']:
                        pet.pet_data["hatch_time_remaining"] = 0
                        pet.hatch_egg()
                else:
                    pet.gain_xp(20) 
                
        self.save_mgr.save_data()
        self.update_pc_ui() 
        self.root.after(10000, self.xp_tick_loop)

    def egg_laying_loop(self):
        if self.save_mgr.data.get("settings", {}).get("allow_breeding", True):
            has_egg = any(getattr(p, 'is_egg', False) for p in self.active_instances)
            
            if not has_egg:
                fully_evolved_pets = []
                for pet in self.active_instances:
                    if not pet.is_wild and not getattr(pet, 'is_egg', False):
                        rpg = pet.config.get("rpg_data", {})
                        evos = rpg.get("evolves_to", [])
                        if not evos or evos[0] == "none":
                            fully_evolved_pets.append(pet)
                
                for pet in fully_evolved_pets:
                    if random.randint(1, 100) <= 12: 
                        base_form = self.get_base_form(pet.pet_name)
                        egg_data = {
                            "id": str(uuid.uuid4()), 
                            "species": base_form, 
                            "level": 1, 
                            "xp": 0, 
                            "is_shiny": random.randint(1, 100) <= 25, 
                            "last_evolution_level": 1,
                            "is_egg": True,
                            "everstone": False,
                            "flying_height_pct": 3.0,
                            "hatch_time_remaining": random.randint(900000, 1800000), "xp_boost_expiry": 0
                        }
                        self.save_mgr.data["inventory"].append(egg_data)
                        self.save_mgr.save_data()
                        
                        self.spawn_entity(egg_data, is_wild=False, coords=(pet.x, pet.y))
                        break

        self.root.after(600000, self.egg_laying_loop)

    def on_pet_evolve(self, pet_instance, new_species, is_mid_evo=False, evo_channel=None):
        if getattr(pet_instance, 'is_egg', False):
            pet_instance.pet_data["is_egg"] = False
            self.save_mgr.save_data()
            
            active_count = len([p for p in self.active_instances if not getattr(p, 'is_egg', False) and p != pet_instance])
            
            target_coords = (pet_instance.x, pet_instance.y)
            if pet_instance in self.active_instances:
                self.active_instances.remove(pet_instance)
                # CRITICAL: Syncing here temporarily removes the Pokémon from the "Active" list in JSON
                self.sync_save_state()
            pet_instance.window.destroy()

            if active_count >= 6:
                # OVERFLOW (Walk right and store):
                # Passing is_overflow=True will force FSM to walk and leave.
                # Since it is NOT added to active_instances, it remains safely stored only in PC.
                self.spawn_entity(pet_instance.pet_data, is_wild=False, coords=target_coords, is_mid_evo=is_mid_evo, evo_channel=evo_channel, is_overflow=True)
            else:
                # AVAILABLE SPACE:
                # Hatches normally, enters active_instances and syncs as Active in JSON.
                self.spawn_entity(pet_instance.pet_data, is_wild=False, coords=target_coords, is_mid_evo=is_mid_evo, evo_channel=evo_channel)
            
            self.update_pc_ui()
            return

        pet_instance.pet_data["species"] = new_species
        pet_instance.pet_data["last_evolution_level"] = pet_instance.pet_data["level"]
        self.save_mgr.save_data()

        target_coords = (pet_instance.x, pet_instance.y)
        if pet_instance in self.active_instances:
            self.active_instances.remove(pet_instance)
            self.sync_save_state()
        pet_instance.window.destroy()

        self.spawn_entity(pet_instance.pet_data, is_wild=False, coords=target_coords, is_mid_evo=is_mid_evo, evo_channel=evo_channel)
        self.update_pc_ui()

    def on_pet_removed(self, pet_instance):
        if not getattr(pet_instance, 'is_wild', False):
            sp = pet_instance.pet_data.get("species")
            if sp in self.mega_to_base:
                pet_instance.pet_data["species"] = self.mega_to_base[sp]
        if pet_instance in self.active_instances:
            self.active_instances.remove(pet_instance)
            self.sync_save_state()
            self.update_pc_ui()
            if len(self.active_instances) == 0 and len(self.wild_instances) == 0:
                self.show_pc_ui()
        elif pet_instance in self.wild_instances:
            self.wild_instances.remove(pet_instance)
            if len(self.active_instances) == 0 and len(self.wild_instances) == 0:
                self.show_pc_ui()
        elif pet_instance in getattr(self, 'overflow_instances', []):
            self.overflow_instances.remove(pet_instance)

    def on_pet_caught(self, pet_instance):
        if pet_instance in self.wild_instances:
            self.wild_instances.remove(pet_instance)
            pet_instance.pet_data["id"] = str(uuid.uuid4())
            self.save_mgr.data["inventory"].append(pet_instance.pet_data)
            self.save_mgr.save_data()
            self.update_pc_ui()
            if len(self.active_instances) == 0 and len(self.wild_instances) == 0:
                self.show_pc_ui()

    def sync_save_state(self):
        active_ids = [pet.pet_data["id"] for pet in self.active_instances]
        self.save_mgr.data["active_pets"] = active_ids
        self.save_mgr.save_data()


    def open_settings_menu(self):
        if hasattr(self, 'settings_window') and self.settings_window.winfo_exists():
            self.settings_window.focus()
            return
            
        self.settings_window = tk.Toplevel(self.root)
        self.settings_window.title("Settings")
        self.settings_window.geometry("300x250")
        self.settings_window.attributes('-topmost', True)
        self.settings_window.config(bg="#ECF0F1")
        
        container = tk.Frame(self.settings_window, bg="#ECF0F1")
        container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Trainer Row
        trainer_row = tk.Frame(container, bg="#ECF0F1")
        trainer_row.pack(fill=tk.X, pady=(0, 10))
        tk.Label(trainer_row, text="Trainer:", font=("Segoe UI", 9), bg="#ECF0F1").pack(side=tk.LEFT)
        saved_trainer = self.save_mgr.data.get("settings", {}).get("trainer_selection", "None")
        self.trainer_var = tk.StringVar(value=saved_trainer)
        trainer_combo = ttk.Combobox(trainer_row, textvariable=self.trainer_var, state="readonly", justify="center", values=["None", "Boy", "Girl"])
        trainer_combo.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(10, 0))
        trainer_combo.bind("<<ComboboxSelected>>", self.on_trainer_select)
        
        # Checkboxes Row
        chk_row = tk.Frame(container, bg="#ECF0F1")
        chk_row.pack(fill=tk.X, pady=(0, 10))
        
        self.allow_wild_var = tk.BooleanVar(value=self.save_mgr.data.get("settings", {}).get("allow_wild", True))
        self.allow_breed_var = tk.BooleanVar(value=self.save_mgr.data.get("settings", {}).get("allow_breeding", True))
        self.allow_moves_var = tk.BooleanVar(value=self.save_mgr.data.get("settings", {}).get("allow_moves", True))
        self.allow_berries_var = tk.BooleanVar(value=self.save_mgr.data.get("settings", {}).get("allow_berries", True))
        
        chk_row2 = tk.Frame(container, bg="#ECF0F1")
        chk_row2.pack(fill=tk.X, pady=(0, 10))
        
        tk.Checkbutton(chk_row, text="Wild", font=("Segoe UI", 9), variable=self.allow_wild_var, bg="#ECF0F1", command=self.sync_settings).pack(side=tk.LEFT, expand=True)
        tk.Checkbutton(chk_row, text="Breeding", font=("Segoe UI", 9), variable=self.allow_breed_var, bg="#ECF0F1", command=self.sync_settings).pack(side=tk.LEFT, expand=True)
        
        tk.Checkbutton(chk_row2, text="Berries", font=("Segoe UI", 9), variable=self.allow_berries_var, bg="#ECF0F1", command=self.sync_settings).pack(side=tk.LEFT, expand=True)
        moves_chk = tk.Checkbutton(chk_row2, text="Moves", font=("Segoe UI", 9), variable=self.allow_moves_var, bg="#ECF0F1", command=self.toggle_moves)
        moves_chk.pack(side=tk.LEFT, expand=True)
        
        # Sliders container
        self.sliders_frame = tk.Frame(container, bg="#ECF0F1")
        self.sliders_frame.pack(fill=tk.X, pady=(0, 10))
        
        def update_leg_entry(val):
            self.leg_entry_var.set(str(int(float(val))))
            self.sync_settings()
        def update_leg_slider(*args):
            try:
                val = int(self.leg_entry_var.get())
                if 1 <= val <= 120:
                    self.leg_slider.set(val)
                    self.sync_settings()
            except ValueError: pass
            
        def update_type_entry(val):
            self.type_entry_var.set(str(int(float(val))))
            self.sync_settings()
        def update_type_slider(*args):
            try:
                val = int(self.type_entry_var.get())
                if 1 <= val <= 120:
                    self.type_slider.set(val)
                    self.sync_settings()
            except ValueError: pass

        # Legendary Cooldown
        leg_row = tk.Frame(self.sliders_frame, bg="#ECF0F1")
        leg_row.pack(fill=tk.X, pady=(0, 5))
        tk.Label(leg_row, text="Legendary CD (m):", font=("Segoe UI", 9), bg="#ECF0F1").pack(side=tk.LEFT)
        self.leg_entry_var = tk.StringVar(value=str(self.save_mgr.data.get("settings", {}).get("legendary_cooldown", 60)))
        leg_entry = tk.Entry(leg_row, textvariable=self.leg_entry_var, width=5, justify="center")
        leg_entry.pack(side=tk.RIGHT, padx=(5, 0))
        self.leg_entry_var.trace_add("write", update_leg_slider)
        
        self.leg_slider = ttk.Scale(leg_row, from_=1, to=120, orient=tk.HORIZONTAL, command=update_leg_entry)
        self.leg_slider.set(self.save_mgr.data.get("settings", {}).get("legendary_cooldown", 60))
        self.leg_slider.pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        # Type Cooldown
        type_row = tk.Frame(self.sliders_frame, bg="#ECF0F1")
        type_row.pack(fill=tk.X, pady=(0, 10))
        tk.Label(type_row, text="Type CD (m):", font=("Segoe UI", 9), bg="#ECF0F1").pack(side=tk.LEFT)
        self.type_entry_var = tk.StringVar(value=str(self.save_mgr.data.get("settings", {}).get("type_cooldown", 10)))
        type_entry = tk.Entry(type_row, textvariable=self.type_entry_var, width=5, justify="center")
        type_entry.pack(side=tk.RIGHT, padx=(5, 0))
        self.type_entry_var.trace_add("write", update_type_slider)
        
        self.type_slider = ttk.Scale(type_row, from_=1, to=120, orient=tk.HORIZONTAL, command=update_type_entry)
        self.type_slider.set(self.save_mgr.data.get("settings", {}).get("type_cooldown", 10))
        self.type_slider.pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        self.toggle_moves() # Hide/show sliders on open
        
        # Reset Button
        btn_reset = tk.Button(container, text="Start New Adventure", font=("Segoe UI", 9, "bold"), bg="#E74C3C", fg="white", bd=0, pady=5, command=self.confirm_reset)
        btn_reset.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))

    def toggle_moves(self):
        self.sync_settings()
        if self.allow_moves_var.get():
            self.sliders_frame.pack(fill=tk.X, pady=(0, 10), )
        else:
            self.sliders_frame.pack_forget()


    def exit_game(self):
        if hasattr(self, 'active_toy') and self.active_toy:
            self.active_toy.destroy()
        self.revert_all_megas_to_base()
        self.sync_save_state()
        sys.exit()




