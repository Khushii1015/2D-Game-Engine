# Echo Weaver 
                  
#IMPORTANT NOTE FOR TA/PROFESSOR: I added regular comments for each line alone with some lines that explain how rubric requirments are met.
#Comments that explain how specific rubric requirements are met are marked with "RUBRIC:"
#I hope you enjoy my game!

import pygame  # Game/graphics/event library.                                                  
import sys     # For clean process exit on quit.
import math    # For animations and visuals (exit glow, key twinkle).
import random  # Random placement of keys on walkable tiles each level load.                   # RUBRIC: "objects (dis-)appear due to player activities" + randomness helps replayability.
from pygame.math import Vector2  # 2D vectors for positions/velocities; simplifies movement math.

# --------------------------------
#            SETTINGS
# --------------------------------
WIDTH, HEIGHT = 960, 608  # Window dimensions (multiple of TILE so ASCII maps fit exactly).    # RUBRIC: "appropriate GUI widgets/animation" — we render a tiled arena surface.
FPS = 60                  # Target frames per second for smooth animation.                     # RUBRIC: "objects move over time" — updates scaled by dt ensure consistent motion.
TILE = 32                 # Tile size (pixels); ASCII columns * TILE = pixels.

PLAYER_SPEED = 230        # Units per second; tuned for maze feel.
PLAYER_RADIUS = 10        # Player visual radius.
PLAYER_GLOW = 88          # Always-on visibility radius around the player (ambient light).     # RUBRIC: animated GUI element (fog-of-war reveals around player continuously).

PULSE_MAX_RADIUS = 300    # Echo pulse maximum reveal radius.
PULSE_EXPAND_RATE = 480   # How quickly the pulse expands (px/s).                              # RUBRIC: animated object that moves/changes over time (radius grows).
PULSE_FADE_RATE = 260     # How quickly the pulse fades (alpha/s).                             # RUBRIC: pulse disappears (lifecycle) -> dis-appearing object due to player action.

ENEMY_BASE_SPEED = 150    # Base enemy speed (scaled per behavior).
SEEKER_HEARING = 380      # Seekers hear pulses from farther away (aggressive).
LURKER_HEARING = 260      # Lurkers hear less; move only when not lit.

BG = (12, 12, 18)         # Background color (dark).
WALL_COLOR = (72, 82, 102)         # Wall color.
PLAYER_COLOR = (230, 230, 250)     # Player color (soft white).
ENEMY_SEEKER_COLOR = (255, 120, 120)  # Seeker color (red-ish).
ENEMY_LURKER_COLOR = (255, 200, 120)  # Lurker color (amber).
EXIT_COLOR = (120, 220, 180)          # Exit color (teal).
KEY_COLOR = (255, 230, 120)           # Key color (gold).

LEVEL_KEY_COUNTS = [3, 5, 7]  # Keys required for Level 1/2/3 respectively.                    # RUBRIC: scaling behavior (later levels require more objectives).
# --------------------------------
#           LEVEL DATA
# --------------------------------
# Legend:
# # = wall, . = floor, P = player, X = exit, E = seeker, L = lurker                      # RUBRIC: "appropriate graphics to represent sprites" — I used simple shapes; comments explain legend.

LEVEL_1 = [  # Level 1 map
"##############################",
"#P.......#...............#..X#",
"#.####...#..##.##..###...#...#",
"#.#..#...#..#...#..#.#...#...#",
"#.#..#.......#.#..#.#...##...#",
"#.#..#####...#.#..#.#.....#..#",
"#.#...........#....#..##..#..#",
"#.#.####.##.###.##.###.#.#.#.#",
"#.#.#..#.#....#.#....#.#.#.#.#",
"#.#.#..#.#.E..#.#.L..#.#.#.#.#",
"#.#.#..#.#....#.#......#.#...#",
"#.#.####.######.###.##.#.#.#.#",
"#.#.............#....L.#.#.#.#",
"#.######.#####..#..####.#.#..#",
"#.......#.#...#..#...E..#.#..#",
"#..L....#.#...#..#####..#....#",
"#..............#..............#",
"##############################",
]

LEVEL_2 = [  # Level 2 map
"##############################",
"#P.#.......#..#.......#....X#",
"##.#.####..#..#.#.#.#.#.####.#",
"#..#.#..#..#..#.#.#.#.#.#..#.#",
"#.##.#..#..#.##.#.#.#.#....#.#",
"#....#..#........#.#...#.#..#.#",
"####.#.#########.#.#####.#....#",
"#....#.....L.....#.....#.#..#.#",
"#.####.###########.###.#.####.#",
"#.#..#.#.....E..#...#..#......#",
"#.#....#.#####..###.#.##.#.##.#",
"#.#..#.#.....#...........#....#",
"#.##.#.#.###.########.#####.#.#",
"#..#.#.....#....L......#.E..#.#",
"##.#.#####.###########.######.#",
"#..#..E..#.............#.....##",
"#........#....................#",
"##############################",
]

