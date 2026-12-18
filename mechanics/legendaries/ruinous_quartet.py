import math
import random
import tkinter as tk


class RuinousQuartetMechanics:
    _RUINOUS_MEMBERS = {"chienpao", "chiyu", "tinglu", "wochien"}
    _RUINOUS_COLORS = {
        "chienpao": ["#E0F2FE", "#7DD3FC", "#FFFFFF"],
        "chiyu": ["#FDE047", "#F97316", "#DC2626"],
        "tinglu": ["#78350F", "#A16207", "#D6B887"],
        "wochien": ["#166534", "#65A30D", "#A3E635"],
    }

    def trigger_ruinous_quartet_arts(self):
        name = self.pet_name.lower().replace("_", "").replace("-", "")
        if name not in self._RUINOUS_MEMBERS or self.is_global_mechanic_active():
            return

        self.ruinous_member = name
        self.ruinous_particles = []
        self.ruinous_victims = {}
        self.ruinous_hit_ids = set()
        self.ruinous_cooldown = 72000
        self.ruinous_timer = 24
        self.current_state = "ruinous_channeling"
        self._ruinous_setup_vfx()
        self.schedule_loop(30, self.physics_loop)

    def _ruinous_setup_vfx(self):
        self.ruinous_vfx_win = tk.Toplevel(self.window.master)
        self.ruinous_vfx_win.title("VFX_RuinousQuartet")
        self.ruinous_vfx_win.overrideredirect(True)
        self.ruinous_vfx_win.attributes("-topmost", True)
        transparent = "#010101"
        self.ruinous_vfx_win.config(bg=transparent)
        try:
            self.ruinous_vfx_win.wm_attributes("-transparentcolor", transparent)
        except tk.TclError:
            pass
        self.ruinous_vfx_win.geometry(
            f"{self.v_width}x{self.v_height}+{self.v_x}+{self.v_y}"
        )
        try:
            hwnd = __import__("ctypes").windll.user32.GetParent(
                self.ruinous_vfx_win.winfo_id()
            )
            style = __import__("ctypes").windll.user32.GetWindowLongW(hwnd, -20)
            __import__("ctypes").windll.user32.SetWindowLongW(
                hwnd, -20, style | 0x00080000 | 0x00000020,
            )
        except (AttributeError, OSError):
            pass
        self.ruinous_vfx_canvas = tk.Canvas(
            self.ruinous_vfx_win, width=self.v_width, height=self.v_height,
            bg=transparent, highlightthickness=0,
        )
        self.ruinous_vfx_canvas.pack()

    def cancel_ruinous_quartet_arts(self):
        member = getattr(self, "ruinous_member", None)
        for victim in list(getattr(self, "ruinous_victims", {}).values()):
            victim._ruinous_release_vine()
        canvas = getattr(self, "ruinous_vfx_canvas", None)
        if canvas:
            canvas.delete("all")
        win = getattr(self, "ruinous_vfx_win", None)
        if win:
            try:
                if win.winfo_exists():
                    win.destroy()
            except tk.TclError:
                pass
        for attr in [
            "ruinous_vfx_canvas", "ruinous_vfx_win", "ruinous_particles",
            "ruinous_victims", "ruinous_hit_ids", "ruinous_member",
            "ruinous_timer", "ruinous_target", "ruinous_shots_remaining",
            "ruinous_shot_delay", "ruinous_dash_direction",
            "ruinous_dash_timer", "ruinous_flight_vx",
            "ruinous_flight_phase", "ruinous_flight_center_x",
            "ruinous_flight_amplitude_x", "ruinous_flight_base_y",
            "ruinous_flight_amplitude_y",
            "ruinous_flight_phase_y",
            "ruinous_frost_grounded", "ruinous_frost_falling",
        ]:
            if hasattr(self, attr):
                delattr(self, attr)
        if self.current_state.startswith("ruinous_"):
            if member == "chiyu":
                self.floor_y = self.y
                self.current_state = "ascending"
            else:
                self.current_state = "falling"
            self.v_x_velocity = 0.0
            self.v_y_velocity = 0.0
            self.surface_angle = 180 if getattr(self, "gravity_inverted", False) else 0
            self.schedule_loop(50, self.physics_loop)

    def _ruinous_draw_pixels(self, x, y, color, offsets):
        colors = color if isinstance(color, (list, tuple)) else [color]
        return [
            self.ruinous_vfx_canvas.create_rectangle(
                x + dx, y + dy, x + dx + 8, y + dy + 8,
                fill=colors[index % len(colors)], outline="",
            )
            for index, (dx, dy) in enumerate(offsets)
        ]

    def _ruinous_valid_targets(self):
        if not getattr(self, "get_all_pets", None):
            return []
        return [
            pet for pet in self.get_all_pets()
            if pet != self and not getattr(pet, "is_egg", False)
            and pet.current_state not in ["exiting", "dragged"]
        ]

    def _ruinous_start_move(self):
        self.current_state = "ruinous_active"
        direction = 1 if self.is_facing_right else -1
        cx = self.x - self.v_x + self.size_w / 2
        floor = self.default_floor_y + self.size_h - self.v_y

        if self.ruinous_member == "chienpao":
            targets = self._ruinous_valid_targets()
            self.ruinous_target = min(
                targets,
                key=lambda target: math.hypot(
                    target.x + target.size_w / 2 - (self.x + self.size_w / 2),
                    target.y + target.size_h / 2 - (self.y + self.size_h / 2),
                ),
                default=None,
            )
            if self.ruinous_target:
                dx = self.ruinous_target.x + self.ruinous_target.size_w / 2 - cx - self.v_x
                direction = 1 if dx >= 0 else -1
            self.ruinous_dash_direction = direction
            self.ruinous_dash_timer = 36
            self.current_state = "ruinous_dash"
        elif self.ruinous_member == "chiyu":
            targets = self._ruinous_valid_targets()
            random.shuffle(targets)
            self.ruinous_target = targets[:4]
            self.ruinous_timer = max(
                math.ceil(math.tau / 0.015),
                len(self.ruinous_target) * 48 + 110,
            )
            self.ruinous_shots_remaining = len(self.ruinous_target)
            self.ruinous_shot_delay = 0
            self.ruinous_flight_center_x = self.v_x + (self.v_width - self.size_w) / 2
            self.ruinous_flight_amplitude_x = max(
                1.0, (self.v_width - self.size_w) / 2,
            )
            self.ruinous_flight_base_y = self.v_y + (self.v_height - self.size_h) / 2
            self.ruinous_flight_amplitude_y = max(
                1.0, (self.v_height - self.size_h) / 2,
            )
            horizontal_offset = max(
                -1.0,
                min(
                    1.0,
                    (self.x - self.ruinous_flight_center_x) / self.ruinous_flight_amplitude_x,
                ),
            )
            self.ruinous_flight_phase = math.asin(horizontal_offset)
            if direction < 0:
                self.ruinous_flight_phase = math.pi - self.ruinous_flight_phase
            vertical_offset = max(
                -1.0,
                min(
                    1.0,
                    (self.y - self.ruinous_flight_base_y) / self.ruinous_flight_amplitude_y,
                ),
            )
            vertical_phase = math.asin(vertical_offset)
            if random.random() < 0.5:
                vertical_phase = math.pi - vertical_phase
            self.ruinous_flight_phase_y = vertical_phase - 2 * self.ruinous_flight_phase
        elif self.ruinous_member == "tinglu":
            offsets = [
                (-72, 0), (-60, -12), (-48, -24), (-36, -12), (-24, -36),
                (-12, -24), (0, -48), (12, -36), (24, -60), (36, -36),
                (48, -24), (60, -12), (72, 0),
                (-48, 12), (-24, 12), (0, 0), (24, 12), (48, 12),
                (-24, -12), (24, -24), (48, -48),
            ]
            colors = ["#4B3621", "#78350F", "#A16207", "#D6B887", "#E7D7B5"]
            self.ruinous_particles.append({
                "ids": self._ruinous_draw_pixels(cx, floor, colors, offsets),
                "offsets": offsets, "x": cx, "y": floor, "vx": 24 * direction,
                "life": max(24, int(self.v_width / 24)), "phase": 0.0,
                "hit_ids": set(),
                "type": "earth_rift", "pixel_size": 12,
            })
            self.ruinous_timer = max(24, int(self.v_width / 24)) + 40
        else:
            self.ruinous_timer = 120
            targets = self._ruinous_valid_targets()
            targets.sort(key=lambda target: math.hypot(
                target.x + target.size_w / 2 - (self.x + self.size_w / 2),
                target.y + target.size_h / 2 - (self.y + self.size_h / 2),
            ))
            for target in targets:
                self._ruinous_apply_vines(target)
                if len(self.ruinous_victims) >= 3:
                    break

    def _ruinous_apply_vines(self, target):
        if self._ruinous_mark(target):
            return
        if hasattr(target, "interrupt_current_state"):
            target.interrupt_current_state()
        target.ruinous_vine_source = self
        target.current_state = "ruinous_vined"
        self.ruinous_victims[id(target)] = target
        vine_start_x = self.x - self.v_x + self.size_w / 2
        vine_start_y = self.y - self.v_y + self.size_h / 2
        tether_ids = []
        for color, width in [("#166534", 18), ("#65A30D", 12), ("#A3E635", 5)]:
            tether_ids.append(self.ruinous_vfx_canvas.create_line(
                vine_start_x, vine_start_y, vine_start_x, vine_start_y,
                fill=color, width=width, capstyle="projecting",
            ))
        self.ruinous_particles.append({
            "ids": tether_ids, "target": target,
            "life": 999999, "growth_progress": 0.0, "type": "vine_tether",
        })
        paths = [
            [(-26, -34), (-18, -18), (-26, 0), (-16, 28)],
            [(26, -34), (18, -18), (26, 0), (16, 28)],
            [(-28, -5), (-12, 4), (8, -4), (28, 4)],
        ]
        wrap_ids = []
        for path, color, width in zip(paths, ["#166534", "#65A30D", "#A3E635"], [12, 10, 5]):
            center_x = target.x - self.v_x + target.size_w / 2
            center_y = target.y - self.v_y + target.size_h / 2
            wrap_ids.append(self.ruinous_vfx_canvas.create_line(
                center_x, center_y, center_x, center_y,
                fill=color, width=width, capstyle="projecting",
            ))
        self.ruinous_particles.append({
            "ids": wrap_ids, "target": target, "paths": paths,
            "life": 999999, "growth_progress": 0.0, "type": "vines",
        })

    def _ruinous_release_vine(self):
        source = getattr(self, "ruinous_vine_source", None)
        if source and hasattr(source, "ruinous_victims"):
            source.ruinous_victims.pop(id(self), None)
            for particle in getattr(source, "ruinous_particles", []):
                if particle.get("type") in ["vines", "vine_tether"] and particle.get("target") is self:
                    for item in particle["ids"]:
                        source.ruinous_vfx_canvas.delete(item)
                    particle["life"] = 0
        for attr in ["ruinous_vine_source"]:
            if hasattr(self, attr):
                delattr(self, attr)
        if self.current_state == "ruinous_vined":
            self.current_state = "falling"

    def _ruinous_mark(self, target):
        previous_source = getattr(target, "ruinous_seal_source", None)
        if previous_source and previous_source != self.ruinous_member:
            target.canvas.delete("ruinous_seal")
            target.ruinous_seal_particles = []
            if hasattr(target, "interrupt_current_state"):
                target.interrupt_current_state()
            direction = 1 if target.x >= self.x else -1
            target.current_state = "thrown"
            target.v_x_velocity = direction * 24
            target.v_y_velocity = -28
            self._ruinous_spawn_impact(
                target,
                ["#FFFFFF", "#FDE047", "#A3E635"], 18,
            )
            target.ruinous_seal_source = None
            target.ruinous_seal_timer = 0
            return True

        target.canvas.delete("ruinous_seal")
        target.ruinous_seal_particles = []
        color = self._RUINOUS_COLORS[self.ruinous_member][0]
        colors = [color, "#FFFFFF", self._RUINOUS_COLORS[self.ruinous_member][1]]
        for index in range(8):
            size = 4 if index % 3 else 6
            particle_color = colors[index % len(colors)]
            pid = target.canvas.create_rectangle(
                0, 0, size, size, fill=particle_color, outline="",
                tags="ruinous_seal",
            )
            target.ruinous_seal_particles.append({
                "id": pid, "angle": index * math.tau / 8,
                "radius": 10 + (index % 2) * 5,
                "size": size, "speed": 0.08 + index * 0.004,
            })
        target.canvas.tag_raise("ruinous_seal")
        target.ruinous_seal_source = self.ruinous_member
        target.ruinous_seal_timer = 180
        return False

    def _ruinous_hit(self, target, direction):
        if id(target) in self.ruinous_hit_ids:
            return
        self.ruinous_hit_ids.add(id(target))
        combo = self._ruinous_mark(target)
        if combo:
            return
        if self.ruinous_member == "chienpao":
            if hasattr(target, "interrupt_current_state"):
                target.interrupt_current_state()
            target.current_state = "thrown"
            target.v_x_velocity = direction * 28
            target.v_y_velocity = -16
            self._ruinous_slow_target(target)
            self._ruinous_spawn_ice_shards(target)
        elif self.ruinous_member == "chiyu":
            if hasattr(target, "interrupt_current_state"):
                target.interrupt_current_state()
            target.current_state = "burning"
            target.burning_timer = max(getattr(target, "burning_timer", 0), 180)
        elif self.ruinous_member == "tinglu":
            frozen = (
                target.current_state == "frozen"
                and getattr(target, "frozen_timer", 0) > 0
            )
            if hasattr(target, "interrupt_current_state"):
                target.interrupt_current_state()
            target.current_state = "frozen" if frozen else "thrown"
            target.v_x_velocity = 0 if frozen else direction * 7
            target.v_y_velocity = -48
            self._ruinous_spawn_impact(target, ["#4B3621", "#78350F", "#A16207", "#D6B887"], 22)

    def _ruinous_slow_target(self, target):
        if getattr(target, "ruinous_slow_timer", 0) <= 0:
            target.ruinous_original_speed = target.speed
        target.ruinous_slow_timer = max(getattr(target, "ruinous_slow_timer", 0), 120)
        target.speed = max(0.5, target.ruinous_original_speed * 0.4)

    def _ruinous_spawn_impact(self, target, colors, count):
        cx = target.x - self.v_x + target.size_w / 2
        cy = target.y - self.v_y + target.size_h / 2
        self._ruinous_spawn_impact_at(cx, cy, colors, count)

    def _ruinous_spawn_impact_at(self, cx, cy, colors, count):
        for _ in range(count):
            size = random.choice([6, 8, 10, 12])
            self.ruinous_particles.append({
                "id": self.ruinous_vfx_canvas.create_rectangle(
                    cx, cy, cx + size, cy + size,
                    fill=random.choice(colors), outline="",
                ),
                "x": cx, "y": cy,
                "vx": random.uniform(-12, 12),
                "vy": random.uniform(-18, -5),
                "gravity": random.uniform(0.6, 1.1),
                "size": size, "life": random.randint(18, 30),
                "type": "impact_debris",
            })

    def _ruinous_spawn_absorption_burst(self, target):
        cx = target.x - self.v_x + target.size_w / 2
        cy = target.y - self.v_y + target.size_h / 2
        colors = ["#39FF14", "#A3FF12", "#00FF85", "#22C55E"]
        for _ in range(24):
            angle = random.uniform(0, math.tau)
            size = random.choice([12, 16, 20])
            core_size = size * 0.55
            x = cx + math.cos(angle) * 12
            y = cy + math.sin(angle) * 12
            speed = random.uniform(7, 12)
            self.ruinous_particles.append({
                "id": self.ruinous_vfx_canvas.create_rectangle(
                    x, y, x + size, y + size,
                    fill=random.choice(colors), outline="",
                ),
                "core_id": self.ruinous_vfx_canvas.create_rectangle(
                    x + (size - core_size) / 2,
                    y + (size - core_size) / 2,
                    x + (size + core_size) / 2,
                    y + (size + core_size) / 2,
                    fill="#020617", outline="",
                ),
                "x": x, "y": y,
                "vx": math.cos(angle) * speed,
                "vy": math.sin(angle) * speed,
                "size": size,
                "core_size": core_size,
                "age": 0,
                "life": 60,
                "source": self,
                "type": "absorption_spark",
            })

    def _ruinous_spawn_ice_shards(self, target):
        cx = target.x - self.v_x + target.size_w / 2
        cy = target.y - self.v_y + target.size_h / 2
        for _ in range(14):
            size = random.choice([4, 6, 8])
            self.ruinous_particles.append({
                "id": self.ruinous_vfx_canvas.create_rectangle(
                    cx, cy, cx + size, cy + size,
                    fill=random.choice(["#E0F2FE", "#7DD3FC", "#BAE6FD", "#FFFFFF"]),
                    outline="",
                ),
                "x": cx, "y": cy,
                "vx": random.uniform(-14, 14),
                "vy": random.uniform(-16, -3),
                "gravity": 0.7,
                "size": size, "max_life": 24, "life": 24,
                "type": "ice_shard",
            })

    def _ruinous_spawn_frost_gust(self):
        direction = self.ruinous_dash_direction
        self.current_state = "ruinous_active"
        self.ruinous_timer = 100
        self.ruinous_frost_grounded = False
        self.ruinous_frost_falling = True
        x = self.x - self.v_x + self.size_w / 2 + direction * 36
        y = self.y - self.v_y + self.size_h * 0.35
        offsets = [
            (-36, -24), (-24, -12), (-12, -32), (0, -16), (12, -36),
            (24, -20), (36, -8), (-24, 8), (-12, 20), (0, 4),
            (12, 16), (24, 0), (36, 24), (-36, 32),
        ]
        colors = ["#E0F2FE", "#7DD3FC", "#BAE6FD", "#FFFFFF"]
        self.ruinous_particles.append({
            "ids": self._ruinous_draw_pixels(x, y, colors, offsets),
            "offsets": offsets, "x": x, "y": y,
            "vx": 20 * direction, "life": 100, "hit_ids": set(),
            "pixel_size": 8, "fade_duration": 50, "type": "frost_gust",
        })

    def _ruinous_draw_bead(self, x, y):
        bead = [
            (-8, 0, "#DC2626"), (-8, -8, "#F97316"),
            (0, -16, "#FDE047"), (0, -8, "#FACC15"),
            (0, 0, "#F59E0B"), (8, -8, "#FDE047"),
            (8, 0, "#F97316"), (0, 8, "#B91C1C"),
            (16, -8, "#FDBA74"), (24, -8, "#FDE047"),
        ]
        ids = [
            self.ruinous_vfx_canvas.create_rectangle(
                x + dx, y + dy, x + dx + 8, y + dy + 8,
                fill=color, outline="",
            )
            for dx, dy, color in bead
        ]
        return ids, [(dx, dy) for dx, dy, _ in bead]

    def _ruinous_process_particles(self):
        alive = []
        for particle in self.ruinous_particles:
            particle["life"] -= 1
            kind = particle["type"]
            if kind == "ruinous_spark":
                particle["x"] += particle["vx"]
                particle["y"] += particle["vy"]
                x, y = particle["x"], particle["y"]
                self.ruinous_vfx_canvas.coords(
                    particle["id"], x, y, x + 8, y + 8,
                )
            elif kind == "charge_spark":
                particle["x"] += particle["vx"]
                particle["y"] += particle["vy"]
                x, y = particle["x"], particle["y"]
                self.ruinous_vfx_canvas.coords(
                    particle["id"], x, y, x + 6, y + 6,
                )
            elif kind == "impact_debris":
                particle["x"] += particle["vx"]
                particle["y"] += particle["vy"]
                particle["vy"] += particle["gravity"]
                x, y, size = particle["x"], particle["y"], particle["size"]
                self.ruinous_vfx_canvas.coords(
                    particle["id"], x, y, x + size, y + size,
                )
            elif kind in ["frost_gust", "earth_rift"]:
                particle["x"] += particle["vx"]
                px = particle["x"]
                pixel_size = particle.get("pixel_size", 8)
                if kind == "earth_rift":
                    particle["phase"] += 0.55
                scale = 1.0
                if kind == "frost_gust" and particle["life"] <= particle["fade_duration"]:
                    scale = max(0.0, particle["life"] / particle["fade_duration"])
                size = pixel_size * scale
                inset = (pixel_size - size) / 2
                for index, (item, (dx, dy)) in enumerate(zip(particle["ids"], particle["offsets"])):
                    if kind == "earth_rift":
                        dx += round(math.sin(particle["phase"] + index * 0.7) * 2) * 4
                        dy += round(math.cos(particle["phase"] + index * 0.9) * 2) * 4
                    x = px + dx + inset
                    y = particle["y"] + dy + inset
                    self.ruinous_vfx_canvas.coords(
                        item, x, y, x + size, y + size,
                    )
                for target in self._ruinous_valid_targets():
                    if id(target) in particle["hit_ids"]:
                        continue
                    tx = target.x - self.v_x + target.size_w / 2
                    ty = target.y - self.v_y + target.size_h / 2
                    hit = abs(tx - px) < (86 if kind == "frost_gust" else 96) + target.size_w / 2
                    if kind == "frost_gust":
                        hit = hit and abs(ty - particle["y"]) < 78 + target.size_h / 2
                    else:
                        hit = hit and abs(ty - particle["y"]) < target.size_h / 2 + 72
                    if hit:
                        particle["hit_ids"].add(id(target))
                        self._ruinous_hit(target, 1 if particle["vx"] > 0 else -1)
                if px < -80 or px > self.v_width + 80:
                    if kind == "earth_rift" and not particle.get("edge_burst"):
                        particle["life"] = 0
                        particle["edge_burst"] = True
                        edge_x = 8 if particle["vx"] < 0 else self.v_width - 44
                        self._ruinous_spawn_impact_at(
                            edge_x, particle["y"] - 30,
                            ["#4B3621", "#78350F", "#A16207", "#D6B887", "#E7D7B5"],
                            36,
                        )
            elif kind == "absorption_spark":
                source = particle["source"]
                particle["age"] += 1
                if particle["age"] > 14:
                    tx = source.x - self.v_x + source.size_w / 2
                    ty = source.y - self.v_y + source.size_h / 2
                    dx, dy = tx - particle["x"], ty - particle["y"]
                    distance = max(1.0, math.hypot(dx, dy))
                    particle["vx"] = particle["vx"] * 0.35 + dx / distance * 7
                    particle["vy"] = particle["vy"] * 0.35 + dy / distance * 7
                else:
                    distance = math.inf
                particle["x"] += particle["vx"]
                particle["y"] += particle["vy"]
                size = particle["size"] * min(1.0, particle["life"] / 18)
                core_size = particle["core_size"] * min(1.0, particle["life"] / 18)
                x, y = particle["x"], particle["y"]
                self.ruinous_vfx_canvas.coords(
                    particle["id"], x, y, x + size, y + size,
                )
                inset = (size - core_size) / 2
                self.ruinous_vfx_canvas.coords(
                    particle["core_id"],
                    x + inset, y + inset, x + inset + core_size, y + inset + core_size,
                )
                if distance < 20:
                    particle["life"] = 0
            elif kind == "bead":
                target = particle["target"]
                previous_x, previous_y = particle["x"], particle["y"]
                particle["progress"] = min(1.0, particle["progress"] + particle["progress_speed"])
                progress = particle["progress"]
                tx = target.x - self.v_x + target.size_w / 2
                ty = target.y - self.v_y + target.size_h / 2
                loop = math.sin(progress * math.pi * 4 + particle["phase"])
                particle["x"] = particle["start_x"] + (tx - particle["start_x"]) * progress + loop * particle["amplitude"]
                particle["y"] = (
                    particle["start_y"] + (ty - particle["start_y"]) * progress
                    - abs(math.sin(progress * math.pi * 2)) * particle["arc_height"]
                    + loop * particle["amplitude"] * 0.3
                )
                tangent_x = particle["x"] - previous_x
                tangent_y = particle["y"] - previous_y
                if abs(tangent_x) + abs(tangent_y) > 0.1:
                    particle["angle"] = math.atan2(tangent_y, tangent_x)
                if target.current_state not in ["exiting", "dragged"]:
                    if math.hypot(tx - particle["x"], ty - particle["y"]) < 48 or progress >= 1.0:
                        self._ruinous_hit(target, 1 if tx >= particle["start_x"] else -1)
                        particle["life"] = 0
                else:
                    particle["life"] = 0
                for item, (dx, dy) in zip(particle["ids"], particle["offsets"]):
                    angle = particle.get("angle", 0.0)
                    rx = round((dx * math.cos(angle) - dy * math.sin(angle)) / 4) * 4
                    ry = round((dx * math.sin(angle) + dy * math.cos(angle)) / 4) * 4
                    x, y = particle["x"] + rx, particle["y"] + ry
                    self.ruinous_vfx_canvas.coords(item, x, y, x + 8, y + 8)
            elif kind == "ice_shard":
                particle["x"] += particle["vx"]
                particle["y"] += particle["vy"]
                particle["vy"] += particle["gravity"]
                size = max(2, particle["size"] * particle["life"] / particle["max_life"])
                x, y = particle["x"], particle["y"]
                self.ruinous_vfx_canvas.coords(
                    particle["id"], x, y, x + size, y + size,
                )
            elif kind in ["vines", "vine_tether"]:
                target = particle["target"]
                if target.current_state == "ruinous_vined":
                    growth = min(
                        1.0, particle.get("growth_progress", 1.0) + 0.2,
                    )
                    particle["growth_progress"] = growth
                    if kind == "vine_tether":
                        sx = self.x - self.v_x + self.size_w / 2
                        sy = self.y - self.v_y + self.size_h / 2
                        tx = target.x - self.v_x + target.size_w / 2
                        ty = target.y - self.v_y + target.size_h / 2
                        tx = sx + (tx - sx) * growth
                        ty = sy + (ty - sy) * growth
                        for item in particle["ids"]:
                            self.ruinous_vfx_canvas.coords(item, sx, sy, tx, ty)
                    else:
                        cx = target.x - self.v_x + target.size_w / 2
                        cy = target.y - self.v_y + target.size_h / 2
                        for item, path in zip(particle["ids"], particle["paths"]):
                            coords = []
                            for dx, dy in path:
                                coords.extend([
                                    cx + dx * growth, cy + dy * growth,
                                ])
                            self.ruinous_vfx_canvas.coords(item, *coords)
                else:
                    particle["life"] = 0

            if particle["life"] > 0:
                alive.append(particle)
            else:
                for item in particle.get("ids", []):
                    self.ruinous_vfx_canvas.delete(item)
                if "id" in particle:
                    self.ruinous_vfx_canvas.delete(particle["id"])
                if "core_id" in particle:
                    self.ruinous_vfx_canvas.delete(particle["core_id"])
        self.ruinous_particles = alive

    def _fsm_ruinous_channeling(self):
        self._ruinous_process_particles()
        self.ruinous_timer -= 1
        colors = self._RUINOUS_COLORS[self.ruinous_member]
        cx = self.x - self.v_x + self.size_w / 2
        cy = self.y - self.v_y + self.size_h / 2
        for _ in range(2):
            dx, dy = random.randint(-50, 50), random.randint(-50, 50)
            self.ruinous_particles.append({
                "id": self.ruinous_vfx_canvas.create_rectangle(
                    cx + dx, cy + dy, cx + dx + 6, cy + dy + 6,
                    fill=random.choice(colors), outline="",
                ),
                "x": cx + dx, "y": cy + dy,
                "vx": random.uniform(-2, 2), "vy": random.uniform(-3, 0),
                "life": 12, "type": "charge_spark",
            })
        if self.ruinous_timer <= 0:
            self._ruinous_start_move()
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_ruinous_dash(self):
        target = self.ruinous_target
        direction = self.ruinous_dash_direction
        previous_x = self.x
        target_active = target and target.current_state not in ["exiting", "dragged"]
        if target_active:
            target_edge = (
                target.x - self.size_w
                if direction > 0 else target.x + target.size_w
            )
            target_edge = max(
                float(self.v_x),
                min(float(self.v_x + self.v_width - self.size_w), target_edge),
            )
            if direction > 0 and self.x < target_edge:
                self.x = min(target_edge, self.x + 38)
            elif direction < 0 and self.x > target_edge:
                self.x = max(target_edge, self.x - 38)

            min_y = float(self.v_y)
            max_y = float(self.v_y + self.v_height - self.size_h)
            target_y = target.y + (target.size_h - self.size_h) / 2
            target_y = max(min_y, min(max_y, target_y))
            self.y = max(min_y, min(max_y, self.y + max(-28, min(28, target_y - self.y))))
            horizontal_reached = (
                self.x >= target_edge - 38
                if direction > 0 else self.x <= target_edge + 38
            )
            vertical_reached = abs(self.y - target_y) <= 36
        else:
            self.x = max(
                float(self.v_x),
                min(float(self.v_x + self.v_width - self.size_w), self.x + direction * 38),
            )
            horizontal_reached = self.x == previous_x
            vertical_reached = True
        self.is_facing_right = direction > 0
        self.ruinous_dash_timer -= 1
        reached = self.ruinous_dash_timer <= 0 or (
            horizontal_reached and vertical_reached
        )
        if reached:
            self._ruinous_spawn_frost_gust()
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_ruinous_active(self):
        self._ruinous_process_particles()
        if self.ruinous_member == "wochien":
            if not self.ruinous_victims:
                if not any(
                    particle["type"] == "absorption_spark"
                    for particle in self.ruinous_particles
                ):
                    self.cancel_ruinous_quartet_arts()
                    return
            self.update_position()
            self.schedule_loop(30, self.physics_loop)
            return
        if self.ruinous_member == "chienpao":
            if not self.ruinous_frost_grounded:
                self.current_state = "falling"
                self._fsm_falling()
                self.ruinous_frost_grounded = self.current_state != "falling"
                self.ruinous_frost_falling = not self.ruinous_frost_grounded
                self.current_state = "ruinous_active"
            else:
                self.ruinous_frost_falling = False
                self.update_position()
                self.schedule_loop(20, self.physics_loop)
            self.ruinous_timer -= 1
            if self.ruinous_timer <= 0:
                self.cancel_ruinous_quartet_arts()
            return
        if self.ruinous_member == "chiyu":
            old_x, old_y = self.x, self.y
            self.ruinous_flight_phase += 0.015
            self.x = self.ruinous_flight_center_x + (
                self.ruinous_flight_amplitude_x * math.sin(self.ruinous_flight_phase)
            )
            target_y = self.ruinous_flight_base_y + (
                math.sin(self.ruinous_flight_phase * 2 + self.ruinous_flight_phase_y)
                * self.ruinous_flight_amplitude_y
            )
            self.y = target_y
            dx, dy = self.x - old_x, self.y - old_y
            if abs(dx) + abs(dy) > 0.1:
                self.is_facing_right = dx >= 0
                relative_slope = math.degrees(math.atan2(dy, max(1.0, abs(dx))))
                self.surface_angle = max(-55, min(55, -relative_slope))
            self.ruinous_shot_delay -= 1
            if self.ruinous_shots_remaining > 0 and self.ruinous_shot_delay <= 0:
                target = self.ruinous_target[len(self.ruinous_target) - self.ruinous_shots_remaining]
                sx = self.x - self.v_x + self.size_w / 2
                sy = self.y - self.v_y + self.size_h / 2
                ids, offsets = self._ruinous_draw_bead(sx, sy)
                self.ruinous_particles.append({
                    "ids": ids, "offsets": offsets,
                    "start_x": sx, "start_y": sy, "x": sx, "y": sy,
                    "progress": 0.0, "progress_speed": random.uniform(0.009, 0.014),
                    "phase": random.uniform(0, math.tau),
                    "amplitude": random.uniform(70, 130),
                    "arc_height": random.uniform(65, 125),
                    "target": target, "life": 140, "type": "bead",
                })
                self.ruinous_shots_remaining -= 1
                self.ruinous_shot_delay = 48
        self.ruinous_timer -= 1
        if self.ruinous_timer <= 0:
            self._ruinous_finish_vines()
            self.cancel_ruinous_quartet_arts()
            return
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _ruinous_finish_vines(self):
        for victim in list(getattr(self, "ruinous_victims", {}).values()):
            victim._ruinous_release_vine()

    def _fsm_ruinous_vined(self):
        source = getattr(self, "ruinous_vine_source", None)
        if not source or source.current_state not in ["ruinous_active", "ruinous_channeling"]:
            self._ruinous_release_vine()
            self.update_position()
            self.schedule_loop(30, self.physics_loop)
            return
        target_x = source.x + (source.size_w - self.size_w) / 2
        target_y = source.y + (source.size_h - self.size_h) / 2
        dx, dy = target_x - self.x, target_y - self.y
        if math.hypot(dx, dy) <= 24:
            source._ruinous_spawn_absorption_burst(self)
            self._ruinous_release_vine()
            self.update_position()
            self.schedule_loop(30, self.physics_loop)
            return
        self.x += max(-8.0, min(8.0, dx))
        self.y += max(-6.0, min(6.0, dy))
        self.v_x_velocity = 0.0
        self.v_y_velocity = 0.0
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _ruinous_tick_seal(self):
        slow_timer = getattr(self, "ruinous_slow_timer", 0)
        if slow_timer > 0:
            self.ruinous_slow_timer = slow_timer - 1
            if self.ruinous_slow_timer <= 0:
                self.speed = getattr(self, "ruinous_original_speed", self.speed)
                for attr in ["ruinous_slow_timer", "ruinous_original_speed"]:
                    if hasattr(self, attr):
                        delattr(self, attr)
        if getattr(self, "ruinous_seal_timer", 0) <= 0:
            return
        self.ruinous_seal_timer -= 1
        particles = getattr(self, "ruinous_seal_particles", [])
        for particle in particles:
            particle["angle"] += particle["speed"]
            x = self.size_w / 2 + math.cos(particle["angle"]) * particle["radius"]
            y = self.size_h * 0.3 + math.sin(particle["angle"] * 1.4) * particle["radius"] * 0.55
            size = particle["size"]
            self.canvas.coords(
                particle["id"], x, y, x + size, y + size,
            )
        if self.ruinous_seal_timer <= 0:
            self.canvas.delete("ruinous_seal")
            self.ruinous_seal_source = None
            self.ruinous_seal_particles = []
