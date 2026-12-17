# -*- coding: utf-8 -*-
"""Desktop Pet V2 - Magnet Cat: attracts to cursor, clicks pass through, shake to throw off"""
import tkinter as tk
from PIL import Image, ImageTk
import random
import math
import ctypes
import sys
import os

GIF_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "http_imgload.gif")
SCALE = 1
MOVE_INTERVAL = 30
MAGNET_RANGE = 150
STICK_RANGE = 80
STICK_MOUSE_SPEED = 300  # 鼠标移动速度超过该值才触发吸附（防止猫自己路过时误吸）
SHAKE_SPEED = 1200
FLY_SPEED = 45
FLY_FRICTION = 0.98
BOUNCE_LOSS = 0.85
COOLDOWN_TICKS = 60

user32 = ctypes.windll.user32
SCREEN_X = user32.GetSystemMetrics(76)
SCREEN_Y = user32.GetSystemMetrics(77)
SCREEN_W = user32.GetSystemMetrics(78)
SCREEN_H = user32.GetSystemMetrics(79)

class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]

def get_mouse_pos():
    pt = POINT()
    ctypes.windll.user32.GetCursorPos(ctypes.byref(pt))
    return pt.x, pt.y

def load_gif_frames(path, scale):
    img = Image.open(path)
    frames = []
    durations = []
    try:
        i = 0
        while True:
            img.seek(i)
            frame = img.copy().convert("RGBA")
            data = list(frame.getdata())
            new_data = []
            for pixel in data:
                r, g, b, a = pixel
                if a == 0 or (r > 200 and g > 200 and b > 200):
                    new_data.append((255, 0, 255, 255))
                else:
                    new_data.append((r, g, b, 255))
            frame.putdata(new_data)
            w, h = frame.size
            frame = frame.resize((w * scale, h * scale), Image.NEAREST)
            frames.append(frame)
            durations.append(img.info.get("duration", 100))
            i += 1
    except EOFError:
        pass
    return frames, durations

