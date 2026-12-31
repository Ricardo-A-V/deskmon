import math
import random
import tkinter as tk


class KeldeoMechanics:
    """Hydro-Jet bounce + Resolute form transform + Secret Sword (Sable Místico)
    with optional Swords of Justice synergy for Keldeo / Keldeo-Resolute.
    """

    _TRIO_NAMES = {
        "cobalion", "virizion", "terrakion",
        "ironcrown", "ironleaves", "ironboulder",
    }

    @staticmethod
    def _k_snap(val, p_size=4):
        return round(val / p_size) * p_size

    def cancel_keldeo_arts(self):
        """Immediately destroys the VFX overlay and resets all Keldeo state."""
        if hasattr(self, 'keldeo_vfx_win') and self.keldeo_vfx_win and self.keldeo_vfx_win.winfo_exists():
            self.keldeo_vfx_win.destroy()
            self.keldeo_vfx_win = None

        for attr in [
            'keldeo_vfx_canvas', 'keldeo_particles', 'keldeo_timer',
            'keldeo_bounces', 'keldeo_vx', 'keldeo_vy',
            'keldeo_trio_boost', 'keldeo_trio_allies',
            'keldeo_aim_angle', 'keldeo_hit_ids',
        ]:
            if hasattr(self, attr):
                delattr(self, attr)

        self.canvas.coords(self.canvas_image_id, self.size_w // 2, self.size_h // 2)

        if self.current_state not in ['dragged', 'exiting']:
            self.v_x_velocity = 0.0
            self.v_y_velocity = 0.0
            self.anchored_hwnd = None
            self.current_state = 'falling'
            self.schedule_loop(50, self.physics_loop)

    def trigger_keldeo_arts(self):
        """Starts Phase 1: Hydro-Jet bouncing across the desktop."""
        name = self.pet_name.lower().replace("_", "").replace("-", "")
        if name not in ["keldeo", "keldeo1"]:
            return

        self.anchored_hwnd = None
        self.v_x_velocity = 0.0
        self.v_y_velocity = 0.0
        self.keldeo_particles = []
        self.keldeo_hit_ids = set()
        self.keldeo_bounces = 0
        self.keldeo_timer = 135

        speed_x = random.choice([-1, 1]) * random.uniform(22.0, 28.0)
        speed_y = -random.uniform(30.0, 38.0)
        self.keldeo_vx = speed_x
        self.keldeo_vy = speed_y
        self.is_facing_right = (speed_x > 0)

        self._detect_trio_synergy()
        self._setup_keldeo_vfx_layer()
        self.current_state = 'keldeo_hydro_bounce'
        self.schedule_loop(16, self.physics_loop)

    def _detect_trio_synergy(self):
        """Option C: Checks if Cobalion, Virizion, or Terrakion (or Paradox forms) are on screen."""
        allies = []
        if getattr(self, 'get_all_pets', None):
            excluded = {'exiting', 'dragged', 'despawning_wild', 'spawning_wild', 'falling_pokeball', 'falling_egg'}
            for p in self.get_all_pets():
                if p == self or getattr(p, 'is_egg', False) or getattr(p, 'is_overflow', False):
                    continue
                if p.current_state in excluded:
                    continue
                if not hasattr(p, 'window') or not p.window.winfo_exists():
                    continue
                if not (self.v_x - p.size_w <= p.x <= self.v_x + self.v_width):
                    continue
                pname = p.pet_name.lower().replace("_", "").replace("-", "")
                if pname in self._TRIO_NAMES:
                    allies.append(p)
        self.keldeo_trio_allies = allies
        self.keldeo_trio_boost = len(allies) > 0

    def _setup_keldeo_vfx_layer(self):
        if hasattr(self, 'keldeo_vfx_win') and self.keldeo_vfx_win and self.keldeo_vfx_win.winfo_exists():
            self.keldeo_vfx_canvas.delete("all")
            return

        self.keldeo_vfx_win = tk.Toplevel(self.window.master)
        self.keldeo_vfx_win.title("VFX_Keldeo")
        self.keldeo_vfx_win.overrideredirect(True)
        self.keldeo_vfx_win.attributes('-topmost', True)

        trans_color = '#010101'
        self.keldeo_vfx_win.config(bg=trans_color)
        try:
            self.keldeo_vfx_win.wm_attributes('-transparentcolor', trans_color)
        except Exception:
            pass

        self.keldeo_vfx_win.geometry(f"{self.v_width}x{self.v_height}+{self.v_x}+{self.v_y}")

        try:
            import ctypes
            hwnd = ctypes.windll.user32.GetParent(self.keldeo_vfx_win.winfo_id())
            style = ctypes.windll.user32.GetWindowLongW(hwnd, -20)
            ctypes.windll.user32.SetWindowLongW(hwnd, -20, style | 0x00080000 | 0x00000020)
        except Exception:
            pass

        self.keldeo_vfx_canvas = tk.Canvas(
            self.keldeo_vfx_win,
            width=self.v_width,
            height=self.v_height,
            bg=trans_color,
            highlightthickness=0,
        )
        self.keldeo_vfx_canvas.pack()

    def _spawn_hydro_trail(self):
        if not hasattr(self, 'keldeo_vfx_canvas'):
            return
        cx = self._k_snap(self.x - self.v_x + self.size_w / 2, 4)
        cy = self._k_snap(self.y - self.v_y + self.size_h * 0.75, 4)
        for _ in range(2):
            c = random.choice(["#00FFFF", "#38BDF8", "#E0F2FE", "#FFFFFF"])
            s = random.choice([4, 6, 8])
            px = self._k_snap(cx + random.uniform(-10, 10), 4)
            py = self._k_snap(cy + random.uniform(-8, 8), 4)
            pid = self.keldeo_vfx_canvas.create_rectangle(px - s, py - s, px + s, py + s, fill=c, outline="")
            self.keldeo_particles.append({
                'id': pid, 'x': float(px), 'y': float(py),
                'vx': -self.keldeo_vx * 0.15 + random.uniform(-2, 2),
                'vy': random.uniform(1.0, 4.0),
                'life': 14, 'size': float(s), 'type': 'bubble',
            })

    def _spawn_hydro_splash(self, abs_x, abs_y):
        if not hasattr(self, 'keldeo_vfx_canvas'):
            return
        cx = self._k_snap(abs_x - self.v_x, 4)
        cy = self._k_snap(abs_y - self.v_y, 4)
        for _ in range(10):
            ang = random.uniform(0, 2 * math.pi)
            spd = random.uniform(4.0, 12.0)
            c = random.choice(["#00FFFF", "#38BDF8", "#FFFFFF"])
            s = random.choice([4, 6])
            pid = self.keldeo_vfx_canvas.create_rectangle(cx - s, cy - s, cx + s, cy + s, fill=c, outline="")
            self.keldeo_particles.append({
                'id': pid, 'x': float(cx), 'y': float(cy),
                'vx': math.cos(ang) * spd, 'vy': math.sin(ang) * spd,
                'life': 16, 'size': float(s), 'type': 'droplet',
            })

    def _enter_keldeo_phase2(self):
        """Transforms Keldeo into Resolute form (keldeo_1) and charges Secret Sword."""
        self.keldeo_vx = 0.0
        self.keldeo_vy = 0.0

        name = self.pet_name.lower().replace("_", "").replace("-", "")
        if name == "keldeo" and hasattr(self, 'swap_form_generic'):
            self.swap_form_generic(
                "keldeo_1",
                ["#38BDF8", "#E0F2FE", "#FFFFFF"],
                preserve_state=True,
            )

        self._detect_trio_synergy()
        self.keldeo_aim_angle = self._compute_sable_angle()
        self.is_facing_right = (math.cos(self.keldeo_aim_angle) >= 0)
        self.keldeo_timer = 32
        self.current_state = 'keldeo_sable_charge'

    def _compute_sable_angle(self):
        cx = self.x + self.size_w / 2
        cy = self.y + self.size_h / 2
        nearest = None
        best_dist = float('inf')

        if getattr(self, 'get_all_pets', None):
            for p in self.get_all_pets():
                if p == self or getattr(p, 'is_egg', False) or p.current_state in ['exiting', 'dragged']:
                    continue
                pname = p.pet_name.lower().replace("_", "").replace("-", "")
                if pname in self._TRIO_NAMES:
                    continue
                d = math.hypot((p.x + p.size_w / 2) - cx, (p.y + p.size_h / 2) - cy)
                if d < best_dist:
                    best_dist = d
                    nearest = p

        if nearest:
            return math.atan2((nearest.y + nearest.size_h / 2) - cy, (nearest.x + nearest.size_w / 2) - cx)
        return 0.0 if self.is_facing_right else math.pi

    def _spawn_sable_charge_vfx(self):
        if not hasattr(self, 'keldeo_vfx_canvas'):
            return
        cx = self._k_snap(self.x - self.v_x + self.size_w / 2, 4)
        cy = self._k_snap(self.y - self.v_y + self.size_h * 0.25, 4)
        boost = getattr(self, 'keldeo_trio_boost', False)
        palette = ["#FACC15", "#00FFFF", "#FFFFFF", "#38BDF8"] if boost else ["#00FFFF", "#38BDF8", "#FFFFFF"]

        for _ in range(3 if boost else 2):
            ang = random.uniform(0, 2 * math.pi)
            dist = random.uniform(50, 110)
            px = self._k_snap(cx + math.cos(ang) * dist, 4)
            py = self._k_snap(cy + math.sin(ang) * dist, 4)
            spd = random.uniform(7.0, 13.0)
            c = random.choice(palette)
            s = random.choice([4, 6])
            pid = self.keldeo_vfx_canvas.create_rectangle(px - s, py - s, px + s, py + s, fill=c, outline="")
            self.keldeo_particles.append({
                'id': pid, 'x': float(px), 'y': float(py),
                'vx': -math.cos(ang) * spd, 'vy': -math.sin(ang) * spd,
                'life': 10, 'size': float(s), 'type': 'absorb',
            })

        # Option C: Draw pixel energy particles from Swords of Justice allies toward Keldeo
        if boost and self.keldeo_timer % 4 == 0:
            for ally in getattr(self, 'keldeo_trio_allies', []):
                if ally.current_state in ['exiting', 'dragged']:
                    continue
                ax = self._k_snap(ally.x - self.v_x + ally.size_w / 2, 4)
                ay = self._k_snap(ally.y - self.v_y + ally.size_h / 2, 4)
                dx = cx - ax
                dy = cy - ay
                dist = max(1.0, math.hypot(dx, dy))
                spd = 18.0
                pid = self.keldeo_vfx_canvas.create_rectangle(ax - 5, ay - 5, ax + 5, ay + 5, fill="#FACC15", outline="")
                self.keldeo_particles.append({
                    'id': pid, 'x': float(ax), 'y': float(ay),
                    'vx': (dx / dist) * spd, 'vy': (dy / dist) * spd,
                    'life': max(4, int(dist / spd)), 'size': 5.0, 'type': 'absorb',
                })

    def _fire_secret_sword(self):
        """Launches a pixelated Secret Sword crescent wave across the desktop."""
        if not hasattr(self, 'keldeo_vfx_canvas'):
            return
        cx = self.x - self.v_x + self.size_w / 2
        cy = self.y - self.v_y + self.size_h / 2
        ang = self.keldeo_aim_angle
        boost = getattr(self, 'keldeo_trio_boost', False)
        spd = 36.0 if boost else 28.0
        half_len = 84.0 if boost else 56.0
        edge_color = "#FACC15" if boost else "#38BDF8"
        core_color = "#FFFFFF" if boost else "#E0F2FE"

        blocks = self._build_sable_blocks(cx, cy, ang, half_len, edge_color, core_color)
        self.keldeo_hit_ids = set()
        self.keldeo_particles.append({
            'id': blocks[0][0], 'blocks': blocks,
            'x': float(cx), 'y': float(cy),
            'vx': math.cos(ang) * spd, 'vy': math.sin(ang) * spd,
            'ang': ang, 'half_len': half_len,
            'boost': boost, 'life': 48, 'type': 'sable_wave',
        })

    def _build_sable_blocks(self, cx, cy, ang, half_len, edge_color, core_color):
        """Constructs a stepped pixel-art crescent blade made of discrete squares."""
        perp = ang + math.pi / 2.0
        ca, sa = math.cos(ang), math.sin(ang)
        cp, sp = math.cos(perp), math.sin(perp)
        blocks = []

        for offset in range(-int(half_len), int(half_len) + 1, 10):
            norm = offset / half_len
            bow = (1.0 - norm * norm) * 26.0
            bx = self._k_snap(cx + cp * offset + ca * bow, 4)
            by = self._k_snap(cy + sp * offset + sa * bow, 4)
            bid = self.keldeo_vfx_canvas.create_rectangle(bx - 7, by - 7, bx + 7, by + 7, fill=edge_color, outline="")
            blocks.append((bid, offset, bow, 7))

            cid = self.keldeo_vfx_canvas.create_rectangle(bx - 3, by - 3, bx + 3, by + 3, fill=core_color, outline="")
            blocks.append((cid, offset, bow, 3))

        return blocks

    def _interrupt_and_launch_pet(self, target, vx, vy):
        if target.current_state.startswith('dark_') and hasattr(target, 'cancel_dark_arts'):
            target.cancel_dark_arts()
        if target.current_state.startswith('mewtwo_') and hasattr(target, 'cancel_mewtwo_arts'):
            target.cancel_mewtwo_arts()
        if target.current_state in ['digging_in', 'digging', 'digging_out']:
            target.canvas.itemconfig(target.canvas_image_id, state='normal')
            target.canvas.coords(target.canvas_image_id, target.size_w // 2, target.size_h // 2)
        if hasattr(target, 'interrupt_current_state'):
            target.interrupt_current_state()

        target.current_state = 'thrown'
        target.anchored_hwnd = None
        target.climbing_surface = 'floor'
        target.v_x_velocity = vx
        target.v_y_velocity = vy

    def _spawn_sable_impact(self, abs_x, abs_y, boost=False):
        """Spawns a punchy pixel-art impact flash, shockwave ring, and sparks when Secret Sword hits."""
        if not hasattr(self, 'keldeo_vfx_canvas'):
            return
        cx = self._k_snap(abs_x - self.v_x, 4)
        cy = self._k_snap(abs_y - self.v_y, 4)
        palette = ["#FACC15", "#FFFFFF", "#00FFFF", "#38BDF8"] if boost else ["#00FFFF", "#FFFFFF", "#38BDF8", "#E0F2FE"]

        # Bright center pixel flash
        flash_s = 18 if boost else 14
        fid = self.keldeo_vfx_canvas.create_rectangle(
            cx - flash_s, cy - flash_s, cx + flash_s, cy + flash_s,
            fill="#FFFFFF", outline="",
        )
        self.keldeo_particles.append({
            'id': fid, 'x': float(cx), 'y': float(cy),
            'vx': 0.0, 'vy': 0.0,
            'life': 7, 'size': float(flash_s), 'type': 'bubble',
        })

        # Expanding 12-block pixel shockwave ring
        ring_blocks = []
        ring_color = "#FACC15" if boost else "#00FFFF"
        for k in range(12):
            ang = (2 * math.pi * k) / 12.0
            bx = self._k_snap(cx + math.cos(ang) * 14, 4)
            by = self._k_snap(cy + math.sin(ang) * 14, 4)
            bid = self.keldeo_vfx_canvas.create_rectangle(
                bx - 5, by - 5, bx + 5, by + 5, fill=ring_color, outline="",
            )
            ring_blocks.append((bid, ang))
        self.keldeo_particles.append({
            'id': ring_blocks[0][0], 'blocks': ring_blocks,
            'x': float(cx), 'y': float(cy),
            'r': 14.0, 'max_r': 95.0 if boost else 75.0,
            'life': 12, 'type': 'px_ring',
        })

        # High-velocity pixel impact sparks & water droplets
        for _ in range(20 if boost else 15):
            ang = random.uniform(0, 2 * math.pi)
            spd = random.uniform(8.0, 20.0)
            c = random.choice(palette)
            s = random.choice([4, 6])
            pid = self.keldeo_vfx_canvas.create_rectangle(cx - s, cy - s, cx + s, cy + s, fill=c, outline="")
            self.keldeo_particles.append({
                'id': pid, 'x': float(cx), 'y': float(cy),
                'vx': math.cos(ang) * spd, 'vy': math.sin(ang) * spd - 4.0,
                'life': random.randint(14, 22), 'size': float(s), 'type': 'droplet',
            })

    def _process_keldeo_particles(self):
        if not hasattr(self, 'keldeo_vfx_canvas') or not self.keldeo_vfx_canvas:
            return
        alive = []
        for p in getattr(self, 'keldeo_particles', []):
            p['life'] -= 1
            ptype = p['type']

            if ptype in ('bubble', 'absorb'):
                p['x'] += p['vx']
                p['y'] += p['vy']
                s = max(2.0, p['size'] * (0.94 if ptype == 'bubble' else 1.0))
                p['size'] = s
                qx, qy = self._k_snap(p['x'], 4), self._k_snap(p['y'], 4)
                self.keldeo_vfx_canvas.coords(p['id'], qx - s, qy - s, qx + s, qy + s)

            elif ptype == 'droplet':
                p['vy'] += 1.4
                p['x'] += p['vx']
                p['y'] += p['vy']
                s = p['size']
                qx, qy = self._k_snap(p['x'], 4), self._k_snap(p['y'], 4)
                self.keldeo_vfx_canvas.coords(p['id'], qx - s, qy - s, qx + s, qy + s)

            elif ptype == 'px_ring':
                p['r'] += (p['max_r'] - p['r']) * 0.35
                r = p['r']
                for bid, ang in p['blocks']:
                    bx = self._k_snap(p['x'] + math.cos(ang) * r, 4)
                    by = self._k_snap(p['y'] + math.sin(ang) * r, 4)
                    self.keldeo_vfx_canvas.coords(bid, bx - 4, by - 4, bx + 4, by + 4)
                if p['life'] <= 0:
                    for bid, _ in p['blocks'][1:]:
                        self.keldeo_vfx_canvas.delete(bid)

            elif ptype == 'sable_wave':
                p['x'] += p['vx']
                p['y'] += p['vy']
                ang = p['ang']
                perp = ang + math.pi / 2.0
                ca, sa = math.cos(ang), math.sin(ang)
                cp, sp = math.cos(perp), math.sin(perp)

                for bid, offset, bow, s in p['blocks']:
                    bx = self._k_snap(p['x'] + cp * offset + ca * bow, 4)
                    by = self._k_snap(p['y'] + sp * offset + sa * bow, 4)
                    self.keldeo_vfx_canvas.coords(bid, bx - s, by - s, bx + s, by + s)

                # Hitbox check along the wave
                abs_wx = p['x'] + self.v_x
                abs_wy = p['y'] + self.v_y
                hit_rad = p['half_len'] + 38.0
                if getattr(self, 'get_all_pets', None):
                    for target in self.get_all_pets():
                        if target == self or getattr(target, 'is_egg', False) or target.current_state in ['exiting', 'dragged']:
                            continue
                        if id(target) in self.keldeo_hit_ids:
                            continue
                        tx = target.x + target.size_w / 2
                        ty = target.y + target.size_h / 2
                        if math.hypot(tx - abs_wx, ty - abs_wy) <= hit_rad:
                            self.keldeo_hit_ids.add(id(target))
                            mult = 1.45 if p['boost'] else 1.0
                            push_x = (1.0 if p['vx'] >= 0 else -1.0) * 38.0 * mult
                            self._interrupt_and_launch_pet(target, push_x, -26.0 * mult)
                            self._spawn_sable_impact(tx, ty, p['boost'])

                out_of_bounds = (
                    p['x'] < -100 or p['x'] > self.v_width + 100
                    or p['y'] < -100 or p['y'] > self.v_height + 100
                )
                if out_of_bounds:
                    p['life'] = 0

                if p['life'] <= 0:
                    for bid, _, _, _ in p['blocks'][1:]:
                        self.keldeo_vfx_canvas.delete(bid)

            if p['life'] > 0:
                alive.append(p)
            else:
                self.keldeo_vfx_canvas.delete(p['id'])

        self.keldeo_particles = alive

    def _fsm_keldeo_hydro_bounce(self):
        self.keldeo_timer -= 1
        self._process_keldeo_particles()
        self._spawn_hydro_trail()

        self.keldeo_vy += 0.50
        self.x += self.keldeo_vx
        self.y += self.keldeo_vy

        bounced = False
        if self.x <= self.v_x:
            self.x = float(self.v_x)
            self.keldeo_vx = abs(self.keldeo_vx)
            self.is_facing_right = True
            bounced = True
        elif self.x >= self.v_x + self.v_width - self.size_w:
            self.x = float(self.v_x + self.v_width - self.size_w)
            self.keldeo_vx = -abs(self.keldeo_vx)
            self.is_facing_right = False
            bounced = True

        if self.y <= self.v_y + 40:
            self.y = float(self.v_y + 40)
            self.keldeo_vy = abs(self.keldeo_vy)
            bounced = True
        elif self.y >= self.default_floor_y:
            self.y = float(self.default_floor_y)
            self.keldeo_vy = -random.uniform(30.0, 40.0)
            bounced = True

        if bounced:
            self.keldeo_bounces += 1
            self._spawn_hydro_splash(self.x + self.size_w / 2, self.y + self.size_h / 2)

        # Light splash push on pets grazed during hydro-jet bounce
        if getattr(self, 'get_all_pets', None):
            cx = self.x + self.size_w / 2
            cy = self.y + self.size_h / 2
            for target in self.get_all_pets():
                if target == self or getattr(target, 'is_egg', False) or target.current_state in ['exiting', 'dragged']:
                    continue
                if id(target) in self.keldeo_hit_ids:
                    continue
                tx = target.x + target.size_w / 2
                ty = target.y + target.size_h / 2
                if math.hypot(tx - cx, ty - cy) <= 75:
                    self.keldeo_hit_ids.add(id(target))
                    self._interrupt_and_launch_pet(target, self.keldeo_vx * 0.45, -14.0)

        if self.keldeo_bounces >= 6 or self.keldeo_timer <= 0:
            self._enter_keldeo_phase2()
            self.update_position()
            self.schedule_loop(30, self.physics_loop)
            return

        self.update_position()
        self.schedule_loop(16, self.physics_loop)

    def _fsm_keldeo_sable_charge(self):
        self.keldeo_timer -= 1
        self._spawn_sable_charge_vfx()
        self._process_keldeo_particles()

        if self.keldeo_timer <= 0:
            self._fire_secret_sword()
            self.current_state = 'keldeo_wait_clear'
            self.keldeo_timer = 55

        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_keldeo_wait_clear(self):
        timer = getattr(self, 'keldeo_timer', None)
        if timer is None:
            self.cancel_keldeo_arts()
            return

        self.keldeo_timer = timer - 1
        self._process_keldeo_particles()

        if not getattr(self, 'keldeo_particles', []) or self.keldeo_timer <= 0:
            self.cancel_keldeo_arts()
            return

        self.update_position()
        self.schedule_loop(30, self.physics_loop)
