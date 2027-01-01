import math
import random
import time
import tkinter as tk
from PIL import Image, ImageTk


class ArceusMechanics:
    ARCEUS_TYPE_ORDER = (
        "normal", "fighting", "flying", "poison", "ground", "rock",
        "bug", "ghost", "steel", "fire", "water", "grass", "electric",
        "psychic", "ice", "dragon", "dark", "fairy",
    )
    ARCEUS_TYPE_PROFILES = {
        "normal": {
            "form": "arceus_9", "label": "N", "plate": "#A8A878",
            "highlight": "#F5F5E8", "colors": ("#F5F5E8", "#A8A878", "#FFFFFF"),
            "force": 1.0, "pulse_duration": 120,
        },
        "fighting": {
            "form": "arceus_1", "label": "FI", "plate": "#C03028",
            "highlight": "#F08030", "colors": ("#F08030", "#C03028", "#FFE0A0"),
            "force": 1.2, "pulse_duration": 96,
        },
        "flying": {
            "form": "arceus_2", "label": "FL", "plate": "#A890F0",
            "highlight": "#D8C8FF", "colors": ("#D8C8FF", "#A890F0", "#FFFFFF"),
            "force": 1.0, "pulse_duration": 108,
        },
        "poison": {
            "form": "arceus_3", "label": "P", "plate": "#A040A0",
            "highlight": "#D070D0", "colors": ("#D070D0", "#A040A0", "#F8C0FF"),
            "force": 0.9, "pulse_duration": 132,
        },
        "ground": {
            "form": "arceus_4", "label": "G", "plate": "#E0C068",
            "highlight": "#F0D898", "colors": ("#F0D898", "#E0C068", "#FFF4D0"),
            "force": 1.15, "pulse_duration": 126,
        },
        "rock": {
            "form": "arceus_5", "label": "R", "plate": "#B8A038",
            "highlight": "#D8C060", "colors": ("#D8C060", "#B8A038", "#FFF0A0"),
            "force": 1.2, "pulse_duration": 132,
        },
        "bug": {
            "form": "arceus_6", "label": "B", "plate": "#A8B820",
            "highlight": "#D0E040", "colors": ("#D0E040", "#A8B820", "#F4FFB0"),
            "force": 0.95, "pulse_duration": 108,
        },
        "ghost": {
            "form": "arceus_7", "label": "GH", "plate": "#705898",
            "highlight": "#A090D0", "colors": ("#A090D0", "#705898", "#E0D0FF"),
            "force": 1.0, "pulse_duration": 126,
        },
        "steel": {
            "form": "arceus_8", "label": "ST", "plate": "#8888A0",
            "highlight": "#D0D0E0", "colors": ("#D0D0E0", "#8888A0", "#FFFFFF"),
            "force": 1.1, "pulse_duration": 108,
        },
        "fire": {
            "form": "arceus_10", "label": "F", "plate": "#F08030",
            "highlight": "#FFB060", "colors": ("#FFB060", "#F08030", "#FFF0A0"),
            "force": 1.15, "pulse_duration": 96,
        },
        "water": {
            "form": "arceus_11", "label": "W", "plate": "#6890F0",
            "highlight": "#A8C8FF", "colors": ("#A8C8FF", "#6890F0", "#FFFFFF"),
            "force": 1.0, "pulse_duration": 126,
        },
        "grass": {
            "form": "arceus_12", "label": "GR", "plate": "#58A840",
            "highlight": "#B0E880", "colors": ("#B0E880", "#58A840", "#F0FFD0"),
            "force": 0.95, "pulse_duration": 132,
        },
        "electric": {
            "form": "arceus_13", "label": "E", "plate": "#D0A800",
            "highlight": "#FFE878", "colors": ("#FFE878", "#D0A800", "#FFFFFF"),
            "force": 1.05, "pulse_duration": 90,
        },
        "psychic": {
            "form": "arceus_14", "label": "PS", "plate": "#D83868",
            "highlight": "#FFA8C0", "colors": ("#FFA8C0", "#D83868", "#FFE0F0"),
            "force": 0.9, "pulse_duration": 102,
        },
        "ice": {
            "form": "arceus_15", "label": "I", "plate": "#68B8C0",
            "highlight": "#D0FFFF", "colors": ("#D0FFFF", "#68B8C0", "#FFFFFF"),
            "force": 0.9, "pulse_duration": 120,
        },
        "dragon": {
            "form": "arceus_16", "label": "D", "plate": "#5830D0",
            "highlight": "#A880FF", "colors": ("#A880FF", "#5830D0", "#E8D8FF"),
            "force": 1.2, "pulse_duration": 102,
        },
        "dark": {
            "form": "arceus_17", "label": "DK", "plate": "#504038",
            "highlight": "#A89078",
            "colors": ("#17131F", "#241D2D", "#352B40"),
            "force": 1.1, "pulse_duration": 132,
        },
        "fairy": {
            "form": "arceus_18", "label": "FA", "plate": "#D87090",
            "highlight": "#FFD0E0", "colors": ("#FFD0E0", "#D87090", "#FFFFFF"),
            "force": 0.95, "pulse_duration": 114,
        },
    }
    ARCEUS_ATTACK_EFFECTS = {
        "normal": {"style": "burst", "status": None},
        "fighting": {"style": "fist", "status": None},
        "flying": {"style": "wind", "status": None},
        "poison": {"style": "poison_cloud", "status": "poisoned"},
        "ground": {"style": "quake", "status": None},
        "rock": {"style": "rockfall", "status": None},
        "bug": {"style": "swarm", "status": None},
        "ghost": {"style": "haunt", "status": None},
        "steel": {"style": "shards", "status": None},
        "fire": {"style": "explosion", "status": "burning"},
        "water": {"style": "water_wave", "status": None},
        "grass": {"style": "vines", "status": None},
        "electric": {"style": "lightning", "status": None},
        "psychic": {"style": "psychic", "status": None},
        "ice": {"style": "cold_wind", "status": "frozen"},
        "dragon": {"style": "dragon_burst", "status": None},
        "dark": {"style": "shadow", "status": None},
        "fairy": {"style": "sparkles", "status": None},
    }

    def trigger_arceus_judgment(self):
        if self.is_global_mechanic_active():
            return

        normalized_form = self.pet_name.lower().replace("_", "").replace("-", "")
        form_type = self._arceus_type_from_form(self.pet_name)
        self.arceus_fixed_type = (
            form_type if normalized_form != "arceus" else None
        )
        monitor_left, monitor_top, monitor_right, monitor_bottom = (
            self._arceus_get_monitor_bounds()
        )
        self.arceus_monitor_left = monitor_left
        self.arceus_monitor_top = monitor_top
        self.arceus_monitor_width = monitor_right - monitor_left
        self.arceus_monitor_height = monitor_bottom - monitor_top
        self.arceus_screen_left = self.v_x
        self.arceus_screen_top = self.v_y
        self.arceus_screen_width = self.v_width
        self.arceus_screen_height = self.v_height
        self.arceus_floor_y = (
            monitor_bottom - self.size_h - getattr(self, "offset_y", 0)
        )
        self.arceus_cooldown = self.get_legendary_cooldown(72000)
        self.arceus_center_x = (
            monitor_left + self.arceus_monitor_width / 2 - self.arceus_screen_left
        )
        self.arceus_center_y = (
            monitor_top + self.arceus_monitor_height / 2 - self.arceus_screen_top
        )
        self.arceus_absorb_tick = 0
        self.arceus_judgment_tick = 0
        self.arceus_selected_type = None
        self.arceus_type_profile = None
        self.arceus_plate_tick = 0
        self.arceus_plate_selection_tick = None
        self.arceus_selected_plate = None
        self.arceus_original_scale = getattr(self, "scale_mod", 1.0)
        self.arceus_landed = False
        self.arceus_shrink_tick = 0
        self.arceus_hit_targets = set()
        self.arceus_victims = {}
        self.arceus_particles = []
        self.arceus_target_queue = []
        self.arceus_target_pillars = []
        self.arceus_water_waves = []
        self.arceus_lightning = []
        self.arceus_fighting_beams = []
        self.arceus_special_attacks = []
        self.arceus_projectiles = []
        self.arceus_special_beams = []
        self.arceus_bug_beams = []
        self.arceus_bug_webs = {}
        self.arceus_bug_targets = []
        self.arceus_bug_hang_timers_started = False
        self.arceus_shadow_launch_queue = []
        self.arceus_shadow_targets = {}
        self.arceus_shadow_expected_hits = {}
        self.arceus_shadow_hit_counts = {}
        self.arceus_shadow_clones = []
        self.arceus_shadow_absorb_tick = 0
        self.arceus_shadow_launch_tick = 0
        self.arceus_shadow_post_launch_timer = None
        self.arceus_shadow_attack_started = False
        self.arceus_shadow_sprite_cache = {}
        self.arceus_psychic_lock_targets = []
        self.arceus_solar_queue = []
        self.arceus_solar_charge_target = None
        self.arceus_solar_charge_timer = 0
        self.arceus_solar_flight_active = False
        self.arceus_solar_charge_tick = 0
        self.arceus_solar_hit_targets = set()
        if not hasattr(self, "arceus_fire_zones"):
            self.arceus_fire_zones = []
        self.arceus_trail_tick = 0
        self.arceus_beam_ids = []
        self.arceus_rings = []
        self.arceus_orbit_type = None
        self.arceus_orbit_tick = 0
        self.arceus_orbit_transition = None
        self.arceus_plates = []
        self.arceus_phase = 0.0
        self.arceus_orbit_scale = 0.0
        self._arceus_setup_vfx()
        self._arceus_setup_orbits()
        self.current_state = "arceus_absorbing"
        self.schedule_loop(30, self.physics_loop)

    def _arceus_get_monitor_bounds(self):
        try:
            import win32api
            import win32con
        except ImportError:
            return (
                self.v_x, self.v_y,
                self.v_x + self.v_width, self.v_y + self.v_height,
            )

        point = (
            int(self.x + self.size_w / 2),
            int(self.y + self.size_h / 2),
        )
        monitor = win32api.MonitorFromPoint(
            point, win32con.MONITOR_DEFAULTTONEAREST,
        )
        return tuple(win32api.GetMonitorInfo(monitor)["Monitor"])

    def _arceus_type_from_form(self, species):
        normalized = species.lower().replace("_", "").replace("-", "")
        if normalized == "arceus":
            return "normal"
        suffix = normalized.removeprefix("arceus")
        if suffix.isdigit():
            index = int(suffix)
            if 1 <= index <= 8:
                return self.ARCEUS_TYPE_ORDER[index]
            if index == 9:
                return "normal"
            if 10 <= index <= 18:
                return self.ARCEUS_TYPE_ORDER[index - 1]
        return None

    def _arceus_set_type_properties(self, type_name):
        if type_name not in self.ARCEUS_TYPE_PROFILES:
            return
        physics = self.config.setdefault("physics", {})
        for pokemon_type in self.ARCEUS_TYPE_ORDER:
            is_type = pokemon_type == type_name
            setattr(self, f"{pokemon_type}_type", is_type)
            physics[f"{pokemon_type}_type"] = is_type

    def _arceus_setup_vfx(self):
        self.arceus_vfx_win = tk.Toplevel(self.window.master)
        self.arceus_vfx_win.title("VFX_ArceusJudgment")
        self.arceus_vfx_win.overrideredirect(True)
        self.arceus_vfx_win.attributes("-topmost", True)
        transparent = "#010101"
        self.arceus_vfx_win.config(bg=transparent)
        try:
            self.arceus_vfx_win.wm_attributes("-transparentcolor", transparent)
        except tk.TclError:
            pass
        self.arceus_vfx_win.geometry(
            f"{self.arceus_screen_width}x{self.arceus_screen_height}"
            f"+{int(self.arceus_screen_left)}+{int(self.arceus_screen_top)}"
        )
        try:
            user32 = __import__("ctypes").windll.user32
            hwnd = user32.GetParent(
                self.arceus_vfx_win.winfo_id()
            )
            style = user32.GetWindowLongW(hwnd, -20)
            user32.SetWindowLongW(
                hwnd, -20, style | 0x00080000 | 0x00000020,
            )
        except (AttributeError, OSError):
            pass
        self.arceus_vfx_canvas = tk.Canvas(
            self.arceus_vfx_win,
            width=self.arceus_screen_width,
            height=self.arceus_screen_height,
            bg=transparent, highlightthickness=0,
        )
        self.arceus_vfx_canvas.pack()

    def _arceus_setup_orbits(self):
        canvas = self.arceus_vfx_canvas
        anchor_x, anchor_y = self._arceus_orbit_anchor()
        ring_colors = ["#F5C542", "#FFF4B8", "#FFFFFF"]
        for radius, count, speed in [
            (min(self.arceus_monitor_width, self.arceus_monitor_height) * 0.16, 12, 0.035),
            (min(self.arceus_monitor_width, self.arceus_monitor_height) * 0.28, 16, -0.024),
            (min(self.arceus_monitor_width, self.arceus_monitor_height) * 0.40, 20, 0.017),
        ]:
            ids = [
                canvas.create_rectangle(
                    anchor_x, anchor_y, anchor_x + 1, anchor_y + 1,
                    fill=ring_colors[index % len(ring_colors)], outline="",
                )
                for index in range(count)
            ]
            self.arceus_rings.append({
                "ids": ids, "radius": radius, "speed": speed,
                "phase": random.uniform(0, math.tau),
                "colors": [
                    ring_colors[index % len(ring_colors)]
                    for index in range(count)
                ],
            })

        radius = min(
            self.arceus_monitor_width, self.arceus_monitor_height,
        ) * 0.26
        for index, type_name in enumerate(self.ARCEUS_TYPE_ORDER):
            profile = self.ARCEUS_TYPE_PROFILES[type_name]
            outer_id = canvas.create_rectangle(
                anchor_x, anchor_y, anchor_x, anchor_y,
                fill=profile["plate"], outline="",
            )
            inner_id = canvas.create_rectangle(
                anchor_x, anchor_y, anchor_x, anchor_y,
                fill=profile["highlight"], outline="",
            )
            label_id = canvas.create_text(
                anchor_x, anchor_y, text=profile["label"],
                fill="#202020", font=("Consolas", 8, "bold"),
                state="hidden",
            )
            self.arceus_plates.append({
                "outer_id": outer_id, "inner_id": inner_id,
                "label_id": label_id, "type": type_name,
                "profile": profile, "size": 24, "inner_size": 16,
                "angle": index * math.tau / len(self.ARCEUS_TYPE_ORDER),
                "radius": radius,
                "direction": 1 if index % 2 else -1,
                "x": anchor_x, "y": anchor_y,
            })

    def _arceus_orbit_anchor(self):
        return (
            self.x - self.arceus_screen_left + self.size_w / 2,
            self.y - self.arceus_screen_top + self.size_h * 0.62,
        )

    def _arceus_draw_type_plate(self, plate, center_x, center_y, scale):
        canvas = self.arceus_vfx_canvas
        size = plate["size"] * scale
        inner_size = plate["inner_size"] * scale
        left, top = center_x - size / 2, center_y - size / 2
        inset = (size - inner_size) / 2
        canvas.coords(
            plate["outer_id"], left, top, left + size, top + size,
        )
        canvas.coords(
            plate["inner_id"],
            left + inset, top + inset,
            left + inset + inner_size, top + inset + inner_size,
        )
        canvas.coords(plate["label_id"], center_x, center_y)
        canvas.itemconfig(
            plate["label_id"],
            font=("Consolas", max(1, int(8 * scale)), "bold"),
            state="normal" if scale >= 0.25 else "hidden",
        )

    def _arceus_update_type_plates(self):
        anchor_x, anchor_y = self._arceus_orbit_anchor()
        if self.arceus_selected_plate is None:
            progress = min(1, self.arceus_plate_tick / 120)
            speed = 0.018 + 0.42 * progress * progress
            scale = min(1, (self.arceus_plate_tick + 1) / 12)
            for plate in self.arceus_plates:
                plate["angle"] += speed * plate["direction"]
                angle = plate["angle"]
                plate["x"] = anchor_x + math.cos(angle) * plate["radius"]
                plate["y"] = anchor_y + math.sin(angle) * plate["radius"] * 0.62
                self._arceus_draw_type_plate(
                    plate, plate["x"], plate["y"], scale,
                )
            self.arceus_plate_tick += 1
            if self.arceus_plate_tick >= 120:
                self.arceus_selected_plate = random.choice(self.arceus_plates)
                self.arceus_selected_plate["start_x"] = self.arceus_selected_plate["x"]
                self.arceus_selected_plate["start_y"] = self.arceus_selected_plate["y"]
                self.arceus_plate_selection_tick = 0
            return

        self.arceus_plate_selection_tick += 1
        selection_tick = self.arceus_plate_selection_tick
        selected = self.arceus_selected_plate
        progress = min(1, selection_tick / 18)
        for plate in self.arceus_plates:
            if plate is selected:
                x = plate["start_x"] + (anchor_x - plate["start_x"]) * progress
                y = plate["start_y"] + (anchor_y - plate["start_y"]) * progress
                scale = 1 if selection_tick < 15 else (18 - selection_tick) / 3
                plate["x"], plate["y"] = x, y
            else:
                scale = max(0, 1 - selection_tick / 3)
            self._arceus_draw_type_plate(
                plate, plate["x"], plate["y"], scale,
            )

    def _arceus_finish_type_selection(self):
        selected = self.arceus_selected_plate
        if selected is None:
            return
        for plate in self.arceus_plates:
            for key in ("outer_id", "inner_id", "label_id"):
                self.arceus_vfx_canvas.delete(plate[key])

        self._arceus_begin_judgment(selected["type"])

    def _arceus_begin_judgment(self, type_name):
        self.arceus_selected_type = type_name
        self.arceus_type_profile = {
            **self.ARCEUS_TYPE_PROFILES[type_name],
            **self.ARCEUS_ATTACK_EFFECTS[type_name],
        }
        self._arceus_begin_orbit_transition(type_name)
        target_form = self.arceus_type_profile["form"]
        if self.pet_name != target_form:
            self.swap_form_generic(
                target_form,
                [
                    self.arceus_type_profile["plate"],
                    self.arceus_type_profile["highlight"],
                    "#FFFFFF",
                ],
                preserve_state=True,
            )
        self._arceus_set_type_properties(self.arceus_selected_type)
        targets = self._arceus_valid_targets()
        random.shuffle(targets)
        if self.arceus_type_profile["style"] == "explosion":
            self.arceus_target_queue = [
                target for target in targets[:10]
                for _ in range(random.randint(1, 2))
            ]
        elif self.arceus_type_profile["style"] == "water_wave":
            self.arceus_target_queue = [
                target for target in targets[:10]
                for _ in range(random.randint(1, 3))
            ]
        elif self.arceus_type_profile["style"] == "swarm":
            self.arceus_target_queue = list(targets)
            self.arceus_bug_targets = list(targets)
        elif self.arceus_type_profile["style"] == "shadow":
            self.arceus_target_queue = []
            self._arceus_prepare_shadow_attack(targets)
        else:
            self.arceus_target_queue = targets[:10]
        self.arceus_pillar_launch_cooldown = 0
        self.arceus_plates = []
        self.current_state = "arceus_judgment"
        self.arceus_judgment_tick = 0
        if self.arceus_type_profile["style"] not in [
            "lightning", "vines", "psychic", "swarm", "shadow",
        ]:
            self._arceus_create_beam()

    def _arceus_prepare_shadow_attack(self, targets):
        self.arceus_shadow_targets = {
            id(target): target for target in targets
        }
        remaining_hits = {
            id(target): random.randint(5, 10)
            for target in targets
        }
        self.arceus_shadow_expected_hits = dict(remaining_hits)
        self.arceus_shadow_hit_counts = {
            target_id: 0 for target_id in remaining_hits
        }
        previous_target_id = None
        while remaining_hits:
            target_ids = list(remaining_hits)
            random.shuffle(target_ids)
            if (
                len(target_ids) > 1
                and target_ids[0] == previous_target_id
            ):
                target_ids[0], target_ids[1] = target_ids[1], target_ids[0]
            for target_id in target_ids:
                self.arceus_shadow_launch_queue.append(
                    self.arceus_shadow_targets[target_id]
                )
                remaining_hits[target_id] -= 1
                previous_target_id = target_id
                if remaining_hits[target_id] == 0:
                    del remaining_hits[target_id]

    def _arceus_valid_targets(self):
        if not getattr(self, "get_all_pets", None):
            return []
        left, top = self.arceus_screen_left, self.arceus_screen_top
        right = left + self.arceus_screen_width
        bottom = top + self.arceus_screen_height
        return [
            pet for pet in self.get_all_pets()
            if pet is not self and not getattr(pet, "is_egg", False)
            and pet.current_state not in [
                "exiting", "dragged", "arceus_victim_lifted",
                "arceus_fire_blast", "arceus_fighting_barrage",
                "burning", "poisoned", "paralyzed", "frozen", "asleep",
            ]
            and left <= pet.x + pet.size_w / 2 < right
            and top <= pet.y + pet.size_h / 2 < bottom
        ]

    def _arceus_spawn_absorb_wave(self, count):
        canvas = self.arceus_vfx_canvas
        colors = ["#FFFFFF", "#FFF4B8", "#F5C542", "#E0B43C"]
        width, height = self.arceus_screen_width, self.arceus_screen_height
        for _ in range(count):
            edge = random.randrange(4)
            if edge == 0:
                x, y = random.uniform(0, width), 0
            elif edge == 1:
                x, y = width, random.uniform(0, height)
            elif edge == 2:
                x, y = random.uniform(0, width), height
            else:
                x, y = 0, random.uniform(0, height)
            size = random.choice([5, 7, 9])
            start_speed = random.uniform(2, 4)
            self.arceus_particles.append({
                "id": canvas.create_rectangle(
                    x, y, x + 1, y + 1,
                    fill=random.choice(colors), outline="",
                ),
                "x": x, "y": y, "size": size, "age": 0,
                "grow_frames": random.randint(40, 60),
                "start_speed": start_speed,
                "speed": start_speed,
                "target_speed": random.uniform(16, 22),
                "swirl": random.uniform(0.8, 2.2),
                "phase": random.uniform(0, math.tau),
                "life": 240, "fade_frames": 7, "fade_age": 0,
                "fading": False, "type": "origin_energy",
            })

    def _arceus_begin_orbit_transition(self, type_name):
        self.arceus_orbit_type = type_name
        self.arceus_orbit_tick = 0
        if type_name == "normal":
            self.arceus_orbit_transition = None
            return

        particles = []
        for ring in self.arceus_rings:
            for index, item in enumerate(ring["ids"]):
                coords = self.arceus_vfx_canvas.coords(item)
                particles.append({
                    "x": coords[0],
                    "y": coords[1],
                    "size": coords[2] - coords[0],
                    "color": ring["colors"][index],
                })
        self.arceus_orbit_transition = {
            "particles": particles,
            "tick": 0,
            "duration": 30 if type_name == "dark" else 60,
        }
        if type_name == "dark":
            base_radius = min(
                self.arceus_monitor_width, self.arceus_monitor_height,
            )
            for ring_index, ring in enumerate(self.arceus_rings):
                ring_radius = base_radius * (0.12 + ring_index * 0.06)
                ring["shadow_orbits"] = [
                    {
                        "angle": random.uniform(0, math.tau),
                        "base_radius": ring_radius,
                        "radius": ring_radius * random.uniform(0.65, 1.3),
                        "target_radius": ring_radius * random.uniform(0.65, 1.3),
                        "angular_speed": random.choice((-1, 1))
                        * random.uniform(0.12, 0.42),
                        "next_turn": random.randint(3, 10),
                    }
                    for _ in ring["ids"]
                ]

    @staticmethod
    def _arceus_blend_orbit_color(start, end, amount):
        start_rgb = tuple(
            int(start[index:index + 2], 16) for index in (1, 3, 5)
        )
        end_rgb = tuple(
            int(end[index:index + 2], 16) for index in (1, 3, 5)
        )
        blended = tuple(
            round(first + (second - first) * amount)
            for first, second in zip(start_rgb, end_rgb)
        )
        return "#{:02X}{:02X}{:02X}".format(*blended)

    def _arceus_orbit_position(
        self, type_name, ring, ring_index, index, particle_index,
        total_particles, anchor_x, anchor_y,
    ):
        count = len(ring["ids"])
        angle = ring["phase"] + math.tau * index / count
        radius = ring["radius"] * self.arceus_orbit_scale
        tick = self.arceus_orbit_tick

        if type_name == "fire":
            cycle = 112
            phase = (tick + particle_index * 3) % cycle
            inner_radius = radius * 0.18
            if phase < 84:
                progress = phase / 84
                progress = progress * progress * (3 - 2 * progress)
                radius = radius + (inner_radius - radius) * progress
            else:
                progress = (phase - 84) / 28
                progress = progress * progress * (3 - 2 * progress)
                radius = inner_radius + (radius - inner_radius) * progress
        elif type_name == "water":
            radius += (42 + ring_index * 18) * math.sin(
                angle * 2 - tick * 0.075 + ring_index
            )
            angle += 0.1 * math.sin(tick * 0.035 + ring_index)
        elif type_name == "electric":
            angle = math.tau * index / count + ring_index * math.pi / 12
            phase = (tick + (particle_index % 8) * 5) % 70
            progress = phase / 35 if phase < 35 else (70 - phase) / 35
            progress = progress * progress * (3 - 2 * progress)
            radius = (radius * 0.16) + (radius * 1.18 - radius * 0.16) * progress
        elif type_name == "fighting":
            phase = (tick + ring_index * 24) % 72
            if phase < 18:
                progress = phase / 18
                progress = progress * progress * (3 - 2 * progress)
                radius *= 1 - 0.88 * progress
            elif phase < 30:
                progress = (phase - 18) / 12
                progress = progress * progress * (3 - 2 * progress)
                radius *= 0.12 + 1.78 * progress
            elif phase < 42:
                progress = (phase - 30) / 12
                progress = progress * progress * (3 - 2 * progress)
                radius *= 1.9 - 0.9 * progress
        elif type_name == "grass":
            cycle = 128
            phase = (tick + particle_index * 4) % cycle
            inner_radius = max(10, radius * 0.12)
            if phase < 96:
                progress = phase / 96
                progress = progress * progress * (3 - 2 * progress)
            else:
                progress = 1 - (phase - 96) / 32
                progress = progress * progress * (3 - 2 * progress)
            radius = inner_radius + (radius - inner_radius) * progress
            angle += 0.42 * math.sin(progress * math.tau + particle_index * 0.3)
        elif type_name == "psychic":
            strand = particle_index % 2
            strand_index = particle_index // 2
            progress = (
                strand_index / max(1, total_particles / 2)
                + tick * 0.005
            ) % 1
            angle = progress * math.tau * 3 + strand * math.pi
            sphere_radius = min(
                self.arceus_monitor_width, self.arceus_monitor_height,
            ) * 0.22
            sphere_profile = math.sqrt(max(
                0, 1 - (2 * progress - 1) ** 2,
            ))
            helix_radius = sphere_radius * (0.14 + 0.86 * sphere_profile)
            height = min(
                min(self.arceus_monitor_width, self.arceus_monitor_height) * 0.46,
                520,
            )
            return (
                anchor_x + math.cos(angle) * helix_radius,
                anchor_y + (progress - 0.5) * height
                + math.sin(angle) * helix_radius * 0.35,
            )
        elif type_name == "bug":
            web_ring = particle_index // 12
            web_node = particle_index % 12
            angle = (
                math.tau * web_node / 12
                + self.arceus_orbit_tick * 0.018
            )
            radius = (
                min(self.arceus_monitor_width, self.arceus_monitor_height)
                * (0.07 + 0.065 * web_ring)
                * self.arceus_orbit_scale
            )
        elif type_name == "dark":
            orbit = ring["shadow_orbits"][index]
            if self.arceus_orbit_tick >= orbit["next_turn"]:
                orbit["angular_speed"] = random.choice((-1, 1)) * random.uniform(
                    0.12, 0.48,
                )
                orbit["target_radius"] = (
                    orbit["base_radius"] * random.uniform(0.5, 1.35)
                )
                orbit["next_turn"] = (
                    self.arceus_orbit_tick + random.randint(3, 10)
                )
            orbit["angle"] += orbit["angular_speed"]
            orbit["radius"] += (
                orbit["target_radius"] - orbit["radius"]
            ) * 0.14
            radius = orbit["radius"] * self.arceus_orbit_scale
            return (
                anchor_x + math.cos(orbit["angle"]) * radius,
                anchor_y + math.sin(orbit["angle"]) * radius * 0.58,
            )
        else:
            type_index = self.ARCEUS_TYPE_ORDER.index(type_name)
            lobes = 2 + type_index % 5
            radius *= 1 + 0.13 * math.sin(
                lobes * angle - self.arceus_phase * 1.4
            )

        return (
            anchor_x + math.cos(angle) * radius,
            anchor_y + math.sin(angle) * radius * 0.58,
        )

    def _arceus_update_visuals(self):
        canvas = self.arceus_vfx_canvas
        self.arceus_phase += 0.04
        self.arceus_orbit_tick += 1
        waiting_to_descend = (
            self.current_state == "arceus_descending"
            and (
                not self._arceus_psychic_targets_inverted()
                or (
                    self.arceus_type_profile["style"] == "vines"
                    and self._arceus_solar_attacks_pending()
                )
                or (
                    self.arceus_type_profile["style"] == "swarm"
                    and not self._arceus_bug_targets_hanging()
                )
            )
        )
        if self.current_state == "arceus_descending" and not waiting_to_descend:
            self.arceus_orbit_scale = max(0, self.arceus_orbit_scale - 1 / 60)
        elif self.current_state != "arceus_descending":
            self.arceus_orbit_scale = min(1, self.arceus_orbit_scale + 1 / 60)
        anchor_x, anchor_y = self._arceus_orbit_anchor()

        transition = self.arceus_orbit_transition
        transition_progress = 1
        if transition:
            transition["tick"] += 1
            transition_progress = min(
                1, transition["tick"] / transition["duration"],
            )
            transition_progress = (
                transition_progress * transition_progress
                * (3 - 2 * transition_progress)
            )
        total_particles = sum(len(ring["ids"]) for ring in self.arceus_rings)
        particle_index = 0
        dynamic_type = self.arceus_orbit_type not in (None, "normal")
        colors = (
            self.arceus_type_profile["colors"]
            if dynamic_type else None
        )
        for ring_index, ring in enumerate(self.arceus_rings):
            ring["phase"] += ring["speed"]
            count = len(ring["ids"])
            for index, item in enumerate(ring["ids"]):
                if dynamic_type:
                    x, y = self._arceus_orbit_position(
                        self.arceus_orbit_type, ring, ring_index, index,
                        particle_index, total_particles, anchor_x, anchor_y,
                    )
                    color_index = (particle_index + ring_index) % len(colors)
                    color = colors[color_index]
                    if transition:
                        start = transition["particles"][particle_index]
                        x += (start["x"] - x) * (1 - transition_progress)
                        y += (start["y"] - y) * (1 - transition_progress)
                        if self.arceus_orbit_type != "dark":
                            color = self._arceus_blend_orbit_color(
                                start["color"], color, transition_progress,
                            )
                    canvas.itemconfig(item, fill=color)
                else:
                    angle = ring["phase"] + math.tau * index / count
                    radius = ring["radius"] * self.arceus_orbit_scale
                    x = anchor_x + math.cos(angle) * radius
                    y = anchor_y + math.sin(angle) * radius * 0.58
                size = 8 * self.arceus_orbit_scale
                if transition:
                    start_size = transition["particles"][particle_index]["size"]
                    size = start_size + (size - start_size) * transition_progress
                canvas.coords(item, x, y, x + size, y + size)
                particle_index += 1
        if transition and transition["tick"] >= transition["duration"]:
            self.arceus_orbit_transition = None

        alive = []
        for particle in self.arceus_particles:
            particle["life"] -= 1
            particle["age"] += 1
            growth = min(1, particle["age"] / particle["grow_frames"])
            if not particle["fading"] and particle["life"] <= particle["fade_frames"]:
                particle["fading"] = True
                particle["fade_age"] = 0

            if particle["type"] == "origin_energy":
                particle["speed"] = (
                    particle["start_speed"]
                    + (particle["target_speed"] - particle["start_speed"]) * growth
                )
                if not particle["fading"]:
                    dx, dy = anchor_x - particle["x"], anchor_y - particle["y"]
                    distance = max(1.0, math.hypot(dx, dy))
                    if growth < 1 and distance < 48:
                        particle.setdefault(
                            "hold_angle",
                            math.atan2(
                                particle["y"] - anchor_y,
                                particle["x"] - anchor_x,
                            ),
                        )
                        particle["hold_angle"] += 0.12
                        radius = 34 + math.sin(self.arceus_phase + particle["phase"]) * 4
                        particle["x"] = anchor_x + math.cos(particle["hold_angle"]) * radius
                        particle["y"] = anchor_y + math.sin(particle["hold_angle"]) * radius
                    else:
                        particle.pop("hold_angle", None)
                        swirl = (
                            math.sin(self.arceus_phase + particle["phase"])
                            * particle["swirl"]
                        )
                        particle["x"] += dx / distance * particle["speed"] - dy / distance * swirl
                        particle["y"] += dy / distance * particle["speed"] + dx / distance * swirl
                    if growth >= 1 and math.hypot(
                        anchor_x - particle["x"], anchor_y - particle["y"],
                    ) < 28:
                        particle["fading"] = True
                        particle["fade_age"] = 0
            elif particle["type"] == "shadow_absorb":
                if not particle["fading"]:
                    dx, dy = anchor_x - particle["x"], anchor_y - particle["y"]
                    distance = max(1.0, math.hypot(dx, dy))
                    if distance <= particle["speed"]:
                        particle["fading"] = True
                        particle["fade_age"] = 0
                    else:
                        swirl = math.sin(
                            particle["age"] * 0.16 + particle["phase"],
                        ) * particle["swirl"]
                        particle["x"] += (
                            dx / distance * particle["speed"]
                            - dy / distance * swirl
                        )
                        particle["y"] += (
                            dy / distance * particle["speed"]
                            + dx / distance * swirl
                        )
            elif not particle["fading"]:
                particle["x"] += particle["vx"]
                particle["y"] += particle["vy"]
                if particle["type"] == "impact":
                    particle["vy"] += particle["gravity"]

            fade_scale = 1.0
            if particle["fading"]:
                particle["fade_age"] += 1
                fade_scale = max(
                    0.0, 1 - particle["fade_age"] / particle["fade_frames"],
                )
                if particle["fade_age"] >= particle["fade_frames"]:
                    particle["life"] = 0

            size = particle["size"] * growth * fade_scale
            if particle["type"] != "origin_energy":
                size = max(1, size)
            x, y = particle["x"], particle["y"]
            canvas.coords(particle["id"], x, y, x + size, y + size)

            if particle["life"] > 0:
                alive.append(particle)
            else:
                canvas.delete(particle["id"])
        self.arceus_particles = alive

    def _arceus_create_beam(self):
        center = self.arceus_center_x
        colors = (
            self.arceus_type_profile["colors"]
            if self.arceus_type_profile
            else self.ARCEUS_TYPE_PROFILES["normal"]["colors"]
        )
        self.arceus_beam_ids = [
            self.arceus_vfx_canvas.create_rectangle(
                center - 0.5, 0, center + 0.5, self.arceus_screen_height,
                fill=colors[0], outline="", stipple="gray50",
            ),
            self.arceus_vfx_canvas.create_rectangle(
                center - 0.5, 0, center + 0.5, self.arceus_screen_height,
                fill=colors[1], outline="",
            ),
            self.arceus_vfx_canvas.create_rectangle(
                center - 0.5, 0, center + 0.5, self.arceus_screen_height,
                fill=colors[2], outline="",
            ),
        ]

    def _arceus_update_beam(self, tick):
        if not self.arceus_beam_ids:
            return
        transition_frames = 17
        scale = max(
            0, min(1, (tick + 1) / transition_frames, (120 - tick) / transition_frames),
        )
        center = self.arceus_center_x
        for item, full_width in zip(self.arceus_beam_ids, (96, 36, 12)):
            half_width = max(0.5, full_width * scale / 2)
            self.arceus_vfx_canvas.coords(
                item, center - half_width, 0,
                center + half_width, self.arceus_screen_height,
            )

    def _arceus_spawn_target_pillar(self):
        while self.arceus_target_queue:
            target = self.arceus_target_queue.pop(0)
            if target.current_state in ["exiting", "dragged"]:
                continue
            x = target.x - self.arceus_screen_left + target.size_w / 2
            colors = self.arceus_type_profile["colors"]
            ids = [
                self.arceus_vfx_canvas.create_rectangle(
                    x - 0.5, 0, x + 0.5, self.arceus_screen_height,
                    fill=colors[index], outline="",
                    stipple="gray50" if index == 0 else "",
                )
                for index in range(3)
            ]
            self.arceus_target_pillars.append({
                "ids": ids, "target": target, "x": x, "age": 0,
                "hit": False,
            })
            return True
        return False

    def _arceus_schedule_target_pillar(self):
        if self.arceus_pillar_launch_cooldown > 0:
            self.arceus_pillar_launch_cooldown -= 1
            return
        if not self.arceus_target_queue:
            return
        if self._arceus_spawn_target_pillar():
            interval = (
                33 if self.arceus_type_profile["style"] in {
                    "explosion", "water_wave",
                } else 12
            )
            self.arceus_pillar_launch_cooldown = interval - 1

    def _arceus_update_target_pillars(self):
        alive = []
        colors = self.arceus_type_profile["colors"]
        repeat_hits = self.arceus_type_profile["style"] in {
            "explosion", "water_wave",
        }
        for pillar in self.arceus_target_pillars:
            target = pillar["target"]
            pillar["age"] += 1
            age = pillar["age"]
            x = pillar["x"]
            inactive_states = ["exiting", "dragged", "arceus_fighting_barrage"]
            if not repeat_hits:
                inactive_states.extend(["burning", "arceus_fire_blast"])
            target_is_active = target.current_state not in inactive_states
            if target_is_active:
                x = target.x - self.arceus_screen_left + target.size_w / 2
                pillar["x"] = x
            if age <= 12:
                scale = age / 12
            elif age <= 20:
                scale = 1
            else:
                scale = max(0, (30 - age) / 10)

            for item, full_width, color in zip(
                pillar["ids"], (84, 36, 12), colors,
            ):
                half_width = max(0.5, full_width * scale / 2)
                self.arceus_vfx_canvas.coords(
                    item, x - half_width, 0, x + half_width,
                    self.arceus_screen_height,
                )
                self.arceus_vfx_canvas.itemconfig(item, fill=color)

            if age >= 12 and not pillar["hit"]:
                pillar["hit"] = True
                if target_is_active and (
                    repeat_hits or id(target) not in self.arceus_hit_targets
                ):
                    if id(target) not in self.arceus_hit_targets:
                        self._arceus_hit_target(target)
                    self._arceus_spawn_type_effect(target)

            if age < 30:
                alive.append(pillar)
            else:
                for item in pillar["ids"]:
                    self.arceus_vfx_canvas.delete(item)
        self.arceus_target_pillars = alive

    def _arceus_spawn_type_effect(self, target):
        profile = self.arceus_type_profile
        x = target.x - self.arceus_screen_left + target.size_w / 2
        y = target.y - self.arceus_screen_top + target.size_h / 2
        style = profile["style"]
        if style == "explosion":
            self._arceus_apply_fire_blast(target)
            self._arceus_spawn_fire_explosion(x, y)
            self._arceus_spawn_fire_ground_zone(x)
            return
        if style == "fist":
            return
        if style == "water_wave":
            self._arceus_spawn_water_waves(target)
            return
        if style == "lightning":
            self._arceus_spawn_lightning(target)

        colors = profile["colors"]
        count = 24 if style in ["poison_cloud", "cold_wind"] else 18
        for index in range(count):
            angle = math.tau * index / count + random.uniform(-0.2, 0.2)
            speed = random.uniform(3, 9)
            size = random.choice([5, 7, 9])
            gravity = 0.0
            particle_type = "type_effect"
            px, py = x, y
            vx, vy = math.cos(angle) * speed, math.sin(angle) * speed

            if style in ["wind", "cold_wind"]:
                direction = -1 if index % 2 else 1
                vx = direction * random.uniform(4, 10)
                vy = random.uniform(-5, 2)
                px += random.uniform(-45, 45)
                py += random.uniform(-35, 35)
                size = random.choice([3, 5, 7])
            elif style == "poison_cloud":
                px += random.uniform(-55, 55)
                py += random.uniform(-30, 30)
                vx = random.uniform(-1.5, 1.5)
                vy = -random.uniform(1, 4)
                size = random.choice([6, 8, 10])
            elif style == "quake":
                px += random.uniform(-80, 80)
                py += target.size_h * 0.35
                vx = random.uniform(-7, 7)
                vy = -random.uniform(1, 5)
                gravity = 0.3
                particle_type = "impact"
            elif style == "rockfall":
                px += random.uniform(-90, 90)
                py -= random.uniform(60, 170)
                vx = random.uniform(-1.5, 1.5)
                vy = random.uniform(5, 10)
                gravity = 0.2
                particle_type = "impact"
                size = random.choice([8, 12, 16])
            elif style in ["swarm", "psychic"]:
                radius = random.uniform(25, 75)
                px += math.cos(angle) * radius
                py += math.sin(angle) * radius
                vx = -math.sin(angle) * speed * 0.65
                vy = math.cos(angle) * speed * 0.65
                size = random.choice([3, 5, 7])
            elif style == "haunt":
                px += random.uniform(-65, 65)
                py += random.uniform(-60, 60)
                vx = -math.cos(angle) * random.uniform(1, 4)
                vy = -random.uniform(1, 3)
            elif style == "shards":
                vx *= 1.5
                vy *= 1.5
                size = random.choice([3, 5, 8])
            elif style == "vines":
                px += random.uniform(-35, 35)
                py += target.size_h * 0.4
                vx = random.uniform(-2, 2)
                vy = -random.uniform(4, 8)
                size = random.choice([6, 9, 12])
            elif style == "dragon_burst":
                vy -= random.uniform(2, 5)
                size = random.choice([6, 9, 12])
            elif style == "shadow":
                px += math.cos(angle) * random.uniform(40, 90)
                py += math.sin(angle) * random.uniform(40, 90)
                vx = -math.cos(angle) * random.uniform(2, 5)
                vy = -math.sin(angle) * random.uniform(2, 5)
            elif style == "sparkles":
                vx *= 0.55
                vy = -abs(vy) * 0.7
                size = random.choice([3, 4, 6])

            particle_id = self.arceus_vfx_canvas.create_rectangle(
                px, py, px + 1, py + 1,
                fill=random.choice(colors), outline="",
            )
            self.arceus_particles.append({
                "id": particle_id, "x": px, "y": py,
                "vx": vx, "vy": vy, "gravity": gravity,
                "size": size, "age": 0, "grow_frames": 8,
                "fade_frames": 18, "fade_age": 0,
                "fading": False, "life": 42, "type": particle_type,
            })

    def _arceus_spawn_fire_explosion(self, x, y):
        colors = ("#FFF5B0", "#FFD43B", "#FF9A1F", "#F04418", "#B82016")
        for _ in range(72):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(9, 20)
            size = random.choice([7, 10, 13, 16])
            px = x + random.uniform(-8, 8)
            py = y + random.uniform(-8, 8)
            self.arceus_particles.append({
                "id": self.arceus_vfx_canvas.create_rectangle(
                    px, py, px + 1, py + 1,
                    fill=random.choice(colors), outline="",
                ),
                "x": px, "y": py,
                "vx": math.cos(angle) * speed,
                "vy": math.sin(angle) * speed - random.uniform(2, 7),
                "gravity": 0.38, "size": size, "age": 0,
                "grow_frames": 4, "fade_frames": 18, "fade_age": 0,
                "fading": False, "life": 42, "type": "impact",
            })

    def _arceus_spawn_fire_ground_zone(self, x):
        floor_y = (
            self.arceus_monitor_top + self.arceus_monitor_height
            - getattr(self, "offset_y", 0)
        )
        for offset in (-90, -45, 0, 45, 90):
            screen_x = self.arceus_screen_left + x + offset
            self.arceus_fire_zones.append({
                "x": screen_x, "y": floor_y, "expires": time.time() + 10,
            })
            if hasattr(self, "_spawn_fire_puddle_vfx"):
                self._spawn_fire_puddle_vfx(screen_x, floor_y, 10000)

    def _arceus_check_fire_zones(self):
        zones = getattr(self, "arceus_fire_zones", None)
        if not zones:
            return
        now = time.time()
        self.arceus_fire_zones = [
            zone for zone in zones if zone["expires"] > now
        ]
        if not getattr(self, "get_all_pets", None):
            return
        for target in self.get_all_pets():
            if (
                target is self or getattr(target, "is_egg", False)
                or target.current_state.startswith("arceus_")
                or target.current_state in [
                    "exiting", "dragged", "poisoned", "burning",
                    "frozen", "asleep", "paralyzed", "webbed",
                    "bubbled", "tk_lifted", "dragon_fear", "dragon_flee",
                    "digging", "digging_in", "digging_out",
                ]
            ):
                continue
            for zone in self.arceus_fire_zones:
                dx = abs(target.x + target.size_w / 2 - zone["x"])
                dy = abs(target.y + target.size_h - zone["y"])
                if dx < 50 and dy < 25:
                    if hasattr(target, "interrupt_current_state"):
                        target.interrupt_current_state()
                    target.current_state = "burning"
                    target.burning_timer = 250
                    break

    def _arceus_spawn_fighting_impact(self, x, y):
        colors = ("#FFFFFF", "#FFE7A3", "#F08030", "#C03028")
        for _ in range(12):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(2, 7)
            size = random.choice([4, 6, 8])
            px, py = x + random.uniform(-5, 5), y + random.uniform(-5, 5)
            self.arceus_particles.append({
                "id": self.arceus_vfx_canvas.create_rectangle(
                    px, py, px + 1, py + 1,
                    fill=random.choice(colors), outline="",
                ),
                "x": px, "y": py,
                "vx": math.cos(angle) * speed,
                "vy": math.sin(angle) * speed,
                "gravity": 0.1, "size": size, "age": 0,
                "grow_frames": 3, "fade_frames": 10, "fade_age": 0,
                "fading": False, "life": 16, "type": "impact",
            })
        beam_colors = self.arceus_type_profile["colors"]
        ids = [
            self.arceus_vfx_canvas.create_rectangle(
                x - 0.5, 0, x + 0.5, self.arceus_screen_height,
                fill=color, outline="",
                stipple="gray50" if index == 0 else "",
            )
            for index, color in enumerate(beam_colors)
        ]
        self.arceus_fighting_beams.append({
            "ids": ids, "x": x, "age": 0,
        })

    def _arceus_apply_fire_blast(self, target):
        if not getattr(self, "get_all_pets", None):
            targets = [target]
        else:
            targets = list(self.get_all_pets())
            if target not in targets:
                targets.append(target)

        center_x = target.x + target.size_w / 2
        center_y = target.y + target.size_h / 2
        blast_radius = 190
        for pet in targets:
            if (
                pet is self or getattr(pet, "is_egg", False)
                or (
                    pet is not target and pet.current_state in [
                        "exiting", "dragged", "burning",
                        "arceus_fire_blast", "arceus_fighting_barrage",
                    ]
                )
            ):
                continue
            px = pet.x + pet.size_w / 2
            py = pet.y + pet.size_h / 2
            dx, dy = px - center_x, py - center_y
            distance = math.hypot(dx, dy)
            if distance > blast_radius:
                continue

            if hasattr(pet, "interrupt_current_state"):
                pet.interrupt_current_state()
            direction = 1 if dx >= 0 else -1
            falloff = 1 - distance / blast_radius
            pet.arceus_source = self
            pet.arceus_fire_burn_timer = 150
            pet.v_x_velocity = direction * (12 + 9 * falloff)
            pet.v_y_velocity = -(12 + 10 * falloff)
            pet.anchored_hwnd = None
            pet.anchored_rect = None
            pet.climbing_surface = "floor"
            pet.surface_angle = 0
            pet.current_state = "arceus_fire_blast"
            self.arceus_victims[id(pet)] = pet

    def _arceus_start_fighting_barrage(self, target):
        if hasattr(target, "interrupt_current_state"):
            target.interrupt_current_state()
        target.arceus_source = self
        target.arceus_barrage_hits_remaining = random.randint(2, 4)
        target.arceus_barrage_cooldown = 50
        target.arceus_barrage_airborne = False
        target.surface_angle = 0
        target.anchored_hwnd = None
        target.anchored_rect = None
        target.climbing_surface = "floor"
        target.current_state = "arceus_fighting_barrage"
        self.arceus_victims[id(target)] = target
        self._arceus_fighting_strike(target)

    def _arceus_fighting_strike(self, target):
        direction = random.choice((-1, 1))
        target.v_x_velocity = direction * random.uniform(8, 15)
        target.v_y_velocity = -random.uniform(40, 46)
        target.arceus_barrage_airborne = True
        target.arceus_spin_velocity = direction * random.uniform(10, 18)
        self._arceus_spawn_fighting_impact(
            target.x - self.arceus_screen_left + target.size_w / 2,
            target.y - self.arceus_screen_top + target.size_h / 2,
        )

    def _arceus_spawn_water_waves(self, target):
        x = target.x - self.arceus_screen_left + target.size_w / 2
        y = target.y - self.arceus_screen_top + target.size_h
        self.beast_vfx_canvas = self.arceus_vfx_canvas
        self.beast_particles = getattr(self, "beast_particles", [])
        for direction in (-1, 1):
            self.beast_particles.append({
                "id": "dummy", "x": x, "y": y,
                "vx": 15 * direction, "vy": 0,
                "life": 33, "size": 80, "dir": direction,
                "type": "wave", "level": 0, "phase": 0.0,
                "color": "#87CEFA",
            })
        self.arceus_water_waves = [
            particle for particle in self.beast_particles
            if particle["type"] == "wave"
        ]

    def _arceus_spawn_lightning(self, target):
        x = target.x - self.arceus_screen_left + target.size_w / 2
        y = target.y - self.arceus_screen_top + target.size_h / 2
        colors = self.arceus_type_profile["colors"]
        for branch in (-1, 0, 1):
            points = [(x + branch * 34, 0)]
            segments = 8
            for index in range(1, segments):
                progress = index / segments
                points.append((
                    x + branch * 34 * (1 - progress)
                    + random.uniform(-24, 24),
                    y * progress,
                ))
            points.append((x, y))
            line_id = self.arceus_vfx_canvas.create_line(
                *(coordinate for point in points for coordinate in point),
                fill=colors[0] if branch else "#FFFFFF",
                width=5 if branch == 0 else 3,
            )
            self.arceus_lightning.append({
                "id": line_id, "points": points, "age": 0, "life": 10,
                "color": colors[0] if branch else "#FFFFFF",
            })
        self._arceus_spawn_pixel_burst(
            x, y, ("#FFF9A8", "#FFE43B", "#F5BE16", "#FFFFFF"),
            18, 3, 10, 0.08,
        )

    def _arceus_spawn_pixel_burst(
        self, x, y, colors, count, min_speed, max_speed, gravity, owner=None,
    ):
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(min_speed, max_speed)
            size = random.choice([4, 6, 8, 10])
            px, py = x + random.uniform(-4, 4), y + random.uniform(-4, 4)
            self.arceus_particles.append({
                "id": self.arceus_vfx_canvas.create_rectangle(
                    px, py, px + 1, py + 1,
                    fill=random.choice(colors), outline="",
                ),
                "x": px, "y": py,
                "vx": math.cos(angle) * speed,
                "vy": math.sin(angle) * speed,
                "gravity": gravity, "size": size, "age": 0,
                "grow_frames": 3, "fade_frames": 15, "fade_age": 0,
                "fading": False, "life": 30, "type": "impact",
                "owner": owner,
            })

    def _arceus_start_bug_attack(self, target):
        if target.current_state in ["exiting", "dragged"]:
            return
        if hasattr(target, "interrupt_current_state"):
            target.interrupt_current_state()

        target.arceus_source = self
        target.v_x_velocity = (
            (1 if target.x + target.size_w / 2 >= self.x + self.size_w / 2 else -1)
            * random.uniform(2, 3.5)
        )
        target.v_y_velocity = -random.uniform(38, 44)
        target.anchored_hwnd = None
        target.anchored_rect = None
        target.climbing_surface = "floor"
        target.surface_angle = 0
        target.current_state = "arceus_bug_launched"
        self.arceus_victims[id(target)] = target

        x = target.x - self.arceus_screen_left + target.size_w / 2
        colors = (
            self.arceus_type_profile["plate"],
            self.arceus_type_profile["highlight"],
            self.arceus_type_profile["colors"][2],
            "#FFFFFF", "#FFFFFF",
        )
        widths = (180, 132, 88, 48, 20)
        ids = [
            self.arceus_vfx_canvas.create_rectangle(
                x - width / 2, 0, x + width / 2, 0,
                fill=color, outline="",
                stipple="gray50" if index == 0 else "",
            )
            for index, (color, width) in enumerate(
                zip(colors, widths)
            )
        ]
        self.arceus_bug_beams.append({
            "ids": ids, "target": target, "age": 0, "widths": widths,
        })

    def _arceus_update_bug_beams(self):
        alive = []
        for beam in self.arceus_bug_beams:
            target = beam["target"]
            if target.current_state == "exiting":
                for item in beam["ids"]:
                    self.arceus_vfx_canvas.delete(item)
                self._arceus_forget_exiting_bug_target(target)
                continue
            if target.current_state == "dragged":
                for item in beam["ids"]:
                    self.arceus_vfx_canvas.delete(item)
                continue
            beam["age"] += 1
            if beam["age"] >= 18:
                for item in beam["ids"]:
                    self.arceus_vfx_canvas.delete(item)
                continue
            pulse = 0.9 + 0.1 * math.sin(beam["age"] * 0.7)
            fade = min(1, (18 - beam["age"]) / 5)
            x = target.x - self.arceus_screen_left + target.size_w / 2
            for item, width in zip(beam["ids"], beam["widths"]):
                half_width = width * pulse * fade / 2
                self.arceus_vfx_canvas.coords(
                    item, x - half_width, 0,
                    x + half_width, self.arceus_screen_height,
                )
            alive.append(beam)
        self.arceus_bug_beams = alive

    def _arceus_update_bug_webs(self):
        for web in list(self.arceus_bug_webs.values()):
            target = web["target"]
            if target.current_state == "exiting":
                self._arceus_forget_exiting_bug_target(target)
                continue
            if target.current_state == "dragged":
                self._arceus_remove_bug_web(target)
                continue
            if target.current_state == "arceus_bug_web_drop":
                web["progress"] = min(1, web["progress"] + 0.3)
            else:
                web["progress"] = 1
            x = target.x - self.arceus_screen_left + target.size_w / 2
            y = (
                target.y - self.arceus_screen_top
                + target.size_h * 0.65
            )
            self.arceus_vfx_canvas.coords(
                web["ids"][0], x, 0, x, max(0, y) * web["progress"],
            )

    def _arceus_remove_bug_web(self, target):
        web = self.arceus_bug_webs.pop(id(target), None)
        if web:
            for item in web["ids"]:
                self.arceus_vfx_canvas.delete(item)
        alive_beams = []
        for beam in self.arceus_bug_beams:
            if beam["target"] is target:
                for item in beam["ids"]:
                    self.arceus_vfx_canvas.delete(item)
            else:
                alive_beams.append(beam)
        self.arceus_bug_beams = alive_beams
        alive_particles = []
        for particle in self.arceus_particles:
            if particle.get("owner") is target:
                self.arceus_vfx_canvas.delete(particle["id"])
            else:
                alive_particles.append(particle)
        self.arceus_particles = alive_particles

    def _arceus_forget_exiting_bug_target(self, target):
        self.arceus_victims.pop(id(target), None)
        self._arceus_remove_bug_web(target)
        target._arceus_clear_victim_attrs()

    def _arceus_start_bug_web_drop(self, target):
        if target.current_state != "arceus_bug_launched":
            return
        target.arceus_bug_apex_y = target.y
        target.arceus_bug_hang_y = (
            self.arceus_screen_top
            + self.arceus_screen_height * random.uniform(0.125, 0.25)
        )
        target.arceus_bug_web_tick = 0
        target.current_state = "arceus_bug_web_drop"
        x = target.x - self.arceus_screen_left + target.size_w / 2
        ids = [
            self.arceus_vfx_canvas.create_line(
                x, 0, x, 0, fill="#E8E8E8", width=2,
            )
        ]
        self.arceus_bug_webs[id(target)] = {
            "target": target, "ids": ids, "progress": 0,
        }

    def _arceus_bug_targets_hanging(self):
        return (
            not self.arceus_target_queue
            and all(
                target.current_state == "arceus_bug_hanging"
                or (
                    id(target) not in self.arceus_victims
                    and target.current_state in [
                        "dragged", "exiting", "falling", "thrown",
                    ]
                )
                for target in self.arceus_bug_targets
            )
        )

    def _arceus_start_bug_hang_timers(self):
        if self.arceus_bug_hang_timers_started:
            return
        self.arceus_bug_hang_timers_started = True
        for target in self.arceus_victims.values():
            target.arceus_bug_hang_timer = random.randint(500, 1000)

    def _arceus_start_special_attack(self, target):
        if id(target) in self.arceus_hit_targets:
            return
        self.arceus_hit_targets.add(id(target))
        style = self.arceus_type_profile["style"]
        if style == "swarm":
            self._arceus_start_bug_attack(target)
        elif style == "lightning":
            self.arceus_special_attacks.append({
                "kind": "electric", "target": target,
                "remaining": random.randint(4, 8), "cooldown": 0,
            })
        elif style == "vines":
            self._arceus_launch_projectile(target, "grass")
        elif style == "psychic":
            target.arceus_psychic_global_lock = True
            if target not in self.arceus_psychic_lock_targets:
                self.arceus_psychic_lock_targets.append(target)
            self.arceus_special_attacks.append({
                "kind": "psychic", "target": target,
                "remaining": random.randint(1, 3), "cooldown": 0,
            })

    def _arceus_spawn_shadow_absorb(self):
        anchor_x, anchor_y = self._arceus_orbit_anchor()
        colors = ("#17131F", "#211B2A", "#30263A")
        max_radius = min(
            self.arceus_screen_width, self.arceus_screen_height,
        ) * 0.25
        for _ in range(12):
            angle = random.uniform(0, math.tau)
            radius = random.uniform(max_radius * 0.45, max_radius)
            x = min(
                self.arceus_screen_width,
                max(0, anchor_x + math.cos(angle) * radius),
            )
            y = min(
                self.arceus_screen_height,
                max(0, anchor_y + math.sin(angle) * radius),
            )
            dx, dy = anchor_x - x, anchor_y - y
            distance = max(1, math.hypot(dx, dy))
            speed = random.uniform(24, 40)
            swirl = random.uniform(4, 9)
            self.arceus_particles.append({
                "id": self.arceus_vfx_canvas.create_rectangle(
                    x, y, x + 1, y + 1,
                    fill=random.choice(colors), outline="",
                ),
                "x": x, "y": y,
                "vx": dx / distance * speed - dy / distance * swirl,
                "vy": dy / distance * speed + dx / distance * swirl,
                "gravity": 0, "size": random.choice([9, 13, 17]),
                "speed": speed, "swirl": swirl,
                "phase": random.uniform(0, math.tau),
                "age": 0, "grow_frames": 4,
                "fade_frames": 12, "fade_age": 0,
                "fading": False, "life": 90, "type": "shadow_absorb",
            })

    def _arceus_shadow_clone_image(self, frame_index, angle):
        frames = getattr(
            getattr(self, "animator", None), "frames_walk_right", (),
        )
        if not frames:
            raise RuntimeError("Arceus shadow clones require walk animation frames")
        facing_left = math.cos(angle) < 0
        relative_angle = angle - (math.pi if facing_left else 0)
        relative_angle = (relative_angle + math.pi) % math.tau - math.pi
        angle_bucket = round(math.degrees(relative_angle) / 10)
        key = (frame_index % len(frames), facing_left, angle_bucket)
        image = self.arceus_shadow_sprite_cache.get(key)
        if image is None:
            frame = frames[key[0]]
            silhouette = Image.new("RGBA", frame.size, (25, 9, 39, 235))
            silhouette.putalpha(
                frame.getchannel("A").point(lambda alpha: alpha * 4 // 5),
            )
            if facing_left:
                silhouette = silhouette.transpose(
                    Image.Transpose.FLIP_LEFT_RIGHT,
                )
            silhouette = silhouette.rotate(
                -angle_bucket * 10,
                resample=Image.Resampling.NEAREST,
                expand=False,
            )
            image = ImageTk.PhotoImage(
                silhouette, master=self.arceus_vfx_canvas,
            )
            self.arceus_shadow_sprite_cache[key] = image
        return image, key

    def _arceus_launch_shadow_clone(self, target):
        if target.current_state in ["exiting", "dragged"]:
            return
        phase = random.uniform(0, math.tau)
        radius = random.uniform(35, 75)
        x = (
            self.x - self.arceus_screen_left + self.size_w / 2
            + math.cos(phase) * radius
        )
        y = (
            self.y - self.arceus_screen_top + self.size_h / 2
            + math.sin(phase) * radius * 0.58
        )
        target_x = target.x - self.arceus_screen_left + target.size_w / 2
        target_y = target.y - self.arceus_screen_top + target.size_h / 2
        angle = math.atan2(target_y - y, target_x - x)
        image, image_key = self._arceus_shadow_clone_image(0, angle)
        image_id = self.arceus_vfx_canvas.create_image(
            x, y, image=image, anchor=tk.CENTER,
        )
        self.arceus_shadow_clones.append({
            "id": image_id, "image": image, "image_key": image_key,
            "target": target, "x": x, "y": y,
            "speed": random.uniform(120, 190),
            "frame_tick": 0,
        })

    def _arceus_update_shadow_attack(self):
        if not self.arceus_shadow_attack_started:
            if self.arceus_shadow_absorb_tick % 4 == 0:
                self._arceus_spawn_shadow_absorb()
            self.arceus_shadow_absorb_tick += 1
            if self.arceus_shadow_absorb_tick >= 134:
                self.arceus_shadow_attack_started = True
            return

        if self.arceus_shadow_launch_queue:
            if self.arceus_shadow_launch_tick % 2 == 0:
                target = self.arceus_shadow_launch_queue.pop(0)
                self._arceus_launch_shadow_clone(target)
            self.arceus_shadow_launch_tick += 1
        elif self.arceus_shadow_post_launch_timer is None:
            self.arceus_shadow_post_launch_timer = 34
        elif self.arceus_shadow_post_launch_timer > 0:
            self.arceus_shadow_post_launch_timer -= 1

    def _arceus_update_shadow_clones(self):
        if not self.arceus_shadow_clones:
            return
        frames = self.animator.frames_walk_right
        alive = []
        for clone in self.arceus_shadow_clones:
            target = clone["target"]
            if target.current_state in ["exiting", "dragged"]:
                self.arceus_vfx_canvas.delete(clone["id"])
                continue
            target_x = target.x - self.arceus_screen_left + target.size_w / 2
            target_y = target.y - self.arceus_screen_top + target.size_h / 2
            dx, dy = target_x - clone["x"], target_y - clone["y"]
            distance = math.hypot(dx, dy)
            if distance <= clone["speed"] + target.size_w / 2:
                self._arceus_hit_shadow_target(target, dx, dy)
                self.arceus_vfx_canvas.delete(clone["id"])
                continue
            clone["x"] += dx / distance * clone["speed"]
            clone["y"] += dy / distance * clone["speed"]
            clone["frame_tick"] += 1
            frame_index = (
                clone["frame_tick"] // 4
            ) % len(frames)
            angle = math.atan2(dy, dx)
            image, image_key = self._arceus_shadow_clone_image(
                frame_index, angle,
            )
            if image_key != clone["image_key"]:
                self.arceus_vfx_canvas.itemconfig(
                    clone["id"], image=image,
                )
                clone["image"] = image
                clone["image_key"] = image_key
            self.arceus_vfx_canvas.coords(
                clone["id"], clone["x"], clone["y"],
            )
            alive.append(clone)
        self.arceus_shadow_clones = alive

    def _arceus_hit_shadow_target(self, target, dx, dy):
        if target.current_state in ["exiting", "dragged"]:
            return
        if hasattr(target, "interrupt_current_state"):
            target.interrupt_current_state()
        target.current_state = "thrown"
        target.v_x_velocity = (
            (1 if dx >= 0 else -1) * random.uniform(28, 38)
        )
        target.v_y_velocity = -random.uniform(18, 26) - abs(dy) * 0.02
        target.anchored_hwnd = None
        target.anchored_rect = None
        target.climbing_surface = "floor"
        target.surface_angle = 0
        target_id = id(target)
        self.arceus_hit_targets.add(target_id)
        self.arceus_shadow_hit_counts[target_id] += 1
        self._arceus_spawn_pixel_burst(
            target.x - self.arceus_screen_left + target.size_w / 2,
            target.y - self.arceus_screen_top + target.size_h / 2,
            ("#17131F", "#292331", "#44394F", "#655A70"),
            16, 2, 8, 0.05, owner=target,
        )

    def _arceus_shadow_attack_complete(self):
        return (
            self.arceus_shadow_attack_started
            and not self.arceus_shadow_launch_queue
            and not self.arceus_shadow_clones
            and self.arceus_shadow_post_launch_timer == 0
            and all(
                target.current_state in ["dragged", "exiting"]
                or self.arceus_shadow_hit_counts[target_id]
                >= self.arceus_shadow_expected_hits[target_id]
                for target_id, target in self.arceus_shadow_targets.items()
            )
        )

    def _arceus_launch_projectile(self, target, kind):
        x = self.x - self.arceus_screen_left + self.size_w / 2
        y = self.y - self.arceus_screen_top + self.size_h / 2
        if kind == "solar":
            y = self.y - self.arceus_screen_top + self.size_h * 0.78
        if kind == "grass":
            colors = ("#B8F28B", "#70D84B")
            offsets = ((-5, -4, 5, 4), (-2, -2, 2, 2))
            duration = 34
        elif kind == "psychic":
            colors = ()
            rows = (
                (12, 18),
                (6, 12, 18, 24),
                (0, 6, 12, 18, 24, 30),
                (0, 6, 12, 18, 24, 30),
                (6, 12, 18, 24),
                (12, 18),
            )
            offsets = []
            orb_colors = []
            for row, columns in enumerate(rows):
                for column in columns:
                    offsets.append((
                        column - 18, row * 6 - 18,
                        column - 12, row * 6 - 12,
                    ))
                    if row in (2, 3) and column in (12, 18):
                        orb_colors.append("#FFF0FF")
                    elif row in (1, 4) and column in (12, 18):
                        orb_colors.append("#FFB3F5")
                    else:
                        orb_colors.append("#FF2BD6")
            colors = tuple(orb_colors)
            duration = 100
        else:
            colors = ("#FFF7A1", "#B9FF75", "#56D54A")
            offsets = ()
            duration = 8
        if kind == "solar":
            ids = [
                self.arceus_vfx_canvas.create_line(
                    x, y, x, y, fill=color, width=width,
                    capstyle=tk.ROUND,
                )
                for color, width in zip(colors, (36, 21, 9))
            ]
        else:
            ids = [
                self.arceus_vfx_canvas.create_rectangle(
                    x + left, y + top, x + right, y + bottom,
                    fill=color, outline="",
                )
                for (left, top, right, bottom), color in zip(offsets, colors)
            ]
        self.arceus_projectiles.append({
            "kind": kind, "target": target, "ids": ids,
            "offsets": offsets,
            "x": x, "y": y, "start_x": x, "start_y": y,
            "age": 0, "duration": duration,
            "travel_duration": 8 if kind == "solar" else duration,
            "hit": False,
            "curve": random.choice((-1, 1)) * random.uniform(90, 150),
            "loops": random.randint(2, 4) if kind == "psychic" else 0,
            "beam_curve": random.uniform(-24, 24),
            "phase": random.uniform(0, math.tau),
        })

    def _arceus_update_projectiles(self):
        alive = []
        for projectile in self.arceus_projectiles:
            target = projectile["target"]
            if target.current_state in ["exiting", "dragged"]:
                for item in projectile["ids"]:
                    self.arceus_vfx_canvas.delete(item)
                if projectile["kind"] == "solar":
                    self.arceus_solar_flight_active = False
                if (
                    getattr(target, "arceus_psychic_global_lock", False)
                    and not getattr(target, "gravity_inverted", False)
                    and target.current_state not in [
                        "arceus_psychic_levitated", "arceus_psychic_fall",
                    ]
                ):
                    delattr(target, "arceus_psychic_global_lock")
                continue
            projectile["age"] += 1
            if projectile["kind"] == "solar" and projectile["hit"]:
                progress = 1
                end_x = projectile["impact_x"]
                end_y = projectile["impact_y"]
            else:
                travel_time = projectile["travel_duration"]
                progress = min(1, projectile["age"] / travel_time)
                end_x = target.x - self.arceus_screen_left + target.size_w / 2
                end_y = target.y - self.arceus_screen_top + target.size_h / 2
            dx, dy = end_x - projectile["start_x"], end_y - projectile["start_y"]
            distance = max(1, math.hypot(dx, dy))
            if projectile["kind"] == "solar":
                curve = math.sin(math.pi * progress) * projectile["beam_curve"]
            elif projectile["kind"] == "grass":
                curve = math.sin(math.pi * progress) * projectile["curve"]
                curve += (
                    math.sin(progress * math.tau * 2 + projectile["phase"])
                    * 22 * (1 - progress)
                )
            else:
                curve = (
                    math.sin(
                        progress * math.tau * projectile["loops"]
                        + projectile["phase"],
                    )
                    * projectile["curve"]
                    * math.sin(math.pi * progress)
                )
            x = projectile["start_x"] + dx * progress - dy / distance * curve
            y = projectile["start_y"] + dy * progress + dx / distance * curve
            projectile["x"], projectile["y"] = x, y
            if projectile["kind"] == "solar":
                pulse = 0.8 + 0.2 * (
                    0.5 + 0.5 * math.sin(projectile["age"] * 0.65)
                )
                for item, width, color in zip(
                    projectile["ids"], (36, 21, 9),
                    ("#FFF7A1", "#B9FF75", "#56D54A"),
                ):
                    self.arceus_vfx_canvas.coords(
                        item, projectile["start_x"], projectile["start_y"],
                        x, y,
                    )
                    self.arceus_vfx_canvas.itemconfig(
                        item, width=max(1, int(width * pulse)), fill=color,
                    )
                if projectile["age"] % 2 == 0:
                    normal_x, normal_y = -dy / distance, dx / distance
                    for _ in range(3):
                        flow = random.uniform(0, progress)
                        flow_x = projectile["start_x"] + dx * flow
                        flow_y = projectile["start_y"] + dy * flow
                        offset = random.uniform(-16, 16)
                        flow_x += normal_x * offset
                        flow_y += normal_y * offset
                        speed = random.uniform(4, 8)
                        self.arceus_particles.append({
                            "id": self.arceus_vfx_canvas.create_rectangle(
                                flow_x, flow_y, flow_x + 1, flow_y + 1,
                                fill=random.choice(
                                    ("#39FF14", "#8BFF42", "#CEFF6B", "#FFFFFF"),
                                ),
                                outline="",
                            ),
                            "x": flow_x, "y": flow_y,
                            "vx": dx / distance * speed,
                            "vy": dy / distance * speed,
                            "gravity": 0, "size": random.choice([5, 7, 9]),
                            "age": 0, "grow_frames": 2,
                            "fade_frames": 8, "fade_age": 0,
                            "fading": False, "life": 12, "type": "impact",
                        })
            else:
                for item, (left, top, right, bottom) in zip(
                    projectile["ids"], projectile["offsets"],
                ):
                    self.arceus_vfx_canvas.coords(
                        item, x + left, y + top, x + right, y + bottom,
                    )

            if (
                projectile["kind"] == "grass"
                and projectile["age"] % 2 == 0
            ):
                self._arceus_spawn_pixel_burst(
                    x, y, ("#C8FF9B", "#7CE65A", "#E9FFC8"),
                    2, 0.5, 2.5, 0,
                )
            elif (
                projectile["kind"] == "psychic"
                and projectile["age"] % 3 == 0
            ):
                self._arceus_spawn_pixel_burst(
                    x, y, ("#FF2BD6", "#FF67E7", "#FFF0FF"),
                    1, 0.5, 1.5, 0,
                )

            if projectile["kind"] == "solar":
                if progress >= 1 and not projectile["hit"]:
                    projectile["hit"] = True
                    projectile["impact_x"] = end_x
                    projectile["impact_y"] = end_y
                    self._arceus_apply_solar_beam(target)
                if projectile["age"] >= projectile["duration"]:
                    for item in projectile["ids"]:
                        self.arceus_vfx_canvas.delete(item)
                    self.arceus_solar_flight_active = False
                else:
                    alive.append(projectile)
            elif progress >= 1:
                for item in projectile["ids"]:
                    self.arceus_vfx_canvas.delete(item)
                if projectile["kind"] == "grass":
                    self._arceus_apply_sleep_spore(target)
                else:
                    self._arceus_apply_psychic_orb(target)
            else:
                alive.append(projectile)
        self.arceus_projectiles = alive

    def _arceus_apply_sleep_spore(self, target):
        if target.current_state in ["exiting", "dragged"]:
            return
        if hasattr(target, "interrupt_current_state"):
            target.interrupt_current_state()
        target.v_x_velocity = 0.0
        target.v_y_velocity = 0.0
        target.current_state = "asleep"
        target.asleep_timer = 1800
        target.zzz_particles = []
        self.arceus_special_attacks.append({
            "kind": "solar_wait", "target": target, "cooldown": 100,
        })

    def _arceus_apply_solar_beam(self, target):
        if target.current_state != "asleep":
            return
        x = target.x - self.arceus_screen_left + target.size_w / 2
        y = target.y - self.arceus_screen_top + target.size_h / 2
        self._arceus_spawn_pixel_burst(
            x, y, ("#C9FF91", "#83E85A", "#4DB84D", "#F1FFD8"),
            84, 6, 20, 0.16,
        )
        radius = 190
        targets = (
            list(self.get_all_pets())
            if getattr(self, "get_all_pets", None)
            else [target]
        )
        if target not in targets:
            targets.append(target)
        affected_ids = set()
        for pet in targets:
            if pet is self or getattr(pet, "is_egg", False):
                continue
            if pet.current_state in ["exiting", "dragged"]:
                continue
            px = pet.x + pet.size_w / 2
            py = pet.y + pet.size_h / 2
            dx, dy = px - (self.arceus_screen_left + x), py - (
                self.arceus_screen_top + y
            )
            distance = math.hypot(dx, dy)
            if distance > radius:
                continue
            affected_ids.add(id(pet))
            self.arceus_solar_hit_targets.add(id(pet))
            if hasattr(pet, "interrupt_current_state"):
                pet.interrupt_current_state()
            if hasattr(pet, "asleep_timer"):
                pet.asleep_timer = 0
            if hasattr(pet, "zzz_particles"):
                pet.zzz_particles = []
            falloff = 1 - distance / radius
            if distance < 1:
                direction = 1 if dx >= 0 else -1
                knock_x = direction * (22 + 10 * falloff)
            else:
                knock_x = dx / distance * (22 + 10 * falloff)
            pet.current_state = "thrown"
            pet.v_x_velocity = knock_x
            pet.v_y_velocity = -(32 + 14 * falloff) + dy / max(1, distance) * 8
            pet.anchored_hwnd = None
            pet.anchored_rect = None
            pet.climbing_surface = "floor"
            pet.surface_angle = (
                180 if getattr(pet, "gravity_inverted", False) else 0
            )
        if affected_ids:
            self.arceus_special_attacks = [
                attack for attack in self.arceus_special_attacks
                if not (
                    attack["kind"] == "solar_wait"
                    and id(attack["target"]) in affected_ids
                )
            ]
            self.arceus_solar_queue = [
                pet for pet in self.arceus_solar_queue
                if id(pet) not in affected_ids
            ]

    def _arceus_apply_electric_strike(self, target):
        was_paralyzed = target.current_state == "paralyzed"
        if not was_paralyzed and hasattr(target, "interrupt_current_state"):
            target.interrupt_current_state()
        direction = (
            1 if target.x + target.size_w / 2 >= self.x + self.size_w / 2
            else -1
        )
        target.current_state = "paralyzed"
        target.para_timer = 500
        target.v_x_velocity = direction * random.uniform(8, 13)
        target.v_y_velocity = -random.uniform(10, 15)
        target.anchored_hwnd = None
        target.anchored_rect = None
        target.climbing_surface = "floor"
        target.surface_angle = (
            180 if getattr(target, "gravity_inverted", False) else 0
        )
        if not was_paralyzed and hasattr(target, "para_vfx_loop"):
            target.para_vfx_loop()

    def _arceus_spawn_solar_charge_particles(self):
        center_x = self.x - self.arceus_screen_left + self.size_w / 2
        center_y = self.y - self.arceus_screen_top + self.size_h / 2
        colors = ("#39FF14", "#8BFF42", "#CEFF6B", "#FFFFFF")
        for _ in range(7):
            angle = random.uniform(0, math.tau)
            radius = random.uniform(65, 105)
            x = center_x + math.cos(angle) * radius
            y = center_y + math.sin(angle) * radius
            dx, dy = center_x - x, center_y - y
            distance = max(1, math.hypot(dx, dy))
            speed = random.uniform(4.5, 6.5)
            swirl = random.uniform(1, 2)
            self.arceus_particles.append({
                "id": self.arceus_vfx_canvas.create_rectangle(
                    x, y, x + 1, y + 1,
                    fill=random.choice(colors), outline="",
                ),
                "x": x, "y": y,
                "vx": dx / distance * speed - dy / distance * swirl,
                "vy": dy / distance * speed + dx / distance * swirl,
                "gravity": 0, "size": random.choice([6, 9, 12]),
                "age": 0, "grow_frames": 4,
                "fade_frames": 8, "fade_age": 0,
                "fading": False, "life": 30, "type": "impact",
            })

    def _arceus_update_solar_queue(self):
        target = self.arceus_solar_charge_target
        if target and target.current_state != "asleep":
            self.arceus_solar_charge_target = None
            self.arceus_solar_charge_timer = 0
            self.arceus_solar_charge_tick = 0
            target = None
        if self.arceus_solar_flight_active:
            return
        while target is None and self.arceus_solar_queue:
            candidate = self.arceus_solar_queue.pop(0)
            if (
                candidate.current_state == "asleep"
                and id(candidate) not in self.arceus_solar_hit_targets
            ):
                target = candidate
                self.arceus_solar_charge_target = candidate
                self.arceus_solar_charge_timer = 34
        if target is None:
            self.arceus_solar_charge_tick = 0
            return
        if self.arceus_solar_charge_tick % 3 == 0:
            self._arceus_spawn_solar_charge_particles()
        self.arceus_solar_charge_tick += 1
        self.arceus_solar_charge_timer -= 1
        if self.arceus_solar_charge_timer <= 0:
            if target.current_state == "asleep":
                self._arceus_launch_projectile(target, "solar")
                self.arceus_solar_flight_active = True
            self.arceus_solar_charge_target = None
            self.arceus_solar_charge_timer = 0
            self.arceus_solar_charge_tick = 0

    def _arceus_spawn_special_beam(self, x, colors):
        ids = [
            self.arceus_vfx_canvas.create_rectangle(
                x - 0.5, 0, x + 0.5, self.arceus_screen_height,
                fill=color, outline="",
                stipple="gray50" if index == 0 else "",
            )
            for index, color in enumerate(colors)
        ]
        self.arceus_special_beams.append({"ids": ids, "x": x, "age": 0})

    def _arceus_update_special_beams(self):
        alive = []
        for beam in self.arceus_special_beams:
            beam["age"] += 1
            age = beam["age"]
            if age >= 24:
                for item in beam["ids"]:
                    self.arceus_vfx_canvas.delete(item)
                continue
            scale = min(1, age / 3, (24 - age) / 8)
            for item, width in zip(beam["ids"], (72, 30, 10)):
                half_width = max(0.5, width * scale / 2)
                self.arceus_vfx_canvas.coords(
                    item, beam["x"] - half_width, 0,
                    beam["x"] + half_width, self.arceus_screen_height,
                )
            alive.append(beam)
        self.arceus_special_beams = alive

    def _arceus_update_special_attacks(self):
        alive = []
        for attack in self.arceus_special_attacks:
            target = attack["target"]
            if target.current_state in ["exiting", "dragged"]:
                if (
                    getattr(target, "arceus_psychic_global_lock", False)
                    and not getattr(target, "gravity_inverted", False)
                    and attack["kind"] == "psychic"
                ):
                    delattr(target, "arceus_psychic_global_lock")
                continue
            if attack["kind"] == "electric":
                attack["cooldown"] -= 1
                if attack["cooldown"] <= 0:
                    self._arceus_spawn_lightning(target)
                    self._arceus_apply_electric_strike(target)
                    attack["remaining"] -= 1
                    attack["cooldown"] = random.randint(8, 50)
                if attack["remaining"] > 0:
                    alive.append(attack)
            elif attack["kind"] == "psychic":
                attack["cooldown"] -= 1
                if attack["cooldown"] <= 0:
                    self._arceus_launch_projectile(target, "psychic")
                    attack["remaining"] -= 1
                    attack["cooldown"] = 5
                if attack["remaining"] > 0:
                    alive.append(attack)
            elif attack["kind"] == "solar_wait":
                attack["cooldown"] -= 1
                if attack["cooldown"] <= 0:
                    if (
                        target.current_state == "asleep"
                        and id(target) not in self.arceus_solar_hit_targets
                    ):
                        self.arceus_solar_queue.append(target)
                else:
                    alive.append(attack)
        self.arceus_special_attacks = alive
        self._arceus_update_solar_queue()
        self._arceus_update_projectiles()
        self._arceus_update_special_beams()

    def _arceus_apply_psychic_orb(self, target):
        if target.current_state in ["exiting", "dragged"]:
            return
        direction = 1 if target.x + target.size_w / 2 >= self.x + self.size_w / 2 else -1
        if target.current_state != "arceus_psychic_levitated":
            if hasattr(target, "interrupt_current_state"):
                target.interrupt_current_state()
            target.arceus_source = self
            target.arceus_psychic_global_lock = True
            if target not in self.arceus_psychic_lock_targets:
                self.arceus_psychic_lock_targets.append(target)
            target.arceus_psychic_lift_origin_y = target.y
            target.arceus_psychic_lift_rise = 0
            target.arceus_psychic_phase = 0.0
            target.arceus_psychic_spin = random.choice((-1, 1)) * random.uniform(8, 15)
            target.arceus_psychic_push = direction * 7
            target.current_state = "arceus_psychic_levitated"
            self.arceus_victims[id(target)] = target
        else:
            target.arceus_psychic_push += direction * 4
            target.arceus_psychic_lift_origin_y = min(
                target.arceus_psychic_lift_origin_y, target.y,
            )
            target.arceus_psychic_lift_rise = 0
        target.arceus_psychic_lift_timer = 100

    def _arceus_update_type_effects(self):
        self._arceus_update_fighting_beams()
        self._arceus_update_special_attacks()
        self._arceus_update_bug_beams()
        self._arceus_update_bug_webs()
        self._arceus_update_shadow_clones()
        if getattr(self, "beast_particles", None):
            self._process_beast_particles()
            self.arceus_water_waves = [
                particle for particle in self.beast_particles
                if particle["type"] == "wave"
            ]
        self._arceus_check_fire_zones()

        alive_lightning = []
        for bolt in self.arceus_lightning:
            bolt["age"] += 1
            if bolt["age"] >= bolt["life"]:
                self.arceus_vfx_canvas.delete(bolt["id"])
                continue
            points = bolt["points"]
            jittered = [points[0]]
            jittered.extend(
                (
                    x + random.uniform(-12, 12),
                    y + random.uniform(-8, 8),
                )
                for x, y in points[1:-1]
            )
            jittered.append(points[-1])
            flat = [coordinate for point in jittered for coordinate in point]
            self.arceus_vfx_canvas.coords(bolt["id"], *flat)
            self.arceus_vfx_canvas.itemconfig(
                bolt["id"],
                fill=random.choice([bolt["color"], "#FFFFFF"]),
                width=max(1, 5 - bolt["age"] // 3),
            )
            alive_lightning.append(bolt)
        self.arceus_lightning = alive_lightning

    def _arceus_update_fighting_beams(self):
        alive = []
        for beam in self.arceus_fighting_beams:
            beam["age"] += 1
            age = beam["age"]
            if age >= 6:
                for item in beam["ids"]:
                    self.arceus_vfx_canvas.delete(item)
                continue
            scale = min(1, age / 2, (6 - age) / 4)
            for item, full_width in zip(beam["ids"], (42, 18, 6)):
                half_width = max(0.5, full_width * scale / 2)
                self.arceus_vfx_canvas.coords(
                    item, beam["x"] - half_width, 0,
                    beam["x"] + half_width, self.arceus_screen_height,
                )
            alive.append(beam)
        self.arceus_fighting_beams = alive

    def _arceus_spawn_impact(self, target):
        x = target.x - self.arceus_screen_left + target.size_w / 2
        y = target.y - self.arceus_screen_top + target.size_h / 2
        profile = self.arceus_type_profile or self.ARCEUS_TYPE_PROFILES["normal"]
        colors = profile["colors"]
        for _ in range(14):
            size = random.choice([6, 8, 10])
            self.arceus_particles.append({
                "id": self.arceus_vfx_canvas.create_rectangle(
                    x, y, x + 1, y + 1,
                    fill=random.choice(colors), outline="",
                ),
                "x": x, "y": y,
                "vx": random.uniform(-5, 5),
                "vy": random.uniform(-6, -2),
                "gravity": 0.12,
                "size": size, "age": 0, "grow_frames": 45,
                "fade_frames": 60, "fade_age": 0,
                "fading": False, "life": 120,
                "type": "impact",
            })

    def _arceus_hit_target(self, target):
        if id(target) in self.arceus_hit_targets:
            return
        self.arceus_hit_targets.add(id(target))
        profile = self.arceus_type_profile or self.ARCEUS_TYPE_PROFILES["normal"]
        if profile["style"] == "fist":
            self._arceus_start_fighting_barrage(target)
        elif profile["style"] != "explosion" and profile.get("status"):
            self._arceus_apply_hit_status(target, profile["status"])

    def _arceus_apply_hit_status(self, target, status):
        if hasattr(target, "interrupt_current_state"):
            target.interrupt_current_state()
        target.v_x_velocity = 0.0
        target.v_y_velocity = 0.0
        if status == "paralyzed":
            target.current_state = "paralyzed"
            target.para_timer = 90
            if hasattr(target, "para_vfx_loop"):
                target.para_vfx_loop()
        elif status == "poisoned":
            target.current_state = "poisoned"
            target.poisoned_timer = 180
        elif status == "frozen":
            target.current_state = "frozen"
            target.frozen_timer = 90
            if hasattr(target, "frozen_cube_loop"):
                target.frozen_cube_loop()

    def _arceus_spawn_trail(self):
        canvas = self.arceus_vfx_canvas
        colors = (
            self.arceus_type_profile["colors"]
            if self.arceus_type_profile
            else self.ARCEUS_TYPE_PROFILES["normal"]["colors"]
        )
        x = self.x - self.arceus_screen_left + self.size_w / 2
        y = self.y - self.arceus_screen_top + self.size_h - 4
        for size, color in [(6, colors[0]), (3, colors[1])]:
            px = x + random.uniform(-self.size_w * 0.3, self.size_w * 0.3)
            py = y + random.uniform(-3, 3)
            self.arceus_particles.append({
                "id": canvas.create_rectangle(
                    px, py, px + 1, py + 1, fill=color, outline="",
                ),
                "x": px, "y": py,
                "vx": random.uniform(-0.7, 0.7),
                "vy": random.uniform(0.2, 1.0),
                "size": size, "age": 0, "grow_frames": 45,
                "fade_frames": 60, "fade_age": 0,
                "fading": False, "life": 106,
                "type": "trail",
            })

    def _fsm_arceus_absorbing(self):
        tick = self.arceus_absorb_tick
        if tick in (0, 24, 48, 72):
            self._arceus_spawn_absorb_wave(40 if tick == 0 else 20)
        self._arceus_update_visuals()
        growth = min(1, (tick + 1) / 96)
        self.scale_mod = self.arceus_original_scale * (1 + 0.6 * growth)
        self.arceus_absorb_tick += 1
        has_energy = any(
            particle["type"] == "origin_energy"
            for particle in self.arceus_particles
        )
        if self.arceus_absorb_tick >= 96 and not has_energy:
            self.arceus_trail_tick = 0
            self.current_state = "arceus_approach"
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_arceus_approach(self):
        target_x = (
            self.arceus_screen_left + self.arceus_center_x - self.size_w / 2
        )
        target_y = (
            self.arceus_screen_top + self.arceus_center_y - self.size_h / 2
        )
        dx, dy = target_x - self.x, target_y - self.y
        distance = math.hypot(dx, dy)
        if distance > 0:
            step = min(5.0, distance)
            self.x += dx / distance * step
            self.y += dy / distance * step
            if abs(dx) > 1:
                self.is_facing_right = dx > 0
        self.arceus_trail_tick += 1
        if self.arceus_trail_tick % 3 == 0:
            self._arceus_spawn_trail()
        if distance > 5:
            self.current_state = "arceus_approach"
        else:
            self.x, self.y = target_x, target_y
            if self.arceus_fixed_type is not None:
                self._arceus_begin_judgment(self.arceus_fixed_type)
            else:
                self.current_state = "arceus_type_selection"
                self.arceus_plate_tick = 0
                self.arceus_plate_selection_tick = None
                self.arceus_selected_plate = None
        self._arceus_update_visuals()
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_arceus_type_selection(self):
        self._arceus_update_visuals()
        self._arceus_update_type_plates()
        if (
            self.arceus_selected_plate is not None
            and self.arceus_plate_selection_tick >= 18
        ):
            self._arceus_finish_type_selection()
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_arceus_judgment(self):
        self._arceus_update_visuals()
        self._arceus_update_beam(self.arceus_judgment_tick)
        style = self.arceus_type_profile["style"]
        if style == "shadow":
            self._arceus_update_shadow_attack()
        elif style in [
            "lightning", "vines", "psychic", "swarm",
        ]:
            attack_interval = 67 if style == "swarm" else 12
            attack_due = self.arceus_judgment_tick % attack_interval == 0
            if (
                attack_due
                and (
                    style != "swarm"
                    or self.arceus_judgment_tick > 0
                )
            ):
                while self.arceus_target_queue:
                    target = self.arceus_target_queue.pop(0)
                    if target.current_state not in ["exiting", "dragged"]:
                        self._arceus_start_special_attack(target)
                        break
        else:
            self._arceus_schedule_target_pillar()
        if style not in ["lightning", "vines", "psychic", "swarm", "shadow"]:
            self._arceus_update_target_pillars()
        self._arceus_update_type_effects()
        self.arceus_judgment_tick += 1
        if style == "shadow":
            if self._arceus_shadow_attack_complete():
                self.current_state = "arceus_descending"
        elif self.arceus_judgment_tick >= 120:
            for item in self.arceus_beam_ids:
                self.arceus_vfx_canvas.delete(item)
            self.arceus_beam_ids = []
            self.arceus_trail_tick = 0
            if style == "swarm":
                if (
                    not self.arceus_target_queue
                    and self._arceus_bug_targets_hanging()
                ):
                    self._arceus_start_bug_hang_timers()
                    self.current_state = "arceus_descending"
            elif (
                not self._arceus_attacks_pending()
                and self._arceus_psychic_targets_inverted()
            ):
                self.current_state = "arceus_descending"
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _arceus_psychic_targets_inverted(self):
        return all(
            not getattr(target, "arceus_psychic_global_lock", False)
            or getattr(target, "gravity_inverted", False)
            for target in getattr(self, "arceus_psychic_lock_targets", [])
        )

    def _arceus_solar_attacks_pending(self):
        return (
            bool(self.arceus_solar_queue)
            or self.arceus_solar_charge_target is not None
            or self.arceus_solar_flight_active
            or any(
                projectile["kind"] == "solar"
                for projectile in self.arceus_projectiles
            )
            or any(
                attack["kind"] == "solar_wait"
                for attack in self.arceus_special_attacks
            )
        )

    def _arceus_attacks_pending(self):
        return (
            bool(self.arceus_target_queue)
            or bool(self.arceus_target_pillars)
            or bool(self.arceus_water_waves)
            or bool(self.arceus_lightning)
            or bool(self.arceus_fighting_beams)
            or bool(self.arceus_special_attacks)
            or bool(self.arceus_projectiles)
            or bool(self.arceus_special_beams)
            or self._arceus_solar_attacks_pending()
            or bool(self.arceus_particles)
            or bool(self.arceus_victims)
        )

    def _fsm_arceus_descending(self):
        target_x = (
            self.arceus_screen_left + self.arceus_center_x - self.size_w / 2
        )
        self.x = target_x
        if self.arceus_type_profile["style"] not in [
            "lightning", "vines", "psychic", "swarm", "shadow",
        ]:
            self._arceus_schedule_target_pillar()
        if (
            not self._arceus_psychic_targets_inverted()
            or (
                self.arceus_type_profile["style"] == "vines"
                and self._arceus_solar_attacks_pending()
            )
            or (
                self.arceus_type_profile["style"] == "swarm"
                and not self._arceus_bug_targets_hanging()
            )
        ):
            self._arceus_update_visuals()
            self._arceus_update_target_pillars()
            self._arceus_update_type_effects()
            self.update_position()
            self.schedule_loop(30, self.physics_loop)
            return
        self.arceus_floor_y = (
            self.arceus_monitor_top + self.arceus_monitor_height
            - self.size_h - getattr(self, "offset_y", 0)
        )
        if self.y < self.arceus_floor_y:
            self.y = min(self.arceus_floor_y, self.y + 3)
            self.arceus_trail_tick += 1
            if self.arceus_trail_tick % 6 == 0:
                self._arceus_spawn_trail()
        if self.y >= self.arceus_floor_y:
            self.y = self.arceus_floor_y
            self.arceus_landed = True
            self.arceus_shrink_tick = min(30, self.arceus_shrink_tick + 1)
            shrink = self.arceus_shrink_tick / 30
            self.scale_mod = self.arceus_original_scale * (1.6 - 0.6 * shrink)
        self._arceus_update_visuals()
        self._arceus_update_target_pillars()
        self._arceus_update_type_effects()
        if (
            self.arceus_landed
            and self.arceus_shrink_tick >= 30
            and not self.arceus_target_pillars
            and not self.arceus_target_queue
            and not self.arceus_water_waves
            and not self.arceus_lightning
            and not self.arceus_fighting_beams
            and not self.arceus_special_attacks
            and not self.arceus_projectiles
            and not self.arceus_special_beams
            and not self.arceus_solar_queue
            and self.arceus_solar_charge_target is None
            and not self.arceus_solar_flight_active
            and not self.arceus_particles
            and not self.arceus_victims
            and not getattr(self, "beast_particles", [])
        ):
            self.y = self.arceus_floor_y
            self.floor_y = self.y
            self.v_x_velocity = 0.0
            self.v_y_velocity = 0.0
            self.anchored_hwnd = None
            self.anchored_rect = None
            self.climbing_surface = "floor"
            self.surface_angle = 0
            self._arceus_cleanup(natural=True)
            return
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_arceus_psychic_levitated(self):
        self.arceus_psychic_lift_timer -= 1
        self.arceus_psychic_phase += 0.32
        self.x += self.arceus_psychic_push
        self.arceus_psychic_push *= 0.94
        self.x = max(
            self.v_x,
            min(self.v_x + self.v_width - self.size_w, self.x),
        )
        self.arceus_psychic_lift_rise = min(
            140, self.arceus_psychic_lift_rise + 4.5,
        )
        self.y = max(
            self.v_y,
            self.arceus_psychic_lift_origin_y
            - self.arceus_psychic_lift_rise
            + math.sin(self.arceus_psychic_phase) * 7,
        )
        self.surface_angle = (
            self.surface_angle + self.arceus_psychic_spin
        ) % 360
        if self.arceus_psychic_lift_timer <= 0:
            self.current_state = "arceus_psychic_fall"
            self.arceus_psychic_fall_timer = 25
            self.arceus_psychic_fall_origin_x = self.x
            self.arceus_psychic_fall_origin_y = self.y
            source = getattr(self, "arceus_source", None)
            if source and hasattr(source, "_arceus_spawn_special_beam"):
                x = self.x - source.arceus_screen_left + self.size_w / 2
                y = self.y - source.arceus_screen_top + self.size_h / 2
                source._arceus_spawn_special_beam(
                    x, ("#FFE0F4", "#FF72B8", "#D83868"),
                )
                source._arceus_spawn_pixel_burst(
                    x, y, ("#FFD1EA", "#FF78B8", "#D83868", "#FFFFFF"),
                    30, 2, 9, 0.08,
                )
        self.update_position()
        self.schedule_loop(20, self.physics_loop)

    def _fsm_arceus_psychic_fall(self):
        self.arceus_psychic_fall_timer -= 1
        progress = 1 - max(0, self.arceus_psychic_fall_timer) / 25
        self.x = self.arceus_psychic_fall_origin_x + math.sin(
            progress * math.pi,
        ) * 22
        self.y = self.arceus_psychic_fall_origin_y + math.sin(
            progress * math.pi / 2,
        ) * 120
        self.surface_angle = (
            self.surface_angle + self.arceus_psychic_spin
        ) % 360
        if self.arceus_psychic_fall_timer <= 0:
            self._arceus_detach_victim()
            self.apply_gravity_inversion(10)
            self.v_y_velocity = -12.0
        self.update_position()
        self.schedule_loop(20, self.physics_loop)

    def _fsm_arceus_bug_launched(self):
        source = getattr(self, "arceus_source", None)
        if source is None or self.current_state == "dragged":
            self._arceus_release_bug_target(self)
            return
        self.x += self.v_x_velocity
        self.y += self.v_y_velocity
        self.v_x_velocity *= 0.94
        self.v_y_velocity += 2.4
        self.x = max(
            self.v_x,
            min(self.v_x + self.v_width - self.size_w, self.x),
        )
        if self.v_y_velocity >= 0:
            source._arceus_start_bug_web_drop(self)
        self.update_position()
        self.schedule_loop(20, self.physics_loop)

    def _fsm_arceus_bug_web_drop(self):
        self.arceus_bug_web_tick += 1
        progress = min(1, max(0, (self.arceus_bug_web_tick - 2) / 10))
        progress = progress * progress * (3 - 2 * progress)
        self.y = (
            self.arceus_bug_apex_y
            + (self.arceus_bug_hang_y - self.arceus_bug_apex_y) * progress
        )
        self.surface_angle = 180 * progress
        if self.arceus_bug_web_tick >= 12:
            source = self.arceus_source
            self.y = self.arceus_bug_hang_y
            self.surface_angle = 180
            self.v_x_velocity = 0.0
            self.v_y_velocity = 0.0
            self.current_state = "arceus_bug_hanging"
            self.arceus_bug_hang_timer = None
            x = self.x - source.arceus_screen_left + self.size_w / 2
            y = self.y - source.arceus_screen_top
            source._arceus_spawn_pixel_burst(
                x, y, ("#E8E8E8", "#FFFFFF", "#A8A8A8"),
                24, 2, 8, 0.08, owner=self,
            )
        self.update_position()
        self.schedule_loop(20, self.physics_loop)

    def _fsm_arceus_bug_hanging(self):
        if self.arceus_bug_hang_timer is not None:
            self.arceus_bug_hang_timer -= 1
            if self.arceus_bug_hang_timer <= 0:
                self._arceus_release_bug_target(self)
        else:
            self.surface_angle = 180
        self.update_position()
        self.schedule_loop(20, self.physics_loop)

    def _arceus_release_bug_target(self, target):
        source = getattr(target, "arceus_source", None)
        if source is not None:
            source.arceus_victims.pop(id(target), None)
            source._arceus_remove_bug_web(target)
        target.surface_angle = (
            180 if getattr(target, "gravity_inverted", False) else 0
        )
        target.v_x_velocity = 0.0
        target.v_y_velocity = 0.0
        target.anchored_hwnd = None
        target.anchored_rect = None
        target.climbing_surface = "floor"
        target.current_state = "falling"
        target._arceus_clear_victim_attrs()

    def _fsm_arceus_victim_lifted(self):
        self.arceus_lift_timer -= 1
        elapsed = 36 - self.arceus_lift_timer
        lift = min(96, elapsed * 6)
        source = getattr(self, "arceus_source", None)
        top = getattr(source, "arceus_screen_top", self.v_y)
        self.y = max(float(top), self.arceus_lift_origin_y - lift)
        if self.arceus_lift_timer <= 0:
            if source and hasattr(source, "arceus_victims"):
                source.arceus_victims.pop(id(self), None)
            direction = self.arceus_launch_direction
            effect = getattr(self, "arceus_post_effect", None)
            if effect == "burning":
                self.current_state = "burning"
                self.burning_timer = 150
            elif effect == "paralyzed":
                self.current_state = "paralyzed"
                self.para_timer = 90
                if hasattr(self, "para_vfx_loop"):
                    self.para_vfx_loop()
            elif effect == "poisoned":
                self.current_state = "poisoned"
                self.poisoned_timer = 180
            elif effect == "frozen":
                self.current_state = "frozen"
                self.frozen_timer = 90
                if hasattr(self, "frozen_cube_loop"):
                    self.frozen_cube_loop()
            else:
                self.current_state = "thrown"
                launch_multiplier = getattr(self, "arceus_launch_multiplier", 1.0)
                self.v_x_velocity = direction * 12 * launch_multiplier
                self.v_y_velocity = -18 * launch_multiplier
            self._arceus_clear_victim_attrs()
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_arceus_fighting_barrage(self):
        self.arceus_barrage_cooldown -= 1
        if (
            self.arceus_barrage_cooldown <= 0
            and self.arceus_barrage_hits_remaining > 0
        ):
            self.arceus_barrage_hits_remaining -= 1
            self.arceus_barrage_cooldown = 50
            self.arceus_source._arceus_fighting_strike(self)

        if self.arceus_barrage_airborne:
            self.surface_angle = (
                self.surface_angle + self.arceus_spin_velocity
            ) % 360
        self.v_y_velocity += 1.5
        self.x += self.v_x_velocity
        self.y += self.v_y_velocity
        self.v_x_velocity *= 0.99
        if self.x <= self.v_x:
            self.x = self.v_x
            self.v_x_velocity = abs(self.v_x_velocity)
        elif self.x >= self.v_x + self.v_width - self.size_w:
            self.x = self.v_x + self.v_width - self.size_w
            self.v_x_velocity = -abs(self.v_x_velocity)
        if self.y < self.v_y:
            self.y = self.v_y
            self.v_y_velocity = abs(self.v_y_velocity) * 0.4

        current_env, _ = self.get_window_environment()
        fall_tolerance = max(15, int(self.v_y_velocity) + 15)
        physical_floor = (
            current_env["y"]
            if self.y <= current_env["y"] + fall_tolerance
            else self.default_floor_y
        )
        if self.y >= physical_floor and self.v_y_velocity >= 0:
            self.y = physical_floor
            self.floor_y = physical_floor
            self.v_x_velocity = self.v_y_velocity = 0.0
            self.arceus_barrage_airborne = False
            self.surface_angle = 0
            if self.arceus_barrage_hits_remaining <= 0:
                self.current_state = "idle"
                self._arceus_detach_victim()

        self.update_position()
        self.schedule_loop(20, self.physics_loop)

    def _fsm_arceus_fire_blast(self):
        self.v_y_velocity += 1.5
        self.x += self.v_x_velocity
        self.y += self.v_y_velocity
        self.v_x_velocity *= 0.98
        if self.x <= self.v_x:
            self.x = self.v_x
            self.v_x_velocity = abs(self.v_x_velocity) * 0.4
        elif self.x >= self.v_x + self.v_width - self.size_w:
            self.x = self.v_x + self.v_width - self.size_w
            self.v_x_velocity = -abs(self.v_x_velocity) * 0.4

        current_env, _ = self.get_window_environment()
        fall_tolerance = max(15, int(self.v_y_velocity) + 15)
        physical_floor = (
            current_env["y"]
            if self.y <= current_env["y"] + fall_tolerance
            else self.default_floor_y
        )
        if self.y >= physical_floor and self.v_y_velocity >= 0:
            self.y = physical_floor
            self.floor_y = physical_floor
            self.v_x_velocity = self.v_y_velocity = 0.0
            self.current_state = "burning"
            self.burning_timer = self.arceus_fire_burn_timer
            self._arceus_detach_victim()

        self.update_position()
        self.schedule_loop(20, self.physics_loop)

    def _arceus_detach_victim(self):
        source = getattr(self, "arceus_source", None)
        if source and hasattr(source, "arceus_victims"):
            source.arceus_victims.pop(id(self), None)
        self._arceus_clear_victim_attrs()

    def _arceus_clear_victim_attrs(self):
        for attr in [
            "arceus_source", "arceus_lift_origin_y",
            "arceus_lift_timer", "arceus_launch_direction",
            "arceus_launch_multiplier", "arceus_post_effect",
            "arceus_barrage_hits_remaining", "arceus_barrage_cooldown",
            "arceus_barrage_airborne", "arceus_spin_velocity",
            "arceus_fire_burn_timer",
            "arceus_psychic_lift_origin_y",
            "arceus_psychic_lift_rise",
            "arceus_psychic_lift_timer", "arceus_psychic_phase",
            "arceus_psychic_spin", "arceus_psychic_push",
            "arceus_psychic_fall_timer",
            "arceus_psychic_fall_origin_x",
            "arceus_psychic_fall_origin_y",
            "arceus_bug_apex_y", "arceus_bug_hang_y",
            "arceus_bug_web_tick", "arceus_bug_hang_timer",
        ]:
            if hasattr(self, attr):
                delattr(self, attr)

    def _arceus_cancel_victim(self):
        source = getattr(self, "arceus_source", None)
        if source and hasattr(source, "arceus_victims"):
            source.arceus_victims.pop(id(self), None)
        if self.current_state in [
            "arceus_bug_launched", "arceus_bug_web_drop",
            "arceus_bug_hanging",
        ]:
            if source and hasattr(source, "_arceus_remove_bug_web"):
                source._arceus_remove_bug_web(self)
            self.surface_angle = (
                180 if getattr(self, "gravity_inverted", False) else 0
            )
            self.v_x_velocity = 0.0
            self.v_y_velocity = 0.0
        if self.current_state in [
            "arceus_psychic_levitated", "arceus_psychic_fall",
        ]:
            if not getattr(self, "gravity_inverted", False):
                if hasattr(self, "arceus_psychic_global_lock"):
                    delattr(self, "arceus_psychic_global_lock")
            self.surface_angle = (
                180 if getattr(self, "gravity_inverted", False) else 0
            )
            self.v_x_velocity = 0.0
            self.v_y_velocity = 0.0
        self._arceus_clear_victim_attrs()
        if self.current_state.startswith("arceus_"):
            self.current_state = "falling"

    def cancel_arceus_judgment(self):
        if getattr(self, "current_state", "") in [
            "arceus_victim_lifted", "arceus_fighting_barrage",
            "arceus_fire_blast", "arceus_psychic_levitated",
            "arceus_psychic_fall", "arceus_bug_launched",
            "arceus_bug_web_drop", "arceus_bug_hanging",
        ]:
            self._arceus_cancel_victim()
            return
        self._arceus_cleanup(natural=False)

    def _arceus_cleanup(self, natural):
        for target in getattr(self, "arceus_psychic_lock_targets", []):
            if not getattr(target, "gravity_inverted", False):
                if hasattr(target, "arceus_psychic_global_lock"):
                    delattr(target, "arceus_psychic_global_lock")
        for target in list(getattr(self, "arceus_victims", {}).values()):
            target._arceus_cancel_victim()
        if hasattr(self, "arceus_original_scale"):
            self.scale_mod = self.arceus_original_scale
        canvas = getattr(self, "arceus_vfx_canvas", None)
        if canvas:
            canvas.delete("all")
        win = getattr(self, "arceus_vfx_win", None)
        if win:
            try:
                if win.winfo_exists():
                    win.destroy()
            except tk.TclError:
                pass
        for attr in [
            "arceus_vfx_canvas", "arceus_vfx_win",
            "arceus_absorb_tick", "arceus_trail_tick",
            "arceus_judgment_tick", "arceus_pillar_launch_cooldown",
            "arceus_hit_targets", "arceus_victims",
            "arceus_particles", "arceus_target_queue",
            "arceus_target_pillars", "arceus_water_waves",
            "arceus_lightning", "arceus_fighting_beams",
            "arceus_special_attacks", "arceus_projectiles",
            "arceus_special_beams",
            "arceus_bug_beams", "arceus_bug_webs",
            "arceus_bug_targets", "arceus_bug_hang_timers_started",
            "arceus_shadow_launch_queue", "arceus_shadow_targets",
            "arceus_shadow_expected_hits", "arceus_shadow_hit_counts",
            "arceus_shadow_clones", "arceus_shadow_absorb_tick",
            "arceus_shadow_launch_tick", "arceus_shadow_post_launch_timer",
            "arceus_shadow_attack_started", "arceus_shadow_sprite_cache",
            "arceus_psychic_lock_targets",
            "arceus_solar_charge_tick",
            "arceus_solar_queue", "arceus_solar_charge_target",
            "arceus_solar_charge_timer", "arceus_solar_flight_active",
            "arceus_solar_hit_targets",
            "beast_vfx_canvas", "beast_particles",
            "arceus_beam_ids",
            "arceus_rings", "arceus_plates", "arceus_phase",
            "arceus_orbit_type", "arceus_orbit_tick",
            "arceus_orbit_transition",
            "arceus_orbit_scale",
            "arceus_selected_type", "arceus_type_profile",
            "arceus_plate_tick", "arceus_plate_selection_tick",
            "arceus_selected_plate",
            "arceus_original_scale", "arceus_landed", "arceus_shrink_tick",
            "arceus_center_x", "arceus_center_y",
            "arceus_floor_y",
            "arceus_monitor_left", "arceus_monitor_top",
            "arceus_monitor_width", "arceus_monitor_height",
            "arceus_screen_left", "arceus_screen_top",
            "arceus_screen_width", "arceus_screen_height",
            "arceus_fixed_type",
        ]:
            if hasattr(self, attr):
                delattr(self, attr)
        if self.current_state.startswith("arceus_"):
            if natural:
                self.floor_y = self.y
                self.current_state = "idle"
            else:
                self.current_state = "falling"
            self.v_x_velocity = 0.0
            self.v_y_velocity = 0.0
            self.surface_angle = 180 if getattr(self, "gravity_inverted", False) else 0
            self.update_position()
            if natural:
                self.schedule_loop(50, self.physics_loop)