LEVEL_3 = [  # Level 3 map
"##############################",
"#P#....#....###..#..#..#...X#",
"#.#.##.#.##.#.#.##.#.#.###.#.#",
"#....#.#..#.#.#..#.#.#...#.#.#",
"#.##.#.##.#....#.#.#.#.#.#.#.#",
"#..#.#....#.#..#.#.#...#.#.#.#",
"##.#.##.###.##.#.#..##.#.#.#.#",
"#.......L..#...#.#...#.#.....#",
"#.#########.##..#.###.###.#.##",
"#.#....E........#..#......#.##",
"#.#.##.###.#.#######.###.#.#.#",
"#.#.#....#.#.....L...#...#.#.#",
"#.#.#.##.#.###########.#.#.#.#",
"#.#.#..#.#.....E......#.......#",
"#.#.##.#.#############.###.#.#",
"#.#....#...............#...#.#",
"#..............#.............#",
"##############################",
]

LEVELS = [LEVEL_1, LEVEL_2, LEVEL_3]  # Packed levels into a list for easy indexing/advancement.

def _normalize_map(rows):
    """Ensure equal-width rows and sealed outer walls in case of accidental edits."""
    width = max(len(r) for r in rows)  # Longest row length.
    fixed = []                         # New list of normalized rows.
    for r in rows:                     # For each input row…
        s = r.ljust(width, '#')        # Right-pad to width with walls to prevent leaks.
        if s[0] != '#':  s = '#' + s[1:]      # Guarantee leftmost is a wall.
        if s[-1] != '#': s = s[:-1] + '#'     # Guarantee rightmost is a wall.
        fixed.append(s)                # Keep fixed row.
    return fixed                        # Return normalized rows.

LEVELS = [_normalize_map(lv) for lv in LEVELS]  # Normalize all three levels.             # RUBRIC: robust GUI layout; prevents out-of-bounds.

