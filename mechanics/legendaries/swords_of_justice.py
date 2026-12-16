import math
import random
import tkinter as tk


class SwordsOfJusticeMechanics:
    """Shared 'Sacred Sword Judgment' 3-slash combo mechanic for Cobalion, Virizion,
    Terrakion, and their Future Paradox counterparts (Iron Crown, Iron Leaves, Iron Boulder).
    """

    _SWORD_CONFIGS = {
        "cobalion": {
            "type": "cobalion",
            "paradox": False,
            "colors": ["#38BDF8", "#94A3B8", "#E2E8F0", "#0284C7"],
            "slash_core": "#FFFFFF",
            "slash_edge": "#38BDF8",
        },
        "ironcrown": {
            "type": "cobalion",
            "paradox": True,
            "colors": ["#00FFFF", "#38BDF8", "#E2E8F0", "#0EA5E9"],
            "slash_core": "#FFFFFF",
            "slash_edge": "#00FFFF",
        },
        "virizion": {
            "type": "virizion",
            "paradox": False,
            "colors": ["#22C55E", "#86EFAC", "#F472B6", "#FFFFFF"],
            "slash_core": "#FFFFFF",
            "slash_edge": "#22C55E",
        },
        "ironleaves": {
            "type": "virizion",
            "paradox": True,
            "colors": ["#00FF7F", "#34D399", "#FF69B4", "#FFFFFF"],
            "slash_core": "#FFFFFF",
            "slash_edge": "#00FF7F",
        },
        "terrakion": {
            "type": "terrakion",
            "paradox": False,
            "colors": ["#D97706", "#B45309", "#FBBF24", "#78350F"],
            "slash_core": "#FEF3C7",
            "slash_edge": "#D97706",
        },
        "ironboulder": {
            "type": "terrakion",
            "paradox": True,
            "colors": ["#F59E0B", "#FDE047", "#38BDF8", "#92400E"],
            "slash_core": "#FEF9C3",
            "slash_edge": "#F59E0B",
        },
    }

    def cancel_sword_arts(self):
        """Immediately destroys the VFX overlay and resets all Sacred Sword state."""
        if hasattr(self, 'sword_vfx_win') and self.sword_vfx_win and self.sword_vfx_win.winfo_exists():
            self.sword_vfx_win.destroy()
            self.sword_vfx_win = None

        for attr in [
            'sword_vfx_canvas', 'sword_timer', 'sword_type', 'sword_cfg',
            'sword_particles', 'sword_combo_step', 'sword_targets',
            'sword_dash_start', 'sword_dash_end', 'sword_dash_progress',
            'sword_dash_steps', 'sword_hit_ids', 'sword_pending_slams',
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

    def trigger_sword_arts(self):
        """Starts the Sacred Sword Judgment sequence for the Swords of Justice and Paradox forms."""
        name = self.pet_name.lower().replace("_", "").replace("-", "")
        cfg = self._SWORD_CONFIGS.get(name)
        if not cfg:
            return

        self.sword_cfg = cfg
        self.sword_type = cfg["type"]
        self.sword_combo_step = 0
        self.sword_particles = []
        self.sword_hit_ids = set()
        self.sword_pending_slams = []
        self.anchored_hwnd = None
        self.v_x_velocity = 0.0
        self.v_y_velocity = 0.0

        self._setup_sword_vfx_layer()
        self.sword_targets = self._pick_sword_targets(3)
        self.sword_timer = 36
        self.current_state = 'sword_channeling'
        self.schedule_loop(30, self.physics_loop)

    def _setup_sword_vfx_layer(self):
        if hasattr(self, 'sword_vfx_win') and self.sword_vfx_win and self.sword_vfx_win.winfo_exists():
            self.sword_vfx_canvas.delete("all")
            return

        self.sword_vfx_win = tk.Toplevel(self.window.master)
        self.sword_vfx_win.title("VFX_Swords_Of_Justice")
        self.sword_vfx_win.overrideredirect(True)
        self.sword_vfx_win.attributes('-topmost', True)

        trans_color = '#010101'
        self.sword_vfx_win.config(bg=trans_color)
        try:
            self.sword_vfx_win.wm_attributes('-transparentcolor', trans_color)
        except Exception:
            pass

        self.sword_vfx_win.geometry(f"{self.v_width}x{self.v_height}+{self.v_x}+{self.v_y}")

        try:
            import ctypes
            hwnd = ctypes.windll.user32.GetParent(self.sword_vfx_win.winfo_id())
            style = ctypes.windll.user32.GetWindowLongW(hwnd, -20)
            ctypes.windll.user32.SetWindowLongW(hwnd, -20, style | 0x00080000 | 0x00000020)
        except Exception:
            pass

        self.sword_vfx_canvas = tk.Canvas(
            self.sword_vfx_win,
            width=self.v_width,
            height=self.v_height,
            bg=trans_color,
            highlightthickness=0,
        )
        self.sword_vfx_canvas.pack()

    def _pick_sword_targets(self, count):
        """Selects up to `count` target pets or fallback screen coordinates."""
        margin_x = 110
        margin_y_top = 120
        floor_limit = self.default_floor_y

        candidates = []
        if getattr(self, 'get_all_pets', None):
            for p in self.get_all_pets():
                if p == self or getattr(p, 'is_egg', False) or p.current_state in ['exiting', 'dragged']:
                    continue
                candidates.append(p)

        random.shuffle(candidates)
        targets = []
        for p in candidates[:count]:
            targets.append(('pet', p))

        while len(targets) < count:
            tx = random.randint(self.v_x + margin_x, max(self.v_x + margin_x + 1, self.v_x + self.v_width - margin_x))
            if self.sword_type == "terrakion":
                ty = random.randint(max(self.v_y + margin_y_top, floor_limit - 140), floor_limit)
            else:
                ty = random.randint(self.v_y + margin_y_top, max(self.v_y + margin_y_top + 1, floor_limit))
            targets.append(('point', (float(tx), float(ty))))

        return targets

    def _begin_next_sword_dash(self):
        if self.sword_combo_step >= len(self.sword_targets):
            self.current_state = 'sword_wait_clear'
            self.sword_timer = 75
            return

        kind, data = self.sword_targets[self.sword_combo_step]
        margin_x = 60
        margin_y_top = 80
        floor_limit = float(self.default_floor_y)

        if kind == 'pet' and data.current_state not in ['exiting', 'dragged']:
            # Aim through the target pet's center and overshoot past it
            curr_cx = self.x + self.size_w / 2
            curr_cy = self.y + self.size_h / 2
            tgt_cx = data.x + data.size_w / 2
            tgt_cy = data.y + data.size_h / 2

            dx = tgt_cx - curr_cx
            dy = tgt_cy - curr_cy
            dist = math.hypot(dx, dy)
            overshoot = 140.0
            if dist > 1.0:
                end_cx = tgt_cx + (dx / dist) * overshoot
                end_cy = tgt_cy + (dy / dist) * overshoot
            else:
                dir_x = 1.0 if self.is_facing_right else -1.0
                end_cx = tgt_cx + dir_x * overshoot
                end_cy = tgt_cy

            tx = end_cx - self.size_w / 2
            ty = end_cy - self.size_h / 2
        elif kind == 'point':
            tx, ty = data
        else:
            tx = float(random.randint(self.v_x + margin_x, max(self.v_x + margin_x + 1, self.v_x + self.v_width - margin_x)))
            ty = float(random.randint(self.v_y + margin_y_top, max(self.v_y + margin_y_top + 1, int(floor_limit))))

        tx = max(float(self.v_x + margin_x), min(float(self.v_x + self.v_width - margin_x - self.size_w), tx))
        ty = max(float(self.v_y + margin_y_top), min(floor_limit, ty))

        if self.sword_type == "terrakion" and self.sword_combo_step == len(self.sword_targets) - 1:
            ty = floor_limit

        self.sword_dash_start = (float(self.x), float(self.y))
        self.sword_dash_end = (float(tx), float(ty))
        self.sword_dash_progress = 0
        self.sword_dash_steps = 7 if self.sword_type == "virizion" else (12 if self.sword_type == "terrakion" else 10)
        self.sword_hit_ids = set()

        dx = tx - self.x
        if abs(dx) > 2:
            self.is_facing_right = (dx > 0)

        self.current_state = 'sword_dash'

    def _spawn_sword_charge_particle(self):
        if not hasattr(self, 'sword_vfx_canvas'):
            return
        cx = self.x - self.v_x + self.size_w / 2
        cy = self.y - self.v_y + self.size_h * 0.3
        angle = random.uniform(0, 2 * math.pi)
        dist = random.uniform(55, 115)
        px = cx + math.cos(angle) * dist
        py = cy + math.sin(angle) * dist
        speed = random.uniform(6.0, 12.0)
        color = random.choice(self.sword_cfg["colors"])
        size = random.choice([3, 4, 5])
        pid = self.sword_vfx_canvas.create_rectangle(px - size, py - size, px + size, py + size, fill=color, outline="")
        self.sword_particles.append({
            'id': pid, 'x': px, 'y': py,
            'vx': -math.cos(angle) * speed, 'vy': -math.sin(angle) * speed,
            'life': 10, 'size': float(size), 'type': 'absorb',
        })

    def _spawn_sword_dash_trail(self):
        if not hasattr(self, 'sword_vfx_canvas'):
            return
        cx = self.x - self.v_x + self.size_w / 2
        cy = self.y - self.v_y + self.size_h / 2
        color = random.choice(self.sword_cfg["colors"])
        size = random.choice([5, 7, 9])
        pid = self.sword_vfx_canvas.create_rectangle(cx - size, cy - size, cx + size, cy + size, fill=color, outline="")
        self.sword_particles.append({
            'id': pid, 'x': cx, 'y': cy,
            'vx': 0.0, 'vy': 0.0,
            'life': 12, 'size': float(size), 'type': 'trail',
        })

    @staticmethod
    def _snap_px(val, p_size=6):
        return round(val / p_size) * p_size

    def _spawn_slash_arc(self, x0, y0, x1, y1):
        """Draws a stepped pixel-art Sacred Sword slash arc along the dash vector."""
        if not hasattr(self, 'sword_vfx_canvas'):
            return
        lx0, ly0 = x0 - self.v_x, y0 - self.v_y
        lx1, ly1 = x1 - self.v_x, y1 - self.v_y

        dx, dy = lx1 - lx0, ly1 - ly0
        length = max(1.0, math.hypot(dx, dy))
        nx, ny = -dy / length, dx / length
        bow = random.choice([-1, 1]) * min(45.0, length * 0.16)
        mx, my = (lx0 + lx1) / 2 + nx * bow, (ly0 + ly1) / 2 + ny * bow

        steps = max(10, int(length / 10))
        edge_color = self.sword_cfg["slash_edge"]
        core_color = self.sword_cfg["slash_core"]
        seen_outer = set()
        seen_inner = set()

        for i in range(steps + 1):
            t = i / float(steps)
            omt = 1.0 - t
            bx = omt * omt * lx0 + 2 * omt * t * mx + t * t * lx1
            by = omt * omt * ly0 + 2 * omt * t * my + t * t * ly1

            ox, oy = self._snap_px(bx, 8), self._snap_px(by, 8)
            if (ox, oy) not in seen_outer:
                seen_outer.add((ox, oy))
                oid = self.sword_vfx_canvas.create_rectangle(
                    ox - 6, oy - 6, ox + 6, oy + 6, fill=edge_color, outline=""
                )
                self.sword_particles.append({'id': oid, 'x': ox, 'y': oy, 'size': 6.0, 'life': 13, 'type': 'slash_px'})

            ix, iy = self._snap_px(bx, 4), self._snap_px(by, 4)
            if (ix, iy) not in seen_inner:
                seen_inner.add((ix, iy))
                iid = self.sword_vfx_canvas.create_rectangle(
                    ix - 3, iy - 3, ix + 3, iy + 3, fill=core_color, outline=""
                )
                self.sword_particles.append({'id': iid, 'x': ix, 'y': iy, 'size': 3.0, 'life': 10, 'type': 'slash_px'})

    def _spawn_terrakion_pillars(self, abs_x):
        """Spawns stepped pixel-art rock pillars erupting from floor_y at `abs_x`."""
        if not hasattr(self, 'sword_vfx_canvas'):
            return
        cx = self._snap_px(abs_x - self.v_x, 6)
        colors = self.sword_cfg["colors"]
        floor_local_y = self._snap_px((self.default_floor_y + self.size_h) - self.v_y, 6)

        for i in range(-2, 3):
            px = self._snap_px(cx + i * 30 + random.uniform(-4, 4), 6)
            w = self._snap_px(random.randint(14, 22), 4)
            max_h = self._snap_px(random.randint(120, 186) if abs(i) <= 1 else random.randint(66, 108), 6)
            c = random.choice(colors)
            base_id = self.sword_vfx_canvas.create_rectangle(
                px - w, floor_local_y - 6, px + w, floor_local_y, fill=c, outline=""
            )
            mid_id = self.sword_vfx_canvas.create_rectangle(
                px - int(w * 0.7), floor_local_y - 6, px + int(w * 0.7), floor_local_y, fill=c, outline=""
            )
            tip_id = self.sword_vfx_canvas.create_rectangle(
                px - int(w * 0.35), floor_local_y - 6, px + int(w * 0.35), floor_local_y, fill="#FEF3C7", outline=""
            )
            self.sword_particles.append({
                'id': base_id, 'mid_id': mid_id, 'tip_id': tip_id,
                'x': px, 'floor_y': floor_local_y,
                'w': w, 'h': 6.0, 'max_h': float(max_h),
                'life': 40, 'type': 'pillar',
            })

    def _spawn_elemental_burst(self, abs_x, abs_y):
        """Spawns pixelated type-specific VFX at the end of each Sacred Sword slash."""
        if not hasattr(self, 'sword_vfx_canvas'):
            return
        cx = self._snap_px(abs_x - self.v_x, 4)
        cy = self._snap_px(abs_y - self.v_y, 4)
        colors = self.sword_cfg["colors"]

        if self.sword_type == "cobalion":
            # Pixelated shockwave ring of 16 discrete blocks + pixel cross-shards
            ring_blocks = []
            for k in range(16):
                ang = (2 * math.pi * k) / 16.0
                bx = self._snap_px(cx + math.cos(ang) * 14, 4)
                by = self._snap_px(cy + math.sin(ang) * 14, 4)
                bid = self.sword_vfx_canvas.create_rectangle(
                    bx - 4, by - 4, bx + 4, by + 4,
                    fill=self.sword_cfg["slash_edge"], outline="",
                )
                ring_blocks.append((bid, ang))
            self.sword_particles.append({
                'id': ring_blocks[0][0], 'blocks': ring_blocks,
                'x': cx, 'y': cy, 'r': 14.0, 'max_r': 96.0, 'life': 12, 'type': 'px_ring',
            })

            for _ in range(6):
                sx = self._snap_px(cx + random.uniform(-64, 64), 4)
                sy = self._snap_px(cy + random.uniform(-44, 44), 4)
                c = random.choice(colors)
                h_id = self.sword_vfx_canvas.create_rectangle(sx - 12, sy - 3, sx + 12, sy + 3, fill=c, outline="")
                v_id = self.sword_vfx_canvas.create_rectangle(sx - 3, sy - 12, sx + 3, sy + 12, fill="#FFFFFF", outline="")
                self.sword_particles.append({
                    'id': h_id, 'v_id': v_id, 'x': sx, 'y': sy,
                    'life': 16, 'detonated': False, 'type': 'shard',
                })

        elif self.sword_type == "virizion":
            # Pixelated swirling leaves & petals
            for _ in range(28):
                ang = random.uniform(0, 2 * math.pi)
                spd = random.uniform(6.0, 15.0)
                s = random.choice([4, 6])
                c = random.choice(colors)
                pid = self.sword_vfx_canvas.create_rectangle(cx - s, cy - s, cx + s, cy + s, fill=c, outline="")
                self.sword_particles.append({
                    'id': pid, 'x': cx, 'y': cy,
                    'vx': math.cos(ang) * spd, 'vy': math.sin(ang) * spd - 4.0,
                    'spin': random.uniform(-0.42, 0.42),
                    'life': random.randint(26, 38), 'size': float(s), 'type': 'leaf',
                })

        elif self.sword_type == "terrakion":
            # Only erupt immediately if no airborne pet is currently being slammed down
            if not getattr(self, 'sword_pending_slams', None):
                self._spawn_terrakion_pillars(abs_x)

            for _ in range(20):
                s = random.choice([4, 6, 8])
                c = random.choice(colors)
                rx = self._snap_px(cx + random.uniform(-32, 32), 4)
                pid = self.sword_vfx_canvas.create_rectangle(rx - s, cy - s, rx + s, cy + s, fill=c, outline="")
                self.sword_particles.append({
                    'id': pid, 'x': rx, 'y': cy,
                    'vx': random.uniform(-14.0, 14.0), 'vy': random.uniform(-22.0, -8.0),
                    'life': random.randint(24, 34), 'size': float(s), 'type': 'rock',
                })

    def _apply_sword_hitbox(self, abs_cx, abs_cy, radius, dash_dx):
        """Applies type-specific physical knockback to pets within `radius` of the slash."""
        if not getattr(self, 'get_all_pets', None):
            return

        for target in self.get_all_pets():
            if target == self or getattr(target, 'is_egg', False) or target.current_state in ['exiting', 'dragged']:
                continue
            if id(target) in self.sword_hit_ids:
                continue

            tx = target.x + target.size_w / 2
            ty = target.y + target.size_h / 2
            if math.hypot(tx - abs_cx, ty - abs_cy) > radius:
                continue

            self.sword_hit_ids.add(id(target))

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

            push_dir = 1.0 if (tx - abs_cx) >= 0 else -1.0
            if abs(dash_dx) > 5:
                push_dir = 1.0 if dash_dx > 0 else -1.0

            if self.sword_type == "cobalion":
                # Heavy horizontal steel knockback across the screen
                target.v_x_velocity = push_dir * 42.0
                target.v_y_velocity = -4.0
            elif self.sword_type == "virizion":
                # Pulls pets inward toward the leaf vortex and lifts them up
                pull_vx = max(-18.0, min(18.0, (abs_cx - tx) * 0.25))
                target.v_x_velocity = pull_vx
                target.v_y_velocity = -20.0
            elif self.sword_type == "terrakion":
                is_airborne = getattr(target, 'is_flying', False) or target.y < target.default_floor_y - 15
                if is_airborne:
                    # Slam airborne/flying pets straight down to the floor; pillars erupt on impact
                    target.v_x_velocity = push_dir * 4.0
                    target.v_y_velocity = 32.0
                    self.sword_pending_slams.append({'target': target, 'life': 45})
                else:
                    target.v_x_velocity = push_dir * 5.0
                    target.v_y_velocity = -42.0

    def _process_pending_slams(self):
        if not getattr(self, 'sword_pending_slams', None):
            return
        still_falling = []
        for entry in self.sword_pending_slams:
            target = entry['target']
            entry['life'] -= 1
            if entry['life'] <= 0 or target.current_state in ['exiting', 'dragged']:
                continue

            if target.y >= target.default_floor_y - 10:
                target.y = target.default_floor_y
                target.current_state = 'thrown'
                target.v_y_velocity = -42.0
                self._spawn_terrakion_pillars(target.x + target.size_w / 2)
            else:
                target.current_state = 'thrown'
                target.v_y_velocity = max(target.v_y_velocity, 32.0)
                still_falling.append(entry)
        self.sword_pending_slams = still_falling

    def _process_sword_particles(self):
        self._process_pending_slams()
        if not hasattr(self, 'sword_vfx_canvas') or not self.sword_vfx_canvas:
            return
        alive = []
        for p in getattr(self, 'sword_particles', []):
            p['life'] -= 1
            ptype = p['type']

            if ptype == 'absorb':
                p['x'] += p['vx']
                p['y'] += p['vy']
                s = p['size']
                qx, qy = self._snap_px(p['x'], 4), self._snap_px(p['y'], 4)
                self.sword_vfx_canvas.coords(p['id'], qx - s, qy - s, qx + s, qy + s)

            elif ptype == 'trail':
                p['size'] *= 0.82
                s = max(2.0, self._snap_px(p['size'], 2))
                qx, qy = self._snap_px(p['x'], 4), self._snap_px(p['y'], 4)
                self.sword_vfx_canvas.coords(p['id'], qx - s, qy - s, qx + s, qy + s)

            elif ptype == 'slash_px':
                if p['life'] <= 5:
                    s = max(2.0, p['size'] * (p['life'] / 5.0))
                    self.sword_vfx_canvas.coords(p['id'], p['x'] - s, p['y'] - s, p['x'] + s, p['y'] + s)

            elif ptype == 'px_ring':
                p['r'] += (p['max_r'] - p['r']) * 0.34
                r = p['r']
                for bid, ang in p['blocks']:
                    bx = self._snap_px(p['x'] + math.cos(ang) * r, 4)
                    by = self._snap_px(p['y'] + math.sin(ang) * r, 4)
                    self.sword_vfx_canvas.coords(bid, bx - 4, by - 4, bx + 4, by + 4)
                if p['life'] <= 0:
                    for bid, _ in p['blocks'][1:]:
                        self.sword_vfx_canvas.delete(bid)

            elif ptype == 'shard':
                if p['life'] <= 5 and not p['detonated']:
                    p['detonated'] = True
                    for _ in range(5):
                        ang = random.uniform(0, 2 * math.pi)
                        spd = random.uniform(6.0, 14.0)
                        c = random.choice(self.sword_cfg["colors"])
                        sp_id = self.sword_vfx_canvas.create_rectangle(
                            p['x'] - 4, p['y'] - 4, p['x'] + 4, p['y'] + 4, fill=c, outline=""
                        )
                        alive.append({
                            'id': sp_id, 'x': p['x'], 'y': p['y'],
                            'vx': math.cos(ang) * spd, 'vy': math.sin(ang) * spd,
                            'life': 10, 'size': 4.0, 'type': 'spark',
                        })
                if p['life'] <= 0 and 'v_id' in p:
                    self.sword_vfx_canvas.delete(p['v_id'])

            elif ptype == 'spark':
                p['vx'] *= 0.88
                p['vy'] *= 0.88
                p['x'] += p['vx']
                p['y'] += p['vy']
                s = max(2.0, p['size'] * 0.92)
                p['size'] = s
                qx, qy = self._snap_px(p['x'], 4), self._snap_px(p['y'], 4)
                self.sword_vfx_canvas.coords(p['id'], qx - s, qy - s, qx + s, qy + s)

            elif ptype == 'leaf':
                vx, vy = p['vx'], p['vy']
                ang = p['spin']
                ca, sa = math.cos(ang), math.sin(ang)
                p['vx'] = (vx * ca - vy * sa) * 0.95
                p['vy'] = (vx * sa + vy * ca) * 0.95 - 0.15
                p['x'] += p['vx']
                p['y'] += p['vy']
                s = p['size']
                qx, qy = self._snap_px(p['x'], 4), self._snap_px(p['y'], 4)
                self.sword_vfx_canvas.coords(p['id'], qx - s, qy - s, qx + s, qy + s)

            elif ptype == 'pillar':
                if p['life'] > 12:
                    p['h'] = min(p['max_h'], p['h'] + (p['max_h'] - p['h']) * 0.45)
                else:
                    p['h'] = max(4.0, p['h'] * 0.82)
                h = self._snap_px(p['h'], 6)
                fy = p['floor_y']
                w = p['w']
                self.sword_vfx_canvas.coords(p['id'], p['x'] - w, fy - int(h * 0.45), p['x'] + w, fy)
                self.sword_vfx_canvas.coords(p['mid_id'], p['x'] - int(w * 0.7), fy - int(h * 0.8), p['x'] + int(w * 0.7), fy - int(h * 0.4))
                self.sword_vfx_canvas.coords(p['tip_id'], p['x'] - int(w * 0.35), fy - h, p['x'] + int(w * 0.35), fy - int(h * 0.75))
                if p['life'] <= 0:
                    self.sword_vfx_canvas.delete(p['mid_id'])
                    self.sword_vfx_canvas.delete(p['tip_id'])

            elif ptype == 'rock':
                p['vy'] += 1.6
                p['x'] += p['vx']
                p['y'] += p['vy']
                s = p['size']
                qx, qy = self._snap_px(p['x'], 4), self._snap_px(p['y'], 4)
                self.sword_vfx_canvas.coords(p['id'], qx - s, qy - s, qx + s, qy + s)

            if p['life'] > 0:
                alive.append(p)
            else:
                self.sword_vfx_canvas.delete(p['id'])

        self.sword_particles = alive

    def _fsm_sword_channeling(self):
        self.sword_timer -= 1
        self._spawn_sword_charge_particle()
        self._process_sword_particles()

        if self.sword_timer <= 0:
            self._begin_next_sword_dash()

        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_sword_dash(self):
        self._process_sword_particles()
        self._spawn_sword_dash_trail()

        self.sword_dash_progress += 1
        t = min(1.0, self.sword_dash_progress / float(self.sword_dash_steps))
        sx, sy = self.sword_dash_start
        ex, ey = self.sword_dash_end

        self.x = sx + (ex - sx) * t
        self.y = sy + (ey - sy) * t

        cx = self.x + self.size_w / 2
        cy = self.y + self.size_h / 2
        self._apply_sword_hitbox(cx, cy, 110, ex - sx)

        if self.sword_dash_progress >= self.sword_dash_steps:
            self.x = ex
            self.y = ey
            end_radius = 175 if self.sword_type == "terrakion" else 135
            self._apply_sword_hitbox(ex + self.size_w / 2, ey + self.size_h / 2, end_radius, ex - sx)
            self._spawn_slash_arc(sx + self.size_w / 2, sy + self.size_h / 2, ex + self.size_w / 2, ey + self.size_h / 2)
            self._spawn_elemental_burst(ex + self.size_w / 2, ey + self.size_h / 2)
            self.current_state = 'sword_slash'
            self.sword_timer = 14 if self.sword_type == "virizion" else 18

        self.update_position()
        self.schedule_loop(16, self.physics_loop)

    def _fsm_sword_slash(self):
        self.sword_timer -= 1
        self._process_sword_particles()

        # Brief impact shake on Terrakion / Cobalion strikes
        if self.sword_timer > 8:
            ox = random.choice([-4, 0, 4])
            oy = random.choice([-3, 0, 3])
            self.canvas.coords(self.canvas_image_id, (self.size_w // 2) + ox, (self.size_h // 2) + oy)
        else:
            self.canvas.coords(self.canvas_image_id, self.size_w // 2, self.size_h // 2)

        if self.sword_timer <= 0:
            self.sword_combo_step += 1
            self._begin_next_sword_dash()

        self.update_position()
        self.schedule_loop(30, self.physics_loop)

    def _fsm_sword_wait_clear(self):
        self.sword_timer -= 1
        self._process_sword_particles()

        if (not self.sword_particles and not getattr(self, 'sword_pending_slams', None)) or self.sword_timer <= 0:
            self.cancel_sword_arts()
            return

        self.update_position()
        self.schedule_loop(30, self.physics_loop)
