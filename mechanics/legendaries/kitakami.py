import math
import random
import tkinter as tk


class KitakamiMechanics:
    """Interconnected pixel-art mechanics for the Loyal Three (Okidogi, Munkidori, Fezandipiti),
    Pecharunt (10s Mochi Dance + Loyal Three boost + Ogerpon parry), and Ogerpon (Ivy Cudgel + Masks).
    """

    _LOYAL_THREE = {"okidogi", "munkidori", "fezandipiti"}
    _KITAKAMI_RIVALS = {"okidogi", "munkidori", "fezandipiti", "pecharunt"}
    _OGERPON_FORMS = {
        "ogerpon", "ogerpon1", "ogerpon2", "ogerpon3",
        "ogerpon4", "ogerpon5", "ogerpon6", "ogerpon7",
    }
    _OGERPON_MASK_UPGRADE = {
        "ogerpon": ("ogerpon_4", ["#22C55E", "#34D399", "#FFFFFF"]),
        "ogerpon1": ("ogerpon_5", ["#00FFFF", "#38BDF8", "#FFFFFF"]),
        "ogerpon2": ("ogerpon_6", ["#FF4500", "#FFA500", "#FEF08A"]),
        "ogerpon3": ("ogerpon_7", ["#D97706", "#92400E", "#FDE047"]),
    }

    @staticmethod
    def _k_snap(val, p_size=4):
        return round(val / p_size) * p_size

    def cancel_kitakami_arts(self):
        """Immediately destroys the VFX overlay and resets Kitakami mechanic state."""
        for particle in getattr(self, 'kitakami_particles', []):
            if particle.get('type') == 'ogerpon_wave':
                for entry in list(particle.get('targets', {}).values()):
                    entry['target']._k_release_ogerpon_wave_target()
        if hasattr(self, 'kitakami_vfx_win') and self.kitakami_vfx_win and self.kitakami_vfx_win.winfo_exists():
            self.kitakami_vfx_win.destroy()
            self.kitakami_vfx_win = None

        for attr in [
            'kitakami_vfx_canvas', 'kitakami_particles', 'kitakami_timer',
            'kitakami_mode', 'kitakami_vx', 'kitakami_vy',
            'kitakami_hit_ids', 'kitakami_target_x', 'kitakami_target',
            'kitakami_ogerpon_target',
            'kitakami_charm_source', 'kitakami_charm_timer',
            'kitakami_mochi_shots_remaining', 'kitakami_mochi_target_ids',
            'kitakami_root_timer', 'kitakami_root_start_y', 'kitakami_root_target_y',
            'mochi_dance_timer', 'mochi_dance_phase', 'mochi_dance_base_y',
        ]:
            if hasattr(self, attr):
                delattr(self, attr)

        self._k_clear_mochi_dance_particles()
        self.canvas.delete('kitakami_rooted')
        self.canvas.coords(self.canvas_image_id, self.size_w // 2, self.size_h // 2)

        if self.current_state not in ['dragged', 'exiting']:
            self.v_x_velocity = 0.0
            self.v_y_velocity = 0.0
            self.anchored_hwnd = None
            if getattr(self, 'is_flying', False):
                self.floor_y = self.y
                self.current_state = 'ascending'
            else:
                self.current_state = 'falling'
            self.schedule_loop(50, self.physics_loop)

    def trigger_kitakami_arts(self):
        """Starts the exclusive mechanic for Okidogi, Munkidori, Fezandipiti, Pecharunt, or Ogerpon."""
        name = self.pet_name.lower().replace("_", "").replace("-", "")
        if name not in self._KITAKAMI_RIVALS and name not in self._OGERPON_FORMS:
            return

        self.kitakami_mode = name
        self.kitakami_particles = []
        self.kitakami_hit_ids = set()
        self.anchored_hwnd = None
        self.v_x_velocity = 0.0
        self.v_y_velocity = 0.0

        self._setup_kitakami_vfx_layer()

        if name == "okidogi":
            self.kitakami_timer = 26
            self.current_state = 'kitakami_okidogi_charge'
        elif name == "munkidori":
            self.kitakami_timer = 26
            self.current_state = 'kitakami_munkidori_charge'
        elif name == "fezandipiti":
            self.kitakami_timer = 26
            self.current_state = 'kitakami_fezandipiti_charge'
        elif name == "pecharunt":
            self.kitakami_timer = 28
            self.current_state = 'kitakami_pecharunt_charge'
        else:
            self.kitakami_timer = 24
            self.current_state = 'kitakami_ogerpon_charge'

        self.schedule_loop(30, self.physics_loop)

    def _setup_kitakami_vfx_layer(self):
        if hasattr(self, 'kitakami_vfx_win') and self.kitakami_vfx_win and self.kitakami_vfx_win.winfo_exists():
            self.kitakami_vfx_canvas.delete("all")
            return

        self.kitakami_vfx_win = tk.Toplevel(self.window.master)
        self.kitakami_vfx_win.title("VFX_Kitakami")
        self.kitakami_vfx_win.overrideredirect(True)
        self.kitakami_vfx_win.attributes('-topmost', True)

        trans_color = '#010101'
        self.kitakami_vfx_win.config(bg=trans_color)
        try:
            self.kitakami_vfx_win.wm_attributes('-transparentcolor', trans_color)
        except Exception:
            pass

        self.kitakami_vfx_win.geometry(f"{self.v_width}x{self.v_height}+{self.v_x}+{self.v_y}")

        try:
            import ctypes
            hwnd = ctypes.windll.user32.GetParent(self.kitakami_vfx_win.winfo_id())
            style = ctypes.windll.user32.GetWindowLongW(hwnd, -20)
            ctypes.windll.user32.SetWindowLongW(hwnd, -20, style | 0x00080000 | 0x00000020)
        except Exception:
            pass

        self.kitakami_vfx_canvas = tk.Canvas(
            self.kitakami_vfx_win,
            width=self.v_width,
            height=self.v_height,
            bg=trans_color,
            highlightthickness=0,
        )
        self.kitakami_vfx_canvas.pack()

    def _k_interrupt_target(self, target):
        if target.current_state == 'wave_riding':
            target._k_release_ogerpon_wave_target()
        if target.current_state.startswith('dark_') and hasattr(target, 'cancel_dark_arts'):
            target.cancel_dark_arts()
        if target.current_state.startswith('mewtwo_') and hasattr(target, 'cancel_mewtwo_arts'):
            target.cancel_mewtwo_arts()
        if target.current_state in ['digging_in', 'digging', 'digging_out']:
            target.canvas.itemconfig(target.canvas_image_id, state='normal')
            target.canvas.coords(target.canvas_image_id, target.size_w // 2, target.size_h // 2)
        if hasattr(target, 'interrupt_current_state'):
            target.interrupt_current_state()
        target.anchored_hwnd = None
        target.climbing_surface = 'floor'

    def _k_position_ogerpon_wave_target(self, target, wave, entry):
        target.x = self.v_x + wave['x'] + entry['offset_x'] - target.size_w / 2
        target.y = self.v_y + wave['y'] + entry['offset_y']
        target.v_x_velocity = 0.0
        target.v_y_velocity = 0.0
        target.update_position()

    def _k_attach_ogerpon_wave_target(self, target, wave):
        target_id = id(target)
        if target_id in wave.get('released_ids', set()):
            return
        if target_id in wave['targets'] and getattr(target, 'ogerpon_wave_particle', None) is wave:
            return
        self._k_interrupt_target(target)
        wave_x = self.v_x + wave['x']
        wave_y = self.v_y + wave['y']
        entry = {
            'target': target,
            'offset_x': target.x + target.size_w / 2 - wave_x,
            'offset_y': target.y - wave_y,
        }
        wave['targets'][target_id] = entry
        target.ogerpon_wave_source = self
        target.ogerpon_wave_particle = wave
        target.current_state = 'wave_riding'
        self._k_position_ogerpon_wave_target(target, wave, entry)

    def _k_forget_ogerpon_wave_target(self):
        wave = getattr(self, 'ogerpon_wave_particle', None)
        if wave:
            wave.get('targets', {}).pop(id(self), None)
            wave.setdefault('released_ids', set()).add(id(self))
        for attr in ['ogerpon_wave_source', 'ogerpon_wave_particle']:
            if hasattr(self, attr):
                delattr(self, attr)

    def _k_release_ogerpon_wave_target(self, next_state='thrown'):
        wave = getattr(self, 'ogerpon_wave_particle', None)
        was_riding = self.current_state == 'wave_riding'
        vx = wave['vx'] * 0.9 if wave else 0.0
        self._k_forget_ogerpon_wave_target()
        if was_riding:
            self.current_state = next_state
            self.v_x_velocity = vx if next_state == 'thrown' else 0.0
            self.v_y_velocity = -4.0 if next_state == 'thrown' else 0.0

    def _k_get_valid_targets(self):
        if not getattr(self, 'get_all_pets', None):
            return []
        return [
            target for target in self.get_all_pets()
            if target != self and not getattr(target, 'is_egg', False)
            and target.current_state not in ['exiting', 'dragged']
        ]

    def _k_get_ogerpon_target(self):
        targets = self._k_get_valid_targets()
        rivals = [
            target for target in targets
            if target.pet_name.lower().replace("_", "").replace("-", "") in self._KITAKAMI_RIVALS
        ]
        pool = rivals or targets
        return min(
            pool,
            key=lambda target: math.hypot(
                (target.x + target.size_w / 2) - (self.x + self.size_w / 2),
                (target.y + target.size_h / 2) - (self.y + self.size_h / 2),
            ),
            default=None,
        )

    def _k_charm_target(self, target):
        self._k_interrupt_target(target)
        target.kitakami_charm_source = self
        target.kitakami_charm_timer = 167
        target.v_x_velocity = 0.0
        target.v_y_velocity = 0.0
        target.current_state = 'kitakami_charmed'
        if hasattr(target, 'show_heart_vfx'):
            target.show_heart_vfx()

    def _k_root_target(self, target):
        self._k_interrupt_target(target)
        target.kitakami_root_start_y = float(target.y)
        target.kitakami_root_target_y = float(target.default_floor_y + target.size_h / 2)
        target.kitakami_root_timer = 18
        target.v_x_velocity = 0.0
        target.v_y_velocity = 0.0
        target.current_state = 'kitakami_root_grabbed'
        target.canvas.delete('kitakami_rooted')

        cx = target.size_w / 2
        base_y = target.size_h - 4
        roots = [
            [(-20, 0), (-20, -4), (-16, -8), (-20, -12), (-16, -16), (-12, -20), (-16, -24), (-12, -28)],
            [(-4, 0), (0, -4), (-4, -8), (0, -12), (4, -16), (0, -20), (4, -24), (8, -28)],
            [(8, 0), (4, -4), (8, -8), (12, -12), (8, -16), (12, -20), (16, -24), (12, -28)],
            [(20, 0), (16, -4), (20, -8), (16, -12), (12, -16), (16, -20), (12, -24), (8, -28)],
        ]
        for path_index, path in enumerate(roots):
            for block_index, (dx, dy) in enumerate(path):
                color = "#166534" if (path_index + block_index) % 2 else "#22C55E"
                target.canvas.create_rectangle(
                    cx + dx, base_y + dy, cx + dx + 4, base_y + dy + 4,
                    fill=color, outline="", tags="kitakami_rooted",
                )
        target.canvas.tag_raise("kitakami_rooted")

    def _k_release_root_effect(self):
        self.canvas.delete("kitakami_rooted")
        for attr in ["kitakami_root_timer", "kitakami_root_start_y", "kitakami_root_target_y"]:
            if hasattr(self, attr):
                delattr(self, attr)
        if self.current_state in ["kitakami_root_grabbed", "kitakami_root_pinned"]:
            self.current_state = "falling"
            self.v_y_velocity = 0.0
            self.climbing_surface = "floor"

    def _k_burn_target(self, target):
        if target.current_state in ['exiting', 'dragged', 'burning']:
            return
        self._k_interrupt_target(target)
        target.current_state = 'burning'
        target.burning_timer = 250

    def _k_spawn_ogerpon_fire_sparks(self, abs_x, abs_y):
        if not hasattr(self, 'kitakami_vfx_canvas'):
            return
        cx = self._k_snap(abs_x - self.v_x, 4)
        cy = self._k_snap(abs_y - self.v_y, 4)
        for _ in range(20):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(4.0, 9.0)
            size = random.choice([3, 4, 5])
            color = random.choice(["#FF4500", "#FF8C00", "#FFD166"])
            pid = self.kitakami_vfx_canvas.create_rectangle(
                cx - size, cy - size, cx + size, cy + size,
                fill=color, outline="",
            )
            self.kitakami_particles.append({
                'id': pid, 'x': float(cx), 'y': float(cy),
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed - 1.0,
                'size': float(size), 'initial_size': float(size),
                'life': 50, 'type': 'fire_spark',
            })

    def _k_ogerpon_wave_points(self, x, y, size, direction, phase):
        crest_offset = math.sin(phase) * (size * 0.15)
        if direction > 0:
            return [
                x - size * 1.2, y,
                x + size * 0.6, y,
                x + size * 0.3, y - size * 0.8 + crest_offset,
                x - size * 0.1, y - size + crest_offset,
                x - size * 0.5, y - size * 0.5,
                x - size * 0.9, y - size * 0.2,
            ]
        return [
            x + size * 1.2, y,
            x - size * 0.6, y,
            x - size * 0.3, y - size * 0.8 + crest_offset,
            x + size * 0.1, y - size + crest_offset,
            x + size * 0.5, y - size * 0.5,
            x + size * 0.9, y - size * 0.2,
        ]

    def _k_spawn_ogerpon_wave(self, abs_x, direction):
        if not hasattr(self, 'kitakami_vfx_canvas'):
            return
        x = self._k_snap(abs_x - self.v_x, 4)
        y = self._k_snap(self.default_floor_y + self.size_h - self.v_y, 4)
        size = 120.0
        wave_id = self._draw_pixel_polygon(
            self.kitakami_vfx_canvas,
            self._k_ogerpon_wave_points(x, y, size, direction, 0.0),
            fill="#38BDF8", outline="", p_size=8, tags="kitakami_wave",
        )
        particle = {
            'id': wave_id,
            'x': float(x), 'y': float(y), 'base_y': float(y),
            'vx': 15.0 * direction,
            'size': size, 'direction': direction,
            'phase': 0.0,
            'targets': {},
            'released_ids': set(),
            'life': 9999,
            'type': 'ogerpon_wave',
        }
        self.kitakami_particles.append(particle)
        return particle

    def _k_spawn_ogerpon_rock_pillars(self, abs_x, direction):
        if not hasattr(self, 'kitakami_vfx_canvas'):
            return
        cx = self._k_snap(abs_x - self.v_x - direction * 40, 4)
        fy = self._k_snap(self.default_floor_y + self.size_h - self.v_y, 4)
        rock_shapes = [
            (-36, 64.0, [(-1, 1), (-2, 2), (-3, 3), (-3, 3), (-2, 3), (-3, 2), (-2, 2), (-1, 1)]),
            (0, 96.0, [(-1, 1), (-2, 2), (-3, 3), (-4, 4), (-4, 4), (-5, 5), (-4, 5), (-4, 4), (-3, 4), (-3, 3), (-2, 3), (-1, 2)]),
            (36, 64.0, [(-1, 1), (-2, 2), (-3, 3), (-3, 3), (-2, 3), (-3, 2), (-2, 2), (-1, 1)]),
        ]
        for offset, max_h, rows in rock_shapes:
            x = cx + offset
            segments = []
            for row, (left, right) in enumerate(rows):
                top, bottom = row / len(rows), (row + 1) / len(rows)
                for col in range(left, right):
                    if row == 0:
                        color = "#D1D5DB"
                    elif col < 0:
                        color = "#9CA3AF" if (row + col) % 3 else "#6B7280"
                    elif col > 1:
                        color = "#4B5563" if (row + col) % 3 else "#6B7280"
                    else:
                        color = "#9CA3AF" if (row + col) % 2 else "#6B7280"
                    x1, x2 = col * 8, (col + 1) * 8
                    pid = self.kitakami_vfx_canvas.create_rectangle(
                        x + x1, fy - max_h * bottom, x + x2, fy - max_h * top,
                        fill=color, outline="",
                    )
                    segments.append((pid, x1, top, x2, bottom))
            self.kitakami_particles.append({
                'id': segments[0][0], 'x': x, 'fy': fy,
                'h': 4.0, 'max_h': max_h, 'segments': segments,
                'life': 36, 'type': 'rock_pillar',
            })

    def _k_create_pixel_cluster(self, cx, cy, pixels):
        blocks = []
        for x1, y1, x2, y2, color in pixels:
            pid = self.kitakami_vfx_canvas.create_rectangle(
                cx + x1, cy + y1, cx + x2, cy + y2, fill=color, outline="",
            )
            blocks.append((pid, x1, y1, x2, y2))
        return blocks

    def _k_position_pixel_cluster(self, blocks, cx, cy):
        for pid, x1, y1, x2, y2 in blocks:
            self.kitakami_vfx_canvas.coords(
                pid, cx + x1, cy + y1, cx + x2, cy + y2,
            )

    def _k_spawn_mochi_projectile(self, target):
        if not hasattr(self, 'kitakami_vfx_canvas'):
            return
        cx = self._k_snap(self.x - self.v_x + self.size_w / 2, 4)
        cy = self._k_snap(self.y - self.v_y + self.size_h / 2, 4)
        tx = target.x - self.v_x + target.size_w / 2
        ty = target.y - self.v_y + target.size_h / 2
        flight_ticks = 42.0
        gravity = 0.55
        dx, dy = tx - cx, ty - cy
        pixel_blocks = self._k_create_pixel_cluster(cx, cy, [
            (-4, -8, 4, -4, "#D8B4FE"),
            (-8, -4, 8, 0, "#D8B4FE"),
            (-8, 0, 8, 4, "#D8B4FE"),
            (-4, 4, 4, 8, "#D8B4FE"),
            (-4, -4, 0, 0, "#F5D0FE"),
        ])
        self.kitakami_particles.append({
            'id': pixel_blocks[0][0], 'pixel_blocks': pixel_blocks,
            'x': float(cx), 'y': float(cy),
            'vx': dx / flight_ticks,
            'vy': dy / flight_ticks - gravity * (flight_ticks + 1) / 2,
            'gravity': gravity, 'age': 0, 'target': target,
            'life': 60, 'type': 'mochi',
        })

    def _k_clear_mochi_dance_particles(self):
        for particle in getattr(self, 'kitakami_mochi_particles', []):
            self.canvas.delete(particle['id'])
        if hasattr(self, 'kitakami_mochi_particles'):
            del self.kitakami_mochi_particles

    def _k_spawn_mochi_dance_particles(self):
        if not hasattr(self, 'canvas'):
            return
        particles = getattr(self, 'kitakami_mochi_particles', [])
        for _ in range(2):
            size = random.choice([2, 3])
            x = random.uniform(0, self.size_w - size)
            y = random.uniform(4, self.size_h * 0.75)
            color = random.choice(["#7E22CE", "#A855F7", "#E879F9"])
            pid = self.canvas.create_rectangle(
                x, y, x + size, y + size, fill=color, outline=color,
                tags="kitakami_mochi_particle",
            )
            particles.append({
                'id': pid, 'vx': random.uniform(-0.7, 0.7),
                'vy': random.uniform(-1.5, -0.4), 'life': random.randint(8, 15),
            })

        alive = []
        for particle in particles:
            particle['life'] -= 1
            self.canvas.move(particle['id'], particle['vx'], particle['vy'])
            if particle['life'] > 0:
                alive.append(particle)
            else:
                self.canvas.delete(particle['id'])
        self.kitakami_mochi_particles = alive

    def _k_launch_target(self, target, vx, vy):
        self._k_interrupt_target(target)
        target.current_state = 'thrown'
        target.v_x_velocity = vx
        target.v_y_velocity = vy

    def _k_poison_target(self, target):
        """Poisons target for ~5 seconds (250 ticks at 20ms) using Poison-type state."""
        if getattr(target, 'current_state', 'exiting') in ['exiting', 'dragged', 'digging', 'digging_in', 'digging_out', 'celebi_frozen']:
            return
        self._k_interrupt_target(target)
        target.current_state = 'poisoned'
        target.poisoned_timer = 250

    def _k_spawn_absorb(self, colors):
        if not hasattr(self, 'kitakami_vfx_canvas'):
            return
        cx = self._k_snap(self.x - self.v_x + self.size_w / 2, 4)
        cy = self._k_snap(self.y - self.v_y + self.size_h * 0.4, 4)
        for _ in range(2):
            ang = random.uniform(0, 2 * math.pi)
            dist = random.uniform(50, 105)
            px = self._k_snap(cx + math.cos(ang) * dist, 4)
            py = self._k_snap(cy + math.sin(ang) * dist, 4)
            spd = random.uniform(6.0, 11.0)
            s = random.choice([4, 6])
            c = random.choice(colors)
            pid = self.kitakami_vfx_canvas.create_rectangle(px - s, py - s, px + s, py + s, fill=c, outline="")
            self.kitakami_particles.append({
                'id': pid, 'x': float(px), 'y': float(py),
                'vx': -math.cos(ang) * spd, 'vy': -math.sin(ang) * spd,
                'life': 10, 'size': float(s), 'type': 'simple',
            })

    def _k_spawn_burst(self, abs_x, abs_y, colors, count=14):
        if not hasattr(self, 'kitakami_vfx_canvas'):
            return
        cx = self._k_snap(abs_x - self.v_x, 4)
        cy = self._k_snap(abs_y - self.v_y, 4)
        for _ in range(count):
            ang = random.uniform(0, 2 * math.pi)
            spd = random.uniform(5.0, 15.0)
            s = random.choice([4, 6])
            c = random.choice(colors)
            pid = self.kitakami_vfx_canvas.create_rectangle(cx - s, cy - s, cx + s, cy + s, fill=c, outline="")
            self.kitakami_particles.append({
                'id': pid, 'x': float(cx), 'y': float(cy),
                'vx': math.cos(ang) * spd, 'vy': math.sin(ang) * spd - 3.0,
                'life': random.randint(14, 24), 'size': float(s), 'type': 'falling_px',
            })

    def _k_spawn_ring(self, abs_x, abs_y, color, max_r=180.0):
        if not hasattr(self, 'kitakami_vfx_canvas'):
            return
        cx = self._k_snap(abs_x - self.v_x, 4)
        cy = self._k_snap(abs_y - self.v_y, 4)
        blocks = []
        for k in range(16):
            ang = (2 * math.pi * k) / 16.0
            bx = self._k_snap(cx + math.cos(ang) * 14, 4)
            by = self._k_snap(cy + math.sin(ang) * 14, 4)
            bid = self.kitakami_vfx_canvas.create_rectangle(bx - 5, by - 5, bx + 5, by + 5, fill=color, outline="")
            blocks.append((bid, ang))
        self.kitakami_particles.append({
            'id': blocks[0][0], 'blocks': blocks,
            'x': float(cx), 'y': float(cy), 'r': 14.0, 'max_r': max_r,
            'life': 18, 'type': 'px_ring',
        })

    def _process_kitakami_particles(self):
        if not hasattr(self, 'kitakami_vfx_canvas') or not self.kitakami_vfx_canvas:
            return
        alive = []
        for p in getattr(self, 'kitakami_particles', []):
            p['life'] -= 1
            ptype = p['type']

            if ptype == 'simple':
                p['x'] += p['vx']
                p['y'] += p['vy']
                s = p['size']
                qx, qy = self._k_snap(p['x'], 4), self._k_snap(p['y'], 4)
                self.kitakami_vfx_canvas.coords(p['id'], qx - s, qy - s, qx + s, qy + s)

            elif ptype == 'falling_px':
                p['vy'] += 1.2
                p['x'] += p['vx']
                p['y'] += p['vy']
                s = p['size']
                qx, qy = self._k_snap(p['x'], 4), self._k_snap(p['y'], 4)
                self.kitakami_vfx_canvas.coords(p['id'], qx - s, qy - s, qx + s, qy + s)

            elif ptype == 'px_ring':
                p['r'] += (p['max_r'] - p['r']) * 0.28
                r = p['r']
                for bid, ang in p['blocks']:
                    bx = self._k_snap(p['x'] + math.cos(ang) * r, 4)
                    by = self._k_snap(p['y'] + math.sin(ang) * r, 4)
                    self.kitakami_vfx_canvas.coords(bid, bx - 5, by - 5, bx + 5, by + 5)
                if p['life'] <= 0:
                    for bid, _ in p['blocks'][1:]:
                        self.kitakami_vfx_canvas.delete(bid)

            elif ptype == 'toxic_orb':
                t = p.get('target')
                if t and t.current_state not in ['exiting', 'dragged']:
                    tx = t.x - self.v_x + t.size_w / 2
                    ty = t.y - self.v_y + t.size_h / 2
                    ang = math.atan2(ty - p['y'], tx - p['x'])
                    p['vx'] = p['vx'] * 0.82 + math.cos(ang) * 4.2
                    p['vy'] = p['vy'] * 0.82 + math.sin(ang) * 4.2
                    if math.hypot(tx - p['x'], ty - p['y']) <= 42.0:
                        p['life'] = 0
                        abs_tx, abs_ty = t.x + t.size_w / 2, t.y + t.size_h / 2
                        self._k_spawn_burst(abs_tx, abs_ty, ["#86198F", "#C026D3", "#BEF264"], 14)
                        self._k_poison_target(t)
                p['x'] += p['vx']
                p['y'] += p['vy']
                qx, qy = self._k_snap(p['x'], 4), self._k_snap(p['y'], 4)
                self._k_position_pixel_cluster(p['pixel_blocks'], qx, qy)

            elif ptype == 'feather':
                p['phase'] += 0.25
                p['vy'] = min(3.2, p['vy'] + 0.18)
                p['x'] += p['vx'] + math.sin(p['phase']) * 1.6
                p['y'] += p['vy']
                p['age'] += 1
                if p['age'] > 100:
                    p['size'] = max(0.1, 5.0 * (167 - p['age']) / 67.0)
                abs_fx, abs_fy = p['x'] + self.v_x, p['y'] + self.v_y
                if getattr(self, 'get_all_pets', None):
                    for t in self.get_all_pets():
                        if t == self or getattr(t, 'is_egg', False) or t.current_state in ['exiting', 'dragged']:
                            continue
                        if id(t) in self.kitakami_hit_ids:
                            continue
                        tx, ty = t.x + t.size_w / 2, t.y + t.size_h / 2
                        if math.hypot(tx - abs_fx, ty - abs_fy) <= 45.0:
                            self.kitakami_hit_ids.add(id(t))
                            self._k_charm_target(t)
                            self._k_spawn_burst(tx, ty, ["#F472B6", "#C084FC", "#FFFFFF"], 10)
                qx, qy = self._k_snap(p['x'], 4), self._k_snap(p['y'], 4)
                s = p['size']
                self.kitakami_vfx_canvas.coords(p['id'], qx - s, qy - s, qx + s, qy + s)

            elif ptype == 'fire_spark':
                p['x'] += p['vx']
                p['y'] += p['vy']
                p['vy'] += 0.12
                p['size'] = p['initial_size'] * max(0, p['life']) / 50.0
                for target in self._k_get_valid_targets():
                    if id(target) in self.kitakami_hit_ids:
                        continue
                    tx = target.x - self.v_x + target.size_w / 2
                    ty = target.y - self.v_y + target.size_h / 2
                    if math.hypot(tx - p['x'], ty - p['y']) <= max(18.0, min(target.size_w, target.size_h) * 0.4):
                        self.kitakami_hit_ids.add(id(target))
                        p['life'] = 0
                        self._k_burn_target(target)
                        self._k_spawn_burst(
                            target.x + target.size_w / 2,
                            target.y + target.size_h / 2,
                            ["#FF4500", "#FFA500", "#FFD166"], 8,
                        )
                        break
                s = p['size']
                qx, qy = self._k_snap(p['x'], 4), self._k_snap(p['y'], 4)
                self.kitakami_vfx_canvas.coords(p['id'], qx - s, qy - s, qx + s, qy + s)

            elif ptype == 'ogerpon_wave':
                p['x'] += p['vx']
                p['phase'] += 0.4
                p['y'] = p['base_y']
                self.kitakami_vfx_canvas.delete(p['id'])
                p['id'] = self._draw_pixel_polygon(
                    self.kitakami_vfx_canvas,
                    self._k_ogerpon_wave_points(
                        p['x'], p['y'], p['size'], p['direction'], p['phase'],
                    ),
                    fill="#38BDF8", outline="", p_size=8, tags="kitakami_wave",
                )
                wave_abs_x = p['x'] + self.v_x
                for target in self._k_get_valid_targets():
                    if id(target) in p['targets'] or id(target) in p['released_ids']:
                        continue
                    tx = target.x + target.size_w / 2
                    ty = target.y + target.size_h / 2
                    if p['y'] - p['size'] < ty < p['y'] + 15 and abs(tx - wave_abs_x) < p['size'] * 0.6:
                        self._k_attach_ogerpon_wave_target(target, p)
                for target_id, entry in list(p['targets'].items()):
                    target = entry['target']
                    if target.current_state in ['exiting', 'dragged']:
                        del p['targets'][target_id]
                        target._k_forget_ogerpon_wave_target()
                        continue
                    if target.current_state != 'wave_riding':
                        del p['targets'][target_id]
                        target._k_forget_ogerpon_wave_target()
                        continue
                    self._k_position_ogerpon_wave_target(target, p, entry)
                front_edge = wave_abs_x + p['size'] * 0.6 * p['direction']
                hit_wall = (
                    (p['direction'] < 0 and front_edge <= self.v_x)
                    or (p['direction'] > 0 and front_edge >= self.v_x + self.v_width)
                )
                if hit_wall:
                    p['life'] = 0

            elif ptype == 'mochi':
                t = p.get('target')
                p['age'] += 1
                p['vy'] += p['gravity']
                p['x'] += p['vx']
                p['y'] += p['vy']
                if t and t.current_state not in ['exiting', 'dragged']:
                    tx = t.x - self.v_x + t.size_w / 2
                    ty = t.y - self.v_y + t.size_h / 2
                    if math.hypot(tx - p['x'], ty - p['y']) <= 42.0:
                        p['life'] = 0
                        abs_tx, abs_ty = t.x + t.size_w / 2, t.y + t.size_h / 2
                        t_name = t.pet_name.lower().replace("_", "").replace("-", "")
                        if t_name in self._OGERPON_FORMS:
                            # Ogerpon parries the mochi away!
                            self._k_spawn_burst(abs_tx, abs_ty, ["#22C55E", "#FDE047", "#FFFFFF"], 14)
                        elif t_name in self._LOYAL_THREE:
                            # Empowers Loyal Three by resetting their cooldown
                            t.kitakami_cooldown = 0
                            self._k_spawn_burst(abs_tx, abs_ty, ["#A855F7", "#FACC15", "#FFFFFF"], 16)
                        else:
                            # 10-second Mochi Dance (333 ticks * 30ms ≈ 10s)
                            self._k_interrupt_target(t)
                            t.mochi_dance_base_y = float(t.y)
                            t.mochi_dance_phase = random.uniform(0, 2 * math.pi)
                            t.mochi_dance_timer = 333
                            t.current_state = 'kitakami_mochi_dance'
                            self._k_spawn_burst(abs_tx, abs_ty, ["#A855F7", "#E879F9", "#FFFFFF"], 14)
                qx, qy = self._k_snap(p['x'], 4), self._k_snap(p['y'], 4)
                self._k_position_pixel_cluster(p['pixel_blocks'], qx, qy)

            elif ptype == 'pillar':
                if p['life'] > 10:
                    p['h'] = min(p['max_h'], p['h'] + (p['max_h'] - p['h']) * 0.45)
                else:
                    p['h'] = max(4.0, p['h'] * 0.8)
                h = self._k_snap(p['h'], 4)
                fy, w = p['fy'], p['w']
                self.kitakami_vfx_canvas.coords(p['id'], p['x'] - w, fy - h, p['x'] + w, fy)

            elif ptype == 'rock_pillar':
                if p['life'] > 10:
                    p['h'] = min(p['max_h'], p['h'] + (p['max_h'] - p['h']) * 0.45)
                else:
                    p['h'] = max(4.0, p['h'] * 0.8)
                h = self._k_snap(p['h'], 4)
                for pid, x1, top, x2, bottom in p['segments']:
                    self.kitakami_vfx_canvas.coords(
                        pid, p['x'] + x1, p['fy'] - h * bottom,
                        p['x'] + x2, p['fy'] - h * top,
                    )

            if p['life'] > 0:
                alive.append(p)
            else:
                if ptype == 'ogerpon_wave':
                    for entry in list(p.get('targets', {}).values()):
                        entry['target']._k_release_ogerpon_wave_target()
                pixel_blocks = p.get('pixel_blocks', [])
                if pixel_blocks:
                    for block in pixel_blocks:
                        self.kitakami_vfx_canvas.delete(block[0])
                elif p.get('segments'):
                    for segment in p['segments']:
                        self.kitakami_vfx_canvas.delete(segment[0])
                else:
                    self.kitakami_vfx_canvas.delete(p['id'])

        self.kitakami_particles = alive

    # --- OKIDOGI FSM ---
    def _fsm_kitakami_okidogi_charge(self):
        self.kitakami_timer -= 1
        self._k_spawn_absorb(["#9333EA", "#22C55E", "#581C87"])
        self._process_kitakami_particles()
        if self.kitakami_timer <= 0:
            targets = self._k_get_valid_targets()
            self.kitakami_target = min(
                targets,
                key=lambda target: math.hypot(
                    (target.x + target.size_w / 2) - (self.x + self.size_w / 2),
                    (target.y + target.size_h / 2) - (self.y + self.size_h / 2),
                ),
                default=None,
            )
            if self.kitakami_target:
                self.is_facing_right = self.kitakami_target.x >= self.x
            self.kitakami_vy = -42.0
            self.kitakami_vx = (1.0 if self.is_facing_right else -1.0) * 10.0
            self.current_state = 'kitakami_okidogi_leap'
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_kitakami_okidogi_leap(self):
        self._process_kitakami_particles()
        self.kitakami_vy += 1.8
        targets = self._k_get_valid_targets()
        target = getattr(self, 'kitakami_target', None)
        if target not in targets:
            target = min(
                targets,
                key=lambda pet: math.hypot(
                    (pet.x + pet.size_w / 2) - (self.x + self.size_w / 2),
                    (pet.y + pet.size_h / 2) - (self.y + self.size_h / 2),
                ),
                default=None,
            )
            self.kitakami_target = target
        if target:
            dx = target.x + target.size_w / 2 - (self.x + self.size_w / 2)
            self.kitakami_vx = max(-36.0, min(36.0, dx * 0.22))
            self.is_facing_right = dx >= 0
        self.x = max(float(self.v_x), min(float(self.v_x + self.v_width - self.size_w), self.x + self.kitakami_vx))
        self.y += self.kitakami_vy

        if self.y >= self.default_floor_y and self.kitakami_vy > 0:
            self.y = float(self.default_floor_y)
            if target:
                self.x = max(
                    float(self.v_x),
                    min(
                        float(self.v_x + self.v_width - self.size_w),
                        target.x + target.size_w / 2 - self.size_w / 2,
                    ),
                )
            abs_cx, abs_cy = self.x + self.size_w / 2, self.y + self.size_h / 2
            self._k_spawn_ring(abs_cx, abs_cy, "#9333EA", 320.0)
            self._k_spawn_burst(abs_cx, abs_cy, ["#9333EA", "#22C55E", "#FFFFFF"], 36)
            if target:
                target_dir = 1.0 if target.x + target.size_w / 2 >= abs_cx else -1.0
                self._k_launch_target(target, target_dir * 34.0, -52.0)
            for pet in self._k_get_valid_targets():
                if pet == target:
                    continue
                tx, ty = pet.x + pet.size_w / 2, pet.y + pet.size_h / 2
                if math.hypot(tx - abs_cx, ty - abs_cy) <= 320.0:
                    push_dir = 1.0 if tx >= abs_cx else -1.0
                    self._k_launch_target(pet, push_dir * 24.0, -40.0)
            self.current_state = 'kitakami_wait_clear'
            self.kitakami_timer = 45

        self.update_position()
        self.schedule_loop(20, self.physics_loop)

    # --- MUNKIDORI FSM ---
    def _fsm_kitakami_munkidori_charge(self):
        self.kitakami_timer -= 1
        self._k_spawn_absorb(["#A855F7", "#E879F9", "#581C87"])
        self._process_kitakami_particles()
        if self.kitakami_timer <= 0:
            if hasattr(self, 'kitakami_vfx_canvas'):
                cx = self._k_snap(self.x - self.v_x + self.size_w / 2, 4)
                cy = self._k_snap(self.y - self.v_y + self.size_h * 0.3, 4)
                targets = []
                if getattr(self, 'get_all_pets', None):
                    targets = [
                        t for t in self.get_all_pets()
                        if t != self and not getattr(t, 'is_egg', False) and t.current_state not in ['exiting', 'dragged']
                    ]
                for i in range(3):
                    t = targets[i % len(targets)] if targets else None
                    if t:
                        tx = t.x - self.v_x + t.size_w / 2
                        ty = t.y - self.v_y + t.size_h / 2
                        ang = math.atan2(ty - cy, tx - cx) + (i - 1) * 0.15
                    else:
                        ang = (0.0 if self.is_facing_right else math.pi) + (i - 1) * 0.35
                    pixel_blocks = self._k_create_pixel_cluster(cx, cy, [
                        (-4, -12, 4, -8, "#86198F"),
                        (-8, -8, 8, -4, "#86198F"),
                        (-12, -4, 12, 4, "#86198F"),
                        (-8, 4, 8, 8, "#86198F"),
                        (-4, 8, 4, 12, "#86198F"),
                        (-4, -4, 4, 4, "#C026D3"),
                        (0, 0, 4, 4, "#BEF264"),
                    ])
                    self.kitakami_particles.append({
                        'id': pixel_blocks[0][0], 'pixel_blocks': pixel_blocks,
                        'x': float(cx), 'y': float(cy),
                        'vx': math.cos(ang) * 18.0, 'vy': math.sin(ang) * 18.0,
                        'target': t, 'life': 60, 'type': 'toxic_orb',
                    })
            self.current_state = 'kitakami_wait_clear'
            self.kitakami_timer = 65
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    # --- FEZANDIPITI FSM ---
    def _fsm_kitakami_fezandipiti_charge(self):
        self.kitakami_timer -= 1
        self._k_spawn_absorb(["#F472B6", "#C084FC", "#FFFFFF"])
        self._process_kitakami_particles()
        if self.kitakami_timer <= 0:
            if hasattr(self, 'kitakami_vfx_canvas'):
                cx = self._k_snap(self.x - self.v_x + self.size_w / 2, 4)
                cy = self._k_snap(self.y - self.v_y + self.size_h / 2, 4)
                for _ in range(18):
                    ang = random.uniform(-math.pi, 0.0)
                    spd = random.uniform(6.0, 15.0)
                    c = random.choice(["#F472B6", "#C084FC", "#FBCFE8"])
                    pid = self.kitakami_vfx_canvas.create_rectangle(cx - 5, cy - 5, cx + 5, cy + 5, fill=c, outline="")
                    self.kitakami_particles.append({
                        'id': pid, 'x': float(cx), 'y': float(cy),
                        'vx': math.cos(ang) * spd, 'vy': random.uniform(-4.0, -2.5),
                        'phase': random.uniform(0, 2 * math.pi),
                        'age': 0, 'size': 5.0, 'life': 167, 'type': 'feather',
                    })
            self.current_state = 'kitakami_wait_clear'
            self.kitakami_timer = 180
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    # --- PECHARUNT FSM ---
    def _fsm_kitakami_pecharunt_charge(self):
        self.kitakami_timer -= 1
        self._k_spawn_absorb(["#7E22CE", "#E879F9", "#FACC15"])
        self._process_kitakami_particles()
        if self.kitakami_timer <= 0:
            target_count = len(self._k_get_valid_targets())
            self.kitakami_mochi_shots_remaining = min(random.randint(1, 4), target_count)
            self.kitakami_mochi_target_ids = set()
            self.current_state = 'kitakami_pecharunt_throw'
            self.kitakami_timer = 0
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_kitakami_pecharunt_throw(self):
        self._process_kitakami_particles()
        if self.kitakami_timer > 0:
            self.kitakami_timer -= 1
            if self.kitakami_timer > 0:
                self.update_position()
                self.schedule_loop(30, self.physics_loop)
                return

        targets = self._k_get_valid_targets()
        if self.kitakami_mochi_shots_remaining > 0 and targets:
            fresh_targets = [
                target for target in targets
                if id(target) not in self.kitakami_mochi_target_ids
            ]
            target = random.choice(fresh_targets or targets)
            self.kitakami_mochi_target_ids.add(id(target))
            self._k_spawn_mochi_projectile(target)
            self.kitakami_mochi_shots_remaining -= 1

        if self.kitakami_mochi_shots_remaining > 0 and targets:
            self.kitakami_timer = 33
            self.update_position()
            self.schedule_loop(30, self.physics_loop)
            return

        self.current_state = 'kitakami_wait_clear'
        self.kitakami_timer = 65
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_kitakami_mochi_dance(self):
        """10-second involuntary mochi dance for pets hit by Pecharunt."""
        self.mochi_dance_timer = getattr(self, 'mochi_dance_timer', 0) - 1
        self.mochi_dance_phase = getattr(self, 'mochi_dance_phase', 0.0) + 0.32
        base_y = getattr(self, 'mochi_dance_base_y', float(self.y))
        self._k_spawn_mochi_dance_particles()

        hop = abs(math.sin(self.mochi_dance_phase)) * 22.0
        self.y = max(float(self.v_y + 20), base_y - hop)
        if int(self.mochi_dance_phase * 2) % 6 == 0:
            self.is_facing_right = not self.is_facing_right

        if self.mochi_dance_timer <= 0:
            self._k_clear_mochi_dance_particles()
            for attr in ['mochi_dance_timer', 'mochi_dance_phase', 'mochi_dance_base_y']:
                if hasattr(self, attr):
                    delattr(self, attr)
            if getattr(self, 'is_flying', False):
                self.floor_y = self.y
                self.current_state = 'ascending'
            else:
                self.current_state = 'falling'
            self.schedule_loop(50, self.physics_loop)
            return

        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_kitakami_charmed(self):
        self.kitakami_charm_timer -= 1
        source = self.kitakami_charm_source
        if source and source.current_state not in ['exiting', 'dragged']:
            dx = source.x + source.size_w / 2 - (self.x + self.size_w / 2)
            if abs(dx) > 16.0:
                self.is_facing_right = dx > 0
                speed = max(0.6, min(1.25, self.speed * 0.25))
                self.x += min(abs(dx) - 16.0, speed) * (1.0 if dx > 0 else -1.0)
                self.x = max(float(self.v_x), min(float(self.v_x + self.v_width - self.size_w), self.x))

        if self.kitakami_charm_timer <= 0:
            for attr in ['kitakami_charm_source', 'kitakami_charm_timer']:
                if hasattr(self, attr):
                    delattr(self, attr)
            if getattr(self, 'is_flying', False):
                self.floor_y = self.y
                self.current_state = 'ascending'
            else:
                self.current_state = 'falling'
            self.schedule_loop(50, self.physics_loop)
            return

        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_kitakami_root_grabbed(self):
        self.kitakami_root_timer -= 1
        progress = (18 - max(0, self.kitakami_root_timer)) / 18.0
        self.y = self.kitakami_root_start_y + (
            self.kitakami_root_target_y - self.kitakami_root_start_y
        ) * progress
        self.canvas.move('kitakami_rooted', 0, -2)
        if self.kitakami_root_timer <= 0:
            self.y = self.kitakami_root_target_y
            del self.kitakami_root_timer
            self.current_state = 'kitakami_root_pinned'
        self.v_x_velocity = 0.0
        self.v_y_velocity = 0.0
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_kitakami_root_pinned(self):
        self.y = self.kitakami_root_target_y
        self.v_x_velocity = 0.0
        self.v_y_velocity = 0.0
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_wave_riding(self):
        source = getattr(self, 'ogerpon_wave_source', None)
        wave = getattr(self, 'ogerpon_wave_particle', None)
        entry = wave.get('targets', {}).get(id(self)) if wave else None
        if source and wave and entry and wave['life'] > 0:
            source._k_position_ogerpon_wave_target(self, wave, entry)
        else:
            self._k_release_ogerpon_wave_target()
            self.update_position()
        self.schedule_loop(30, self.physics_loop)

    # --- OGERPON FSM ---
    def _ogerpon_mask_element(self):
        name = self.pet_name.lower().replace("_", "").replace("-", "")
        if name in ("ogerpon1", "ogerpon5"):
            return "water", ["#00FFFF", "#38BDF8", "#FFFFFF"], "#00FFFF"
        if name in ("ogerpon2", "ogerpon6"):
            return "fire", ["#FF4500", "#FFA500", "#FEF08A"], "#FF4500"
        if name in ("ogerpon3", "ogerpon7"):
            return "rock", ["#D97706", "#92400E", "#FDE047"], "#D97706"
        return "grass", ["#22C55E", "#86EFAC", "#FFFFFF"], "#22C55E"

    def _fsm_kitakami_ogerpon_charge(self):
        self.kitakami_timer -= 1
        elem, colors, _ = self._ogerpon_mask_element()
        charge_colors = ["#6B7280", "#9CA3AF", "#D1D5DB"] if elem == "rock" else colors
        self._k_spawn_absorb(charge_colors)
        self._process_kitakami_particles()
        if self.kitakami_timer <= 0:
            target = self._k_get_ogerpon_target()
            self.kitakami_ogerpon_target = target
            if target:
                dx = (target.x + target.size_w / 2) - (self.x + self.size_w / 2)
                self.kitakami_vx = max(-36.0, min(36.0, dx / 18.0))
                self.is_facing_right = (dx >= 0)
            else:
                self.kitakami_vx = (1.0 if self.is_facing_right else -1.0) * 12.0

            self.kitakami_vy = -36.0
            self.current_state = 'kitakami_ogerpon_leap'
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_kitakami_ogerpon_leap(self):
        self._process_kitakami_particles()
        self.kitakami_vy += 1.8
        targets = self._k_get_valid_targets()
        target = getattr(self, 'kitakami_ogerpon_target', None)
        if target not in targets:
            target = self._k_get_ogerpon_target()
            self.kitakami_ogerpon_target = target
        if target:
            dx = target.x + target.size_w / 2 - (self.x + self.size_w / 2)
            self.kitakami_vx = max(-36.0, min(36.0, dx * 0.22))
            self.is_facing_right = dx >= 0
        self.x = max(float(self.v_x), min(float(self.v_x + self.v_width - self.size_w), self.x + self.kitakami_vx))
        self.y += self.kitakami_vy

        if self.y >= self.default_floor_y and self.kitakami_vy > 0:
            self.y = float(self.default_floor_y)
            if target:
                self.x = max(
                    float(self.v_x),
                    min(
                        float(self.v_x + self.v_width - self.size_w),
                        target.x + target.size_w / 2 - self.size_w / 2,
                    ),
                )
            elem, colors, ring_color = self._ogerpon_mask_element()
            abs_cx, abs_cy = self.x + self.size_w / 2, self.y + self.size_h / 2

            # Put on the mask if unmasked!
            raw_name = self.pet_name.lower().replace("_", "").replace("-", "")
            if raw_name in self._OGERPON_MASK_UPGRADE and hasattr(self, 'swap_form_generic'):
                masked_form, mask_colors = self._OGERPON_MASK_UPGRADE[raw_name]
                self.swap_form_generic(masked_form, mask_colors)
                self.current_state = 'kitakami_ogerpon_leap'

            self._k_spawn_ring(abs_cx, abs_cy, ring_color, 210.0)
            self._k_spawn_burst(abs_cx, abs_cy, colors, 24)

            wave = None
            if elem == "rock":
                self._k_spawn_ogerpon_rock_pillars(abs_cx, 1 if self.is_facing_right else -1)
            elif elem == "water":
                wave = self._k_spawn_ogerpon_wave(
                    abs_cx, 1 if self.is_facing_right else -1,
                )
            elif elem == "fire":
                self._k_spawn_ogerpon_fire_sparks(abs_cx, abs_cy)

            for pet in self._k_get_valid_targets():
                tx, ty = pet.x + pet.size_w / 2, pet.y + pet.size_h / 2
                if pet != target and math.hypot(tx - abs_cx, ty - abs_cy) > 250.0:
                    continue
                push_dir = 1.0 if tx >= abs_cx else -1.0
                if elem == "grass":
                    self._k_root_target(pet)
                elif elem == "water":
                    if wave:
                        self._k_attach_ogerpon_wave_target(pet, wave)
                    else:
                        self._k_launch_target(pet, push_dir * 30.0, -12.0)
                elif elem == "fire":
                    self._k_launch_target(pet, push_dir * 18.0, -26.0)
                    self.kitakami_hit_ids.add(id(pet))
                    self._k_burn_target(pet)
                elif elem == "rock":
                    self._k_launch_target(pet, push_dir * 5.0, -60.0)

            self.current_state = 'kitakami_wait_clear'
            self.kitakami_timer = math.ceil(self.v_width / 15.0) + 10 if elem == "water" else 50

        self.update_position()
        self.schedule_loop(20, self.physics_loop)

    def _fsm_kitakami_wait_clear(self):
        self.kitakami_timer -= 1
        self._process_kitakami_particles()
        if not self.kitakami_particles or self.kitakami_timer <= 0:
            self.cancel_kitakami_arts()
            return
        self.update_position()
        self.schedule_loop(30, self.physics_loop)