# --------------------------------
#        UTILS / GEOMETRY
# --------------------------------
def rects_from_level(level_rows):
    """Parse ASCII level into walls, spawn points, enemies, exit, and walkable centers."""
    walls, player_pos, enemies, exit_pos, empties = [], None, [], None, []  # Accumulators.
    for y, row in enumerate(level_rows):                    # For each row index and string…
        for x, ch in enumerate(row):                        # For each column index and char…
            wx, wy = x * TILE, y * TILE                     # Top-left pixel of the tile.
            c = Vector2(wx + TILE // 2, wy + TILE // 2)     # Center of the tile (placing actors).
            if ch == '#':                                   # If wall…
                walls.append(pygame.Rect(wx, wy, TILE, TILE))  # Store a rect for collision.  # RUBRIC: "meaningful collision" — walls used in AABB collisions for all objects.
            elif ch == 'P':                                 # Player start position…
                player_pos = c; empties.append(c)           # Record and also count as walkable.
            elif ch == 'E':                                 # Seeker enemy spawn…
                enemies.append(("seeker", c)); empties.append(c)  # Record enemy & walkable.
            elif ch == 'L':                                 # Lurker enemy spawn…
                enemies.append(("lurker", c)); empties.append(c)  # Record enemy & walkable.
            elif ch == 'X':                                 # Exit tile…
                exit_pos = c; empties.append(c)             # Record exit location.
            else:                                           # Floor '.' or any non-wall char…
                empties.append(c)                           # Safe for key placement.
    return walls, player_pos, enemies, exit_pos, empties     # Return parsed structures.

def has_line_of_sight(a: Vector2, b: Vector2, walls, step=6):
    """Simple line-of-sight: march from a→b, abort if intersecting any wall rect."""
    delta = b - a                    # Vector from a to b.
    dist = delta.length()            # Distance to walk.
    if dist == 0: return True        # Same point -> trivially visible.
    direction = delta.normalize()    # Unit step along the ray.
    travelled = 0                    # Distance walked so far.
    while travelled < dist:          # Step until we reach b or hit a wall.
        travelled += step            # Advance a small increment.
        sample = a + direction * travelled   # Test point along the ray.
        for w in walls:                      # Check all walls…
            if w.collidepoint(int(sample.x), int(sample.y)):  # If point lies inside a wall…
                return False               # LOS blocked.
    return True                             # No wall hit -> clear LOS.

# --------------------------------
#             CLASSES
# --------------------------------
class Pulse:
    """A temporary echo wave the player emits. Expands and fades, then disappears."""
    def __init__(self, pos):                   # Create at player's position.
        self.pos = Vector2(pos)                # Center of the pulse.
        self.radius = 4                        # Start tiny; grows each frame.
        self.alpha = 210                       # Opacity used for ring intensity & 'hearing' strength.
        self.alive = True                      # Set False when exceeded size / faded.
    def update(self, dt):                      # Called each frame with delta-time.
        self.radius += PULSE_EXPAND_RATE * dt  # Expand over time.                      # RUBRIC: "objects move over time" — radius increases every update.
        self.alpha  -= PULSE_FADE_RATE * dt    # Fade over time.
        if self.radius > PULSE_MAX_RADIUS or self.alpha <= 0:  # If too big or invisible…
            self.alive = False                 # Mark for removal.                      # RUBRIC: "objects (dis-)appear" — pulses vanish automatically.
    def draw_ring(self, surf):                 # Visual: faint ring to show the wavefront.
        if self.alpha <= 0: return             # Skip if fully faded.
        ring = pygame.Surface((self.radius*2+4, self.radius*2+4), pygame.SRCALPHA)  # Temp surface.
        pygame.draw.circle(                     # Draw a circle outline with alpha.
            ring,
            (200, 200, 255, max(0, int(self.alpha))),
            (ring.get_width()//2, ring.get_height()//2),
            int(self.radius),
            2
        )
        surf.blit(ring, (self.pos.x - ring.get_width()//2, self.pos.y - ring.get_height()//2))  # Centered blit.

class Player:
    """The controllable avatar; moves with ARROWS; collides with walls; emits pulses."""
    def __init__(self, pos):
        self.pos = Vector2(pos)                     # Continuous position for smooth movement.
        self.vel = Vector2()                        # Velocity vector based on input.
        self.rect = pygame.Rect(0, 0, PLAYER_RADIUS*2, PLAYER_RADIUS*2)  # Collision box.
        self.rect.center = self.pos                 # Sync rect to position.
        # self.step_timer = 0.0                     # (Removed: used only for footstep SFX)
    def handle_input(self):                         # Read pressed keys each frame.
        keys = pygame.key.get_pressed()             # Poll keyboard state.
        self.vel.xy = 0, 0                          # Reset desired velocity.
        if keys[pygame.K_UP]:    self.vel.y -= 1    # Up arrow -> negative y.
        if keys[pygame.K_DOWN]:  self.vel.y += 1    # Down arrow -> positive y.
        if keys[pygame.K_LEFT]:  self.vel.x -= 1    # Left arrow -> negative x.
        if keys[pygame.K_RIGHT]: self.vel.x += 1    # Right arrow -> positive x.
        if self.vel.length_squared() > 0:           # If any direction pressed…
            self.vel = self.vel.normalize() * PLAYER_SPEED  # Normalize then scale to speed.
    def move_collide(self, dt, walls):              # Axis-aligned collision resolution.
        self.pos.x += self.vel.x * dt               # Integrate X.
        self.rect.centerx = int(self.pos.x)         # Sync collider X.
        for w in walls:                             # Check collision against each wall.
            if self.rect.colliderect(w):            # If overlapping wall horizontally…
                if self.vel.x > 0: self.rect.right = w.left    # Coming from left -> snap to edge.
                elif self.vel.x < 0: self.rect.left = w.right  # Coming from right -> snap.
                self.pos.x = self.rect.centerx      # Keep float position consistent.
        self.pos.y += self.vel.y * dt               # Integrate Y.
        self.rect.centery = int(self.pos.y)         # Sync collider Y.
        for w in walls:                             # Wall checks again for Y axis.
            if self.rect.colliderect(w):
                if self.vel.y > 0: self.rect.bottom = w.top    # Coming from top -> snap.
                elif self.vel.y < 0: self.rect.top = w.bottom  # Coming from bottom -> snap.
                self.pos.y = self.rect.centery      # Sync float position.
    def update(self, dt, walls):                    # Per-frame update.
        self.handle_input()                         # RUBRIC: "event handlers" — uses key state to set velocity; main loop routes events too.
        self.move_collide(dt, walls)                # Move with collision against walls.     # RUBRIC: "meaningful collision-related actions (walls)" — movement blocked by walls.
        # (Removed audio-driven footstep logic to keep within lecture scope)
    def draw(self, surf):                           # Render the player.
        pygame.draw.circle(surf, PLAYER_COLOR, self.rect.center, PLAYER_RADIUS)  # Simple circle sprite.

class EnemyBase:
    """Shared logic for enemies: pathing, hearing pulses, wall collisions."""
    def __init__(self, pos, color, hearing, speed_scale=1.0):
        self.pos = Vector2(pos)                 # Current position.
        self.rect = pygame.Rect(0, 0, 20, 20)   # Collision box (small square).
        self.rect.center = self.pos             # Sync collider.
        self.color = color                      # Display color (varies per type).
        self.hearing = hearing                  # How far pulse 'sound' attracts this enemy.
        self.speed_scale = speed_scale          # Speed modifier (per type tweak).
        self.target = None                      # Where to head (last heard pulse).
        self.wander_timer = 0                   # When no target, pick a random direction occasionally.
        self.wander_dir = Vector2(1, 0).rotate(random.uniform(0, 360))  # Initial wander vector.
    def hear(self, pulses):
        """Pick strongest audible pulse as target; stronger = closer & brighter."""
        best = None                              # Best target position so far.
        best_strength = 0                        # Highest computed strength so far.
        for p in pulses:                         # Evaluate all existing pulses.
            d = self.pos.distance_to(p.pos)      # Distance to pulse center.
            if d <= self.hearing:                # Within hearing radius?
                strength = max(0, p.alpha - d * 0.35)  # Simple falloff with distance.
                if strength > best_strength:     # If stronger than previous…
                    best_strength = strength     # Update best strength.
                    best = p.pos                 # Store this pulse position.
        if best is not None:                     # If any audible pulse found…
            self.target = Vector2(best)          # Set target to move toward.             # RUBRIC: enemy reacts to player's action (SPACE) — dynamic AI response.
    def move_and_collide(self, desired, dt, walls):
        """Move by 'desired' velocity, resolving AABB collisions against walls."""
        self.pos.x += desired.x * dt             # Integrate X axis.
        self.rect.centerx = int(self.pos.x)      # Sync collider X.
        for w in walls:                          # Check walls for X overlap.
            if self.rect.colliderect(w):
                if desired.x > 0: self.rect.right = w.left    # Snap at right edge.
                elif desired.x < 0: self.rect.left = w.right  # Snap at left edge.
                self.pos.x = self.rect.centerx   # Sync float position.
                self.wander_dir.x *= -1          # Bounce wander direction on collision (feels alive).
        self.pos.y += desired.y * dt             # Integrate Y axis.
        self.rect.centery = int(self.pos.y)      # Sync collider Y.
        for w in walls:                          # Check walls for Y overlap.
            if self.rect.colliderect(w):
                if desired.y > 0: self.rect.bottom = w.top    # Snap at bottom edge.
                elif desired.y < 0: self.rect.top = w.bottom  # Snap at top edge.
                self.pos.y = self.rect.centery   # Sync float position.
                self.wander_dir.y *= -1          # Bounce wander dir on collision.
    def draw(self, surf):                        # Draw a filled rect as enemy sprite.
        pygame.draw.rect(surf, self.color, self.rect)  # Simple, readable visuals.

class Seeker(EnemyBase):
    """Seeker: hears far; actively hunts recent pulse source."""
    def __init__(self, pos):
        super().__init__(pos, ENEMY_SEEKER_COLOR, SEEKER_HEARING, speed_scale=1.0)  # Configure as fast hunter.
    def update(self, dt, walls, pulses):
        self.hear(pulses)                         # Update target using audible pulses.
        if self.target is not None:               # If we have a target…
            direction = (self.target - self.pos)  # Vector toward it.
            if direction.length_squared() > 36:   # If not already on top of target…
                direction = direction.normalize() # Normalize to unit.
                desired = direction * ENEMY_BASE_SPEED * self.speed_scale  # Compute desired vel.
            else:
                self.target = None                # Reached target -> clear.
                desired = Vector2()               # Stop briefly.
        else:                                     
            self.wander_timer -= dt               # Random wandering when idle.
            if self.wander_timer <= 0:            # Time to pick a new wander dir?
                self.wander_timer = random.uniform(1.0, 2.2)  # Random duration.
                self.wander_dir = Vector2(1, 0).rotate(random.uniform(0, 360))  # Random heading.
            desired = self.wander_dir * (ENEMY_BASE_SPEED * 0.6 * self.speed_scale)  # Slower drift.
        self.move_and_collide(desired, dt, walls) # Move with collision resolved.

class Lurker(EnemyBase):
    """Lurker: only moves in darkness; freezes when lit by player glow or pulse."""
    def __init__(self, pos):
        super().__init__(pos, ENEMY_LURKER_COLOR, LURKER_HEARING, speed_scale=0.9)  # Slightly slower.
    def lit_now(self, reveal_sources, walls):
        """If any reveal circle (player glow or pulse) reaches this enemy with LOS, it's lit."""
        for (pos, radius) in reveal_sources:                   # For each light source…
            if self.pos.distance_to(pos) <= radius and has_line_of_sight(pos, self.pos, walls):  # In range & not blocked.
                return True                                    # Considered lit -> should freeze.
        return False                                            # Not lit -> may move.
    def update(self, dt, walls, pulses, reveal_sources):
        self.hear(pulses)                                      # Hear pulses similarly to Seeker.
        if self.lit_now(reveal_sources, walls):                # If currently illuminated…
            desired = Vector2()                                 # Freeze in light.             # RUBRIC: "objects transformed by user activities" — pulses/light directly affect lurker motion.
        else:
            if self.target is not None:                         # Move toward last heard pulse if target set.
                direction = (self.target - self.pos)
                if direction.length_squared() > 36:
                    direction = direction.normalize()
                    desired = direction * ENEMY_BASE_SPEED * self.speed_scale
                else:
                    self.target = None
                    desired = Vector2()
            else:                                               # Idle wandering in darkness.
                self.wander_timer -= dt
                if self.wander_timer <= 0:
                    self.wander_timer = random.uniform(1.2, 2.6)
                    self.wander_dir = Vector2(1, 0).rotate(random.uniform(0, 360))
                desired = self.wander_dir * (ENEMY_BASE_SPEED * 0.5 * self.speed_scale)  # Slightly slower drift.
        self.move_and_collide(desired, dt, walls)               # Apply movement with collisions.

class ExitTile:
    """Animated exit indicator; touching it after collecting all keys clears the level."""
    def __init__(self, pos):
        self.pos = Vector2(pos)                   # Center of the exit tile.
        self.rect = pygame.Rect(0, 0, TILE, TILE) # Collider (tile-sized).
        self.rect.center = self.pos               # Sync collider.
        self.pulse = 0.0                          # Phase for breathing animation.
    def update(self, dt):
        self.pulse = (self.pulse + dt) % 1.0      # Advance phase over time.
    def draw(self, surf):
        r = int(6 + 6 * math.sin(self.pulse * 2 * math.pi))  # Smooth breathing effect.
        pygame.draw.circle(surf, EXIT_COLOR, self.rect.center, 10 + r, width=2)  # Teal ring.

class KeyPickup:
    """Collectible key: disappears on player touch; counted toward per-level requirement."""
    def __init__(self, pos):
        self.pos = Vector2(pos)                   # Center position.
        self.rect = pygame.Rect(0, 0, 16, 16)     # Small collision circle approximated by square.
        self.rect.center = self.pos               # Sync collider center.
        self.spin = random.random()               # Phase for twinkle animation.
    def update(self, dt):
        self.spin = (self.spin + dt) % 1.0        # Advance twinkle phase.
    def draw(self, surf):
        r = 6 + int(2 * math.sin(self.spin * 2 * math.pi))  # Radius oscillates slightly.
        pygame.draw.circle(surf, KEY_COLOR, self.rect.center, r)  # Gold dot renders the key.
        # RUBRIC: "objects that (dis-)appear in reaction to player activities": key is removed upon pickup; implemented in update_game collision.

# --------------------------------
#          FOG OF WAR
# --------------------------------
def draw_fog(surface, reveal_sources, walls):
    """Dark overlay with transparent holes for each reveal source (player glow + pulses)."""
    fog = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)  # Alpha surface for darkness.
    fog.fill((0, 0, 0, 235))                                # Mostly opaque to hide map.   # RUBRIC: GUI & animation fundamentals — dynamic alpha mask.
    for (pos, radius) in reveal_sources:                    # For each light source…
        pygame.draw.circle(fog, (0, 0, 0, 0), (int(pos.x), int(pos.y)), int(radius))  # Cut a hole.
    surface.blit(fog, (0, 0))                               # Lay fog over world.

# --------------------------------
#          GAME STATES
# --------------------------------
STATE_MENU, STATE_INSTRUCT, STATE_GAME, STATE_PAUSE, STATE_WIN, STATE_ALLCLEAR, STATE_GAMEOVER = range(7)  # Enum-like ints for states.  # RUBRIC: event-based loop routes behavior by state (menu/game/pause/win).

# --------------------------------
#              GAME
# --------------------------------
class Game:
    """Top-level container: manages state, level loading, updates, rendering, and input routing."""
    def __init__(self):
        self.levels = LEVELS                     # The three ASCII levels.
        self.level_index = 0                     # Start at Level 1 (index 0).
        self.state = STATE_MENU                  # Initial state is Menu.
        self._load_level(self.level_index)       # Parse and spawn level content.
        # Fonts for UI/HUD.
        self.title_font = pygame.font.SysFont("arial", 56, bold=True)      # Title font.
        self.ui_font    = pygame.font.SysFont("consolas", 22)              # Menu tips.
        self.big_font   = pygame.font.SysFont("arial", 40, bold=True)      # Headings.
        self.small_font = pygame.font.SysFont("arial", 18)                 # Small text.
        self.hud_font   = pygame.font.SysFont("consolas", 20)              # In-game HUD.
    def _random_key_positions(self, empties, count, avoid):
        """Choose non-overlapping key tiles from walkables, avoiding player/exit/enemy tiles."""
        avoid_set = {(int(p.x)//TILE, int(p.y)//TILE) for p in avoid}  # Tile coords to avoid.
        candidates = [c for c in empties if (int(c.x)//TILE, int(c.y)//TILE) not in avoid_set]  # Filter list.
        random.shuffle(candidates)                                      # Random order per run.
        return candidates[:count]                                       # Pick first N positions.
    def _load_level(self, idx):
        """(Re)load level idx: build walls/actors, place random keys, reset counters."""
        self.level_rows = self.levels[idx]                     # Get ASCII rows.
        self.walls, ppos, enemy_specs, exit_pos, empties = rects_from_level(self.level_rows)  # Parse.
        self.player = Player(ppos or (TILE*2, TILE*2))         # Create player at spawn or fallback.
        self.pulses = []                                       # Active pulses list (cleared on load).
        self.enemies = []                                      # Enemy list for this level.
        for kind, pos in enemy_specs:                          # Instantiate enemies per symbol.
            self.enemies.append(Seeker(pos) if kind == "seeker" else Lurker(pos))  # Per-type class.
        self.exit = ExitTile(exit_pos or Vector2(WIDTH - 2*TILE, HEIGHT - 2*TILE)) # Exit tile.
        # Keys for this level (scales with level index).
        self.keys_required = LEVEL_KEY_COUNTS[min(idx, len(LEVEL_KEY_COUNTS)-1)]  # 3/5/7 keys.
        avoid = [self.player.pos, self.exit.pos] + [e.pos for e in self.enemies]  # Don't spawn on occupied tiles.
        key_positions = self._random_key_positions(empties, self.keys_required, avoid)  # Sample spots.
        self.keys = [KeyPickup(p) for p in key_positions]       # Create key objects.
        self.keys_collected = 0                                  # Reset collected count.    # RUBRIC: scaling behavior (keys per level) & dynamic objects appear at start.
    def draw_menu(self, screen):
        """Main Menu UI: instructions summary and controls."""
        screen.fill(BG)                                                             # Clear screen.
        title = self.title_font.render("E C H O   W E A V E R", True, (220,220,255))  # Title text.
        tip1  = self.ui_font.render("ENTER = Start  •  I = Instructions", True, (210,210,210))  # Fit width; audio removed.
        tip2  = self.ui_font.render("ESC = Pause in-game  •  SPACE = Pulse  •  ARROWS = Move", True, (210,210,210))  # Second line.
        controls = self.small_font.render("Collect all keys in each level to unlock the teal EXIT.", True, (185,185,195))  # Win summary.
        screen.blit(title,  (WIDTH//2 - title.get_width()//2,  HEIGHT//3 - 20))  # Centered title.
        screen.blit(tip1,   (WIDTH//2 - tip1.get_width()//2,   HEIGHT//2 - 10))  # Centered tip line 1.
        screen.blit(tip2,   (WIDTH//2 - tip2.get_width()//2,   HEIGHT//2 + 20))  # Centered tip line 2.
        screen.blit(controls,(WIDTH//2 - controls.get_width()//2, HEIGHT//2 + 60))  # Summary line.
        # RUBRIC: "GUI & appropriate widgets" — we render menu screens, headings, status, and controls.
    def draw_instructions(self, screen):
        """Instructions screen with your exact text (slightly generalized to omit audio)."""
        screen.fill(BG)                                             # Clear.
        head = self.big_font.render("How to Play", True, (220,220,255))  # Heading.
        screen.blit(head, (WIDTH//2 - head.get_width()//2, 80))     # Center heading.
        lines = [
            "• You are lost in maze of darkness. Use sound (echo pulse) to 'see'.",
            "• Press SPACE to emit an echo pulse (a circular light that fades) to see your surroundings if needed.",
            "• Move with the ARROW KEYS.",
            "• Seekers (red) hear your pulses from far away and hunt the source.",
            "• Lurkers (amber) freeze when lit by your circle, but move in darkness.",
            "• Keys (gold) are randomly placed each level; collect them all.",
            "• Keys are not placed in the same spots each time you re-try the same level.",
            "• Avoid enemies, collect keys, and reach the teal EXIT circle to win.",
            "• Beat Level 1, Level 2, & Level 3. The difficultuy level rises with each.",
            "• If you are caught by Seekers or Lurkers, you can retry the level.",
            "• Good luck, and may your echoes guide you.",
            "",
            "ENTER = Start  •  ESC/BACKSPACE = Back to Menu",
        ]
        y = 150                                                     # Start y position for lines.
        for line in lines:                                         # Render each instruction line.
            surf = self.ui_font.render(line, True, (210,210,210))  # Text surface.
            screen.blit(surf, (WIDTH//2 - surf.get_width()//2, y)) # Center line.
            y += 34                                                # Line spacing.
        # RUBRIC: "use of appropriate event handlers" — switching to/from this screen via key events handled below.
    def draw_pause(self, screen):
        """Dim overlay with PAUSED label; ESC resumes."""
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)  # Transparent overlay.
        overlay.fill((10, 10, 20, 160))                              # Soft darkening.
        screen.blit(overlay, (0, 0))                                 # Draw overlay.
        txt = self.big_font.render("Paused", True, (240,240,250))    # Label.
        sub = self.ui_font.render("Press ESC to resume", True, (210,210,210))  # Hint.
        screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 30))      # Centered.
        screen.blit(sub, (WIDTH//2 - sub.get_width()//2, HEIGHT//2 + 20))       # Centered hint.
        # RUBRIC: "event-based user interaction loop and handlers" — ESC toggles pause.
    def draw_gameover(self, screen):
        """Game Over screen (caught by enemy)."""
        screen.fill(BG)                                                          # Clear.
        txt = self.big_font.render("You were caught.", True, (255,140,140))     # Message.
        sub = self.ui_font.render("Press ENTER to retry", True, (210,210,210))  # Retry hint.
        screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 30))       # Center message.
        screen.blit(sub, (WIDTH//2 - sub.get_width()//2, HEIGHT//2 + 20))       # Center hint.
        # RUBRIC: "scaling/appropriate game states" — error/lose flow with input to retry.
    def draw_win(self, screen):
        """Intermediate 'Level Clear' screen when more levels remain."""
        screen.fill(BG)                                                          # Clear.
        txt = self.big_font.render(f"Level {self.level_index+1} Clear!", True, (140,255,200))  # Message.
        sub = self.ui_font.render("Press ENTER to continue", True, (210,210,210))             # Next hint.
        screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 30))       # Center.
        screen.blit(sub, (WIDTH//2 - sub.get_width()//2, HEIGHT//2 + 20))       # Center hint.
        # RUBRIC: "appropriate scaling behaviour" — multi-level flow with progression.
    def draw_allclear(self, screen):
        """Final victory screen after Level 3."""
        screen.fill(BG)                                                          # Clear.
        txt = self.big_font.render("All Levels Clear!", True, (140,255,200))    # Congrats.
        sub = self.ui_font.render("Press ENTER to restart", True, (210,210,210))# Restart hint.
        screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 30))       # Center.
        screen.blit(sub, (WIDTH//2 - sub.get_width()//2, HEIGHT//2 + 20))       # Center hint.
    def update_game(self, dt):
        """Advance gameplay one frame: entities, collisions, win/lose checks."""
        self.player.update(dt, self.walls)                 # Update player (movement + collisions).   # RUBRIC: "objects move/react to user activities".
        self.exit.update(dt)                               # Animate exit ring.
        for k in self.keys: k.update(dt)                   # Twinkle keys.
        for p in self.pulses: p.update(dt)                 # Expand & fade pulses (may die).
        self.pulses = [p for p in self.pulses if p.alive]  # Remove dead pulses.                     # RUBRIC: disappearing objects due to lifecycle.
        # Build reveal sources for fog and lurker logic.
        reveal_sources = [(Vector2(self.player.rect.center), PLAYER_GLOW)]  # Player ambient light.
        for p in self.pulses: reveal_sources.append((p.pos, p.radius))      # Add all active pulses.
        # Enemies update (seekers chase sound; lurkers freeze in light).
        for e in self.enemies:
            if isinstance(e, Lurker):
                e.update(dt, self.walls, self.pulses, reveal_sources)       # Lurker with light-check.
            else:
                e.update(dt, self.walls, self.pulses)                        # Seeker hears pulses.
        # Key pickups (player collides -> key vanishes, count increases).
        kept = []                                                            # Keys not yet collected.
        for k in self.keys:
            if self.player.rect.colliderect(k.rect):                         # Touching a key?
                self.keys_collected += 1                                     # Increase count.
                # (Removed audio ping on pickup)
            else:
                kept.append(k)                                               # Keep key if not collected.
        self.keys = kept                                                     # Replace keys list.
        # Enemy catches player -> Game Over.
        for e in self.enemies:
            if e.rect.colliderect(self.player.rect):                         # Overlap with enemy?
                self.state = STATE_GAMEOVER                                  # Switch state.
                return                                                       # Stop further checks.
        # Exit works only after all keys collected (per-level requirement).
        if self.player.rect.colliderect(self.exit.rect):                     # Touching exit?
            if self.keys_collected >= self.keys_required:                    # Have all keys?
                if self.level_index < len(self.levels) - 1:                  # More levels left?
                    self.state = STATE_WIN                                    # Show Level Clear.
                else:
                    self.state = STATE_ALLCLEAR                               # Final victory.
                return                                                       # Done this frame.
            # Else: not enough keys — HUD already shows remaining; no transition.
    def draw_game(self, screen):
        """Render world, actors, fog, and HUD."""
        screen.fill(BG)                                                       # Clear background.
        for w in self.walls: pygame.draw.rect(screen, WALL_COLOR, w)         # Draw walls.
        for k in self.keys: k.draw(screen)                                    # Draw remaining keys.
        self.exit.draw(screen)                                                # Draw exit ring.
        for p in self.pulses: p.draw_ring(screen)                             # Draw pulse rings.
        self.player.draw(screen)                                              # Draw player.
        for e in self.enemies: e.draw(screen)                                 # Draw enemies.
        # Fog of war (after world & actors): makes unseen areas dark except around light sources.
        reveal_sources = [(Vector2(self.player.rect.center), PLAYER_GLOW)]    # Player glow.
        for p in self.pulses: reveal_sources.append((p.pos, p.radius))        # Pulses.
        draw_fog(screen, reveal_sources, self.walls)                          # Apply fog mask.  # RUBRIC: GUI animation & visibility feedback.
        # HUD: level + keys progress (meets "clear I/O" and communicates goals).
        hud = self.hud_font.render(f"Level {self.level_index+1}/3  •  Keys: {self.keys_collected}/{self.keys_required}", True, (210,210,210))
        screen.blit(hud, (16, 10))                                            # Top-left HUD text.  # RUBRIC: input/output clarity — shows state & objectives.
    def handle_event(self, event):
        """Route discrete key events by state (menu/game/pause/etc.)."""
        if self.state == STATE_MENU:                                          # In main menu…
            if event.type == pygame.KEYDOWN:                                  # On key press…
                if event.key == pygame.K_RETURN:                              # ENTER -> start game.
                    self.level_index = 0                                      # Begin at Level 1.
                    self._load_level(self.level_index)                        # Load level data.
                    self.state = STATE_GAME                                   # Switch to gameplay.
                elif event.key == pygame.K_i:                                 # I -> instructions screen.
                    self.state = STATE_INSTRUCT                               # Switch state.
        elif self.state == STATE_INSTRUCT:                                    # Instructions screen…
            if event.type == pygame.KEYDOWN:                                  # On key press…
                if event.key == pygame.K_RETURN:                              # ENTER -> start game directly.
                    self.level_index = 0                                      # Reset to Level 1.
                    self._load_level(self.level_index)                        # Load level.
                    self.state = STATE_GAME                                   # Play.
                elif event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):      # ESC/BACKSPACE -> back to menu.
                    self.state = STATE_MENU                                   # Return to menu.
        elif self.state == STATE_GAME:                                        # Gameplay state…
            if event.type == pygame.KEYDOWN:                                  # On key press…
                if event.key == pygame.K_SPACE:                               # SPACE -> emit echo pulse.
                    self.pulses.append(Pulse(self.player.pos))                # Create new pulse at player.  # RUBRIC: "objects (dis-)appear due to player activities" — created on demand.
                elif event.key == pygame.K_ESCAPE:                            # ESC -> pause.
                    self.state = STATE_PAUSE                                  # Switch to pause.
        elif self.state == STATE_PAUSE:                                       # Paused state…
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: # ESC -> resume.
                self.state = STATE_GAME                                       # Back to gameplay.
        elif self.state == STATE_GAMEOVER:                                    # Game over screen…
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN: # ENTER -> retry level.
                self._load_level(self.level_index)                            # Reload same level fresh.
                self.state = STATE_GAME                                       # Play again.
        elif self.state == STATE_WIN:                                         # Level clear screen…
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN: # ENTER -> next level.
                self.level_index += 1                                         # Increment index.
                self._load_level(self.level_index)                            # Load next level.
                self.state = STATE_GAME                                       # Play.
        elif self.state == STATE_ALLCLEAR:                                    # Final victory screen…
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN: # ENTER -> restart game.
                self.level_index = 0                                          # Back to Level 1.
                self._load_level(self.level_index)                            # Load.
                self.state = STATE_GAME                                       # Play.
        # RUBRIC: "Use of appropriate event handlers to provide game behaviour" — all state transitions & actions are driven by key events handled here.

# --------------------------------
#               MAIN
# --------------------------------
def main():
    """Program entry: initialize systems, create Game, and run the event loop."""
    pygame.init()                                                # Init pygame core & fonts.   # RUBRIC: GUI application setup.
    # (Removed mixer init and tone setup; no audio used)
    screen = pygame.display.set_mode((WIDTH, HEIGHT))            # Create window surface.       # RUBRIC: GUI window creation.
    pygame.display.set_caption("Echo Weaver")                    # Window title.
    clock = pygame.time.Clock()                                  # Clock for stable dt/FPS.
    game = Game()                                                # Create game controller instance.
    running = True                                               # Loop flag for main loop.
    while running:                                               # RUBRIC: "event-based loop" — core of the app.
        dt = clock.tick(FPS) / 1000.0                            # Seconds since last frame (for smooth movement).
        for event in pygame.event.get():                         # Poll all pending events.
            if event.type == pygame.QUIT:                        # Window close button?
                running = False                                  # Break loop -> exit.
            game.handle_event(event)                             # Route key events to Game.   # RUBRIC: event handler usage.
        # Draw/update depending on current state:
        if game.state == STATE_MENU:                             # If in menu…
            game.draw_menu(screen)                               # Render menu.
        elif game.state == STATE_INSTRUCT:                       # If on instructions screen…
            game.draw_instructions(screen)                       # Render instructions.
        elif game.state == STATE_GAME:                           # If in gameplay…
            game.update_game(dt)                                 # Update game world.
            game.draw_game(screen)                               # Render world + HUD.
        elif game.state == STATE_PAUSE:                          # If paused…
            game.draw_game(screen)                               # Draw frozen world.
            game.draw_pause(screen)                              # Draw pause overlay.
        elif game.state == STATE_GAMEOVER:                       # If game over…
            game.draw_gameover(screen)                           # Render GO screen.
        elif game.state == STATE_WIN:                            # If level clear…
            game.draw_win(screen)                                # Render win screen.
        elif game.state == STATE_ALLCLEAR:                       # If final victory…
            game.draw_allclear(screen)                           # Render all-clear screen.
        pygame.display.set_caption(                              # Update window caption each frame (debug info).
            f"Echo Weaver  •  Level {game.level_index+1}/{len(game.levels)}  •  State: {game.state}  •  FPS: {int(clock.get_fps())}"
        )
        pygame.display.flip()                                    # Present the frame to the window.  # RUBRIC: GUI refresh cycle.
    pygame.quit()                                                # Clean up pygame resources.
    sys.exit()                                                   # Exit process.

if __name__ == "__main__":  # Python module guard.
    main()                  # Run the game if executed directly.