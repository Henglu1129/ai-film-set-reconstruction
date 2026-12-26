# Reconstructing a Film's Shooting Set from the Finished Film: Claude Skills for Film Production Reconstruction

[中文](README.md) | **English**

Give the AI nothing but a finished scene: no storyboards, no set photos. It works backwards to how the scene was shot: where each camera stood and how it moved, where the actors walked, where the light came from, what the cast wore and which props filled the room. Then it rebuilds the set in Blender, "re-shoots" it from the same camera positions, and checks the result against the original frame by frame.

This repo collects 12 reusable skills across seven areas of film production and analysis, covering shooting sets, architectural spaces, lighting, costume, art and props, makeup, and shot-by-shot analysis.

| Category | Skill | In one line | Examples |
|---|---|---|---|
| 🎥 **Shooting set · long take** | [`film-set-longtake`](skills/film-set-longtake/SKILL.md) | Track the cast and camera crew frame by frame, including hidden cuts and in-car rigs | *Breaking News* (2004), opening one-take, 6′47″; *La La Land* (2016), the freeway opening, a "long take" stitched from three; *Children of Men* (2006), the ambush in the car, stitched from six takes, and [the four hidden cuts in *Sinners* (2025)](docs/sinners.en.md) |
| 🎬 **Shooting set · multi-shot** | [`film-set-multicam`](skills/film-set-multicam/SKILL.md) | Maps cameras and lights in a shared space and links each field of view to a simulated 3D feed | *The Pig, the Snake and the Pigeon* (2023), cult hall, 138 shots; *Let the Bullets Fly* (2010), banquet, 308 shots; *The Odyssey* (2026), hall massacre, 310 shots → 34 setups, *Paths of Glory* (1957), 11 shots and six simulated views, and *Joker* (2019), talk show, 79 shots across 22 setups and seven simulated cameras |
| 🎞️ **Shooting set · multi-shot + crew** | [`film-set-multicam-crew`](skills/film-set-multicam-crew/SKILL.md) | Beyond camera positions, infers the shooting passes and per-shot camera settings, and builds the full set with actor blocking and crew; two types: dialogue scenes in an enclosed interior, and vehicle scenes in open space (dogfights, car and boat scenes) | *Marriage Story* (2019), apartment argument, 147 shots → 30 setups, 14 passes; *Dunkirk* (2017), the dogfight, 112 shots → 8 camera positions (where the camera is mounted, who is on board) |
| 🏘️ **Architectural spaces** | [`film-space-reconstruction`](skills/film-space-reconstruction/SKILL.md) | Reconstruct buildings and interiors in Blender, match camera angles and check a walkthrough for visual errors | [*My Brilliant Friend*, five locations in Naples](#film-space-reconstruction) |
| 💡 **Lighting** | [`film-lighting-breakdown`](skills/film-lighting-breakdown/SKILL.md) | Layer a shot, reconstruct a scene or track lighting, blocking and set changes across a filmed stage production | *Sicario* and [*Hamilton* · stage reconstruction](docs/hamilton.md) |
| 👗 **Costume** | [`film-costume-reconstruction`](skills/film-costume-reconstruction/SKILL.md) | Counts every outfit the lead wears shot by shot; film still → GPT-image-2 product photo → Rodin 3D; a beat-synced video of 3D turntables and construction cards, plus a costume list | *In the Mood for Love* (2000), Su Li-zhen's 19 cheongsams; *La La Land* (2016), the 41 outfits Mia and Sebastian wear across their meetings |
| 🪑 **Art and props** | [`film-props-reconstruction`](skills/film-props-reconstruction/SKILL.md) | Lists every costume, prop and set-ageing treatment and builds each in 3D; as each prop appears, a line runs from it in the footage to its 3D card, and every line lights up at the freeze frame | *The Grand Budapest Hotel* (2014), 4 scenes, 75 items |
| 💄 **Makeup** | [`film-makeup-reconstruction`](skills/film-makeup-reconstruction/SKILL.md) | Researches the production to list prosthetics, wig, glasses and makeup in layers; a 3D head is stripped layer by layer, then made up step by step, with evidence points in the footage linked to the head | *Darkest Hour* (2017), Gary Oldman becoming Churchill, 11 steps |
| 📋 **Shot-by-shot · report** | [`film-shot-by-shot-breakdown`](skills/film-shot-by-shot-breakdown/SKILL.md) | Breaks a whole film into shots: real shot lengths from boundary detection, then shot size, movement, content, dialogue and audiovisual analysis per shot, as an HTML/PDF report | *Farewell My Concubine*, 1,331 shots; *Eddington*, 825 shots; and more |
| 🎞️ **Shot-by-shot · video** | [`film-shot-by-shot-video`](skills/film-shot-by-shot-video/SKILL.md) | Turns a scene into a breakdown video: shot size, camera movement, lighting and colour drawn on the footage (person outlines plus leader lines to light sources and dominant colours), with action, performance, sound and analysis below, plus Markdown notes | *Possible Love* (2026), 16′28″, 56 shots |
| 🔍 **Shot-by-shot · technique supercut** | [`film-technique-supercut`](skills/film-technique-supercut/SKILL.md) | Reads a whole film, finds every shot that uses a given shooting or framing technique, marks it on the footage and cuts them into a supercut | *Yi Yi* (2000), four techniques, 92 shots: through glass 19, frame within a frame 30, dwarfed in the frame 24, backs of heads 19; a 3′38″ compilation |
| ✂️ **Shot-by-shot · editing** | [`film-editing-breakdown`](skills/film-editing-breakdown/SKILL.md) | Explains how shot length, framing and sound shape what viewers expect. The scene plays above three synchronised displays. | [*Kill Bill: Vol. 1* (2003), snow duel, 51 shots and 29 editing lessons](#kill-bill-editing) |

**Which one to use:** for camera positions and blocking, use the three shooting-set skills (count the cuts first, see below). For light, use the lighting skill. For what people wear and what fills the room, use the costume and props skills. For how a face was built, use the makeup skill. To break a whole film into a shot list first, use the shot-by-shot report; for a breakdown video you can post as is, use the video version; to catalogue the techniques a director keeps returning to across a whole film, use the technique supercut. To see how a sequence of cuts builds tension or delays a reveal, use the editing breakdown. The report also works as a first step for the other skills, to pick which scene to reconstruct.

<table>
<tr>
<td width="50%" align="center"><img src="docs/images/long-take/hero.gif" alt="Breaking News: the original on top, the reconstructed set below, a crane rising along the robbers' building"></td>
<td width="50%" align="center"><img src="docs/images/multishot/hero.gif" alt="The Pig, the Snake and the Pigeon: at every cut, the matching camera lights up on the top-down set plan"></td>
</tr>
<tr>
<td align="center"><b>Long take</b>: the original on top, the reconstructed set below<br>9,768 frames, with the camera matching the original in every one</td>
<td align="center"><b>Multi-shot</b>: whichever shot is playing, its camera lights up on the top-down plan<br>138 shots from only 25 camera setups</td>
</tr>
</table>

The set reconstructions above were made with Claude and Blender MCP. The editing breakdown below was developed in Codex using Node.js and FFmpeg.

**Contents**

- [Two approaches, and which scenes suit each](#two-approaches-and-which-scenes-suit-each)
- [Long take: one camera, one whole street](#long-take-one-camera-one-whole-street)
- [Multi-shot: 138 shots, put back into one room](#multi-shot-138-shots-put-back-into-one-room)
- [Costume, props and lighting at a glance](#costume-props-and-lighting-at-a-glance)
- [The other skills: lighting, costume, props, makeup, shot-by-shot](#the-other-skills-lighting-costume-props-makeup-shot-by-shot)
- [How to use these skills](#how-to-use-these-skills)
- [Repository layout](#repository-layout)
- [A few takeaways](#a-few-takeaways)
- [Disclaimer](#disclaimer)

---

## Two approaches, and which scenes suit each

The two approaches answer different questions.

- **Long take** asks: **where is the camera in every frame, and how does it move?** Reconstruct the cast, operator and rig together. Where a cut is hidden, solve each take separately and match the screen motion across the join.
- **Multi-shot** asks: **which camera shot each cut, and how were the cameras and lights laid out?** The result is a fixed top-down plan of the set; whichever shot is playing, its camera lights up on the plan.

### How to choose

**Count the cuts first.**

- A continuous-looking camera move, even one that hides several cuts inside a single room → long-take reconstruction.
- Many short shots cut back and forth, but always in the same space → multi-shot reconstruction.
- A scene with both, such as an ensemble scene with a long take in the middle → draw the whole scene's plan with the multi-shot approach, then run the long-take pipeline on that one shot.

### Comparison

| | Long-take reconstruction | Multi-shot ensemble reconstruction |
|---|---|---|
| **Suits** | One-takes with few cuts; continuous camera movement (crane, dolly track, Steadicam, handheld follow, car rig); a space the camera "walks" through: streets, stairwells, through several rooms, in and out of doors | A scene covered by several cameras and edited together; a fairly fixed space: room, hall, restaurant, courtroom, interrogation room, train car, rooftop; dozens or even hundreds of shots are fine |
| **Typical scenes** | Street blocking, long takes following a character, "fake one-takes" (hidden cuts handled in segments) | Stand-offs, ensemble scenes, dinners, interrogations, meetings, shoot-outs, stage performances |
| **The frame needs** | Plenty of static structure (façades, doors and windows, cars, furniture) for SfM features; standing people or parked cars for scale | Fixed objects that can serve as rulers (door frames, windows, air-conditioners, a stage, tables and chairs, portraits); ideally a wide or extreme wide shot that establishes the space |
| **Unit of reconstruction** | One continuous camera path `cam(f)`, in metres | Camera setups, numbered A, B, C… |
| **Core method** | Full-shot SfM + vanishing points for focal length and gravity + people and cars for scale + hand-solved keyframes to fill gaps | Cut detection + grouping shots into setups by composition + joint parametric bundle adjustment of the room + per-setup PnP |
| **People** | Each one detected, tracked, identified and placed along their original path | Extras placed in bulk by seat; only the leads get blocking |
| **Lighting** | Not the focus (overcast HDRI for exteriors) | A lighting table, with the evidence and confidence for every light |
| **Video layout** | Top: behind-the-camera view (crane, frustum) · Middle: original · Bottom: action and camera notes | Top: original · Middle: scrolling camera timeline · Bottom: top-down set + camera notes |
| **Effort** | High: SfM breaks into several segments, people are placed one by one, usually 2–3 review rounds, about 3 hours to render the full shot | Medium: grouping setups and reading reference points mostly by eye, 1–2 hours; about two hours from footage to first video |

### Scenes that don't suit, or come with caveats

- **Large dark areas, smoke, water, plain backgrounds**: SfM finds no features, so the long-take pipeline leans heavily on hand-solved keyframes.
- **Close-ups only, no environment**: too little spatial information; cameras can only be inferred from distance, height and direction relative to the actor, with low confidence.
- **Heavy CG or green-screen compositing**: the space in the frame is itself composited; the "set" you reconstruct never existed.
- **Sequences that keep changing location** (chases, montages): no single top-down plan, so the multi-shot pipeline doesn't apply; split it into separate spaces.
- **Long takes with frequent zooms**: the focal length is no longer fixed and must be solved segment by segment, which adds a lot of work.
- **Directors whose plans "grow" during the shoot** (Wong Kar-wai, for instance): cameras and lights can be worked out, but the result is a tidy-up after the fact, not the plan they had. Say so when using it as teaching material.

### Three keys shared by both approaches

1. **Find a ruler first.** The film carries no dimensions; scale comes from things of known size: a person's height (about 1.70–1.80 m), a car body (about 4.3 × 1.7 × 1.45 m), door frames, air-conditioning units.
2. **Project wireframes onto the original; each check takes seconds.** No need to wait for a Blender render: project the wireframes of façades, cars and door frames straight onto the film frame, and if they don't line up, adjust the camera and run again.
3. **Render from the same camera, compare side by side.** Put a "check camera" in the 3D scene at the original position and focal length, render, and compare with the original. Anything without visible evidence is marked "inferred" or "speculative"; inference is never presented as fact.

---

## Long take: one camera, one whole street

> Example: the opening of Johnnie To's *Breaking News* (2004), 01:20.8–08:07.7 in the film, a single take, 407 seconds, 9,768 frames.
> Full method in [`skills/film-set-longtake/SKILL.md`](skills/film-set-longtake/SKILL.md); commands and parameters for every step in [`references/pipeline.md`](skills/film-set-longtake/references/pipeline.md).

### Step 1 · Identify every person and every car

Cut out the shot, remove the black bars, and take one image every 3 frames. YOLOX boxes the people and cars in every frame (run once on the full frame and again on three tiles, so small distant figures are caught too), and MediaPipe marks the skeletal joints.

The boxes are then linked into short tracks in image space, on one rule: **better to break a track than to merge two people into one**. Finally Claude looks at the screenshots and labels each track: robber, plain-clothes officer, patrol officer, passer-by. Automatic re-identification goes wrong easily when angles change or people are occluded, so this step is done "by eye".

![Object detection and body pose: every person and car in the frame gets a label](docs/images/long-take/01-detect.jpg)

### Step 2 · Work out where the camera is in every frame

The hardest step, and the most interesting.

At first the AI "eyeballed" the camera position from the image and was off by several metres. It switched to **SfM (structure from motion)**: from more than 3,000 frames it recovered about 250,000 3D points, plus the position and orientation of the camera in every frame.

- **Focal length**: solved from two orthogonal vanishing points. Long takes usually use a prime; for *Breaking News* the horizontal field of view came out at about 42°.
- **Gravity**: the vertical vanishing point in each frame stands the model upright.
- **Scale**: standing people (feet on the ground, top of the head 1.70 m directly above) and parked cars convert SfM units to metres.
- **Breaks**: SfM always breaks in the dark, on fast whip pans, and where the camera goes through a window. Each segment is aligned to world coordinates on its own; the gaps are filled with keyframes solved by hand from door frames, window sills and car corners, then interpolated.

![The full camera path, coloured from cyan to orange over time](docs/images/long-take/02-camera-path.jpg)

### Step 3 · Build the street

A contact sheet (one frame every 2 seconds) turns everything the camera passes into an ordered **location list**: every building, doorway, window, staircase, shop, roadworks area, vehicle and the shape of each junction. A Python script then generates the whole street in Blender; edit it and run it again.

Places the camera goes inside (the car, the robbers' flat, the stairwell) need interiors.

![Buildings, shops, roadworks, tram tracks and a T-junction, built to match the perspective](docs/images/long-take/03-street.jpg)

### Step 4 · Put everyone back on the ground

Cast a ray from the camera through the pixel at the person's feet; where it meets the ground is where they stand at that moment. When the feet are cut off by the frame, the distance comes from the height of the top of the head instead; points that land inside a wall or a car slide back along the line of sight to the wall or car body. Facing comes from the shoulder and hip directions of the 3D skeleton where available, otherwise from the direction of movement.

![Top left: top-down blocking; right: original and 3D reconstruction; bottom: the crane camera on the street](docs/images/long-take/04-people.jpg)

### Step 5 · Same-camera comparison, page by page

A check camera in Blender at the original's position and focal length renders one frame every 3 seconds, laid side by side with the original in a PDF: 136 pairs in all. A human goes through page by page and reports problems as "page X, frame Y"; the AI turns each one into a camera fix, an added prop, a corrected path or a corrected facing.

![Left: original; right: 3D render from the same camera](docs/images/long-take/05-compare.jpg)

### Step 6 · Iterate on feedback

Over three review rounds, most problems were "something's missing": a door, a staircase, a door behind the camera, people leaning out of windows, an entire T-junction.

There was also a funny bug: when the camera went into a car, the AI hid the whole car, and the two plain-clothes officers sitting in it "vanished" too. It then gave the car an interior: while the camera is inside, the body is hidden and only the cabin shows.

![Three fixes: left original, middle first version, right corrected](docs/images/long-take/06-iterate.jpg)

### Step 7 · Watch from behind the camera, render the video

Finally, a different viewpoint: standing behind the camera, with the crane, dolly and frustum in view. EEVEE renders the 9,768 frames in about 3 hours, then they are composited in segments with the original and a caption strip.

<table>
<tr>
<td width="58%"><img src="docs/images/long-take/07-behind-camera.jpg" alt="The crane rises along the robbers' building, hugs a car window, clears a car roof, reaches the T-junction"></td>
<td width="42%"><img src="docs/images/long-take/07-behind-camera.gif" alt="The crane carries the camera over a car roof"></td>
</tr>
</table>

The video: 1080×1488, the set on top, the original in the middle, and at the bottom one line of action and one line of camera movement for each segment.

<img src="docs/images/long-take/08-final.jpg" width="600" alt="Breaking News opening long take reconstruction: video layout and the whole pipeline">

### A second example: the freeway opening of *La La Land*

The freeway musical number that opens *La La Land* (2016) (00:25–04:47 in the film, about 262 seconds) looks like one take but is stitched from three, with dozens of cars and over a hundred people in frame. This project added several pieces to the skill: research the production first to confirm the seams and the equipment before building; solve each take as its own camera curve, with no smoothing across the seams; number every car and person and build a blocking table; and model the crane, platform truck and camera operators too. The video is 1080×1440: the original on top, the set below, and a small top-down lane map on the left showing which take is playing and which rig and lens it uses.

<table>
<tr>
<td width="36%"><img src="docs/images/long-take/09-lalaland.gif" alt="La La Land opening: the crane clears the car roofs, following the dancers"></td>
<td width="32%"><img src="docs/images/long-take/09-lalaland-crane.jpg" alt="Take two: the crane swings down over the central barrier to look back at the red car"></td>
<td width="32%"><img src="docs/images/long-take/10-lalaland-crowd.jpg" alt="The truck's back doors open on a band, and the crowd floods into frame"></td>
</tr>
</table>

### A third example: the ambush in the car in *Children of Men*

The ambush in *Children of Men* (2006) (26:14.92–30:22.71 in the source, 247.8 seconds) is a long take inside a car: the camera is mounted in a modified car with its roof removed and moves between the front and back seats, while the woods, motorbikes and crowds outside keep moving; the whole sequence is actually stitched from 6 takes with 5 hidden cuts. SfM inside a car is close to useless, so the camera keyframes are placed by hand in the car's own coordinates, and the car's path through the world is built separately. The 3D view doesn't follow the original's close-ups either: it is a fixed high-angle view travelling with the car, showing the modified car, the rail-mounted camera head and the crew riding on the roof; for the stretch where a camera outside takes over, it switches to a normal car with its roof on and the operator outside. The video is 1080×1440: the original on top, the set below, the current take, rig and camera head at top right, and a small inset on the left with a top-down view of the car and a timeline of the 6 takes. At every hidden cut the video freezes for 2.5 seconds to explain how the crew hid it.

<table>
<tr>
<td width="36%"><img src="docs/images/long-take/11-children-of-men.gif" alt="Children of Men: the small talk in the car plays out, then a freeze at the first hidden cut explains how the crew hid it"></td>
<td width="32%"><img src="docs/images/long-take/11-children-of-men-rig.jpg" alt="Take one: the camera on a rail-mounted head inside the roofless modified car, the crew riding on the roof"></td>
<td width="32%"><img src="docs/images/long-take/12-children-of-men-cut.jpg" alt="The first hidden cut: the camera whips past dark clothing, a few frames go dark and blurred, and the second take is joined there"></td>
</tr>
</table>

### A fourth example · How *Sinners* hides four cuts in the juke joint

Watch the post with two lamps at the edge of the dance floor. It briefly blocks the dancers. When they come back into view, the camera is still moving in the same direction, but the film has slipped from the second Steadicam take into the third.

![The post masks a cut. The reconstruction pauses for three seconds while the route and overhead blocking stay visible.](docs/images/long-take/sinners-hidden-cut.gif)

The reconstruction tracks 102 characters in the room alongside the operator and rig. Watch the operator turn in the upper right, find the same spot on the floor plan at left, then look to the lower right to see how the dancers make space. At each hidden cut, the upper right switches to a before-and-after comparison for three seconds.

[Operator GIF, four cut diagrams and both layouts](docs/sinners.en.md) · [Blocking and clearance checks (Chinese)](skills/film-set-longtake/references/ensemble-blocking.md) · [Layouts and timing (Chinese)](skills/film-set-longtake/references/hidden-cut-layout.md)

---

## Multi-shot: 138 shots, put back into one room

> Example: the cult-hall scene in *The Pig, the Snake and the Pigeon* (2023), 1:45:06.6–1:52:50.1 in the film, 7′43″, 138 shots → 25 camera setups, 9 light sources.
> Full method in [`skills/film-set-multicam/SKILL.md`](skills/film-set-multicam/SKILL.md).

A long take follows one camera; multi-shot works the other way round: fit a pile of fragments back into a single space.

One limit first: **the finished film cannot tell "several cameras rolling at once" from "one camera moved and shot several times"**. So the unit of reconstruction is the "camera setup", and "inferred two-camera shoot" is noted only where there is evidence.

### Step 1 · Split the shots

A sudden change between two frames is a cut. But muzzle flashes also change the image suddenly, so the AI checks whether the image "springs back" a few frames later: if it does, it was a flash, not a cut. This massacre scene had 22 muzzle flashes excluded, and after going through the shot list page by page, 12 false cuts were merged, leaving 138 shots.

Optical flow then measures each shot's motion (zoom, handheld shake, parallax) to tell push-ins and pull-outs, handheld, track and locked-off shots apart.

![Orange dots are cuts, yellow crosses are excluded muzzle flashes; below, all 138 shots](docs/images/multishot/01-cuts.jpg)

### Step 2 · Group shots into setups

Same background composition (the same wall, the same objects in the same relative positions) and a similar shot size means the same setup; a lens change on the same setup still counts as one. 138 shots group into 25 setups.

SfM adds hard evidence: shots from the same setup solve to almost the same camera centre.

An interesting result: nearly half the screen time comes from two long-lens cameras set back to back in the middle of the crowd, one facing the door, one facing the stage.

![Shots from the same setup in one row; below, where the 25 setups sit on the set](docs/images/multishot/02-setups.jpg)

### Step 3 · Use the image as a ruler

With no drawings, anything that doesn't move becomes a ruler: the corners of door frames, the air-conditioning cabinet, portraits, the stage edge, a side door, plus the lead's height of about 1.8 m. Every point gets a name, its coordinates are written as functions of the room's dimensions, and everything is solved jointly across many shots: the hall comes out at about 10.4 × 22.6 m.

The AI also found the location records: this is the real auditorium of the old Shilin police precinct in Taipei, and the crew laid tracks on the floor.

![Door frames, the air-conditioning cabinet and people's heights are the rulers](docs/images/multishot/03-ruler.jpg)

### Step 4 · Fit the room back into every shot

With the room's size fixed, each setup is solved for position, height, orientation and focal length. A few points:

- Long focal length and hall depth are coupled; from a single starting point the solve easily lands "with the camera outside the room", so it is solved from many starting points, keeping solutions with low residuals that are also physically plausible.
- Handheld close-ups with no reference points are placed by inference from the image content, with confidence marked "low".

The check is to project the hall's wireframe back onto the original: a tight fit means the solve is right.

![Toggling between the original and the wireframe](docs/images/multishot/04-wireframe.gif)

A surprise: the shots of the leads at the door were taken from the stage with a long lens across the whole hall, which is why the crowd looks so compressed.

### Step 5 · Infer the lighting

Evidence is written up by type:

- The tall windows with sheer curtains on both sides act as two huge softboxes, which is why the hall is so bright and "holy";
- Ceiling light panels, wall lamps, portrait backlights and a glowing stone carving: practicals visible in frame, high confidence;
- Black drapes hang behind the doorway so the lead "pops" off the background.

Any light with no visible evidence is marked "speculative".

![Light sources found in the frame: windows, wall lamps, portrait backlights, the glowing carving, black drapes in the doorway](docs/images/multishot/05-light.jpg)

### Step 6 · Build the set in Blender

All the data lives in one `plan_data.json`: setups, shots, the leads' blocking, lights and people. A Blender build script uses it to rebuild the hall 1:1 and place 25 cameras (body, frustum, tripod or handheld operator) and 162 extras. The extras are generated in bulk by seat, leaving an aisle for the leads.

![The 10 cameras and their framing for the execution sequence; for the stand-off, cameras cluster in the crowd and on the stage](docs/images/multishot/06-build.jpg)

### Step 7 · "Re-shoot" from the same cameras

The solved cameras "shoot" the scene again in 3D, side by side with the original. Low-confidence handheld close-ups not lining up is expected, and is stated in the delivery.

![Left: original; right: re-rendered from the same camera](docs/images/multishot/07-verify.jpg)

### Step 8 · Composite the teaching video and the plan

Each shot gets a top-down render, with on-screen anchors recorded for every camera, person and light; these are composited into 1080×1560 panels: the original on top, a scrolling camera timeline in the middle, the top-down set and camera notes at the bottom.

<table>
<tr>
<td width="45%"><img src="docs/images/multishot/08-final-frame.jpg" alt="One frame of the video: original, camera timeline, top-down set, camera notes"></td>
<td width="55%"><img src="docs/images/multishot/08-execution.gif" alt="The symmetrical wide shot of the execution: camera N is only 1 m off the floor"></td>
</tr>
</table>

There is also an overview: a top-down render of every camera and light, with the camera plan table and the lighting plan table.

<img src="docs/images/multishot/09-overview.jpg" width="700" alt="The Pig, the Snake and the Pigeon cult-hall set reconstruction overview: 25 camera setups, 9 light sources">

### Another example: the hall massacre in *The Odyssey*

The bow contest and hall massacre that close Nolan's *The Odyssey* (2026) (2:30:04–2:41:44 in the film): 310 shots grouped into 34 setups. Every shot lists shot size, IMAX focal length (with the S35 equivalent), inferred stop, camera height, support and movement; on the top-down set below, the current camera's field of view lights up, and a small map at top right traces the characters' paths. A shot table CSV and a same-camera check PDF come with it.

<table>
<tr>
<td width="36%"><img src="docs/images/multishot/10-odyssey.gif" alt="The Odyssey hall massacre: at every cut, the matching camera's field of view lights up on the top-down set"></td>
<td width="32%"><img src="docs/images/multishot/10-odyssey-closeup.jpg" alt="Shot #49: medium shot, about 50mm, T2, IMAX on the shoulder"></td>
<td width="32%"><img src="docs/images/multishot/11-odyssey-handheld.jpg" alt="Shot #302: close-up, about 80mm, T1.4, handheld follow"></td>
</tr>
</table>

### A third example: the dogfight in *Dunkirk*

The Spitfire dogfight in Nolan's *Dunkirk* (2017) (three sequences between 0:35 and 0:49 in the film): 112 shots grouped into 8 camera positions by where the camera is mounted: outside the cockpit, shooting through the windscreen (A); a periscope lens reaching into the windscreen position, facing the actor (B1); a gimbaled cockpit on the ground at a clifftop (B2); on the fuselage at the wing root (C, D); over the actor's shoulder from behind (E); on the nose of an Aerostar camera plane, chasing (F); a forward-facing mount on the fighter's fuselage (G). For the same frontal close-up, whether it was shot in the air or on the ground is told apart by measuring how much the cockpit frame shakes in the image: when the camera is rigidly attached to the plane, the frame barely moves; when it shakes hard, the camera isn't attached, and the cockpit is the ground gimbal. Every shot lists shot size, camera movement, frame roll, bumpiness and who was on board (per production sources), and the 3D below shows the current plane, mount and field of view. The video is 1080×1644, with a short cut of the first sequence only (55 shots) and a per-shot parameter CSV. The method from this example later went into [`film-set-multicam-crew`](skills/film-set-multicam-crew/SKILL.md) as its "vehicle scene in open space" type: instead of inferring shooting passes, camera positions are classified by where the camera is mounted.

<table>
<tr>
<td width="36%"><img src="docs/images/multishot/12-dunkirk.gif" alt="Dunkirk: at every cut, the 3D below switches to the matching plane, mount and field of view"></td>
<td width="32%"><img src="docs/images/multishot/12-dunkirk-periscope.jpg" alt="Position B1: a periscope lens in the windscreen position, a close-up facing the actor"></td>
<td width="32%"><img src="docs/images/multishot/13-dunkirk-ground.jpg" alt="Position B2: the cockpit on a clifftop gimbal, the camera on its own tripod"></td>
</tr>
</table>

### Who’s filming whom on the talk show in *Joker* (2019)?

Same couch, same desk. Why does one cut feel like watching a TV broadcast while the next puts you between Arthur and Murray? Follow the purple camera IDs in the first loop. In the second, watch the starting point of each beam. A1 looks toward Arthur from one side of the stage. B1 takes the reverse angle on Murray.

<table>
<tr><th width="50%">Studio cameras · TV2 → TV3 → TV1</th><th width="50%">Film cameras · A1 → B1 → A1</th></tr>
<tr>
<td><img width="100%" src="docs/images/multishot/joker-broadcast.gif" alt="Purple fields of view switch between three studio cameras"></td>
<td><img width="100%" src="docs/images/multishot/joker-reverse.gif" alt="Yellow and pink beams alternate across the stage for the shot and reverse shot"></td>
</tr>
</table>

We mapped 79 shots to 22 setups across seven simulated cameras. The edit gives us clues to the angles and lenses, but it cannot tell us how many cameras rolled at once.

[Watch on YouTube · 7:38](https://youtu.be/QCBVuwNKw5k) · [Camera diagrams and setup map](docs/joker.md) · [Production checklist (Chinese)](skills/film-set-multicam/references/joker.md)

### Six views of the trench assault in *Paths of Glory* (1957)

How can you tell a cut from a zoom? Watch the gold outline. In the first loop the edit switches from E to A as the soldiers advance. In the second, B stays selected. Its simulated lens widens from 75 mm to 35 mm, bringing more of the wire and the surrounding soldiers into view.

Both loops show [the same 3D set from six angles](skills/film-set-multicam/references/multiview.md). Each camera drives its own monitor and the four lines that outline its view. The reconstruction spans 11 shots. The six feeds illustrate possible coverage. The film alone cannot establish how many cameras ran together.

<table>
<tr><th width="50%">Cut from E to A</th><th width="50%">Zoom out on B, 75 mm to 35 mm</th></tr>
<tr>
<td><img width="100%" src="docs/images/multishot/paths-cut.gif" alt="Cut from E to A"></td>
<td><img width="100%" src="docs/images/multishot/paths-zoom.gif" alt="Zoom out on B, 75 mm to 35 mm"></td>
</tr>
</table>

## Costume, props and lighting at a glance

The workflow and results of the costume, art-and-props and lighting skills, as 18 vertical cards (1080×1440): the cheongsams of *In the Mood for Love*, the props of *The Grand Budapest Hotel*, the lighting plan of *Sicario*, five cards per department, with the overall pipeline at the front and a recap at the end. The detection boxes, measurements, light readings and tables in the cards all come from the projects' actual data. The cards themselves are in Chinese; click to see them full size.

<table>
<tr>
<td width="33%"><a href="docs/images/departments/01-cover.jpg"><img src="docs/images/departments/01-cover.jpg" alt="Cover: three films, three departments"></a></td>
<td width="33%"><a href="docs/images/departments/02-pipeline.jpg"><img src="docs/images/departments/02-pipeline.jpg" alt="Pipeline: watch → identify → research → generate 3D → Blender → deliver"></a></td>
<td width="33%"><a href="docs/images/departments/03-costume-shots.jpg"><img src="docs/images/departments/03-costume-shots.jpg" alt="Costume ①: 505 shots checked one by one, counting only Su Li-zhen"></a></td>
</tr>
<tr>
<td align="center"><b>Cover</b><br>Three films, three departments</td>
<td align="center"><b>Pipeline</b><br>Watch → identify → research → generate 3D → Blender → deliver</td>
<td align="center"><b>Costume ①</b><br>505 shots checked one by one, counting only Su Li-zhen</td>
</tr>
<tr>
<td width="33%"><a href="docs/images/departments/04-costume-detail.jpg"><img src="docs/images/departments/04-costume-detail.jpg" alt="Costume ②: one frame broken into 12 details, each marked measured or inferred"></a></td>
<td width="33%"><a href="docs/images/departments/05-costume-3d.jpg"><img src="docs/images/departments/05-costume-3d.jpg" alt="Costume ③: still → GPT-image-2 product photo → Rodin 3D"></a></td>
<td width="33%"><a href="docs/images/departments/06-costume-qa.jpg"><img src="docs/images/departments/06-costume-qa.jpg" alt="Costume ④: each garment checked against the film; lost details mean a new prompt and a rerun"></a></td>
</tr>
<tr>
<td align="center"><b>Costume ②</b><br>One frame broken into 12 details, each marked measured or inferred</td>
<td align="center"><b>Costume ③</b><br>Still → GPT-image-2 product photo → Rodin 3D</td>
<td align="center"><b>Costume ④</b><br>Each garment checked against the film; lost details mean a new prompt and a rerun</td>
</tr>
<tr>
<td width="33%"><a href="docs/images/departments/07-costume-output.jpg"><img src="docs/images/departments/07-costume-output.jpg" alt="Costume ⑤: 3D, construction cards and deliverables for 19 cheongsams"></a></td>
<td width="33%"><a href="docs/images/departments/08-props-detect.jpg"><img src="docs/images/departments/08-props-detect.jpg" alt="Props ①: 75 items found in 49 seconds, numbered by scene"></a></td>
<td width="33%"><a href="docs/images/departments/09-props-era.jpg"><img src="docs/images/departments/09-props-era.jpg" alt="Props ②: period, material and form for every item"></a></td>
</tr>
<tr>
<td align="center"><b>Costume ⑤</b><br>3D, construction cards and deliverables for 19 cheongsams</td>
<td align="center"><b>Props ①</b><br>75 items found in 49 seconds, numbered by scene</td>
<td align="center"><b>Props ②</b><br>Period, material and form for every item</td>
</tr>
<tr>
<td width="33%"><a href="docs/images/departments/10-props-3d.jpg"><img src="docs/images/departments/10-props-3d.jpg" alt="Props ③: still → product photo → 3D, and two failures"></a></td>
<td width="33%"><a href="docs/images/departments/11-props-ageing.jpg"><img src="docs/images/departments/11-props-ageing.jpg" alt="Props ④: wall and floor ageing as a four-stage sample"></a></td>
<td width="33%"><a href="docs/images/departments/12-props-output.jpg"><img src="docs/images/departments/12-props-output.jpg" alt="Props ⑤: overview of all 75 items, annotated frames and the list"></a></td>
</tr>
<tr>
<td align="center"><b>Props ③</b><br>Still → product photo → 3D, and two failures</td>
<td align="center"><b>Props ④</b><br>Wall and floor ageing as a four-stage sample</td>
<td align="center"><b>Props ⑤</b><br>Overview of all 75 items, annotated frames and the list</td>
</tr>
<tr>
<td width="33%"><a href="docs/images/departments/13-light-question.jpg"><img src="docs/images/departments/13-light-question.jpg" alt="Lighting ①: the 'midday sun' is really a 12K outside the window"></a></td>
<td width="33%"><a href="docs/images/departments/14-light-cameras.jpg"><img src="docs/images/departments/14-light-cameras.jpg" alt="Lighting ②: 69 shots → 29 camera setups"></a></td>
<td width="33%"><a href="docs/images/departments/15-light-stage.jpg"><img src="docs/images/departments/15-light-stage.jpg" alt="Lighting ③: the whole stage rebuilt from Deakins' lighting diagram"></a></td>
</tr>
<tr>
<td align="center"><b>Lighting ①</b><br>The "midday sun" is really a 12K outside the window</td>
<td align="center"><b>Lighting ②</b><br>69 shots → 29 camera setups</td>
<td align="center"><b>Lighting ③</b><br>The whole stage rebuilt from Deakins' lighting diagram</td>
</tr>
<tr>
<td width="33%"><a href="docs/images/departments/16-light-layers.jpg"><img src="docs/images/departments/16-light-layers.jpg" alt="Lighting ④: lights switched on layer by layer from full black, compared with the original"></a></td>
<td width="33%"><a href="docs/images/departments/17-light-output.jpg"><img src="docs/images/departments/17-light-output.jpg" alt="Lighting ⑤: teaching video, lighting table and same-camera check"></a></td>
<td width="33%"><a href="docs/images/departments/18-recap.jpg"><img src="docs/images/departments/18-recap.jpg" alt="Recap: what the AI did, what the human did, six lessons"></a></td>
</tr>
<tr>
<td align="center"><b>Lighting ④</b><br>Lights switched on layer by layer from full black, compared with the original</td>
<td align="center"><b>Lighting ⑤</b><br>Teaching video, lighting table and same-camera check</td>
<td align="center"><b>Recap</b><br>What the AI did, what the human did, six lessons</td>
</tr>
</table>

<a id="film-space-reconstruction"></a>

## 🏘️ Reconstructing film locations in 3D · [`film-space-reconstruction`](skills/film-space-reconstruction/SKILL.md)

The first and last frames of the square in *My Brilliant Friend* looked fine. At frame 55 of the camera move, a piece of the roof floated above the building on the left. Lowering the upper storey had left the coping at its old height. The lower image shows the same frame after fitting the coping to the roof.

![The same frame before and after correcting the floating roofline](skills/film-space-reconstruction/references/examples/roof.jpg)

Use reverse angles and camera movement to infer the layout. Check depth with a simple 3D model before working on materials, lighting and a walkthrough. With only one view, mark uncertain dimensions as estimates. The [case study in Chinese](skills/film-space-reconstruction/references/naples.md) covers the tunnel, courtyard, square, bar and butcher’s shop.

> Use `$film-space-reconstruction` to rebuild the shop in my footage. Locate the entrance and counter from two angles, check the result against a reverse shot, then render stills from the original camera positions.

## The other skills: lighting, costume, props, makeup, shot-by-shot

The shot-by-shot video and editing breakdown skills include scripts. The other entries in this section explain their methods, parameters and pitfalls in `SKILL.md`.

### 💡 Lighting: `film-lighting-breakdown`

Choose a workflow for a shot, a scene or a stage production.

- **Single-shot lighting breakdown**: a 25–30-second vertical video in four stacked layers: the original, 3D from the same camera and shot size, the set with its fixtures, and the technical data. Starting from full black, lights come on one at a time; each layer is first shown on its own, then wiped before/after, and finally compared with the original.
- **Whole-scene lighting plan**: the full original sequence + a 3D still for every shot + a wide view of the whole stage lit fixture by fixture, to show how the overall plan lands in each room.
- **Filmed theatre and musicals.** Keep one stage coordinate system across camera cuts. A shared timeline drives the 3D stage, each performer’s path, the console and the scenery panel. [The *Hamilton* case study](docs/hamilton.md) shows how we corrected a fading floor pattern and a performer who lost contact with a moving staircase. [Workflow and frame checks](skills/film-lighting-breakdown/references/stage.md) (Chinese).

For the two film workflows, start with a 3D set and light positions. Use the set reconstruction skills to build the scene and consult published lighting plans or cinematographer interviews where available.

![Hamilton reconstruction showing Burr jumping as the tablecloth is pulled away](docs/images/hamilton/tablecloth.gif)

### 👗 Costume: `film-costume-reconstruction`

With Su Li-zhen's cheongsams in *In the Mood for Love* as the example, nine versions and 19 garments in the end:

1. **Count the outfits shot by shot**: only the lead herself counts; similar prints on other characters and different angles of the same dress are excluded or merged. Lists found online are a reference only; the film decides.
2. **Film still → GPT-image-2 product photo → Rodin image-to-3D**: the still is first turned into a studio product shot (headless mannequin, front and back), then into 3D. Prints and colours come out far more faithful than text-to-3D.
3. **Colour correction in Blender**: Rodin washes colours out, so each garment is corrected, and fine textures that were smoothed away are restored.
4. **The video**: a beat-synced vertical video, the original on top, a 3D turntable below, with construction cards around it (collar, frog buttons, placket, sleeves, piping, slits, fabric, measurements) linked by leader lines that follow the turntable to the matching detail; plus a costume CSV.

The second example tells a different story, about how the clothes follow the relationship rather than about tailoring: *La La Land* (2016) cut in film order to every meeting between Mia and Sebastian, 41 looks in all. Below are full-body 3D figures of both, with a plot tag (meeting, argument, break-up…), a simple costume card (colour and style), what costume designer Mary Zophres said, and the AI's reading; a colour strip on top tracks each character's dominant colours. At the end, all 41 looks stand in a row.

<table>
<tr>
<td width="36%"><img src="docs/images/costume/lalaland.gif" alt="La La Land: a new look at every meeting, with both characters as full-body 3D figures and costume cards below"></td>
<td width="32%"><img src="docs/images/costume/01-lalaland-look.jpg" alt="The fifth meeting: plot tag, AI reading, both characters' costume cards and the designer's note"></td>
<td width="32%"><img src="docs/images/costume/02-lalaland-lineup.jpg" alt="The ending: all 41 looks in a row"></td>
</tr>
</table>

### 🪑 Art and props: `film-props-reconstruction`

With four scenes of *The Grand Budapest Hotel* (Zero and Gustave's rooms, the staff canteen and more; 49 seconds of film) as the example, 75 items are listed: 11 costumes, 59 physical props, 5 wall and floor ageing treatments. The 3D pipeline is the same as for costume. The video is 1080×1452 vertical: below the footage is a grid of card slots for the scene's props, all empty at first; when a prop appears in the footage, a line runs from its position to its 3D card, and the card stays until the scene ends. Each anchor point is tracked frame by frame, so the lines keep pointing at the props through push-ins, pull-outs and pans; the slots are ordered by each prop's left-to-right position in frame, so the lines barely cross. Each scene ends on a freeze frame with every line lit at once, and the video closes on an overview of all 75 items by category; plus a prop list with category and period. (An earlier layout scrolled three rows of prop cards under the footage, which made it hard to tell which item was which; it has been replaced.)

### 💄 Makeup: `film-makeup-reconstruction`

With *Darkest Hour* (2017) as the example: Gary Oldman spent over three hours in the makeup chair each day to become Churchill. The skill first reads the makeup artists' own articles and trade press to build a layered list (casting and sculpting before the shoot, then the daily application in order), with every item tagged by level of evidence: confirmed in interview, visible in the film, or inferred. These merge into 11 steps: shave and prep → neck piece → two cheek pieces → nose tip and chin → behind-the-ear supports → blending the seams → base → hand-painted detail → setting, brows and lashes → wig → glasses.

The video is 1080×1452 vertical: the original on top; bottom left, a neutral 3D head (labelled as not the actor) is stripped step by step and then made up step by step; bottom right, cards for the props and products used in that step; at each step the footage freezes and thin lines link evidence points to the head. The glasses are the "soul" prop: the first thing off when removing the makeup, the last thing on when applying it. The prosthetic pieces are cut in Blender from the difference between two heads; everything else follows the usual still → GPT-image-2 → Rodin route. A layered list CSV and an annotated evidence image come with it.

<table>
<tr>
<td width="36%"><img src="docs/images/makeup/hero.gif" alt="Darkest Hour: the 3D head stripped layer by layer as the checklist on the right is ticked off"></td>
<td width="32%"><img src="docs/images/makeup/01-step.jpg" alt="Step 6: blending the seams; the footage freezes and evidence points link to the head"></td>
<td width="32%"><img src="docs/images/makeup/02-kit.jpg" alt="Makeup kit overview: every prop and product used in the daily application"></td>
</tr>
</table>

### 📋 Shot-by-shot report: `film-shot-by-shot-breakdown`

Breaks a whole film or series into a shot-by-shot report: one frame per second → shot boundary detection (real shot lengths, not fixed 10-second chunks) → visual spot checks → several agents reading each shot's frames and burned-in subtitles in parallel → an HTML/PDF report with the first frame of every shot. It has been run on full features including *The Testament of Ann Lee*, *Eddington*, *The Battle of Algiers* and *Farewell My Concubine*.

### 🎞️ Shot-by-shot video: `film-shot-by-shot-video`

<p align="center"><img src="docs/images/shot-video/hero.gif" width="480" alt="Possible Love breakdown video: person outlines follow every frame; rings and thin lines point to light sources and dominant colours"></p>

Builds on the report to turn a scene into a breakdown video you can post as is. With *Possible Love* 1:39:24–1:55:52 as the example: the 4K source is transcoded in chunks on the user's computer; in the cloud, three shot detectors run and every disagreement is checked by eye (56 shots); burned-in subtitles are OCR'd in segments and proofread; sound-event classification tells where there is score and where it's only insects and waves. Each shot gets eight fields: shot size, camera movement, lighting and colour are drawn on the footage, while action, performance, sound and an analysis note go in the panel below.

The on-image annotation is the heart of this skill: YOLOv8 segments people in every frame, and a thin white outline shows the shot size; lighting gets a small ring on the light source with a thin line to its label; colour points to the dominant-colour region, with three automatically picked swatches next to the title. Every label finds free space automatically on an occupancy map of "people + faces + bright areas + burned-in subtitles", so nothing covers a face. Markdown notes come with it: scene structure, the shot table and per-shot notes.

<table>
<tr>
<td width="50%"><img src="docs/images/shot-video/01-study.jpg" alt="A long ensemble take in the study: five person outlines, lighting pointing to the window"></td>
<td width="50%"><img src="docs/images/shot-video/03-moon.jpg" alt="A 40-second empty shot of the full moon: the lighting ring sits on the moon"></td>
</tr>
</table>

### 🔍 Technique supercut: `film-technique-supercut`

Instead of breaking down one scene, this works across a whole film: find every shot that uses the same shooting or framing technique, mark it on the footage, and cut them into one "AI breakdown · shooting technique" supercut. With Edward Yang's *Yi Yi* (2000, 173 minutes) as the example: shot detection runs over the whole film, one frame per shot goes into contact sheets that are read one by one, and the result is checked against film criticism. Four techniques came out of it: people shot through glass, 19 shots; a frame within a frame, 30; people made small at key moments (wide shots with empty space), 24; the backs of heads, 19. Each shot belongs to one group only, and the first pass always misses some (the first pass found only 17 frames within a frame; reading through again found 30).

Each technique is highlighted differently: glass gets a white outline around the pane; a frame within a frame gets the whole doorway outlined, with the outside slightly darkened; in wide shots the people are covered with an amber patch, with their share of the frame shown; backs of heads get no lines, only the surroundings darkened. In and out points are set automatically from the subtitles and hard cuts, so no line is cut off mid-sentence. The compilation runs 3′38″, 92 shots in four chapters: each chapter plays its first few shots in full, speeds up through quick cuts in the middle, and lands on one last shot played in full; the four counts at the top light up chapter by chapter, and the top right reads "shot X the AI found across the film". It uses only ffmpeg and Python (OpenCV, Pillow, ultralytics), no Blender.

<table>
<tr>
<td width="36%"><img src="docs/images/technique-supercut/01-yiyi.gif" alt="Yi Yi, quick cuts in the frame-within-a-frame chapter: every shot has the whole doorway outlined, and the count at top right keeps climbing"></td>
<td width="32%"><img src="docs/images/technique-supercut/01-yiyi-glass.jpg" alt="Through glass: a white outline around the pane, with a very light blue tint inside"></td>
<td width="32%"><img src="docs/images/technique-supercut/02-yiyi-longshot.jpg" alt="Wide shot with empty space: the person is covered with an amber patch, and the top right shows they take up only 1.7% of the frame"></td>
</tr>
</table>

<a name="kill-bill-editing"></a>

### ✂️ Editing breakdown · `film-editing-breakdown`

In the snow duel in *Kill Bill: Vol. 1*, a wide shot answers one question and leaves another open. In shot 11, one fighter is standing and the other is down. We immediately know who has the upper hand. In shots 20–21 we can follow their movements, but we have to wait for a close-up to see who was hurt.

The scene plays at its original speed. A filmstrip shows shot lengths, thumbnails compare framing, and waveforms mark sound cues. Each caption points to the shots it explains. At 03:10 the framing row compares shots 28–31, while the sound row covers only 30–31. The active caption turns gold when several are on screen.

<table>
<tr>
<td width="50%" align="center" valign="top"><a href="docs/images/editing-breakdown/01-kill-bill-rhythm.gif"><img src="docs/images/editing-breakdown/01-kill-bill-rhythm.gif" width="100%" alt="Silent 12-second animation of the snow duel. The filmstrip and thumbnails advance with each cut, then the gold caption shifts from sound to shot length."></a><br><b>Shots 5–10 · Rhythm in motion</b><br>A 0.96-second strike leads into a 4.80-second reaction.</td>
<td width="50%" align="center" valign="top"><a href="docs/images/editing-breakdown/02-kill-bill-standoff.jpg"><img src="docs/images/editing-breakdown/02-kill-bill-standoff.jpg" width="100%" alt="The Bride in profile. The framing row covers shots 28–31, while the sound row isolates the water and voices in shots 30–31."></a><br><b>03:10 · The sound of waiting</b><br>Each splash breaks the silence between the fighters.</td>
</tr>
<tr>
<td width="50%" align="center" valign="top"><a href="docs/images/editing-breakdown/03-kill-bill-advantage.jpg"><img src="docs/images/editing-breakdown/03-kill-bill-advantage.jpg" width="100%" alt="A high, wide view of the snowy courtyard shows O-Ren standing and the Bride on the ground."></a><br><b>Shot 11 · The wide shot reveals</b><br>One fighter stands. The other is down.</td>
<td width="50%" align="center" valign="top"><a href="docs/images/editing-breakdown/04-kill-bill-suspense.jpg"><img src="docs/images/editing-breakdown/04-kill-bill-suspense.jpg" width="100%" alt="The fighters cross blades in a wide shot. We can see their footwork, but the cut to a close-up will reveal who was hurt."></a><br><b>Shot 21 · The wide shot withholds</b><br>We can follow the fight, but who was hit?</td>
</tr>
</table>

The [case study](skills/film-editing-breakdown/references/雪地决斗复盘.md) covers five revisions. Its [example data](skills/film-editing-breakdown/references/snow.json) contains timing and text for 51 shots and 29 lessons. Supply your own footage to render the video. The [production guide](skills/film-editing-breakdown/references/制作手册.md) explains how to edit the captions in Markdown and export a new version.

```text
/film-editing-breakdown Analyse this scene. Show me a sample frame and explain
what each edit makes the viewer expect before rendering the full video.
```

In Codex, copy the full skill folder to `~/.codex/skills/` and invoke `$film-editing-breakdown`. When running the scripts with a Claude Code installation, set `S` in the guide to the installed folder, for example `$HOME/.claude/skills/film-editing-breakdown`.

---

## How to use these skills

### What you need

- **Claude**: the original projects were done in the Claude desktop app. Claude runs the computation in the cloud, reads the footage and runs ffmpeg through the linked computer, and drives the local Blender through Blender MCP.
- **Blender** + **a Blender MCP add-on** (for example the open-source [blender-mcp](https://github.com/ahujasid/blender-mcp)): all modelling and rendering goes through the add-on's `execute_blender_code`. People meshes can optionally come from the add-on's Hyper3D Rodin, and assets from Poly Haven.
- **GPT-image-2** (for the costume, props and makeup skills): the original projects called it through MuleRouter's API, with the key passed only as an environment variable, never written to a file.
- **Python libraries**: `opencv-python`, `numpy`, `scipy`, `Pillow`, `pycolmap` (SfM); the long-take skill also needs `onnxruntime` (YOLOX) and `mediapipe`; subtitle recognition uses `rapidocr-onnxruntime`.
- **ffmpeg**: with libass if you want to burn in subtitles.
- The editing breakdown uses Node.js 20 or later, FFmpeg with ffprobe and `@napi-rs/canvas`. The skill includes Source Han Sans CN and its [font licence](skills/film-editing-breakdown/assets/LICENSE.txt).
- **Footage**: film files you obtained legally yourself. This repo provides no footage.

### Install

**In the Claude app**: zip a skill folder (the folder itself at the zip's root), then upload and enable it under Customize → Skills. See the official guide: [Use custom skills](https://support.claude.com/en/articles/12512198-use-custom-skills).

```bash
cd skills
for s in film-*; do zip -r "$s.zip" "$s"; done
```

**In Claude Code**: copy the folders into `~/.claude/skills/` (personal) or `.claude/skills/` in a project (project). See the [Claude Code docs](https://code.claude.com/docs/en/skills).

```bash
cp -r skills/film-* ~/.claude/skills/
```

The `SKILL.md` files are written in Chinese. Claude reads them fine either way, and you can talk to it in English; ask it to reply and label the video in English.

### How to ask

Give it enough context: where the footage is, start and end timecodes to the second, and how you want the result presented. For example:

```text
/film-set-longtake Reconstruct the opening long take of Breaking News, 01:20.8–08:07.7.
The film is in my "Film sources" folder. Make a comparison video with the set
(seen from behind the camera) on top and the original below. Use English labels.
```

```text
/film-set-multicam Reconstruct the cult-hall scene in The Pig, the Snake and the Pigeon, 1:45:06–1:52:49.
Reconstruct every camera and light as a top-down plan; whenever the film cuts,
light up the camera that shot it. Use English labels.
```

From there, the AI first confirms scope, layout and accuracy with you, and gives a plan and a time estimate before the heavy work starts. Your main job is reviewing: go through the same-camera comparison PDF and point out problems as "page X, frame Y".

### About the scripts

`scripts/` holds the code actually run for the long-take and multi-shot projects. Paths, timecodes, room dimensions and camera parameters are specific to those films and need changing one by one for a new film. Read `SKILL.md` first, and look at the matching script when you reach that step. Script indexes:

- Long take: [`skills/film-set-longtake/scripts/README.md`](skills/film-set-longtake/scripts/README.md)
- Multi-shot: [`skills/film-set-multicam/README.md`](skills/film-set-multicam/README.md)
- Shot-by-shot video: [`skills/film-shot-by-shot-video/README.md`](skills/film-shot-by-shot-video/README.md)
- [Editing breakdown guide](skills/film-editing-breakdown/references/制作手册.md) (in Chinese) · [Example data](skills/film-editing-breakdown/references/snow.json)
- [Location reconstruction tools](skills/film-space-reconstruction/references/tools.md) (in Chinese) for frame selection, Blender landmark projection and PNG sequence checks. Frame selection uses Python with Pillow, FFmpeg and ffprobe.

The other 7 skills are a `SKILL.md` only, with the algorithms and parameters written into the text.

---

## Repository layout

```text
.
├── README.md                          # Chinese
├── README.en.md                       # English (this page)
├── docs/images/                       # images for both pages
│   ├── departments/                   #   costume, props and lighting cards (18 vertical images)
│   ├── costume/                       #   La La Land costume
│   ├── makeup/                        #   Darkest Hour makeup
│   ├── long-take/
│   ├── multishot/
│   ├── shot-video/
│   └── technique-supercut/            #   Yi Yi technique supercut
└── skills/
    ├── film-set-longtake/             # Shooting set · long take
    │   ├── SKILL.md                   #   the skill itself
    │   ├── references/                #   commands, spatial continuity, ensemble blocking, in-car rigs and four-panel layouts
    │   └── scripts/                   #   scripts to adapt + reference/ (the Breaking News and Children of Men code as run)
    ├── film-set-multicam/             # Shooting set · multi-shot
    │   ├── SKILL.md
    │   ├── README.md                  #   script index
    │   └── scripts/                   #   02_geometry … 07_showcase, grouped by stage
    ├── film-set-multicam-crew/        # Shooting set · multi-shot + crew (passes, settings, crew blocking; vehicle scenes)
    │   └── SKILL.md
    ├── film-space-reconstruction/     # Architectural spaces, camera matching and walkthrough checks
    ├── film-lighting-breakdown/       # Lighting, scene plans and stage reconstruction
    │   └── SKILL.md
    ├── film-costume-reconstruction/   # Costume: the lead's wardrobe in 3D
    │   └── SKILL.md
    ├── film-props-reconstruction/     # Art and props: costumes, props, ageing
    │   └── SKILL.md
    ├── film-makeup-reconstruction/    # Makeup: prosthetics, wig, makeup, stripped and applied layer by layer
    │   └── SKILL.md
    ├── film-shot-by-shot-breakdown/   # Shot-by-shot report (HTML/PDF)
    │   └── SKILL.md
    ├── film-shot-by-shot-video/       # Shot-by-shot video + notes
    │   ├── SKILL.md
    │   ├── README.md                  #   script index
    │   ├── scripts/                   #   01_device_encode … 08_export_notes + templates/
    │   └── examples/possible-love/    #   per-shot analysis, anchors and public notes for Possible Love
    ├── film-technique-supercut/       # Shot-by-shot: technique supercut video
    │   └── SKILL.md
    └── film-editing-breakdown/        # Editing breakdown
        ├── SKILL.md
        ├── agents/
        ├── assets/                    # Source Han Sans CN and licence
        ├── references/                # Guide and snow duel case study
        └── scripts/                   # Detect cuts, render, revise and verify
```

---

## A few takeaways

- **Give the AI enough context and it can make something really interesting.** Context = material + goal + feedback: the footage, timecodes to the second, the presentation you want, and notes as specific as "page X, frame Y".
- **It doesn't just do as it's told.** When I first wanted to break down *In the Mood for Love*, it pushed back: Wong Kar-wai's plans grow during the shoot, so anything worked out backwards is a tidy-up on his behalf and makes poor teaching material. Wherever it can't be sure, it marks the result "speculative" on its own.
- **Experience can be kept.** After every project, I had it write the method and the pitfalls into a skill, so the next film doesn't start from scratch. Every skill in this repo came about that way.

Watching it pull dimensions, camera positions and light out of a pile of pixels feels a lot like watching a detective at work. Breaking down a film used to rely on experience and imagination; now you can "walk inside" the scene.

If there's a scene you've always wondered "how did they shoot that?", pick it and give it a try.

---

## Disclaimer

- Film images shown here are copyright of their owners and are used for study and commentary only. The repo contains no footage or complete clips.
- Camera positions, blocking, lighting, costumes and props are all inferred from the finished film and do not represent the productions' actual plans; confidence is marked in each plan table.
- The subtitle scripts contain no translations of film dialogue and do not transcribe lyrics.
