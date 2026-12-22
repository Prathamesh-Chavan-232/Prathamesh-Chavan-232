// Player movement for one fixed step (dt = 1/60 s). Units: pixels and seconds.
// game.js calls stepPlayer() to change velocity, then moves the player and resolves
// collisions itself (which sets p.onGround for the next step).

export const PHYS = {
  RUN: 90,          // top horizontal speed
  ACCEL: 900,       // how quickly you reach RUN while holding a direction
  FRICTION: 1100,   // how quickly you stop with no direction held
  GRAVITY: 900,
  MAX_FALL: 360,
  JUMP_V: 250,      // takeoff speed: peak height = JUMP_V^2 / (2 * GRAVITY) ≈ 35 px
  JUMP_CUT: 0.45,   // multiply vy by this when jump is released while still rising
  COYOTE: 0.08,     // seconds you may still jump after walking off a ledge
  BUFFER: 0.1,      // seconds a jump press is remembered before you land
  BOUNCE: 200,      // upward speed after stomping a slime (game.js uses it)
};

// p:     { vx, vy, onGround, coyote, buffer }   (coyote/buffer are timers you own, start at 0)
// input: { dir: -1 | 0 | 1, jumpPressed, jumpReleased }   (pressed/released: this step only)
export function stepPlayer(p, input, dt) {
  // TODO(you): replace this stiff placeholder with game feel, using the PHYS knobs:
  //   - accelerate vx toward input.dir * RUN, decelerate with FRICTION when dir is 0
  //   - coyote time: refill p.coyote while onGround, count it down in the air
  //   - jump buffer: set p.buffer on jumpPressed, count it down; jump when both > 0
  //   - variable height: on jumpReleased while rising, cut vy by JUMP_CUT
  //   - gravity, clamped to MAX_FALL
  p.vx = input.dir * PHYS.RUN;
  if (input.jumpPressed && p.onGround) p.vy = -PHYS.JUMP_V;
  p.vy = Math.min(p.vy + PHYS.GRAVITY * dt, PHYS.MAX_FALL);
}
