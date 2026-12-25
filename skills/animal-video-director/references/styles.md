# Seven visual styles

## A1 · 电影三维

Use warm practical lights against a cool distant plane. Build a readable silhouette before adding fur. A key light should sweep a turning head, cast shadows should anchor the feet, and a catchlight should follow the direction of gaze. Check pupil convergence in a two-eye close-up. Use one primary camera motivation per beat. Reserve the shallowest focus for the reveal. Keep the causal object sharp enough to identify.

For local 3D, copy examples/a1 into the episode workspace and adapt the geometry, acting, lighting and camera functions in theater.cpp. Keep named poses for each action and calculate positions in camera space. Render a low-cost range first. Check for popping at cuts, fur shimmer, falling weight, cloth drag, blink length and intersecting paws. Inspect both the near and far actor at the instant of concealment. The supplied local film is a condensed 10-second version. The separate cinema.json is a 32-second vertical production plan with five possible model takes. Never describe one as footage of the other.

## B2 · 彩色手绘

Set a clear ink hierarchy, colored shadows and a restricted value range behind the eyes. Choose one identifying accent that can cross warm and cool shots. Draw distinct anticipations, changes in silhouette, holds, impacts and delayed follow-through. Protect the shape of the skull when the cheeks swell. Hold the middle of the body stable while a paw makes contact. Set front and rear occlusion masks around a doorway.

For a new short, copy examples/b2 into the project. Inspect orchard.cpp for the character drawing, prop, layer, background, camera and performance functions. Write fresh action curves and pose drawings on a local timeline. Design a new obstacle and resolve it visibly. Test the segment at normal speed and inspect one frame before and after every handoff. When adding an illustrated scene, regenerate missing body views or draw them; do not animate by distorting a flat image. A camera move may reveal a room full of nuts only after the acting has made the audience curious.

## B4 · 像素剧场

Plan on a native grid, such as 384×216 for wide or 216×384 for portrait. Use blocks of midtone, a cool cast shadow, warm edge and one white highlight. Draw independent foot, eye, beak, scarf, hat and particle states. Compute physics in continuous space, then snap positions at draw time. Parallax offsets follow camera travel. A foot in its support phase keeps its place on the ice. Scale by whole numbers where possible. Export the supplied example in 1080p for a 5× grid.

For a new episode copy examples/b4/relay.py into the project. Inspect Relay, penguin, Fjord and render. Define a clear transition condition for each character. A queue reacts to the next character ahead. Another film might send a lost hat against the direction of movement or pass a lantern into darkness. Change the rule, spacing, action and camera. A palette or seed change alone is a variation of the existing film. For a vertical version recompose the path, positions and timing before rendering.

## Four portrait studies · 竖屏试拍

These original stills each open an eight-second storyboard. View the actual eight-second pilots using the sample links from styles. The boards describe intent. Check a fresh take on its own merits. Show the actual example image on request. For an exact study use --style-pilot and its code. For a different story use --style, then apply the visual rules below to a fresh composition. Preserve approved identity and wardrobe across a series. Inspect real movement before proposing extra shots.

### A2 · 超写实动物电影

[抓个正着](../examples/looks/A2.jpg) opens on a wet raccoon under a bakery shutter. The culprit tries to retreat with a pink doughnut still in its teeth. Let the front paw stop before the ears fold back. Keep the muzzle closed around the pastry during the optional internal line. The flashlight must catch on the wet fur and steel from the same direction.

For a new A2 film, spend the first second on something a real animal could do. Shoot at eye height with a practical light source, retain individual wet guard hairs, and hold enough depth to see paw pressure and the incriminating object together. Check real-time playback for a human smile, sliding toes, or light that moves independently of the subject. Try a river otter hiding a fish behind a transparent rock pool wall.

### B1 · 日系治愈动画

[伞往这边偏](../examples/looks/B1.jpg) pairs a Shiba with a wet kitten. One drop from the dog's exposed ear motivates two small steps by the kitten. Only then does the handle tilt, bringing both animals under the canopy. Keep the grip at the muzzle and the reflections tied to each footfall. This pilot intentionally leaves captions empty. Finish with --wordless and authorized rain, steps and receding train sound, without --captioned unless requested.

For a new B1 film, use painted skies and distant planes, soft colored contours and stepped cel poses. Anchor the light across redrawn views. Let one quiet environmental change cause an animal to make room for another. Keep secondary motion on a different rhythm from the acting. Reject texture boil, melting limbs or a wallpaper pan with rain on top. Try a sparrow turning a sunflower head to shelter its sleeping neighbor.

### A5 · 微缩世界摄影

[方糖救援队](../examples/looks/A5.jpg) puts the mouse, line, rescue ring and cube in a single field of view. The ring catches the cube before the mouse pulls. The spoon tips under tension and springs back on release. Watch the rope endpoints from first frame through landing. Keep the call high to protect the lower-right rescue. In the filmed pilot the sugar slipped away. Call to the cube before the loss, then leave the empty rope without an explanation.

For a new A5 film choose a familiar item as the scale reference and make one material property drive the action. Use side light to reveal tiny stitches, pores or a meniscus. Focus the critical joint and the moving object together. Reject a cut that conceals the actual transfer or changes the scale of a prop. Try a field mouse lowering a cherry on a dental floss pulley over a kitchen sink.

### A6 · 史诗奇幻电影

[最后一班云鲸](../examples/looks/A6.jpg) begins with the whale already at the cliff. Let its near fin bridge the last gap. Settle it before the fox places its paw. The glow must travel out from the touch, leaving the final silhouette visible. The pilot plays without the fox narrating the contact. Let the water and music finish the gesture. Check skyline continuity, locked terrain on the moving back and the delay in the falling water.

For a new A6 film stage one small, readable choice inside an immense landscape. Anchor scale with two landmarks, distant haze and a near silhouette. One wind drives fur, cloth and mist with different inertia. The largest body moves the least. Avoid spectacle that hides the moment of choice. Try a mountain ibex tapping a single hoof to wake a glacier-sized sleeping bird.

## Originality test

Can the audience name the event that made this specific animal move? Would a viewer still understand it without captions? Does the new brief change the action as well as the art? If any answer is no, repair that part in the working project. Avoid logo intros, text cards, edge wipes, endless zooms and unrelated spectacle.
