# Production notes for the three styles

## A1 · 电影三维

Use warm practical lights against a cool distant plane. Build a readable silhouette before adding fur. A key light should sweep a turning head, cast shadows should anchor the feet, and a catchlight should follow the direction of gaze. Check pupil convergence in a two-eye close-up. Use one primary camera motivation per beat. Reserve the shallowest focus for the reveal. Keep the causal object sharp enough to identify.

For local 3D, copy examples/a1 into the episode workspace and adapt the geometry, acting, lighting and camera functions in theater.cpp. Keep named poses for each action and calculate positions in camera space. Render a low-cost range first. Check for popping at cuts, fur shimmer, falling weight, cloth drag, blink length and intersecting paws. Inspect both the near and far actor at the instant of concealment. The supplied local film is a condensed 10-second version. The separate cinema.json is a 32-second vertical production plan with five possible model takes. Never describe one as footage of the other.

## B2 · 彩色手绘

Set a clear ink hierarchy, colored shadows and a restricted value range behind the eyes. Choose one identifying accent that can cross warm and cool shots. Draw distinct anticipations, changes in silhouette, holds, impacts and delayed follow-through. Protect the shape of the skull when the cheeks swell. Hold the middle of the body stable while a paw makes contact. Set front and rear occlusion masks around a doorway.

For a new short, copy examples/b2 into the project. Inspect orchard.cpp for the character drawing, prop, layer, background, camera and performance functions. Write fresh action curves and pose drawings on a local timeline. Design a new obstacle and resolve it visibly. Test the segment at normal speed and inspect one frame before and after every handoff. When adding an illustrated scene, regenerate missing body views or draw them; do not animate by distorting a flat image. A camera move may reveal a room full of nuts only after the acting has made the audience curious.

## B4 · 像素剧场

Plan on a native grid, such as 384×216 for wide or 216×384 for portrait. Use blocks of midtone, a cool cast shadow, warm edge and one white highlight. Draw independent foot, eye, beak, scarf, hat and particle states. Compute physics in continuous space, then snap positions at draw time. Parallax offsets follow camera travel. A foot in its support phase keeps its place on the ice. Scale by whole numbers where possible. Export the supplied example in 1080p for a 5× grid.

For a new episode copy examples/b4/relay.py into the project. Inspect Relay, penguin, Fjord and render. Define a clear transition condition for each character. A queue reacts to the next character ahead. Another film might send a lost hat against the direction of movement or pass a lantern into darkness. Change the rule, spacing, action and camera. A palette or seed change alone is a variation of the existing film. For a vertical version recompose the path, positions and timing before rendering.

## Originality test

Can the audience name the event that made this specific animal move? Would a viewer still understand it without captions? Does the new brief change the action as well as the art? If any answer is no, repair that part in the working project. Avoid logo intros, text cards, edge wipes, endless zooms and unrelated spectacle.