class MagnetCat:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("MagnetCat")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-transparentcolor", "#ff00ff")

        self.frames, self.durations = load_gif_frames(GIF_PATH, SCALE)
        self.pet_w = self.frames[0].width
        self.pet_h = self.frames[0].height

        self.x = random.randint(SCREEN_X, SCREEN_X + SCREEN_W - self.pet_w)
        self.y = random.randint(SCREEN_Y, SCREEN_Y + SCREEN_H - self.pet_h)
        self.root.geometry(f"{self.pet_w}x{self.pet_h}+{self.x}+{self.y}")

        self.speed = random.uniform(2, 5)
        self.direction = random.uniform(0, 2 * math.pi)
        self.dir_change_timer = 0

        self.attached = False
        self.magnet_active = True
        self.magnet_enabled = True  # Ctrl+M 切换；吸附开启但猫不主动追光标
        self.flying = False
        self.cooldown_ticks = 0
        self.prev_mx, self.prev_my = get_mouse_pos()
        self.mx, self.my = self.prev_mx, self.prev_my

        self.canvas = tk.Canvas(
            self.root, width=self.pet_w, height=self.pet_h,
            bg="#ff00ff", highlightthickness=0
        )
        self.canvas.pack()

        # No mouse bindings → clicks pass through
        self.set_transparent()

        self.frame_idx = 0
        self.photo_images = []
        self.preload_photos()

        # Ctrl+Q to exit (polled globally)
        self.check_exit_hotkey()
        # Ctrl+M to toggle magnet mode (polled globally)
        self.check_magnet_hotkey()

        self.animate()
        self.move()
        self.root.mainloop()

    def exit_pet(self):
        self.root.destroy()
        sys.exit(0)

    def preload_photos(self):
        for frame in self.frames:
            photo = ImageTk.PhotoImage(frame)
            self.photo_images.append(photo)

    def set_transparent(self):
        """WS_EX_TRANSPARENT + WS_EX_LAYERED: clicks pass through to windows below"""
        hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
        WS_EX_TRANSPARENT = 0x00000020
        WS_EX_LAYERED = 0x00080000
        GWL_EXSTYLE = -20
        style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style | WS_EX_TRANSPARENT | WS_EX_LAYERED)

    def check_exit_hotkey(self):
        """Poll Ctrl+Q globally to exit"""
        VK_CONTROL = 0x11
        VK_Q = 0x51
        ctrl = ctypes.windll.user32.GetAsyncKeyState(VK_CONTROL) & 0x8000
        q = ctypes.windll.user32.GetAsyncKeyState(VK_Q) & 0x8000
        if ctrl and q:
            self.exit_pet()
            return
        self.root.after(150, self.check_exit_hotkey)

    def check_magnet_hotkey(self):
        """Poll Ctrl+M globally to toggle magnet mode"""
        VK_CONTROL = 0x11
        VK_M = 0x4D
        ctrl = ctypes.windll.user32.GetAsyncKeyState(VK_CONTROL) & 0x8000
        m = ctypes.windll.user32.GetAsyncKeyState(VK_M) & 0x8000
        if ctrl and m:
            self.magnet_enabled = not self.magnet_enabled
            if not self.magnet_enabled:
                self.attached = False
                self.flying = False
                self.speed = random.uniform(2, 5)
                self.direction = random.uniform(0, 2 * math.pi)
            # 防抖：等待按键释放后再响应下一次
            while ctypes.windll.user32.GetAsyncKeyState(VK_M) & 0x8000:
                ctypes.windll.user32.Sleep(50)
        self.root.after(150, self.check_magnet_hotkey)

    def animate(self):
        if self.photo_images:
            self.canvas.delete("all")
            self.canvas.create_image(
                self.pet_w // 2, self.pet_h // 2,
                image=self.photo_images[self.frame_idx]
            )
            self.frame_idx = (self.frame_idx + 1) % len(self.photo_images)
        delay = max(self.durations[self.frame_idx] if self.frame_idx > 0 else self.durations[0], 30)
        self.root.after(delay, self.animate)

    def move(self):
        self.prev_mx, self.prev_my = self.mx, self.my
        self.mx, self.my = get_mouse_pos()

        cat_cx = self.x + self.pet_w // 2
        cat_cy = self.y + self.pet_h // 2
        dist = math.hypot(self.mx - cat_cx, self.my - cat_cy)
        mouse_speed = math.hypot(self.mx - self.prev_mx, self.my - self.prev_my) * (1000 / MOVE_INTERVAL)

        if self.cooldown_ticks > 0:
            self.cooldown_ticks -= 1
            if self.cooldown_ticks == 0:
                self.magnet_active = True

        if self.attached and mouse_speed > SHAKE_SPEED:
            self.attached = False
            self.magnet_active = False
            self.flying = True
            mouse_dx = self.mx - self.prev_mx
            mouse_dy = self.my - self.prev_my
            self.direction = math.atan2(mouse_dy, mouse_dx)
            self.speed = FLY_SPEED
            self.dir_change_timer = 0

        if self.flying:
            self.speed *= FLY_FRICTION
            if self.speed < 3:
                self.flying = False
                self.cooldown_ticks = COOLDOWN_TICKS
                self.speed = random.uniform(2, 5)
                self.direction = random.uniform(0, 2 * math.pi)

        if self.magnet_enabled and self.magnet_active and not self.attached and not self.flying:
            # 仅当光标主动移入吸附范围且鼠标在移动时才吸附；猫不主动追光标
            if dist < STICK_RANGE and mouse_speed > STICK_MOUSE_SPEED:
                self.attached = True

        if self.attached:
            self.direction = math.atan2(self.my - cat_cy, self.mx - cat_cx)
            self.speed = min(dist * 0.3, 20)

        if not self.attached and not self.flying:
            self.dir_change_timer -= 1
            if self.dir_change_timer <= 0:
                if random.random() < 0.3:
                    self.direction += random.uniform(-0.8, 0.8)
                if random.random() < 0.05:
                    self.direction = random.uniform(0, 2 * math.pi)
                if random.random() < 0.2:
                    self.speed = random.uniform(1.5, 6)
                self.dir_change_timer = random.randint(10, 40)

        dx = self.speed * math.cos(self.direction)
        dy = self.speed * math.sin(self.direction)
        new_x = self.x + dx
        new_y = self.y + dy

        bounced = False
        if new_x <= SCREEN_X:
            new_x = SCREEN_X
            self.direction = math.pi - self.direction
            bounced = True
        elif new_x >= SCREEN_X + SCREEN_W - self.pet_w:
            new_x = SCREEN_X + SCREEN_W - self.pet_w
            self.direction = math.pi - self.direction
            bounced = True
        if new_y <= SCREEN_Y:
            new_y = SCREEN_Y
            self.direction = -self.direction
            bounced = True
        elif new_y >= SCREEN_Y + SCREEN_H - self.pet_h:
            new_y = SCREEN_Y + SCREEN_H - self.pet_h
            self.direction = -self.direction
            bounced = True
        if bounced:
            if self.flying:
                self.speed *= BOUNCE_LOSS
            else:
                self.dir_change_timer = 0
                self.speed = random.uniform(2, 5)

        self.x = int(new_x)
        self.y = int(new_y)
        self.root.geometry(f"+{self.x}+{self.y}")
        self.root.after(MOVE_INTERVAL, self.move)

if __name__ == "__main__":
    MagnetCat()
