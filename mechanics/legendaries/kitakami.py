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
        if hasattr(self, 'kitakami_vfx_win') and self.kitakami_vfx_win and self.kitakami_vfx_win.winfo_exists():
            self.kitakami_vfx_win.destroy()
            self.kitakami_vfx_win = None

        for attr in [
            'kitakami_vfx_canvas', 'kitakami_particles', 'kitakami_timer',
            'kitakami_mode', 'kitakami_vx', 'kitakami_vy',
            'kitakami_hit_ids', 'kitakami_target_x',
            'mochi_dance_timer', 'mochi_dance_phase', 'mochi_dance_base_y',
        ]:
            if hasattr(self, attr):
                delattr(self, attr)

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
                        self._k_spawn_burst(abs_tx, abs_ty, ["#A855F7", "#E879F9", "#581C87"], 14)
                        self._k_poison_target(t)
                p['x'] += p['vx']
                p['y'] += p['vy']
                qx, qy = self._k_snap(p['x'], 4), self._k_snap(p['y'], 4)
                self.kitakami_vfx_canvas.coords(p['id'], qx - 8, qy - 8, qx + 8, qy + 8)

            elif ptype == 'feather':
                p['phase'] += 0.25
                p['x'] += p['vx'] + math.sin(p['phase']) * 2.2
                p['y'] += p['vy']
                abs_fx, abs_fy = p['x'] + self.v_x, p['y'] + self.v_y
                if getattr(self, 'get_all_pets', None):
                    cx = self.x + self.size_w / 2
                    for t in self.get_all_pets():
                        if t == self or getattr(t, 'is_egg', False) or t.current_state in ['exiting', 'dragged']:
                            continue
                        if id(t) in self.kitakami_hit_ids:
                            continue
                        tx, ty = t.x + t.size_w / 2, t.y + t.size_h / 2
                        if math.hypot(tx - abs_fx, ty - abs_fy) <= 45.0:
                            self.kitakami_hit_ids.add(id(t))
                            p['life'] = 0
                            pull_dir = 1.0 if cx > tx else -1.0
                            self._k_launch_target(t, pull_dir * 16.0, -10.0)
                            self._k_spawn_burst(tx, ty, ["#F472B6", "#C084FC", "#FFFFFF"], 10)
                            break
                qx, qy = self._k_snap(p['x'], 4), self._k_snap(p['y'], 4)
                self.kitakami_vfx_canvas.coords(p['id'], qx - 5, qy - 5, qx + 5, qy + 5)

            elif ptype == 'mochi':
                t = p.get('target')
                if t and t.current_state not in ['exiting', 'dragged']:
                    tx = t.x - self.v_x + t.size_w / 2
                    ty = t.y - self.v_y + t.size_h / 2
                    ang = math.atan2(ty - p['y'], tx - p['x'])
                    p['vx'] = p['vx'] * 0.80 + math.cos(ang) * 4.8
                    p['vy'] = p['vy'] * 0.80 + math.sin(ang) * 4.8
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
                p['x'] += p['vx']
                p['y'] += p['vy']
                qx, qy = self._k_snap(p['x'], 4), self._k_snap(p['y'], 4)
                self.kitakami_vfx_canvas.coords(p['id'], qx - 8, qy - 8, qx + 8, qy + 8)

            elif ptype == 'pillar':
                if p['life'] > 10:
                    p['h'] = min(p['max_h'], p['h'] + (p['max_h'] - p['h']) * 0.45)
                else:
                    p['h'] = max(4.0, p['h'] * 0.8)
                h = self._k_snap(p['h'], 4)
                fy, w = p['fy'], p['w']
                self.kitakami_vfx_canvas.coords(p['id'], p['x'] - w, fy - h, p['x'] + w, fy)

            if p['life'] > 0:
                alive.append(p)
            else:
                self.kitakami_vfx_canvas.delete(p['id'])

        self.kitakami_particles = alive

    # --- OKIDOGI FSM ---
    def _fsm_kitakami_okidogi_charge(self):
        self.kitakami_timer -= 1
        self._k_spawn_absorb(["#9333EA", "#22C55E", "#581C87"])
        self._process_kitakami_particles()
        if self.kitakami_timer <= 0:
            self.kitakami_vy = -24.0
            self.kitakami_vx = (1.0 if self.is_facing_right else -1.0) * 10.0
            self.current_state = 'kitakami_okidogi_leap'
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_kitakami_okidogi_leap(self):
        self._process_kitakami_particles()
        self.kitakami_vy += 1.8
        self.x = max(float(self.v_x), min(float(self.v_x + self.v_width - self.size_w), self.x + self.kitakami_vx))
        self.y += self.kitakami_vy

        if self.y >= self.default_floor_y and self.kitakami_vy > 0:
            self.y = float(self.default_floor_y)
            abs_cx, abs_cy = self.x + self.size_w / 2, self.y + self.size_h / 2
            self._k_spawn_ring(abs_cx, abs_cy, "#9333EA", 240.0)
            self._k_spawn_burst(abs_cx, abs_cy, ["#9333EA", "#22C55E", "#FFFFFF"], 22)
            if getattr(self, 'get_all_pets', None):
                for t in self.get_all_pets():
                    if t == self or getattr(t, 'is_egg', False) or t.current_state in ['exiting', 'dragged']:
                        continue
                    tx, ty = t.x + t.size_w / 2, t.y + t.size_h / 2
                    if math.hypot(tx - abs_cx, ty - abs_cy) <= 240.0:
                        push_dir = 1.0 if tx >= abs_cx else -1.0
                        self._k_launch_target(t, push_dir * 16.0, -32.0)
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
                    pid = self.kitakami_vfx_canvas.create_rectangle(cx - 8, cy - 8, cx + 8, cy + 8, fill="#A855F7", outline="#E879F9")
                    self.kitakami_particles.append({
                        'id': pid, 'x': float(cx), 'y': float(cy),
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
                        'vx': math.cos(ang) * spd, 'vy': random.uniform(1.5, 4.0),
                        'phase': random.uniform(0, 2 * math.pi),
                        'life': 70, 'type': 'feather',
                    })
            self.current_state = 'kitakami_wait_clear'
            self.kitakami_timer = 75
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    # --- PECHARUNT FSM ---
    def _fsm_kitakami_pecharunt_charge(self):
        self.kitakami_timer -= 1
        self._k_spawn_absorb(["#7E22CE", "#E879F9", "#FACC15"])
        self._process_kitakami_particles()
        if self.kitakami_timer <= 0:
            self.current_state = 'kitakami_pecharunt_throw'
            self.kitakami_timer = 0
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_kitakami_pecharunt_throw(self):
        self._process_kitakami_particles()
        if hasattr(self, 'kitakami_vfx_canvas') and getattr(self, 'get_all_pets', None):
            cx = self._k_snap(self.x - self.v_x + self.size_w / 2, 4)
            cy = self._k_snap(self.y - self.v_y + self.size_h / 2, 4)
            targets = [
                t for t in self.get_all_pets()
                if t != self and not getattr(t, 'is_egg', False) and t.current_state not in ['exiting', 'dragged']
            ]
            for t in targets[:6]:
                tx = t.x - self.v_x + t.size_w / 2
                ty = t.y - self.v_y + t.size_h / 2
                ang = math.atan2(ty - cy, tx - cx)
                pid = self.kitakami_vfx_canvas.create_rectangle(cx - 8, cy - 8, cx + 8, cy + 8, fill="#9333EA", outline="#FDE047")
                self.kitakami_particles.append({
                    'id': pid, 'x': float(cx), 'y': float(cy),
                    'vx': math.cos(ang) * 18.0, 'vy': math.sin(ang) * 18.0,
                    'target': t, 'life': 60, 'type': 'mochi',
                })
        self.current_state = 'kitakami_wait_clear'
        self.kitakami_timer = 65
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_kitakami_mochi_dance(self):
        """10-second involuntary mochi dance for pets hit by Pecharunt."""
        self.mochi_dance_timer = getattr(self, 'mochi_dance_timer', 0) - 1
        self.mochi_dance_phase = getattr(self, 'mochi_dance_phase', 0.0) + 0.45
        base_y = getattr(self, 'mochi_dance_base_y', float(self.y))

        hop = abs(math.sin(self.mochi_dance_phase)) * 22.0
        self.y = max(float(self.v_y + 20), base_y - hop)
        if int(self.mochi_dance_phase * 2) % 6 == 0:
            self.is_facing_right = not self.is_facing_right

        if self.mochi_dance_timer <= 0:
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
        _, colors, _ = self._ogerpon_mask_element()
        self._k_spawn_absorb(colors)
        self._process_kitakami_particles()
        if self.kitakami_timer <= 0:
            # Prioritize jumping toward Loyal Three or Pecharunt if on screen
            target = None
            if getattr(self, 'get_all_pets', None):
                all_pets = [t for t in self.get_all_pets() if t != self and not getattr(t, 'is_egg', False) and t.current_state not in ['exiting', 'dragged']]
                rivals = [t for t in all_pets if t.pet_name.lower().replace("_", "").replace("-", "") in self._KITAKAMI_RIVALS]
                pool = rivals if rivals else all_pets
                if pool:
                    target = min(pool, key=lambda t: abs(t.x - self.x))

            if target:
                dx = (target.x + target.size_w / 2) - (self.x + self.size_w / 2)
                self.kitakami_vx = max(-22.0, min(22.0, dx / 18.0))
                self.is_facing_right = (dx >= 0)
            else:
                self.kitakami_vx = (1.0 if self.is_facing_right else -1.0) * 12.0

            self.kitakami_vy = -22.0
            self.current_state = 'kitakami_ogerpon_leap'
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_kitakami_ogerpon_leap(self):
        self._process_kitakami_particles()
        self.kitakami_vy += 1.8
        self.x = max(float(self.v_x), min(float(self.v_x + self.v_width - self.size_w), self.x + self.kitakami_vx))
        self.y += self.kitakami_vy

        if self.y >= self.default_floor_y and self.kitakami_vy > 0:
            self.y = float(self.default_floor_y)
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

            if elem == "rock" and hasattr(self, 'kitakami_vfx_canvas'):
                cx = self._k_snap(abs_cx - self.v_x, 4)
                fy = self._k_snap((self.default_floor_y + self.size_h) - self.v_y, 4)
                for i in range(-1, 2):
                    px = cx + i * 36
                    pid = self.kitakami_vfx_canvas.create_rectangle(px - 14, fy - 4, px + 14, fy, fill="#D97706", outline="")
                    self.kitakami_particles.append({'id': pid, 'x': px, 'fy': fy, 'w': 14, 'h': 4.0, 'max_h': 96.0, 'life': 30, 'type': 'pillar'})

            if getattr(self, 'get_all_pets', None):
                for t in self.get_all_pets():
                    if t == self or getattr(t, 'is_egg', False) or t.current_state in ['exiting', 'dragged']:
                        continue
                    tx, ty = t.x + t.size_w / 2, t.y + t.size_h / 2
                    if math.hypot(tx - abs_cx, ty - abs_cy) <= 210.0:
                        push_dir = 1.0 if tx >= abs_cx else -1.0
                        if elem == "water":
                            self._k_launch_target(t, push_dir * 34.0, -10.0)
                        elif elem == "fire":
                            self._k_launch_target(t, push_dir * 18.0, -26.0)
                            if hasattr(self, 'apply_burn'):
                                self.apply_burn(t)
                        elif elem == "rock":
                            self._k_launch_target(t, push_dir * 8.0, -36.0)
                        else:
                            self._k_launch_target(t, push_dir * 10.0, -24.0)

            self.current_state = 'kitakami_wait_clear'
            self.kitakami_timer = 50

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
