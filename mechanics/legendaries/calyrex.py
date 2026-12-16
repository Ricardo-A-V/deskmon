import math
import random
import tkinter as tk


class CalyrexMechanics:
    """Exclusive pixel-art mechanics for Glastrier, Spectrier, Calyrex,
    Calyrex Ice Rider (calyrex_1), and Calyrex Shadow Rider (calyrex_2).
    """

    @staticmethod
    def _c_snap(val, p_size=4):
        return round(val / p_size) * p_size

    def cancel_calyrex_arts(self):
        """Immediately destroys the VFX overlay and restores alpha/state."""
        if hasattr(self, 'calyrex_vfx_win') and self.calyrex_vfx_win and self.calyrex_vfx_win.winfo_exists():
            self.calyrex_vfx_win.destroy()
            self.calyrex_vfx_win = None

        try:
            self.window.attributes('-alpha', 1.0)
        except Exception:
            pass

        for attr in [
            'calyrex_vfx_canvas', 'calyrex_particles', 'calyrex_timer',
            'calyrex_mode', 'calyrex_dash_vx', 'calyrex_dash_steps',
            'calyrex_orbs_left', 'calyrex_hit_ids',
            'calyrex_levitate_timer', 'calyrex_levitate_base_y', 'calyrex_levitate_phase',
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

    def trigger_calyrex_arts(self):
        """Dispatches the exclusive mechanic for glastrier, spectrier, calyrex, calyrex_1, or calyrex_2."""
        name = self.pet_name.lower().replace("_", "").replace("-", "")
        if name not in ["glastrier", "spectrier", "calyrex", "calyrex1", "calyrex2"]:
            return

        self.calyrex_mode = name
        self.calyrex_particles = []
        self.calyrex_hit_ids = set()
        self.anchored_hwnd = None
        self.v_x_velocity = 0.0
        self.v_y_velocity = 0.0

        self._setup_calyrex_vfx_layer()

        if name == "glastrier":
            self.calyrex_timer = 28
            self.current_state = 'calyrex_glastrier_charge'
            self.schedule_loop(30, self.physics_loop)
        elif name == "spectrier":
            self.calyrex_timer = 24
            self.current_state = 'calyrex_spectrier_charge'
            self.schedule_loop(30, self.physics_loop)
        elif name == "calyrex":
            self.calyrex_timer = 45
            self.current_state = 'calyrex_crown_charge'
            self.schedule_loop(30, self.physics_loop)
        elif name == "calyrex1":
            self.calyrex_timer = 26
            self.calyrex_orbs_left = 3
            self.current_state = 'calyrex_ice_charge'
            self.schedule_loop(30, self.physics_loop)
        elif name == "calyrex2":
            self.calyrex_timer = 28
            self.calyrex_orbs_left = 6
            self.current_state = 'calyrex_shadow_charge'
            self.schedule_loop(30, self.physics_loop)

    def _setup_calyrex_vfx_layer(self):
        if hasattr(self, 'calyrex_vfx_win') and self.calyrex_vfx_win and self.calyrex_vfx_win.winfo_exists():
            self.calyrex_vfx_canvas.delete("all")
            return

        self.calyrex_vfx_win = tk.Toplevel(self.window.master)
        self.calyrex_vfx_win.title("VFX_Calyrex")
        self.calyrex_vfx_win.overrideredirect(True)
        self.calyrex_vfx_win.attributes('-topmost', True)

        trans_color = '#010101'
        self.calyrex_vfx_win.config(bg=trans_color)
        try:
            self.calyrex_vfx_win.wm_attributes('-transparentcolor', trans_color)
        except Exception:
            pass

        self.calyrex_vfx_win.geometry(f"{self.v_width}x{self.v_height}+{self.v_x}+{self.v_y}")

        try:
            import ctypes
            hwnd = ctypes.windll.user32.GetParent(self.calyrex_vfx_win.winfo_id())
            style = ctypes.windll.user32.GetWindowLongW(hwnd, -20)
            ctypes.windll.user32.SetWindowLongW(hwnd, -20, style | 0x00080000 | 0x00000020)
        except Exception:
            pass

        self.calyrex_vfx_canvas = tk.Canvas(
            self.calyrex_vfx_win,
            width=self.v_width,
            height=self.v_height,
            bg=trans_color,
            highlightthickness=0,
        )
        self.calyrex_vfx_canvas.pack()

    def _calyrex_freeze_target(self, target):
        """Freezes a target pet using the exact Ice-type frozen state."""
        if getattr(target, 'current_state', 'exiting') in ['exiting', 'dragged', 'digging', 'digging_in', 'digging_out', 'celebi_frozen']:
            return
        if hasattr(target, 'interrupt_current_state'):
            target.interrupt_current_state()
        target.current_state = 'frozen'
        target.frozen_timer = 150
        if hasattr(target, 'frozen_cube_loop'):
            target.frozen_cube_loop()

    def _calyrex_launch_target(self, target, vx, vy):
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

    def _spawn_c_absorb(self, colors):
        if not hasattr(self, 'calyrex_vfx_canvas'):
            return
        cx = self._c_snap(self.x - self.v_x + self.size_w / 2, 4)
        cy = self._c_snap(self.y - self.v_y + self.size_h * 0.35, 4)
        for _ in range(2):
            ang = random.uniform(0, 2 * math.pi)
            dist = random.uniform(55, 115)
            px = self._c_snap(cx + math.cos(ang) * dist, 4)
            py = self._c_snap(cy + math.sin(ang) * dist, 4)
            spd = random.uniform(6.0, 12.0)
            s = random.choice([4, 6])
            c = random.choice(colors)
            pid = self.calyrex_vfx_canvas.create_rectangle(px - s, py - s, px + s, py + s, fill=c, outline="")
            self.calyrex_particles.append({
                'id': pid, 'x': float(px), 'y': float(py),
                'vx': -math.cos(ang) * spd, 'vy': -math.sin(ang) * spd,
                'life': 10, 'size': float(s), 'type': 'simple',
            })

    def _spawn_ice_spike(self, abs_x):
        if not hasattr(self, 'calyrex_vfx_canvas'):
            return
        px = self._c_snap(abs_x - self.v_x, 4)
        fy = self._c_snap((self.default_floor_y + self.size_h) - self.v_y, 4)
        max_h = self._c_snap(random.randint(52, 92), 4)
        w = 14
        c = random.choice(["#00FFFF", "#87CEFA", "#E0FFFF"])
        b_id = self.calyrex_vfx_canvas.create_rectangle(px - w, fy - 4, px + w, fy, fill=c, outline="")
        t_id = self.calyrex_vfx_canvas.create_rectangle(px - 6, fy - 4, px + 6, fy, fill="#FFFFFF", outline="")
        self.calyrex_particles.append({
            'id': b_id, 't_id': t_id, 'x': px, 'fy': fy,
            'w': w, 'h': 4.0, 'max_h': float(max_h), 'life': 30, 'type': 'ice_spike',
        })

    def _spawn_wisp(self, abs_x, abs_y):
        if not hasattr(self, 'calyrex_vfx_canvas'):
            return
        cx = self._c_snap(abs_x - self.v_x, 4)
        cy = self._c_snap(abs_y - self.v_y, 4)
        pid = self.calyrex_vfx_canvas.create_rectangle(cx - 8, cy - 8, cx + 8, cy + 8, fill="#8B5CF6", outline="#E9D5FF")
        self.calyrex_particles.append({
            'id': pid, 'x': float(cx), 'y': float(cy),
            'vx': random.uniform(-3.0, 3.0), 'vy': random.uniform(-3.0, 3.0),
            'life': 75, 'size': 8.0, 'type': 'wisp',
        })

    def _spawn_ice_lance(self, ang):
        if not hasattr(self, 'calyrex_vfx_canvas'):
            return
        cx = self.x - self.v_x + self.size_w / 2
        cy = self.y - self.v_y + self.size_h / 2
        spd = 28.0
        ca, sa = math.cos(ang), math.sin(ang)
        blocks = []
        for off in range(-28, 32, 8):
            s = 8 if off < 12 else (6 if off < 22 else 4)
            c = "#FFFFFF" if off >= 16 else ("#00FFFF" if off >= 0 else "#38BDF8")
            bx = self._c_snap(cx + ca * off, 4)
            by = self._c_snap(cy + sa * off, 4)
            bid = self.calyrex_vfx_canvas.create_rectangle(bx - s, by - s, bx + s, by + s, fill=c, outline="")
            blocks.append((bid, off, s))
        self.calyrex_particles.append({
            'id': blocks[0][0], 'blocks': blocks,
            'x': float(cx), 'y': float(cy),
            'vx': ca * spd, 'vy': sa * spd,
            'ang': ang, 'life': 55, 'type': 'ice_lance',
        })

    def _spawn_shadow_orb(self, target=None):
        if not hasattr(self, 'calyrex_vfx_canvas'):
            return
        cx = self._c_snap(self.x - self.v_x + self.size_w / 2, 4)
        cy = self._c_snap(self.y - self.v_y + self.size_h * 0.25, 4)
        if target:
            tx = target.x - self.v_x + target.size_w / 2
            ty = target.y - self.v_y + target.size_h / 2
            ang = math.atan2(ty - cy, tx - cx)
        else:
            ang = random.uniform(0, 2 * math.pi)
        spd = 20.0
        pid = self.calyrex_vfx_canvas.create_rectangle(cx - 10, cy - 10, cx + 10, cy + 10, fill="#7C3AED", outline="#E9D5FF")
        self.calyrex_particles.append({
            'id': pid, 'x': float(cx), 'y': float(cy),
            'vx': math.cos(ang) * spd, 'vy': math.sin(ang) * spd,
            'target': target, 'life': 55, 'size': 10.0, 'type': 'shadow_orb',
        })

    def _spawn_burst(self, abs_x, abs_y, colors, count=14):
        if not hasattr(self, 'calyrex_vfx_canvas'):
            return
        cx = self._c_snap(abs_x - self.v_x, 4)
        cy = self._c_snap(abs_y - self.v_y, 4)
        for _ in range(count):
            ang = random.uniform(0, 2 * math.pi)
            spd = random.uniform(6.0, 16.0)
            s = random.choice([4, 6])
            c = random.choice(colors)
            pid = self.calyrex_vfx_canvas.create_rectangle(cx - s, cy - s, cx + s, cy + s, fill=c, outline="")
            self.calyrex_particles.append({
                'id': pid, 'x': float(cx), 'y': float(cy),
                'vx': math.cos(ang) * spd, 'vy': math.sin(ang) * spd - 2.0,
                'life': random.randint(14, 22), 'size': float(s), 'type': 'falling_px',
            })

    def _process_calyrex_particles(self):
        if not hasattr(self, 'calyrex_vfx_canvas') or not self.calyrex_vfx_canvas:
            return
        alive = []
        for p in getattr(self, 'calyrex_particles', []):
            p['life'] -= 1
            ptype = p['type']

            if ptype == 'simple':
                p['x'] += p['vx']
                p['y'] += p['vy']
                s = p['size']
                qx, qy = self._c_snap(p['x'], 4), self._c_snap(p['y'], 4)
                self.calyrex_vfx_canvas.coords(p['id'], qx - s, qy - s, qx + s, qy + s)

            elif ptype == 'falling_px':
                p['vy'] += 1.2
                p['x'] += p['vx']
                p['y'] += p['vy']
                s = p['size']
                qx, qy = self._c_snap(p['x'], 4), self._c_snap(p['y'], 4)
                self.calyrex_vfx_canvas.coords(p['id'], qx - s, qy - s, qx + s, qy + s)

            elif ptype == 'ice_spike':
                if p['life'] > 10:
                    p['h'] = min(p['max_h'], p['h'] + (p['max_h'] - p['h']) * 0.45)
                else:
                    p['h'] = max(4.0, p['h'] * 0.8)
                h = self._c_snap(p['h'], 4)
                fy, w = p['fy'], p['w']
                self.calyrex_vfx_canvas.coords(p['id'], p['x'] - w, fy - int(h * 0.65), p['x'] + w, fy)
                self.calyrex_vfx_canvas.coords(p['t_id'], p['x'] - 6, fy - h, p['x'] + 6, fy - int(h * 0.55))
                if p['life'] <= 0:
                    self.calyrex_vfx_canvas.delete(p['t_id'])

            elif ptype == 'px_ring':
                p['r'] += (p['max_r'] - p['r']) * 0.25
                r = p['r']
                for bid, ang in p['blocks']:
                    bx = self._c_snap(p['x'] + math.cos(ang) * r, 4)
                    by = self._c_snap(p['y'] + math.sin(ang) * r, 4)
                    self.calyrex_vfx_canvas.coords(bid, bx - 4, by - 4, bx + 4, by + 4)
                if p['life'] <= 0:
                    for bid, _ in p['blocks'][1:]:
                        self.calyrex_vfx_canvas.delete(bid)

            elif ptype == 'wisp':
                # Slowly home toward nearest pet
                abs_x, abs_y = p['x'] + self.v_x, p['y'] + self.v_y
                if getattr(self, 'get_all_pets', None):
                    nearest = None
                    best_d = 450.0
                    for t in self.get_all_pets():
                        if t == self or getattr(t, 'is_egg', False) or t.current_state in ['exiting', 'dragged']:
                            continue
                        d = math.hypot((t.x + t.size_w / 2) - abs_x, (t.y + t.size_h / 2) - abs_y)
                        if d < best_d:
                            best_d = d
                            nearest = t
                    if nearest:
                        tx = nearest.x - self.v_x + nearest.size_w / 2
                        ty = nearest.y - self.v_y + nearest.size_h / 2
                        ang = math.atan2(ty - p['y'], tx - p['x'])
                        p['vx'] = p['vx'] * 0.85 + math.cos(ang) * 2.4
                        p['vy'] = p['vy'] * 0.85 + math.sin(ang) * 2.4
                        if best_d <= 45.0:
                            p['life'] = 0
                            self._calyrex_launch_target(nearest, random.uniform(-6, 6), -14.0)
                            self._spawn_burst(nearest.x + nearest.size_w / 2, nearest.y + nearest.size_h / 2, ["#8B5CF6", "#E9D5FF", "#1E1B4B"], 10)
                p['x'] += p['vx']
                p['y'] += p['vy']
                qx, qy = self._c_snap(p['x'], 4), self._c_snap(p['y'], 4)
                self.calyrex_vfx_canvas.coords(p['id'], qx - 8, qy - 8, qx + 8, qy + 8)

            elif ptype == 'ice_lance':
                p['x'] += p['vx']
                p['y'] += p['vy']
                ca, sa = math.cos(p['ang']), math.sin(p['ang'])
                for bid, off, s in p['blocks']:
                    bx = self._c_snap(p['x'] + ca * off, 4)
                    by = self._c_snap(p['y'] + sa * off, 4)
                    self.calyrex_vfx_canvas.coords(bid, bx - s, by - s, bx + s, by + s)

                abs_x, abs_y = p['x'] + self.v_x, p['y'] + self.v_y
                if getattr(self, 'get_all_pets', None):
                    for t in self.get_all_pets():
                        if t == self or getattr(t, 'is_egg', False) or t.current_state in ['exiting', 'dragged', 'frozen', 'celebi_frozen'] or getattr(t, 'frozen_timer', 0) > 0:
                            continue
                        tx, ty = t.x + t.size_w / 2, t.y + t.size_h / 2
                        if math.hypot(tx - abs_x, ty - abs_y) <= 55.0:
                            p['life'] = 0
                            self._spawn_burst(tx, ty, ["#00FFFF", "#87CEFA", "#FFFFFF"], 18)
                            self._calyrex_freeze_target(t)
                            break

                if p['x'] < -80 or p['x'] > self.v_width + 80 or p['y'] < -80 or p['y'] > self.v_height + 80:
                    p['life'] = 0
                    self._spawn_burst(abs_x, abs_y, ["#00FFFF", "#87CEFA", "#FFFFFF"], 10)

                if p['life'] <= 0:
                    for bid, _, _ in p['blocks'][1:]:
                        self.calyrex_vfx_canvas.delete(bid)

            elif ptype == 'shadow_orb':
                t = p.get('target')
                if t and t.current_state not in ['exiting', 'dragged']:
                    tx = t.x - self.v_x + t.size_w / 2
                    ty = t.y - self.v_y + t.size_h / 2
                    ang = math.atan2(ty - p['y'], tx - p['x'])
                    p['vx'] = p['vx'] * 0.78 + math.cos(ang) * 5.2
                    p['vy'] = p['vy'] * 0.78 + math.sin(ang) * 5.2
                    if math.hypot(tx - p['x'], ty - p['y']) <= 42.0:
                        p['life'] = 0
                        abs_tx, abs_ty = t.x + t.size_w / 2, t.y + t.size_h / 2
                        self._calyrex_launch_target(t, random.choice([-1, 1]) * random.uniform(18, 30), -random.uniform(18, 28))
                        self._spawn_burst(abs_tx, abs_ty, ["#7C3AED", "#C084FC", "#FFFFFF", "#1E1B4B"], 16)
                p['x'] += p['vx']
                p['y'] += p['vy']
                # Pixel trail behind orb
                if p['life'] > 0 and p['life'] % 2 == 0:
                    qx, qy = self._c_snap(p['x'], 4), self._c_snap(p['y'], 4)
                    tid = self.calyrex_vfx_canvas.create_rectangle(qx - 4, qy - 4, qx + 4, qy + 4, fill="#A855F7", outline="")
                    alive.append({'id': tid, 'x': float(qx), 'y': float(qy), 'vx': 0.0, 'vy': 0.0, 'life': 8, 'size': 4.0, 'type': 'simple'})
                qx, qy = self._c_snap(p['x'], 4), self._c_snap(p['y'], 4)
                self.calyrex_vfx_canvas.coords(p['id'], qx - 10, qy - 10, qx + 10, qy + 10)

            if p['life'] > 0:
                alive.append(p)
            else:
                self.calyrex_vfx_canvas.delete(p['id'])

        self.calyrex_particles = alive

    # --- GLASTRIER FSM ---
    def _fsm_calyrex_glastrier_charge(self):
        self.calyrex_timer -= 1
        self._spawn_c_absorb(["#00FFFF", "#87CEFA", "#FFFFFF"])
        self._process_calyrex_particles()
        if self.calyrex_timer <= 0:
            self.y = float(self.default_floor_y)
            direction = 1.0 if self.is_facing_right else -1.0
            self.calyrex_dash_vx = direction * 28.0
            self.calyrex_dash_steps = 22
            self.current_state = 'calyrex_glastrier_stampede'
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_calyrex_glastrier_stampede(self):
        self.calyrex_dash_steps -= 1
        self._process_calyrex_particles()
        self.x += self.calyrex_dash_vx
        if self.x <= self.v_x:
            self.x = float(self.v_x)
            self.calyrex_dash_vx = abs(self.calyrex_dash_vx)
            self.is_facing_right = True
        elif self.x >= self.v_x + self.v_width - self.size_w:
            self.x = float(self.v_x + self.v_width - self.size_w)
            self.calyrex_dash_vx = -abs(self.calyrex_dash_vx)
            self.is_facing_right = False

        if self.calyrex_dash_steps % 4 == 0:
            self._spawn_ice_spike(self.x + self.size_w / 2)

        if getattr(self, 'get_all_pets', None):
            cx, cy = self.x + self.size_w / 2, self.y + self.size_h / 2
            for t in self.get_all_pets():
                if t == self or getattr(t, 'is_egg', False) or t.current_state in ['exiting', 'dragged']:
                    continue
                if id(t) in self.calyrex_hit_ids:
                    continue
                if math.hypot((t.x + t.size_w / 2) - cx, (t.y + t.size_h / 2) - cy) <= 95:
                    self.calyrex_hit_ids.add(id(t))
                    self._calyrex_freeze_target(t)

        if self.calyrex_dash_steps <= 0:
            self.current_state = 'calyrex_wait_clear'
            self.calyrex_timer = 55
        self.update_position()
        self.schedule_loop(20, self.physics_loop)

    # --- SPECTRIER FSM ---
    def _fsm_calyrex_spectrier_charge(self):
        self.calyrex_timer -= 1
        self._spawn_c_absorb(["#8B5CF6", "#C084FC", "#1E1B4B"])
        self._process_calyrex_particles()
        if self.calyrex_timer <= 0:
            try:
                self.window.attributes('-alpha', 0.55)
            except Exception:
                pass
            direction = 1.0 if self.is_facing_right else -1.0
            self.calyrex_dash_vx = direction * 30.0
            self.calyrex_dash_steps = 22
            self.current_state = 'calyrex_spectrier_gallop'
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_calyrex_spectrier_gallop(self):
        self.calyrex_dash_steps -= 1
        self._process_calyrex_particles()
        self.x += self.calyrex_dash_vx
        if self.x <= self.v_x:
            self.x = float(self.v_x)
            self.calyrex_dash_vx = abs(self.calyrex_dash_vx)
            self.is_facing_right = True
        elif self.x >= self.v_x + self.v_width - self.size_w:
            self.x = float(self.v_x + self.v_width - self.size_w)
            self.calyrex_dash_vx = -abs(self.calyrex_dash_vx)
            self.is_facing_right = False

        if self.calyrex_dash_steps % 4 == 0:
            self._spawn_wisp(self.x + self.size_w / 2, self.y + self.size_h / 2)

        if self.calyrex_dash_steps <= 0:
            try:
                self.window.attributes('-alpha', 1.0)
            except Exception:
                pass
            self.current_state = 'calyrex_wait_clear'
            self.calyrex_timer = 80
        self.update_position()
        self.schedule_loop(20, self.physics_loop)

    # --- CALYREX BASE FSM ---
    def _fsm_calyrex_crown_charge(self):
        self.calyrex_timer -= 1
        self._spawn_c_absorb(["#34D399", "#38BDF8", "#FDE047"])
        self._process_calyrex_particles()
        if self.calyrex_timer == 20 and hasattr(self, 'calyrex_vfx_canvas'):
            cx = self._c_snap(self.x - self.v_x + self.size_w / 2, 4)
            cy = self._c_snap(self.y - self.v_y + self.size_h / 2, 4)
            for ring_color, max_r, count in [("#34D399", 540.0, 24), ("#FDE047", 360.0, 16)]:
                ring_blocks = []
                for k in range(count):
                    ang = (2 * math.pi * k) / float(count)
                    bx = self._c_snap(cx + math.cos(ang) * 18, 4)
                    by = self._c_snap(cy + math.sin(ang) * 18, 4)
                    bid = self.calyrex_vfx_canvas.create_rectangle(bx - 5, by - 5, bx + 5, by + 5, fill=ring_color, outline="")
                    ring_blocks.append((bid, ang))
                self.calyrex_particles.append({
                    'id': ring_blocks[0][0], 'blocks': ring_blocks,
                    'x': float(cx), 'y': float(cy), 'r': 18.0, 'max_r': max_r, 'life': 24, 'type': 'px_ring',
                })

            # Amplified wide-area royal levitation (~2s) + pixel blossom bursts
            if getattr(self, 'get_all_pets', None):
                abs_cx, abs_cy = self.x + self.size_w / 2, self.y + self.size_h / 2
                for t in self.get_all_pets():
                    if t == self or getattr(t, 'is_egg', False) or t.current_state in ['exiting', 'dragged']:
                        continue
                    tx, ty = t.x + t.size_w / 2, t.y + t.size_h / 2
                    if math.hypot(tx - abs_cx, ty - abs_cy) <= 560:
                        if t.current_state.startswith('dark_') and hasattr(t, 'cancel_dark_arts'):
                            t.cancel_dark_arts()
                        if t.current_state.startswith('mewtwo_') and hasattr(t, 'cancel_mewtwo_arts'):
                            t.cancel_mewtwo_arts()
                        if t.current_state in ['digging_in', 'digging', 'digging_out']:
                            t.canvas.itemconfig(t.canvas_image_id, state='normal')
                            t.canvas.coords(t.canvas_image_id, t.size_w // 2, t.size_h // 2)
                        if hasattr(t, 'interrupt_current_state'):
                            t.interrupt_current_state()
                        t.anchored_hwnd = None
                        t.climbing_surface = 'floor'
                        t.v_x_velocity = 0.0
                        t.v_y_velocity = 0.0
                        t.calyrex_levitate_base_y = float(t.y)
                        t.calyrex_levitate_phase = random.uniform(0.0, 2 * math.pi)
                        t.calyrex_levitate_timer = 65
                        t.current_state = 'calyrex_levitated'
                        self._spawn_burst(tx, ty, ["#34D399", "#38BDF8", "#FDE047", "#FFFFFF"], 18)
        if self.calyrex_timer <= 0:
            self.current_state = 'calyrex_wait_clear'
            self.calyrex_timer = 50
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_calyrex_levitated(self):
        self.calyrex_levitate_timer = getattr(self, 'calyrex_levitate_timer', 0) - 1
        self.calyrex_levitate_phase = getattr(self, 'calyrex_levitate_phase', 0.0) + 0.22
        base_y = getattr(self, 'calyrex_levitate_base_y', float(self.y))
        hover_y = max(float(self.v_y + 40), base_y - 55.0)
        self.y += (hover_y - self.y) * 0.14
        self.y += math.sin(self.calyrex_levitate_phase) * 1.8

        if self.calyrex_levitate_timer <= 0:
            for attr in ['calyrex_levitate_timer', 'calyrex_levitate_base_y', 'calyrex_levitate_phase']:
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

    def _step_rider_run(self, speed=18.0):
        """Moves mounted Calyrex horizontally across the floor while attacking."""
        self.y = float(self.default_floor_y)
        if not hasattr(self, 'calyrex_dash_vx') or self.calyrex_dash_vx == 0:
            self.calyrex_dash_vx = speed if self.is_facing_right else -speed
        self.x += self.calyrex_dash_vx
        if self.x <= self.v_x:
            self.x = float(self.v_x)
            self.calyrex_dash_vx = abs(self.calyrex_dash_vx)
            self.is_facing_right = True
        elif self.x >= self.v_x + self.v_width - self.size_w:
            self.x = float(self.v_x + self.v_width - self.size_w)
            self.calyrex_dash_vx = -abs(self.calyrex_dash_vx)
            self.is_facing_right = False

    # --- CALYREX ICE RIDER FSM ---
    def _fsm_calyrex_ice_charge(self):
        self.calyrex_timer -= 1
        self._spawn_c_absorb(["#00FFFF", "#38BDF8", "#FFFFFF"])
        self._process_calyrex_particles()
        if self.calyrex_timer <= 0:
            self.calyrex_dash_vx = 18.0 if self.is_facing_right else -18.0
            self.current_state = 'calyrex_ice_barrage'
            self.calyrex_timer = 0
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_calyrex_ice_barrage(self):
        self.calyrex_timer -= 1
        self._step_rider_run(18.0)
        self._process_calyrex_particles()
        if self.calyrex_timer <= 0 and self.calyrex_orbs_left > 0:
            base_ang = 0.0 if self.is_facing_right else math.pi
            if getattr(self, 'get_all_pets', None):
                cx, cy = self.x + self.size_w / 2, self.y + self.size_h / 2
                candidates = [
                    t for t in self.get_all_pets()
                    if t != self and not getattr(t, 'is_egg', False)
                    and t.current_state not in ['exiting', 'dragged', 'frozen', 'celebi_frozen']
                    and getattr(t, 'frozen_timer', 0) <= 0
                ]
                if candidates:
                    target = min(candidates, key=lambda t: math.hypot((t.x + t.size_w / 2) - cx, (t.y + t.size_h / 2) - cy))
                    base_ang = math.atan2((target.y + target.size_h / 2) - cy, (target.x + target.size_w / 2) - cx)
            self._spawn_ice_lance(base_ang)
            self.calyrex_orbs_left -= 1
            self.calyrex_timer = 9
        if self.calyrex_orbs_left <= 0:
            self.current_state = 'calyrex_wait_clear'
            self.calyrex_timer = 65
        self.update_position()
        self.schedule_loop(25, self.physics_loop)

    # --- CALYREX SHADOW RIDER FSM ---
    def _fsm_calyrex_shadow_charge(self):
        self.calyrex_timer -= 1
        self._spawn_c_absorb(["#7C3AED", "#C084FC", "#FFFFFF"])
        self._process_calyrex_particles()
        if self.calyrex_timer <= 0:
            self.calyrex_dash_vx = 20.0 if self.is_facing_right else -20.0
            self.current_state = 'calyrex_shadow_barrage'
            self.calyrex_timer = 0
        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_calyrex_shadow_barrage(self):
        self.calyrex_timer -= 1
        self._step_rider_run(20.0)
        self._process_calyrex_particles()
        if self.calyrex_timer <= 0 and self.calyrex_orbs_left > 0:
            targets = []
            if getattr(self, 'get_all_pets', None):
                targets = [t for t in self.get_all_pets() if t != self and not getattr(t, 'is_egg', False) and t.current_state not in ['exiting', 'dragged']]
            target = random.choice(targets) if targets else None
            self._spawn_shadow_orb(target)
            self.calyrex_orbs_left -= 1
            self.calyrex_timer = 5
        if self.calyrex_orbs_left <= 0:
            self.current_state = 'calyrex_wait_clear'
            self.calyrex_timer = 65
        self.update_position()
        self.schedule_loop(25, self.physics_loop)

    def _fsm_calyrex_wait_clear(self):
        self.calyrex_timer -= 1
        self._process_calyrex_particles()
        if not self.calyrex_particles or self.calyrex_timer <= 0:
            self.cancel_calyrex_arts()
            return
        self.update_position()
        self.schedule_loop(30, self.physics_loop)
