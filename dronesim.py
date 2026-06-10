from ursina import *
from ursina.shaders import lit_with_shadows_shader
import cv2
import mediapipe as mp
import math
import random
from collections import deque
import time as ostime

# --- ENGINE CONFIGURATION ---
app = Ursina(vsync=True)
window.title = "AERO-TITAN: ULTIMATE REALISM"
window.borderless = False
window.fps_counter.enabled = False
random.seed(ostime.time())

Sky(color=color.rgb(20, 20, 40))
scene.fog_color = color.rgb(20, 20, 40)
scene.fog_density = 0.0008

sun = DirectionalLight()
sun.look_at(Vec3(1, -1, 1))
sun.intensity = 2
sun.shadows = True

ambient = AmbientLight(color=color.rgb(50, 50, 80))

# --- PARTICLES ---
class EngineParticle(Entity):
    def __init__(self, position, speed):
        super().__init__(
            model='cube',
            color=color.cyan,
            scale=(0.1, 0.1, 0.5),
            position=position
        )
        self.speed = speed
        self.life = 0.5

    def update(self):
        self.z -= (10 + self.speed) * time.dt
        self.scale *= 0.95
        self.alpha -= 0.1
        self.life -= time.dt
        if self.life <= 0:
            destroy(self)

# --- WORLD ---
class WorldManager:
    def __init__(self):
        self.chunks = []

        self.water = Entity(
            model='plane',
            scale=(200, 1, 10000),
            y=-8,
            color=color.azure
        )

        # ✅ FIXED COLOR HERE
        ground_color = color.hex('#0b3d0b')

        self.ground_l = Entity(
            model='plane',
            scale=(5000, 1, 10000),
            x=-2600,
            y=-5,
            color=ground_color
        )

        self.ground_r = Entity(
            model='plane',
            scale=(5000, 1, 10000),
            x=2600,
            y=-5,
            color=ground_color
        )

        for i in range(10):
            self.spawn_chunk(i * 400)

    def spawn_chunk(self, z):
        chunk = []
        for _ in range(random.randint(3, 6)):
            x = random.choice([-1, 1]) * random.randint(60, 400)
            h = random.randint(20, 80)

            obj = Entity(
                model='cube',
                position=(x, h/2 - 5, z + random.randint(-50, 50)),
                scale=(15, h, 15),
                color=color.gray,
                shader=lit_with_shadows_shader
            )
            chunk.append(obj)

        self.chunks.append(chunk)

    def update(self, drone_z):
        if self.chunks and self.chunks[0][0].z < drone_z - 200:
            for obj in self.chunks.pop(0):
                destroy(obj)
            self.spawn_chunk(drone_z + 4000)

# --- DRONE ---
class Drone(Entity):
    def __init__(self):
        super().__init__(
            model='cube',
            color=color.black,
            scale=(3, 0.4, 2),
            position=(0, 10, 0),
            shader=lit_with_shadows_shader
        )

        self.velocity = Vec3(0, 0, 0)
        self.speed = 0

        self.rotors = []
        for x, z in [(1.2, 0.8), (-1.2, 0.8), (1.2, -0.8), (-1.2, -0.8)]:
            mount = Entity(parent=self, model='cube', scale=0.4, position=(x, 0, z))
            blade = Entity(parent=mount, model='cube', scale=(2.5, 0.05, 0.15), y=0.6)
            self.rotors.append(blade)

    def spin(self):
        for r in self.rotors:
            r.rotation_y += (800 + self.speed * 20) * time.dt

    def particles(self):
        if self.speed > 200:
            EngineParticle(self.position, self.speed)

# --- INIT ---
drone = Drone()
world = WorldManager()

camera.parent = drone
camera.position = (0, 12, -55)
camera.rotation_x = 12

# --- MEDIAPIPE INIT ---
try:
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(max_num_hands=1)
except Exception as e:
    print("❌ MediaPipe error:", e)
    exit()

cap = cv2.VideoCapture(0)

# smoothing buffers
bx, by, bs = deque(maxlen=5), deque(maxlen=5), deque(maxlen=7)

def avg(buffer, val):
    buffer.append(val)
    return sum(buffer) / len(buffer)

# --- MAIN LOOP ---
def update():
    world.update(drone.z)

    drone.velocity *= 0.92
    drone.position += drone.velocity * time.dt
    drone.spin()
    drone.particles()

    ret, img = cap.read()
    if not ret:
        return

    img = cv2.flip(img, 1)
    results = hands.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))

    if results.multi_hand_landmarks:
        lms = results.multi_hand_landmarks[0].landmark

        size = math.dist((lms[4].x, lms[4].y), (lms[20].x, lms[20].y))
        size = avg(bs, size)

        drone.speed = 100 + size * 2500

        x = avg(bx, (lms[0].x - 0.5) * 200)
        y = avg(by, (1 - lms[0].y) * 120)

        target = Vec3(clamp(x, -80, 80), clamp(y, 5, 80), drone.z + drone.speed)
        direction = target - drone.position
        direction.z = drone.speed * time.dt * 10

        drone.velocity += direction * 3 * time.dt

    cv2.imshow("Drone View", img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        application.quit()

app.run()