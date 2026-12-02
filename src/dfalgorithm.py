import math
import threading
import time
import numpy as np
from pyray import *
from functools import partial
import clock
from config import Config, ItemType
import json
from algorithms import ALGORITHMS_REGISTRY

class DFItemAlgorithm:

    def __init__(
        self,
        items,
        name,
        algorithm_fn,
        stop_condition=None,
        mode="pixel",
        width=None,
        height=None,
        target_fps=1,
        loop=True,
    ):
        """
            mode:
              - "pixel": algorithm_fn does yield of (buffer_rgba, state_dict)
              - "vector": algorithm_fn does yield of (lista_comandi_disegno, state_dict)
        """
        self.items = items
        self.df = items.df
        self.name = name
        self.file = f"algo://{name}"
        self.folder = "algorithms"
        self.type = ItemType.ALGORITHM
        self.tags = {"Algorithm": name}

        self.paired = False
        self.pair = None
        self.private = name.startswith("@")
        self._skip = False
        self.ftt = 0
        self.ttl = 0  # Se != 0 overwrite df.image_ttl

        self.algorithm_fn = algorithm_fn
        self.stop_condition = stop_condition or (
            lambda s: s.get("progress", 0) >= 1.0
        )
        self.mode = mode
        self.target_fps = target_fps

        # Render resolution
        self.width = width or (self.df.width)
        self.height = height or (self.df.height)

        # Execution state
        self.state = {"step": 0, "progress": 0.0, "elapsed": 0.0}
        self.lock = threading.Lock()
        self.running = False
        self.finished = False
        self.thread = None
        self._active_show = False

        # Resources for mode == "pixel"
        self.buffer = None
        self.dirty = False
        self.texture = None

        # Resources for mode == "vector" (primitive queue to draw on canvas GPU)
        self.pending_cmds = []
        self.canvas_texture_path = None
        self.canvas_texture_alpha = 0.25
        self.canvas_tex = None
        self.render_tex = None

        if self.mode == "pixel":
            self.buffer = np.zeros((self.height, self.width, 4), dtype=np.uint8)
            self.buffer[:, :, 3] = 255

        self.update = self.algo_update
        self.draw = self.algo_draw
        self.close = self.algo_close
        self.loop = loop

    def skip(self):
        self._skip = True

    def set_paused(self, value):
        pass

    def set_ttl(self, value):
        self.ttl = value

    def reset(self):
        # Reset renderer thread
        self.running = False
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=0.2)

        with self.lock:
            self.finished = False
            self.state = {"step": 0, "progress": 0.0, "elapsed": 0.0}

            if self.mode == "pixel" and self.buffer is not None:
                self.buffer.fill(0)
                self.buffer[:, :, 3] = 255
                self.dirty = True

            elif self.mode == "vector":
                self.pending_cmds.clear()

        # Celar the RenderTexture2D (should be done in raylib thread)
        if self.mode == "vector" and self.render_tex is not None:
            begin_texture_mode(self.render_tex)
            clear_background(BLACK)
            end_texture_mode()

    def start_background(self):
        if self.running or self.finished:
            return
        self.running = True
        self.thread = threading.Thread(target=self._worker, daemon=True)
        self.thread.start()

    def _worker(self):
        t0 = time.time()
        for output, state_update in self.algorithm_fn(
            self.width, self.height, self.state
        ):
            if not self.running or not self.df.keep_looping:
                break

            # Suspend the rendering if digitalframe is in standby/pause
            while self.df.paused and self.running and self.df.keep_looping:
                time.sleep(0.1)

            self.state.update(state_update)
            self.state["elapsed"] = time.time() - t0

            with self.lock:
                if self.mode == "pixel":
                    np.copyto(self.buffer, output)
                    self.dirty = True
                elif self.mode == "vector":
                    self.pending_cmds.extend(output)

            if self.stop_condition(self.state):
                self.finished = True
                break

            time.sleep(0.005)

        self.running = False

    def algo_update(self):
        self.ftt += clock.rft

        if not self._active_show:
            self._active_show = True
            set_target_fps(self.target_fps)

            if self.finished and self.loop:
                self.reset()

            self.start_background()

        if self.canvas_texture_path and self.canvas_tex is None:
            self.canvas_tex = load_texture(self.canvas_texture_path)
            set_texture_filter(self.canvas_tex, TextureFilter.TEXTURE_FILTER_BILINEAR)

        if self.mode == "pixel":
            if self.texture is None:
                img = gen_image_color(self.width, self.height, (12, 16, 10, 254))
                image_format(img, PixelFormat.PIXELFORMAT_UNCOMPRESSED_R8G8B8A8)
                self.texture = load_texture_from_image(img)
                set_texture_filter(self.texture, TextureFilter.TEXTURE_FILTER_BILINEAR)
                unload_image(img)

            if self.dirty:
                with self.lock:
                    ptr = ffi.cast("void *", self.buffer.ctypes.data)
                    update_texture(self.texture, ptr)
                    self.dirty = False

        elif self.mode == "vector":
            # RenderTexture2D keeps drawings between frames
            if self.render_tex is None:
                self.render_tex = load_render_texture(self.width, self.height)
                begin_texture_mode(self.render_tex)
                clear_background((12, 16, 10, 254))
                end_texture_mode()

            if self.pending_cmds:
                with self.lock:
                    cmds = self.pending_cmds[:]
                    self.pending_cmds.clear()

                begin_texture_mode(self.render_tex)
                for cmd in cmds:
                    kind = cmd[0]
                    if kind == "line":
                        if len(cmd) == 7:
                            _, x1, y1, x2, y2, thickness, col = cmd
                            draw_line_ex(Vector2(x1, y1), Vector2(x2, y2), float(thickness), col)
                        else:
                            _, x1, y1, x2, y2, col = cmd
                            draw_line(int(x1), int(y1), int(x2), int(y2), col)
                    elif kind == "pixel":
                        _, x, y, col = cmd
                        draw_pixel(int(x), int(y), col)
                    elif kind == "circle":
                        _, x, y, r, col = cmd
                        draw_circle(int(x), int(y), r, col)
                    elif kind == "rect":
                        _, x, y, w, h, col = cmd
                        draw_rectangle(int(x), int(y), int(w), int(h), col)
                end_texture_mode()

        self.df.debug = (
            f"Algo={self.name} step={self.state.get('step')} "
            f"prog={self.state.get('progress', 0)*100:.1f}% finished={self.finished}"
        )

    def algo_draw(self):
        df = self.df
        dest = Rectangle(0, 0, df.width, df.height)

        if self.mode == "pixel" and self.texture:
            src = Rectangle(0, 0, self.width, self.height)
            draw_texture_pro(self.texture, src, dest, Vector2(0, 0), 0.0, WHITE)

        elif self.mode == "vector" and self.render_tex:
            # Note: In OpenGL/raylib, RenderTextures have an inverted Y-axis (-height)
            src = Rectangle(0, 0, self.width, -self.height)
            draw_texture_pro(self.render_tex.texture, src, dest, Vector2(0, 0), 0.0, WHITE)
            if self.canvas_tex and self.canvas_tex.id > 0:
                tex_src = Rectangle(0, 0, self.canvas_tex.width, self.canvas_tex.height)
                tint = Color(255, 255, 255, int(255 * self.canvas_texture_alpha))
                begin_blend_mode(BlendMode.BLEND_MULTIPLIED)
                draw_texture_pro(self.canvas_tex, tex_src, dest, Vector2(0, 0), 0.0, tint)
                end_blend_mode()

        ttl_limit = self.ttl if self.ttl != 0 else df.image_ttl
        if self.ftt > ttl_limit or self._skip:
            self._skip = False
            self.ftt = 0
            self._active_show = False
            set_target_fps(clock.fps)
            df.item = None

    def algo_close(self):
        self.running = False
        if self.texture:
            unload_texture(self.texture)
            self.texture = None
        if self.render_tex:
            unload_render_texture(self.render_tex)
            self.render_tex = None
        if self.canvas_tex:
            unload_texture(self.canvas_tex)
            self.canvas_tex = None

    @classmethod
    def from_file(cls, items, folder, entry):
        file_path = entry.path.replace("\\", "/")
        with open(file_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)

        algo_key = cfg.get("algorithm")
        base_fn = ALGORITHMS_REGISTRY.get(algo_key)
        if not base_fn:
            raise ValueError(f"Algorithm '{algo_key}' not found ALGORITHMS_REGISTRY.")

        # Freeze the parameters read from the JSON using functools.partial
        params = cfg.get("params", {})
        configured_fn = partial(base_fn, **params)

        # Constructs the end condition from the JSON
        stop_cfg = cfg.get("stop_condition", {"type": "progress", "value": 1.0})
        stop_type = stop_cfg.get("type", "progress")
        stop_val = stop_cfg.get("value", 1.0)

        if stop_type == "step":
            stop_fn = lambda s: s.get("step", 0) >= stop_val
        elif stop_type == "elapsed":
            stop_fn = lambda s: s.get("elapsed", 0) >= stop_val
        else:
            stop_fn = lambda s: s.get("progress", 0) >= stop_val

        instance = cls(
            items=items,
            name=cfg.get("name", entry.name),
            algorithm_fn=configured_fn,
            stop_condition=stop_fn,
            mode=cfg.get("mode", "pixel"),
            width=cfg.get("width"),
            height=cfg.get("height"),
            loop=cfg.get("loop", True),
        )

        # Imposta i metadati standard di DigitalFrame per compatibilità con filtri e FolderWatch
        instance.file = file_path
        instance.folder = folder
        instance.ttl = cfg.get("ttl", 0)
        instance.private = entry.name.startswith("@")
        instance.tags.update(cfg.get("tags", {}))
        instance.canvas_texture_path = cfg.get("canvas_texture")
        instance.canvas_texture_alpha = cfg.get("canvas_texture_alpha", 0.35)

        return instance
