# Twelve visual styles

Use 16:9 or 9:16 for a custom film in any style. The ratios below describe the supplied examples. Compose each view around the action and check the extremities of the movement before shooting.

## A1 · 电影三维

Use warm practical lights against a cool distant plane. Build a readable silhouette before adding fur. A key light should sweep a turning head, cast shadows should anchor the feet, and a catchlight should follow the direction of gaze. Check pupil convergence in a two-eye close-up. Use one primary camera motivation per beat. Reserve the shallowest focus for the reveal. Keep the causal object sharp enough to identify.

For local 3D, copy examples/a1 into the episode workspace and adapt the geometry, acting, lighting and camera functions in theater.cpp. Keep named poses for each action and calculate positions in camera space. Render a low-cost range first. Check for popping at cuts, fur shimmer, falling weight, cloth drag, blink length and intersecting paws. Inspect both the near and far actor at the instant of concealment. The supplied local film is a condensed 10-second version. The separate cinema.json is a 32-second vertical production plan with five possible model takes. Never describe one as footage of the other.

## B2 · 彩色手绘

Set a clear ink hierarchy, colored shadows and a restricted value range behind the eyes. Choose one identifying accent that can cross warm and cool shots. Draw distinct anticipations, changes in silhouette, holds, impacts and delayed follow-through. Protect the shape of the skull when the cheeks swell. Hold the middle of the body stable while a paw makes contact. Set front and rear occlusion masks around a doorway.

For a new short, copy examples/b2 into the project. Inspect orchard.cpp for the character drawing, prop, layer, background, camera and performance functions. Write fresh action curves and pose drawings on a local timeline. Design a new obstacle and resolve it visibly. Test the segment at normal speed and inspect one frame before and after every handoff. When adding an illustrated scene, regenerate missing body views or draw them; do not animate by distorting a flat image. A camera move may reveal a room full of nuts only after the acting has made the audience curious.

## B4 · 像素剧场

Plan on a native grid, such as 384×216 for wide or 216×384 for portrait. Use blocks of midtone, a cool cast shadow, warm edge and one white highlight. Draw independent foot, eye, beak, scarf, hat and particle states. Compute physics in continuous space, then snap positions at draw time. Parallax offsets follow camera travel. A foot in its support phase keeps its place on the ice. Scale by whole numbers where possible. Export the supplied example in 1080p for a 5× grid.

For a new episode copy examples/b4/relay.py into the project. Inspect Relay, penguin, Fjord and render. Define a clear transition condition for each character. A queue reacts to the next character ahead. Another film might send a lost hat against the direction of movement or pass a lantern into darkness. Change the rule, spacing, action and camera. A palette or seed change alone is a variation of the existing film. For a vertical version recompose the path, positions and timing before rendering.

## Two wide shorts and two portrait studies · 横屏双镜头与竖屏试拍

A2 and A6 open 16-second shorts. A5 and B1 open 8-second studies. Use styles for the published films. The boards describe intent. Check a fresh take on its own merits. Show the actual example image on request. For an exact study use --style-pilot and its code. For a different story use --style, then apply the visual rules below to a fresh composition. Preserve approved identity and wardrobe across a series. Inspect real movement before proposing extra shots.

### A2 · 超写实动物电影

[别拍了](../examples/looks/A2.jpg) starts with an otter asking for one photo. A burst of shutter clicks makes it cover its face with kelp. The [second take](../examples/looks/A2-next.jpg) starts at the waterline. Wait for eye contact before the next click. [Board](otter.json).

For a new A2 film, spend the first second on something a real animal could do. Shoot at eye height with a practical light source, retain individual wet guard hairs, and hold enough depth to see paw pressure and the incriminating object together. Check real-time playback for a human smile, sliding toes, or light that moves independently of the subject. Try a river otter hiding a fish behind a transparent rock pool wall.

### B1 · 日系治愈动画

[伞往这边偏](../examples/looks/B1.jpg) pairs a Shiba with a wet kitten. One drop from the dog's exposed ear motivates two small steps by the kitten. Only then does the handle tilt, bringing both animals under the canopy. Keep the grip at the muzzle and the reflections tied to each footfall. This pilot intentionally leaves captions empty. Finish with --wordless and authorized rain, steps and receding train sound, without --captioned unless requested.

For a new B1 film, use painted skies and distant planes, soft colored contours and stepped cel poses. Anchor the light across redrawn views. Let one quiet environmental change cause an animal to make room for another. Keep secondary motion on a different rhythm from the acting. Reject texture boil, melting limbs or a wallpaper pan with rain on top. Try a sparrow turning a sunflower head to shelter its sleeping neighbor.

### A5 · 微缩世界摄影

[方糖救援队](../examples/looks/A5.jpg) puts the mouse, line, rescue ring and cube in a single field of view. The ring catches the cube before the mouse pulls. The spoon tips under tension and springs back on release. Watch the rope endpoints from first frame through landing. Keep the call high to protect the lower-right rescue. In the filmed pilot the sugar slipped away. Call to the cube before the loss, then leave the empty rope without an explanation.

