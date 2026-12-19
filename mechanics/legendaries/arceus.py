import math
import random
import tkinter as tk


class ArceusMechanics:
    def trigger_arceus_judgment(self):
        if self.is_global_mechanic_active():
            return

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
        self.arceus_original_scale = getattr(self, "scale_mod", 1.0)
        self.arceus_landed = False
        self.arceus_shrink_tick = 0
        self.arceus_hit_targets = set()
        self.arceus_victims = {}
        self.arceus_particles = []
        self.arceus_trail_tick = 0
        self.arceus_pulses = []
        self.arceus_beam_ids = []
        self.arceus_rings = []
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
        anchor_x = self.x - self.arceus_screen_left + self.size_w / 2
        anchor_y = self.y - self.arceus_screen_top + self.size_h / 2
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
            })

        for index in range(8):
            size = 18 if index % 3 else 22
            core_size = 8 if index % 3 else 10
            outer_id = canvas.create_rectangle(
                anchor_x, anchor_y, anchor_x + 1, anchor_y + 1,
                fill="#F5C542", outline="",
            )
            inner_id = canvas.create_rectangle(
                anchor_x, anchor_y, anchor_x + 1, anchor_y + 1,
                fill="#FFFFFF", outline="",
            )
            self.arceus_plates.append({
                "outer_id": outer_id, "inner_id": inner_id,
                "size": size, "core_size": core_size,
                "angle": index * math.tau / 8,
                "radius": min(self.arceus_monitor_width, self.arceus_monitor_height) * 0.22,
                "speed": 0.045 if index % 2 else -0.035,
            })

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

    def _arceus_update_visuals(self):
        canvas = self.arceus_vfx_canvas
        self.arceus_phase += 0.04
        if self.current_state == "arceus_descending":
            self.arceus_orbit_scale = max(0, self.arceus_orbit_scale - 1 / 60)
        else:
            self.arceus_orbit_scale = min(1, self.arceus_orbit_scale + 1 / 60)
        anchor_x = self.x - self.arceus_screen_left + self.size_w / 2
        anchor_y = self.y - self.arceus_screen_top + self.size_h / 2

        for ring in self.arceus_rings:
            ring["phase"] += ring["speed"]
            count = len(ring["ids"])
            radius = ring["radius"] * self.arceus_orbit_scale
            size = 8 * self.arceus_orbit_scale
            for index, item in enumerate(ring["ids"]):
                angle = ring["phase"] + math.tau * index / count
                x = anchor_x + math.cos(angle) * radius
                y = anchor_y + math.sin(angle) * radius * 0.58
                canvas.coords(item, x, y, x + size, y + size)

        for plate in self.arceus_plates:
            plate["angle"] += plate["speed"]
            radius = plate["radius"] * self.arceus_orbit_scale
            size = plate["size"] * self.arceus_orbit_scale
            core_size = plate["core_size"] * self.arceus_orbit_scale
            x = anchor_x + math.cos(plate["angle"]) * radius - size / 2
            y = anchor_y + math.sin(plate["angle"]) * radius * 0.58 - size / 2
            canvas.coords(
                plate["outer_id"], x, y, x + size, y + size,
            )
            inset = (size - core_size) / 2
            canvas.coords(
                plate["inner_id"],
                x + inset, y + inset, x + inset + core_size, y + inset + core_size,
            )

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
        self.arceus_beam_ids = [
            self.arceus_vfx_canvas.create_rectangle(
                center - 0.5, 0, center + 0.5, self.arceus_screen_height,
                fill="#F5C542", outline="", stipple="gray50",
            ),
            self.arceus_vfx_canvas.create_rectangle(
                center - 0.5, 0, center + 0.5, self.arceus_screen_height,
                fill="#FFF4B8", outline="",
            ),
            self.arceus_vfx_canvas.create_rectangle(
                center - 0.5, 0, center + 0.5, self.arceus_screen_height,
                fill="#FFFFFF", outline="",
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

    def _arceus_spawn_pulse(self):
        colors = ["#FFFFFF", "#F5C542", "#FFF4B8"]
        ids = [
            self.arceus_vfx_canvas.create_rectangle(
                0, 0, 1, 1, fill=colors[index % len(colors)], outline="",
            )
            for index in range(28)
        ]
        self.arceus_pulses.append({
            "ids": ids, "age": 0, "max_age": 120, "previous_radius": 0.0,
            "max_radius": max(
                math.hypot(self.arceus_center_x, self.arceus_center_y),
                math.hypot(
                    self.arceus_screen_width - self.arceus_center_x,
                    self.arceus_center_y,
                ),
                math.hypot(
                    self.arceus_center_x,
                    self.arceus_screen_height - self.arceus_center_y,
                ),
                math.hypot(
                    self.arceus_screen_width - self.arceus_center_x,
                    self.arceus_screen_height - self.arceus_center_y,
                ),
            ) + 60,
        })

    def _arceus_spawn_impact(self, target):
        x = target.x - self.arceus_screen_left + target.size_w / 2
        y = target.y - self.arceus_screen_top + target.size_h / 2
        colors = ["#FFFFFF", "#F5C542", "#FFF4B8", "#E0B43C"]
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
        if hasattr(target, "interrupt_current_state"):
            target.interrupt_current_state()
        target.v_x_velocity = 0.0
        target.v_y_velocity = 0.0
        target.anchored_hwnd = None
        target.anchored_rect = None
        target.climbing_surface = "floor"
        target.surface_angle = 0
        if hasattr(target, "hoopa_thrown"):
            target.hoopa_thrown = False
        # The target's existing physics loop will dispatch the new state.
        target.arceus_source = self
        target.arceus_lift_origin_y = float(target.y)
        target.arceus_lift_timer = 36
        target.arceus_launch_direction = (
            1 if target.x + target.size_w / 2 >= self.x + self.size_w / 2 else -1
        )
        target.current_state = "arceus_victim_lifted"
        self.arceus_victims[id(target)] = target
        self._arceus_spawn_impact(target)

    def _arceus_update_pulses(self):
        if not self.arceus_pulses:
            return
        alive = []
        center_x, center_y = self.arceus_center_x, self.arceus_center_y
        targets = self._arceus_valid_targets()
        canvas = self.arceus_vfx_canvas
        for pulse in self.arceus_pulses:
            pulse["age"] += 1
            radius = pulse["max_radius"] * pulse["age"] / pulse["max_age"]
            previous_radius = pulse["previous_radius"]
            if pulse["age"] <= 60:
                scale = pulse["age"] / 60
            else:
                scale = max(0, (pulse["max_age"] - pulse["age"]) / 60)
            size = max(1, 10 * scale)
            for index, item in enumerate(pulse["ids"]):
                angle = math.tau * index / len(pulse["ids"])
                x = center_x + math.cos(angle) * radius
                y = center_y + math.sin(angle) * radius
                canvas.coords(item, x, y, x + size, y + size)

            for target in targets:
                if id(target) in self.arceus_hit_targets:
                    continue
                tx = target.x - self.arceus_screen_left + target.size_w / 2
                ty = target.y - self.arceus_screen_top + target.size_h / 2
                distance = math.hypot(tx - center_x, ty - center_y)
                target_radius = max(target.size_w, target.size_h) / 2
                if previous_radius - target_radius <= distance <= radius + target_radius:
                    self._arceus_hit_target(target)

            pulse["previous_radius"] = radius
            if pulse["age"] < pulse["max_age"]:
                alive.append(pulse)
            else:
                for item in pulse["ids"]:
                    canvas.delete(item)
        self.arceus_pulses = alive

    def _arceus_spawn_trail(self):
        canvas = self.arceus_vfx_canvas
        x = self.x - self.arceus_screen_left + self.size_w / 2
        y = self.y - self.arceus_screen_top + self.size_h - 4
        for size, color in [(6, "#F5C542"), (3, "#FFF4B8")]:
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
            self.current_state = "arceus_judgment"
            self.arceus_judgment_tick = 0
            self._arceus_create_beam()
        self._arceus_update_visuals()
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_arceus_judgment(self):
        self._arceus_update_visuals()
        self._arceus_update_beam(self.arceus_judgment_tick)
        if self.arceus_judgment_tick in [0, 24, 48]:
            self._arceus_spawn_pulse()
        self._arceus_update_pulses()
        self.arceus_judgment_tick += 1
        if self.arceus_judgment_tick >= 120:
            for item in self.arceus_beam_ids:
                self.arceus_vfx_canvas.delete(item)
            self.arceus_beam_ids = []
            self.arceus_trail_tick = 0
            self.current_state = "arceus_descending"
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_arceus_descending(self):
        target_x = (
            self.arceus_screen_left + self.arceus_center_x - self.size_w / 2
        )
        self.x = target_x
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
        self._arceus_update_pulses()
        if (
            self.arceus_landed
            and self.arceus_shrink_tick >= 30
            and not self.arceus_pulses
            and not self.arceus_particles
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
            self.current_state = "thrown"
            self.v_x_velocity = direction * 12
            self.v_y_velocity = -18
            self._arceus_clear_victim_attrs()
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _arceus_clear_victim_attrs(self):
        for attr in [
            "arceus_source", "arceus_lift_origin_y",
            "arceus_lift_timer", "arceus_launch_direction",
        ]:
            if hasattr(self, attr):
                delattr(self, attr)

    def _arceus_cancel_victim(self):
        source = getattr(self, "arceus_source", None)
        if source and hasattr(source, "arceus_victims"):
            source.arceus_victims.pop(id(self), None)
        self._arceus_clear_victim_attrs()
        if self.current_state == "arceus_victim_lifted":
            self.current_state = "falling"

    def cancel_arceus_judgment(self):
        if getattr(self, "current_state", "").startswith("arceus_victim_"):
            self._arceus_cancel_victim()
            return
        self._arceus_cleanup(natural=False)

    def _arceus_cleanup(self, natural):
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
            "arceus_judgment_tick",
            "arceus_hit_targets", "arceus_victims",
            "arceus_particles", "arceus_pulses", "arceus_beam_ids",
            "arceus_rings", "arceus_plates", "arceus_phase",
            "arceus_orbit_scale",
            "arceus_original_scale", "arceus_landed", "arceus_shrink_tick",
            "arceus_center_x", "arceus_center_y",
            "arceus_floor_y",
            "arceus_monitor_left", "arceus_monitor_top",
            "arceus_monitor_width", "arceus_monitor_height",
            "arceus_screen_left", "arceus_screen_top",
            "arceus_screen_width", "arceus_screen_height",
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
            self.schedule_loop(50, self.physics_loop)