For a new A5 film choose a familiar item as the scale reference and make one material property drive the action. Use side light to reveal tiny stitches, pores or a meniscus. Focus the critical joint and the moving object together. Reject a cut that conceals the actual transfer or changes the scale of a prop. Try a field mouse lowering a cherry on a dental floss pulley over a kitchen sink.

### A6 · 史诗奇幻电影

[一不小心放了场烟花](../examples/looks/A6.jpg) starts with a sneeze on the roof. Follow one spark from the dragon's mouth to a single gold flash. Check for fine, separate light trails that slow, fall and fade. Keep the city quiet until the [reply](../examples/looks/A6-next.jpg). Only then do three rockets rise from the rooftops. Hold the last line until the answer is visible. The first shot's fireworks in the published film were rebuilt in post-production. The [revised board](dragon.json) describes the intended motion. No new take was generated from the updated prompt.

For a new A6 film stage one small, readable choice inside an immense landscape. Anchor scale with two landmarks, distant haze and a near silhouette. One wind drives fur, cloth and mist with different inertia. The largest body moves the least. Avoid spectacle that hides the moment of choice. Try a mountain ibex tapping a single hoof to wake a glacier-sized sleeping bird.

## Five widescreen studies · 横屏试拍

Use the following boards as acting targets. For an exact study use --style-pilot. For new material select --style and --ratio and build a fresh frame.

### A3 · 羊毛毡定格动画

[围巾分你一半](../examples/looks/A3.jpg) brings a fox and a small bird together in the snow. Let the fox nudge the loose end of its yellow scarf toward the bird. Pause as the fringe reaches the bird's toes. The bird nestles into the wool and closes its eyes. Give the yarn a soft scrape and the bird one sleepy chirp. Time the brief spoken invitation before contact and leave the cuddle uncaptioned.

For a new A3 film, rim-light the loose fibers against a cool background. Move the puppet in small steps and let the fabric settle a beat later. Keep the knitted loops traceable from one end to the other. Check for flickering fur, sliding feet and cloth that passes through a paw.

### A4 · 黏土定格动画

[面团不服](../examples/looks/A4.jpg) starts with a hippo chef poised over a mound of dough. Press the center down until the edges bulge. Lift the palm, hold the dent for a beat, then spring the dough into the hippo's snout. Let the tall hat wobble last. Pair a sticky release with a muffled slap. Keep the impact clear of captions.

For a new A4 film, use raking light to reveal thumbprints in matte clay. Shape each stage of compression around the point of contact. Check the side view for lost volume, a floating base or a sudden jump between the release and the hit.

### B3 · 美式复古动画

[花粉过敏](../examples/looks/B3.jpg) follows a bee with flying goggles. Time the boast before the flower makes contact. Hold a squint for the inhale, then send the bee tumbling on the sneeze. The scarf trails the turn. Give the pollen a tight start and a loose drift. [Render the original scene](../examples/b3/bee.sh) with Bash, g++ and Cairo in an empty project directory on Linux. Pass a fresh MP4 path. The renderer produces silent picture. Add the approved voice and foley separately.

For new B3 scenes use an inked outline and painted layers with distinct parallax speeds. Favor long curves in the windup, a decisive contact frame and a short recovery. Check the eye line at high speed, especially when the whole body rotates. Avoid rubber limbs detaching and untethered scenery.

### B5 · 东方水墨动画

[点水](../examples/looks/B5.jpg) suspends a crane's beak just above its reflection. Let the koi curl, flick its tail and splash the crane. Snap the neck back as the first drop lands. Let the widening rings break the reflection while a pale wash blooms across the distant peaks. Follow the splash with one drop from the beak. Leave the water clear of captions.

For a new B5 film, reserve vermilion for the two points of attention. Use dry strokes for weight on rock and diluted ink for distance. Hold the paper grain still as the brush shapes change. Check for a drifting shoreline, a detached reflection or ink that obscures the contact.

### B6 · 极简黑白漫画

[鼻尖上的黑点](../examples/looks/B6.jpg) stages two attempts at catching one bouncing dot. Give the first miss a light tap. Land heavily on the second pounce. A closer camera lets the eyes find the dot at the end. [Render the original scene](../examples/b6/cat.py) with Python 3 and Cairo in an empty project directory on Linux. Supply a fresh MP4 path. Use --study instead to inspect the poses. Add the sound separately.

For a new B6 scene reduce the set to one reference line. Alternate large black shapes with unmarked paper. Hold each key pose at thumbnail scale. Keep the small prop legible against negative space, avoid black limbs merging at the payoff and keep captions away from the floor line. Both local studies require FFmpeg with libx264 and libcairo.so.2.

## Originality test

Can the audience name the event that made this specific animal move? Would a viewer still understand it without captions? Does the new brief change the action as well as the art? If any answer is no, repair that part in the working project. Avoid logo intros, text cards, edge wipes, endless zooms and unrelated spectacle.
