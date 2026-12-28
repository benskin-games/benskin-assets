# The recipe formats

## A concept image

One TOML file in `recipes/concepts/` describes one image. The file name is its id.

| Field | Type | Meaning |
|---|---|---|
| `series` | text | `zone`, `bike`, `passenger`, `uniform`, `bandit`, `prop` or `building` |
| `status` | text | `draft` or `approved`; only a person writes `approved` |
| `version` | number | 0 for a draft; 1 for the first approved image, then one more for each new one |
| `subject` | text | What the image shows, the view and the light |
| `style` | text | The part of the prompt that every recipe shares |
| `colours` | list | Names from `style/palette.toml` |
| `provider` | table | `name`, `api` and `model` that made the image |
| `licence` | table | `output` licence, and the `references` used with theirs |

`just recipes` checks this format.

## A mesh

One TOML file in `recipes/meshes/` describes one mesh. It has the name of its concept recipe.

| Field | Type | Meaning |
|---|---|---|
| `length_m` | number | The real length of the longest horizontal side, in metres |
| `triangles` | number | The limit. A mesh above it fails |
| `finer` | number | Optional. The most triangles of the clean mesh, when `just meshes` makes it finer: see [A finer mesh](#a-finer-mesh) |
| `texture` | number | The side of the texture inside the clean mesh: a power of two from 64 to 1024 pixels. 256 when it is absent |
| `texture_px` | number | Optional. The largest texture that the game streams: a power of two from 64 to 2048 pixels |
| `light` | number | Optional. The most triangles of a second file, `<model>-light.glb`, for the slowest phones. It is one object without a texture: that of `<model>.glb` fits it. When each face shows one plain colour, its smallest parts go first |
| `light_scraps` | number | Optional. The light copy loses each piece that is shorter than this, in metres. The triangles go to the pieces that you see from far, not to rods and bolts |
| `light_largest` | true or false | Optional. `true` keeps only the pieces with the most surface in the light copy, for a building whose picture shows a worn surface |
| `keep_colours` | true or false | Optional. `true` keeps the colours of the texture that a person approved, such as rust and dirt |
| `round` | true or false | Optional. `true` lets the light flow over each part whose faces all turn less than 80 degrees, such as a fruit. The other parts keep flat faces |
| `coats` | list or table | Optional. Other colours for the same mesh: see [The coats of a mesh](#the-coats-of-a-mesh) |
| `material` | text | Optional. The shared picture that the mesh wears: see [A shared picture](#a-shared-picture) |
| `sheets` | true or false | Optional, with a `material` only. `true` for a mesh with leaves, cloth or bowls that have no thickness. It may have open edges, and `just meshes` copies the file as it is. The game must draw both sides |
| `provider` | table | `name`, `api`, `model` and `settings` that made the mesh |

A character has `height_m` in place of `length_m`: see [A character](#a-character).

A model can also have a light copy that somebody made by hand. That copy is a file of its own, with
its own recipes, and its name ends with `-simple`. It keeps the ribs of a roof and the frames of windows, which `light`
would melt. The buildings of the hill quarter have one.

`just meshes` reads the `colours` of the concept recipe, and every field but `provider` and
`texture_px`. The game reads `texture_px`. Without it, a model whose name starts with `bike` or
`sign` goes up to 1024 pixels, and any other up to 512. `just recipes` checks its value.

## A shared picture

Several models can wear one picture, so a whole quarter costs the memory of one. One TOML file in
`recipes/materials/` describes the picture, and `materials/` holds it in three sizes.

| File | For |
|---|---|
| `materials/<name>-2048.png` | Computers |
| `materials/<name>-1024.png` | Phones and browsers |
| `materials/<name>-256.png` | The light level |

| Field | Type | Meaning |
|---|---|---|
| `about` | text | What the picture shows |
| `pixels_per_metre` | number | How sharp it is on a model, at 2048 pixels |
| `licence`, `terms` | text, list | The licence of the photos, and where it stands |
| `sources` | list | The page of each photo |
| `bands` | table | The first row and the number of rows of each material, from the top, at 2048 pixels |

A band repeats from left to right, so a long board needs no stretching. A band can also hold several
skins side by side, as in the picture of the food. Then nothing on it repeats. The bands fill the picture from top to
bottom. `just recipes` checks this, and the size of the files.

A mesh with a `material` holds no picture, and has its real size before `just meshes`. That step checks
its length, triangles and holes, keeps its layout, and moves nothing. So a light copy
that lost a rod still stands where the whole model stands. The fields for colours, coats, parts and light copies do nothing there,
and `just recipes` refuses them.

## A sound

One TOML file in `recipes/sounds/` describes one sound. The file `sounds/<recipe name>.ogg` holds it,
in Ogg Vorbis. A person chose each one by listening.

| Field | Type | Meaning |
|---|---|---|
| `prompt` | text | What the service was asked to make |
| `loop` | true or false | `true` for a sound that repeats: its end joins its start |
| `rpm` | number | Only for the engine: the speed that you hear when the file plays at its own pitch |
| `provider` | table | `name`, `api`, `model` and `settings` that made the sound |
| `licence` | table | `output` licence, and the `terms` of the service that allow it |

`just recipes` checks this format. It also fails when a sound has no recipe, or a recipe no sound.

The engine is `engine-low` and `engine-mid` together. To play it at a speed, change the pitch of each
loop by that speed divided by its `rpm`. Then blend the two: only `engine-low` below 2074 rpm, only
`engine-mid` above 8018 rpm, and a mix between them.

The radio pieces play once and are stereo. All other sounds have one channel.

## The files of a clean mesh

| File | Holds |
|---|---|
| `models/clean/<model>.glb` | The mesh, with its small texture |
| `models/clean/<model>.png` | The same texture at 2048 pixels, from which the game bakes the sizes that it streams. It is sRGB, with 8 bits a channel and no transparency |

A character has its small texture apart: see [A character](#a-character). Both textures have the same layout, so the game can replace one by the other. In the layout, the
pieces of one colour lie together. At 2048 pixels, 50 free pixels surround them, so no other
colour leaks in at 64 pixels. Pieces of the same colour lie closer, to keep the texture sharp.

The whole object in the GLB has the extra value `texture_span_m`: the metres of surface that the
width of the texture covers. The game needs it to choose a size.

## The coats of a mesh

A coat is another texture for the same mesh, with the same layout. Each coat becomes
`models/clean/<model>-<coat>.png`, with 2048 pixels, and `<model>-<coat>-small.png` with the size of the
texture in the GLB. The small one has a palette of 256 colours, so it takes few bytes. The GLB and
its light copy stay as they are.

| Recipe | How it gives its coats |
|---|---|
| With `keep_colours = true` | A list. `coats = ["blue"]` reads `models/<model>-blue.png`, with 2048 pixels and the layout of the GLB |
| With `[[parts]]` and palette colours | A table for each coat. `tank = "cloth_blue"` under `[coats.blue]` gives that part this palette colour |

The run fails when a file is missing, or when a part or a colour does not exist. It also fails when
another model already has the name `<model>-<coat>`.

## What `just meshes` does to a mesh

| Step | Result |
|---|---|
| Shape | Fails when the mesh has too many triangles, or when a part has a hole |
| Size and origin | The length of the recipe. The origin is on the ground, in the centre |
| Colours | Each part gets one colour of its concept recipe: the nearest for most of its surface |
| Grain | The light and dark lines of the original stay, around that colour |
| Texture | The size of the recipe, and a PNG of 2048 pixels. The run fails when a side is too far from its palette colour |

A piece that needs two colours is not supported: cut it, or model it as two pieces.

With `keep_colours = true`, the texture and its layout stay as they are, so the steps for colours and
grain do not run. Such a recipe cannot add faces: no `[[wheels]]`, no `[[blocks]]`, and no hole to
close.

## A finer mesh

With `finer`, the clean mesh has more triangles than the file in `models/`, which stays as it is.
`triangles` is still the limit of that file.

| Step | Result |
|---|---|
| Round parts | Each part whose faces turn little from one to the next gets rounder, up to three times. It stays inside its old shape, so nothing comes through the stripe or the cloth on it |
| Fruit and balls | They get round, however angular they are |
| Hard edges | They get a bevel of 6 mm at most, which catches the light |

Large parts come first, until there are `finer` triangles. The light copy keeps the shape of the file in
`models/`, and `light` says how many triangles it may have. Without `light`, it keeps all of them.

Only a mesh with `keep_colours = true` and one plain colour on each face can get finer. The normals in
the file are smooth, so the game keeps them.

## A character

A recipe with `height_m` describes a character: a person or an animal. `just meshes` keeps its
skeleton, its shape and the colours of its texture.

| Field | Meaning |
|---|---|
| `height_m` | The real height, in metres |
| `texture` | The side of the texture inside the clean mesh. 512 when it is absent |
| `skeleton` | `person`, `four-legs` or `bird`. `person` when it is absent |
| `stance` | `open` for the men and the boys: see [The open stance](#the-open-stance). `as-made` when it is absent |
| `light` | The most triangles of a second file, `<model>-light.glb`, for the slowest phones. It has the same bones, clips and texture layout, so the coats fit it too. A finger that is a piece of its own keeps all its triangles |
| `fine` | The most triangles of a third file, `<model>-fine.glb`, for strong computers: see [The fine copy of a person](#the-fine-copy-of-a-person) |
| `hair` | Coils on the hair of the fine copy: `short`, `coils` or `afro` |
| `earrings` | Golden earrings on the fine copy: `studs`, `drops`, `hoops` or `large-hoops` |
| `coats` | More textures for the same mesh. `black` is `models/<model>-black.png`, with 2048 pixels and the layout of the GLB |
| `[clips]` | The movements to keep, by their name in the source file |

| Field of a clip | Meaning |
|---|---|
| `poses` | The first and the last pose to keep, counted from 0, with 30 in a second. The whole clip when it is absent |
| `loop` | `false` for a movement that plays once. A loop when it is absent |
| `keep_place` | `true` keeps the body where the source file has it, so that two clips join. The clean file centres it when absent |

Players pay for each megabyte, so the files are small. The small texture is `models/clean/<model>-small.png`,
with 256 colours. The clean GLB and its light copy read it from the same folder: copy it with them.
The numbers in a GLB keep only the digits that a player can see.

Without `keep_place`, the clean file never moves the character forward, because the game does. When `poses` cuts a loop out
of a longer clip, its last 6 poses melt into the 6 before its start.

The run fails when:

- the mesh has too many triangles, or its height is not that of the recipe
- a bone of the skeleton is missing, or a point follows no bone or more than four
- the file of a coat is missing
- a loop jumps by more than 2 cm where it starts again

Every person has the same skeleton, that of Mixamo. So a movement made for one plays on another.

The two bandits share one image. The man with the cap is `bandit-cap-disguised` before he covers his
face and `bandit-cap-revealed` after. The man with the open shirt is `bandit-shirt-disguised` and
`bandit-shirt-revealed`. Both files of a man have the same height, skeleton and clips.

The three officers wear the uniform of the police. Their coats are three other forces:

| Coat | Force | Colours |
|---|---|---|
| `gendarme` | Gendarmerie | Petrol grey, with a red beret |
| `intervention` | Intervention unit of the police | Black |
| `municipal` | Municipal police | Purple shirt, midnight-blue trousers and beret |

Each coat becomes `models/clean/<model>-<coat>.png`, and `<model>-<coat>-small.png` with the size of
the texture in the GLB. The game draws the clean GLB with one of them.

### Other clothes

Twenty-six people have more coats: other clothes, often another skin tone, on the same mesh. They add no
triangles. The game picks one coat for each person that it shows.

| Model | Coats |
|---|---|
| `bike-owner` | `pagne`, `green` |
| `crossing-dress-girl` | `school`, `red`, `pagne` |
| `crossing-football-boy` | `plantain`, `stripes`, `grey` |
| `crossing-herder` | `white`, `earth`, `green` |
| `crossing-mother` | `plantain`, `red`, `sky` |
| `crossing-old-woman` | `night`, `rust`, `white` |
| `crossing-primary-pupil` | `khaki`, `checks`, `green` |
| `crossing-schoolboy` | `white-navy`, `sky-grey`, `wine` |
| `crossing-schoolgirl` | `navy`, `wine`, `green` |
| `crossing-street-seller` | `red`, `stripes`, `green`, `print` |
| `crossing-tyre-boy` | `orange`, `sky`, `hoops` |
| `grill-cook` | `white`, `green` |
| `handcart-pusher` | `green`, `yellow`, `sky` |
| `mechanic` | `orange`, `green`, `grey` |
| `night-guard` | `navy`, `olive` |
| `passenger-businesswoman` | `red`, `grey`, `pagne` |
| `passenger-goat-owner` | `checks`, `sky` |
| `passenger-grandfather` | `blue`, `white`, `brown` |
| `passenger-groom` | `charcoal`, `sand`, `wine` |
| `passenger-late-student` | `red-bag`, `khaki`, `stripes` |
| `passenger-market-trader` | `sun`, `indigo`, `fern`, `ember` |
| `rider-elder` | `green`, `yellow`, `black` |
| `rider-football` | `red`, `yellow`, `sky` |
| `rider-rival` | `black`, `blue`, `plantain`, `green` |
| `rider-woman` | `red`, `blue`, `green` |
| `stall-owner` | `indigo`, `sunday`, `clay` |

### A detailed character on an old skeleton

`scripts/bake_body.py` puts the look of a detailed character on the skeleton and the clips of an older
one. The detailed model can have 200,000 triangles. The script paints its colours and the shade of its
folds on one image of 2048 pixels. The new mesh has few triangles and wears that image.

    blender --background --python scripts/bake_body.py -- BEFORE.glb DETAILED.glb AFTER.glb --triangles 6000

| Option | Meaning |
|---|---|
| `--triangles` | The most triangles of the new mesh. 6000 when it is absent |
| `--kind` | `person` or `animal`. The head and the hands of a person get 40% of the triangles, the head of an animal 30% |
| `--here` | The detailed model already stands in its place. Use it after `fit_animal.py` |

Both models stand in the same pose, because the script moves the detailed one onto the old one. The new mesh
has a new texture layout, so every coat is made again.

A service that makes a shape from a picture of an old animal copies its flat facets.
`scripts/round_animal.py -- BEFORE.glb SHAPE.glb AFTER.glb` smooths them away and keeps the pose. Then
the service paints the round shape, and `bake_body.py` does the rest.

### A new body for an animal

A new model of an animal has other proportions than its old skeleton. `scripts/fit_animal.py` moves the joints
into the new model. No bone turns, so the clips still fit.

    blender --background --python scripts/fit_animal.py -- BEFORE.glb DETAILED.glb SKELETON.glb PLACED.glb

| File | What it is |
|---|---|
| BEFORE | The animal before its small joints, named after its recipe, such as `zebu.glb` |
| DETAILED | The new model. It stands straight and looks towards -Y |
| SKELETON | Written: BEFORE with its joints where the new model has them |
| PLACED | Written: the new model at the size of the game. Give it to `bake_body.py --here` and `finer_body.py --here` |

`scripts/mesh_tools/animal_fits.py` says where the joints are in each new model, and
`scripts/mesh_tools/animal_parts.py` where its eyes and its mouth are. Make `drink` again for the new body,
because it depends on the length of the neck.

A light body has too few triangles for loose hairs, such as the mane of the donkey. `scripts/comb_hair.py` joins
them into one solid shape:

    blender --background --python scripts/comb_hair.py -- PLACED.glb COMBED.glb --animal crossing-donkey

Give COMBED to `bake_body.py --shape` and to `finer_body.py` in place of PLACED.

### The fine copy of a person

A person has up to three files in `models/clean/`. All have the same skeleton and the same layout of the
picture, so the game changes one for another while the person moves.

| File | Triangles | What it holds |
|---|---|---|
| `<model>-light.glb` | `light` | The shape, for the slowest phones. Its fingers do not bend |
| `<model>.glb` | `triangles` | The shape, the clips and the name of the small texture |
| `<model>-fine.glb` | `fine` | The shape alone, for a strong computer that shows the person from near |

`models/<model>-fine.glb` is its source. `scripts/finer_body.py` makes it from the detailed model that
`bake_body.py` used:

    blender --background --python scripts/finer_body.py -- BODY.glb DETAILED.glb AFTER.glb --triangles 24000

BODY is `models/<model>.glb`. The script gives the detailed model the layout of BODY, so the picture and
every coat fit. It copies how the light falls on the detailed model, so each fold still shows.

The driver has no detailed model. `scripts/rounder_body.py -- BODY.glb AFTER.glb` rounds off his own shape
and adds no detail.

### The hair and the earrings

The picture of a person shows the hair as a smooth cap. With `hair`, `just meshes` covers it with small
coils, which add about 6,000 to 15,000 triangles to those of `fine`. Each coil takes the colour of the cap
below it, so every coat fits. The run fails when the crown and the cheeks have the same colour.
Someone with braids, a hat or a scarf needs no `hair`: their fine copy already has the shape.

`earrings` hang from the lowest place of each ear. An ear below a scarf or a cap has none.

### The fingers

The skeleton of Mixamo ends at the hand. `just meshes` finds the fingers of a person with `fine`, and
gives each three bones, such as `mixamorig:LeftHandIndex1`. It then lays them in every pose of a clip:

| Hand | Clips |
|---|---|
| Loose | `stand`, `wait`, `walk`, `catch_breath`, `sit`, `ride` and each clip without another hand |
| Closed | `run`, `run_tired`, `anger` |
| Around a thing | `push`, `repair`, and each clip that ends with `_carry` |
| Right hand open, left hand loose | `wave`, `stop_order`, `sit_order`, `stand_arm_up`, `walk_arm_up` |

The bones of the fingers come last in the file, so the light copy fits the same skeleton. The driver and
the riders keep the fingers of their source files.

### The joints of the animals

`scripts/animal_joints.py -- BEFORE.glb AFTER.glb` gives an animal the joints that Meshy leaves out, and shares its
skin among all bones again, so that no thigh tears. Run it once, on a body that `bake_body.py` made.
`scripts/mesh_tools/animal_parts.py` says where the parts of each animal are.

| Part | Who has it | When it moves |
|---|---|---|
| `lid.L`, `lid.R` | All | A blink, in every clip where the animal stands or lies |
| `jaw` | Animals with four legs | It chews in `idle` and `carried`, and swallows in `drink`. The dog and the cat only swallow |
| Ears | Animals with four legs | They turn one at a time, and lie back in `run` |
| `wing.L`, `wing.R` | Birds | They open in `run`, and settle once in `idle` |
| `toe1.L` and `claw1.L`, up to 4 on each foot | Birds | They close while the foot is off the ground |

The clip `idle` of an animal with four legs is 6.7 seconds long, with one look to each side.

Then `scripts/finer_body.py -- BODY.glb DETAILED.glb AFTER.glb --triangles 30000 --kind animal` makes the fine
copy `models/<model>-fine.glb` for strong computers. Make it again after each change of the body.

### The arms and the clothes

Meshy makes a clip for a thin body, so the hands of someone in a wide robe go into it. `just meshes`
looks at each pose and swings the upper arm out, just until the arm and the hand are 1.2 cm outside the
cloth. The arm swings gently, never by more than 40 degrees. The run prints the widest swing of each clip.

Some hands stay where they are. In `steer`, `steer_bent`, `push` and `repair` they hold a thing that does
not move with them. In `pay` they reach into a pocket.

In `ride` the hands rest on the thighs. An arm that swings out would leave the legs, so the run looks for a
place on the thigh where the hand is free. It turns the shoulder and bends the elbow for that.

### The open stance

Men in Cameroon rarely stand or walk with their feet together, but the clips of Meshy do. `just meshes`
corrects them when a recipe says `stance = "open"`. The models in `models/` stay as they are.

| Clips | Between the ankles, as a share of the width of the hips | Each foot points outwards by |
|---|---|---|
| `stand`, `stand_carry`, `wait`, `wait_carry`, `wave`, `pay`, `catch_breath` | 1.8 | 30 degrees |
| `walk`, `walk_carry`, `push` | 1.35 | 24 degrees |
| `run`, `run_carry`, `run_tired` | 1.0 | 16 degrees |

These are the least: a clip with wider feet keeps them. The whole clip moves by the same amount, so the
length of a step stays, and the feet do not slide. The other clips, such as those on the bike, stay as
they are.

## A mesh with named parts

A recipe with `[[parts]]` gives a file with one object for each part, so the game can find it by
name. A mesh without them stays one object.

Places are in metres on the clean mesh: `x` along its length, `y` across, `z` up. A box is
`[x, y, z, x, y, z]`: its lowest corner, then its highest. A box chooses the pieces that have their
middle in it.

| Field | Meaning |
|---|---|
| `scraps` | Deletes the open pieces with this many triangles or fewer |
| `delete` | Boxes of the pieces to delete |
| `[[cuts]]` | Cuts the pieces in the box `at`: where two `colours` meet, or around the `faces` in a box, which get a `colour` |
| `[[paint]]` | Gives a palette `colour` to the pieces in the box `at` |
| `[[wheels]]` | Replaces the tyre in the box `at` by `tyre_<name>` and a rim in `wheel_<name>`, with this many `sides`. `tyre` and `rim` list the radius and the `y` of each corner |
| `[[blocks]]` | Adds a `box` of a `colour` to a `part` |

Then the holes are closed, and `[[parts]]` names the pieces. A piece takes the first part that
matches, and the others are the part `frame`.

| Field of a part | Meaning |
|---|---|
| `name` | The name in the file |
| `at` | A list of boxes |
| `parent` | The part that moves it. Without one, it hangs from the whole object |
| `turns_at` | The point it turns around. A wheel has its axle without this field |
| `axis` | The direction that becomes the vertical of the part. Without one, it is the vertical of the bike |

## A mesh that breaks

A recipe with a `[broken]` table also gives `models/clean/<model>-broken.glb`: the clean mesh, cut
into pieces. No second model is needed.

| Field | Meaning |
|---|---|
| `cuts` | 1 to 3 places along `x`, from the lowest to the highest. They give 2 to 4 pieces |
| `inside` | The palette colour of the inside of a cut |

Each cut has a rough edge, and the same recipe always gives the same one. The pieces are named
`piece_1`, `piece_2` and so on, from the lowest `x`. Each turns around its middle. Where the file puts them,
together they look like the intact mesh. They use the same texture layout, so the PNG of the intact
mesh fits them too. All the pieces together have at most 1.5 times the `triangles` of the recipe, or 1.5
times `finer` when it has one.

A mesh with named parts cannot break.

## The parts of the handcart

The handcart looks towards `-x`, as the bike does. Its push bar is at `x` = 0.98 m, 0.95 m high.
`wheel_left` and `wheel_right` turn around their axle, and `body` is the rest with the load. A script
builds it: see [The vehicles built from shapes](#the-vehicles-built-from-shapes).

The model `handcart-pusher` is the man who pushes it. In his clip `push`, his hands hold the bar when
he stands 0.32 m behind it and looks the same way as the cart.

## The things that passengers hold

Four passengers hold their things in two clips: `wait_carry` standing and `walk_carry` walking. The
things are models of their own. The game hangs the clean mesh from the bone of this table, with the
place and the turn of the GLB file. A turn is a quaternion `x, y, z, w`.

| Passenger | Model | Bone | Place | Turn |
|---|---|---|---|---|
| `passenger-market-trader` | `prop-plantain-tray` | `mixamorig:Head` | `-0.017, 0.225, -0.023` | `-0.064, 0.037, 0.037, 0.997` |
| `passenger-goat-owner` | `goat`, at 0.62 of its size | `mixamorig:Spine2` | `-0.011, -0.273, 0.214` | `0.134, 0.694, 0.170, 0.687` |
| `passenger-grandfather` | `prop-walking-stick` | `mixamorig:RightHand` | `-0.621, 0.562, 0.550` | `-0.802, -0.216, -0.331, 0.447` |
| `passenger-grandfather` | `prop-radio` | `mixamorig:LeftHand` | `0.035, 0.133, -0.005` | `0.099, -0.444, -0.700, 0.550` |
| `passenger-businesswoman` | `prop-phone` | `mixamorig:RightHand` | `-0.044, 0.009, -0.004` | `0.086, -0.344, -0.226, 0.907` |
| `passenger-businesswoman` | `prop-phone` | `mixamorig:LeftHand` | `0.039, 0.037, -0.005` | `0.081, 0.367, 0.201, 0.905` |

The goat plays its clip `carried`: its legs hang and it looks around. The walking stick touches the
ground together with the left foot.

## Animals at the water

| Model | Clip | What it shows |
|---|---|---|
| `zebu`, `goat`, `crossing-dog`, `crossing-pig` | `drink` | A loop. The hooves stay, and the muzzle laps 1 to 6 cm under the ground |
| `crossing-pig` | `wallow` | 7 seconds. The pig lies down, rolls on its back in the mud, stands up and shakes itself. It starts and ends on its feet |

The head goes down far in `drink`. Blend from `idle` in 0.8 seconds or more.

## The parts of the bike's variants

`bike-umbrella`, `bike-luxury` and `bike-broken` hold only what changes on the bike. Add the place in
the table to the origin of `bike.glb`. As above, `z` is up here.

| Model | Its place on the bike | Parts | Hide on the bike |
|---|---|---|---|
| `bike-umbrella` | `[0.065, 0, 0.980]` | `frame` is the pole. Show `umbrella_open` or `umbrella_closed` | Nothing |
| `bike-luxury` | `[0.071, 0, 0.280]` | `frame` is the red seat with its backrest. `lamps` and `light_row` shine. `cap_front` and `cap_rear` turn with the wheels | `seat` |
| `bike-broken` | `[-0.031, -0.060, 0.176]` | `frame` is the torn seat. `headlamp_glass`, `mirror_left` and `mudguard_front` replace the parts of the same name | `seat`, `headlamp_glass`, `mirror_left`, `mudguard_front` |

The pole of the umbrella, the mirror, the mudguard, the glass and the caps move with the parts of the
bike that hold them. The open umbrella and the luxury parts together add 486 triangles to the bike.

The basic bike needs no model: hide `rack`, `guard_left`, `guard_right` and `mirror_left`.

## The other bikes

`bike-giant` is the 3.2 m bike that welders build for six passengers. `bike-trail` is for bad roads,
and `bike-scooter` is a small town scooter. Their parts have the names of those of `bike`. The front of
the scooter is one piece, so its handlebar does not turn. None of them has broken parts yet.

## The loads

A load has one part. Add the place in the table to the origin of the vehicle. `z` is up here. The
loads for a roof also fit the racks of the other buses: change `x` and `z`.

| Model | On | Its place | Triangles |
|---|---|---|---|
| `load-roof-market` | `prop-minibus` | `[0.618, -0.005, 2.100]` | 2508 |
| `load-roof-mattress` | `prop-minibus` | `[0.600, 0.000, 2.089]` | 288 |
| `load-roof-luggage` | `prop-station-wagon` | `[0.710, -0.005, 1.653]` | 776 |
| `load-roof-tarp` | `prop-midibus` | `[-0.030, 0.000, 2.740]` | 758 |
| `load-back-plantains` | `prop-pickup` | `[1.324, 0.000, 0.873]` | 3474 |
| `load-back-cement` | `prop-tricycle` | `[0.789, 0.000, 0.726]` | 1472 |
| `load-back-cans` | `prop-tricycle` | `[0.752, -0.001, 0.720]` | 1512 |
| `load-back-drums` | `prop-pickup` | `[1.290, 0.000, 0.820]` | 876 |
| `load-bike-sacks` | `bike` | `[0.800, 0.000, 0.850]` | 296 |
| `load-bike-plantains` | `bike` | `[0.838, 0.010, 0.444]` | 2052 |
| `load-bike-baskets` | `bike` | `[0.820, 0.000, 0.445]` | 988 |
| `load-bike-cans` | `bike` | `[0.805, 0.000, 0.465]` | 516 |
| `load-bike-hens` | `bike` | `[0.800, 0.006, 0.398]` | 804 |
| `load-bike-gas` | `bike` | `[0.780, 0.000, 0.845]` | 288 |
| `load-bike-mattress` | `bike` | `[0.800, 0.000, 0.844]` | 416 |
| `load-bike-music` | `bike` | `[0.833, 0.000, 0.845]` | 336 |
| `load-bike-party` | `bike` | `[0.411, 0.001, 0.814]` | 736 |

Each load for the bike sits on its rack, so it hides nothing. `load-bike-party` has flowers on the
handlebar, which do not turn with it.

## The things that people carry

| Model | Who holds it |
|---|---|
| `prop-packet-box` | `crossing-street-seller`, on his shoulder |
| `prop-black-umbrella` | `crossing-old-woman` |
| `prop-shopping-bag` | `crossing-mother` |
| `prop-herder-stick` | `crossing-herder` |
| `prop-football` | `crossing-football-boy`, at his feet |
| `prop-hoop-tyre`, `prop-hoop-stick` | `crossing-tyre-boy` |

The sticks lie along `x`. In the clip `walk_carry`, the hand holds the thing. The boy with the tyre also
has `run_carry`. The game hangs the clean mesh from the bone of the hand, with the place and the turn
of this table. They are those of the GLB file, and a turn is a quaternion `x, y, z, w`.

| Model | Bone | Place | Turn |
|---|---|---|---|
| `prop-packet-box` | `mixamorig:LeftHand` | `0.018, 0.025, 0.026` | `0.538, 0.766, 0.336, 0.101` |
| `prop-black-umbrella` | `mixamorig:LeftHand` | `0.083, 0.068, -0.071` | `-0.356, 0.738, 0.569, 0.071` |
| `prop-shopping-bag` | `mixamorig:LeftHand` | `0.058, 0.532, 0.007` | `-0.883, 0.036, 0.467, 0.015` |
| `prop-herder-stick` | `mixamorig:LeftHand` | `-0.086, 0.102, 0.148` | `-0.300, -0.813, -0.450, 0.215` |
| `prop-hoop-stick` | `mixamorig:RightHand` | `-0.039, 0.267, 0.010` | `0.687, 0.719, 0.062, 0.086` |

The hand keeps its direction during the whole clip, so the umbrella and the bag stay upright. The tyre
is not in a hand. It rolls 0.72 m in front of the boy and 0.20 m to his right, and the game turns it.

## The things of the street

Most of these models come from the approved `zone-*` images. The others have no image before them: their
concept image is a picture of the model. The front of a building, a stall or a chair looks
towards `-y`. A vehicle looks towards `-x`, as the bike does.

| Group | Models |
|---|---|
| Vehicles | `prop-taxi`, `prop-car`, `prop-police-car`, `prop-suv`, `prop-minibus`, `prop-bus`, `prop-truck`, `prop-pickup`, `prop-station-wagon`, `prop-midibus`, `prop-hatchback`, `prop-tricycle`, `prop-dump-truck`, `prop-market-truck`, `prop-tanker`, `prop-timber-truck`, `prop-container-truck` |
| Loads | See [The loads](#the-loads) |
| Market | `prop-parasol-*` in four colours, `prop-food-stall`, `prop-cloth-stall`, `prop-fruit-crate`, `prop-basket`, `prop-shoe-mat` |
| Bar | `prop-chair-*` in three colours, `prop-chair-stack-*` in two colours, `prop-plastic-table`, `prop-bottle-crates`, `prop-grill`, `prop-string-lights` |
| Roadside | `prop-street-lamp`, `prop-street-lamp-broken`, `prop-power-pole`, `prop-billboard`, `prop-tyre-pile`, `prop-jerrycan`, `prop-barrier`, `prop-drum`, `prop-traffic-cone`, `prop-road-divider`, `prop-road-sign`, `prop-gutter-planks`, `prop-branch`, `prop-mattress` |
| Plants | `prop-tree-large`, `prop-tree-small`, `prop-bush`, `prop-palm`, `prop-banana-plant`, `prop-flower-hedge` |
| Street life | See [Street life](#street-life) |
| Buildings | `building-*`: `tin-house`, `shop`, `bar`, `two-storey`, `flats`, `unfinished`, `villa`, `kitchen`, `kiosk`, `wall`, `barbed-wall`, `gate`, `repair-shop`, `veranda`, `bank`, `glass-office`, `police-hut`, `guard-booth`, `scrapyard` |
| Houses | See [The houses](#the-houses) |
| Factories | `building-*`: `power-station`, `transformer-yard`, `fuel-tanks`, `warehouse`, `warehouse-2`, `bottling-works`, `factory`. The power station follows photos of the one at Dibamba, near Douala |
| Quarry | See [The quarry](#the-quarry) |
| Nkongsamba | `building-*`: `station`, `goods-shed`, `market-gate`, `covered-market`, `lele-monument`, `town-hall`, `parade-stand`, `old-wagon`, `cathedral`, `round-church`. The wagon, the cathedral and the round church are our own design. The others follow photos |
| In a hand | `prop-student-papers`, `prop-driver-papers`, `prop-torch` |
| Back yard | `prop-washing-line`, `prop-cooking-pot`, `prop-cooking-fire` |
| Bike | `prop-tool-box`, `prop-spanner`, `prop-padlock` |
| Landmarks | See [The landmarks](#the-landmarks) |

Sixteen vehicles have no recipe: see [The vehicles built from shapes](#the-vehicles-built-from-shapes).
`prop-midibus`, `prop-market-truck`, `prop-timber-truck` and `prop-container-truck` have one. These four
have the parts `frame`, `wheel_front_left`, `wheel_front_right`, `wheel_rear_left` and `wheel_rear_right`.

For every vehicle, left is the left of its driver. A wheel turns around its own `z` in the GLB file.
The front wheels steer around their own `y`. A rear wheel of the truck is two tyres on one axle.

`prop-timber-truck` and `prop-container-truck` have four axles: `wheel_middle_1_*` and
`wheel_middle_2_*` stand between the front and the rear.

Most vehicles have [coats](#the-coats-of-a-mesh). Three colours of the taxi are those of real towns:
green for Brazzaville, blue for Pointe-Noire and red for Dolisie, each with a white roof.

Except for the vehicles, each shade fills one plain square of the texture. So 64 pixels look the same
as 2048, and `texture_px = 64` saves memory.

### Street life

What fills a street, after photos of Mbouda, Penja, Bafia and Douala. Every model has a light copy.

| Group | Models |
|---|---|
| Goods on the ground | `prop-goods-*`: `avocados`, `potatoes`, `tomatoes`, `onions`, `roots`, `plantains`, `pineapples`, `peanuts`, `fish`, `charcoal`, `watermelons`, `greens`. More of them in [New goods, trees and statues](#new-goods-trees-and-statues) |
| Crates and baskets | `prop-crate-*`: `mangoes`, `oranges`, `tomatoes`. `prop-basket-*`: `tomatoes`, `peppers` |
| Street food | `prop-food-*`: `beignet-fire`, `beignet-stool`, `braise`, `soya`, `breakfast`, `water`, `pot`, `palm-wine` |
| Fuel | `prop-fuel-bottles` |
| Trees | `prop-tree-*`: `mango`, `almond`, `flamboyant`, `ashoka`, `papaya`, `coconut`, `baobab`, `eucalyptus` |
| Plants | `prop-plant-*`: `bamboo`, `raffia`, `maize`, `cocoyam`, `traveller`, `bougainvillea`, `thorn-fence`, `tyre-pot` |
| Painted signs | `prop-sign-*`: `coiffure`, `pneus`, `menu`, `photo`, `milestone`, `marche`, `couture`, `a-vendre` |
| For sale and at work | `prop-craft-*`: `bed`, `sofa`, `doors`, `gate`, `sewing`, `workbench`, `basins`, `stools`, `pots` |
| Rubbish | `prop-rubbish-*`: `heap`, `container`, `bin`, `litter`, `fridge`, `ashes`, `tv`, `rubble` |
| Building site | `prop-site-*`: `sand`, `gravel`, `blocks`, `wheelbarrow`, `cement`, `rebar`, `mixer`, `scaffold`, `poles` |
| Animals | `crossing-*`: `donkey`, `cat`, `duck`, `egret`, `camel` |

The baobab, the thorn fence, the donkey and the camel belong to the dry north. Raffia grows in wet valleys,
and eucalyptus on the hills of the west. The new crates and baskets have the size of the old ones.

### The houses

Fifteen kinds of houses from CEMAC countries. Each kind has two versions: the second has the same name with `-2`.
Each version has its own concept image. The longest side on the ground is for the first version.

| Kind | Model | Longest side |
|---|---|---|
| Plank house | `building-plank-house` | 8.1 m |
| House on posts | `building-stilt-house` | 7 m |
| Row of rooms to rent | `building-room-row` | 16.9 m |
| Earth brick house | `building-earth-brick-house` | 7.3 m |
| Brick house with a veranda | `building-brick-hipped-house` | 9.7 m |
| Wooden house with a balcony | `building-balcony-house` | 8.3 m |
| Old trading house | `building-merchant-house` | 16 m |
| House with three pointed roofs | `building-three-point-house` | 13.5 m |
| Hall of a chief | `building-chief-hall` | 13 m |
| Villa on a hill | `building-hill-villa` | 16 m |
| Flat earth house | `building-flat-earth-house` | 8.3 m |
| Compound of round houses | `building-round-compound` | 15.5 m |
| Shell house | `building-shell-house` | 11.6 m |
| Unfinished house where people live | `building-half-finished-home` | 10 m |
| Corner house with a covered walk | `building-corner-arcade` | 14.1 m |

The back of a house is plain, so place it away from the road. `building-half-finished-home` has people in it,
and `building-unfinished` has nobody.

### The hospital and the schools

Twelve models. Photos of hospitals and schools in Cameroon gave the ideas, but none copies a real building.
Their words are painted in French. All walls are worn: red earth, rain streaks and peeled paint. The two
largest have a picture of their own. The other ten share two: `hospital-quarter` and `school-quarter`,
and each has a light copy that ends with `-simple`.

| Thing | Models | Length |
|---|---|---|
| Main block of the hospital, 22 m high, with a clock and a green cross | `building-hospital` | 39.2 m |
| Entrance for emergencies, with a wide roof for vehicles | `building-hospital-emergency` | 19 m |
| Pavilion with beds | `building-hospital-ward` | 23.6 m |
| Covered way between pavilions. Several stand in a row | `building-hospital-walkway` | 6 m |
| Gate of the hospital, with 7.5 m between its posts | `building-hospital-gate` | 29.1 m |
| Pharmacy | `building-pharmacy` | 10.2 m |
| Large block of the lycée, with two floors | `building-lycee` | 40.9 m |
| Three old classrooms | `building-classrooms` | 26.7 m |
| Gate of the lycée, between two giant pencils | `building-lycee-gate` | 22.6 m |
| Mast with the flag, bell of the school, bed on wheels | `prop-flag-mast`, `prop-school-bell`, `prop-stretcher` | 1.7 to 4 m |

### The ministries

Seven models after photos of ministries and public buildings in Yaoundé. None shows any writing or coat of arms.

The texture of each shows worn concrete, rain streaks, moss, red dust and curtains behind the glass. Two
photos from ambientCG, CC0, give the grain. The light copy keeps the texture and only the largest pieces:
see `light_largest`.

| Thing | Model | Longest side on the ground |
|---|---|---|
| Tower with thirteen floors, 58 m high | `building-ministry-tower` | 22.8 m |
| Ministry with a folded roof | `building-ministry-slab` | 35.8 m |
| Ministry between two blue towers | `building-ministry-slab-2` | 37.9 m |
| Office behind blades of burnt clay, with its yard | `building-ministry-office` | 26.8 m |
| Old administration with a roof of corrugated iron, with its yard | `building-ministry-office-2` | 26.8 m |
| Round council hall | `building-council-hall` | 23.2 m |
| Middle of a roundabout, with three carved poles | `building-carved-poles` | 10 m |

The yard of an office has railings along the road, an open gate and the booth of a guard.

### The university

Eight models after photos of campuses in Yaoundé. None shows any writing.

| Thing | Model | Longest side |
|---|---|---|
| Faculty with a clock tower, 22 m high | `building-faculty` | 32.2 m |
| Lecture hall with ochre walls | `building-lecture-hall` | 26.6 m |
| Lecture hall of stone, with the plan of a fan | `building-lecture-hall-2` | 20.6 m |
| Round concrete roofs, where students sit | `building-mushroom-roofs` | 11.2 m |
| Rooms for students, on three floors | `building-student-rooms` | 21.5 m |
| Hut for copies | `building-copy-shop` | 4.6 m |
| Gate of the campus, with 9 m between its feet | `building-campus-gate` | 25.4 m |
| Notice board | `prop-notice-board` | 3.6 m |

Their roofs are corrugated sheets, with real waves. Each model has a light copy.

### Places and sizes

- `building-veranda`: the bike rides along `x`, between the wall and the posts. The way is 2.3 m wide, with a
  ramp at each end. The floor is 0.16 m high.
- `prop-cooking-pot` stands on `prop-cooking-fire`, 0.17 m above the ground. The two are separate, so the pot
  can fall.
- `prop-string-lights` hangs between two points 6 m apart. The file has no posts.
- `prop-branch` lies on two stones and closes 5.3 m of road.
- `building-scrapyard`: its entrance looks towards `-y`, and the yard is open to the sky. It has no ground of
  its own. It wears the shared picture `scrapyard`, as its light copy `building-scrapyard-simple` does.
- The things for a hand have no table of places yet: no clip holds them.
- `prop-padlock`: its chain goes around the tyre and the rim of a wheel. The wheel passes through along `y`.

### What replaces a thing after a hit

`prop-drum-dented` replaces `prop-drum`, and `prop-fruit-crate-smashed` replaces `prop-fruit-crate`. They are
whole models. The barrier, both stalls, the chairs and the plastic table break into pieces: see
[A mesh that breaks](#a-mesh-that-breaks).

### The fishing village

After photos of Kribi and Limbe. The boats lie along `x`, with their front at `-x`.

| Group | Models |
|---|---|
| Homes | `building-fisher-house`, `building-fisher-house-2` |
| Work | `building-fish-shelter`, `building-smokehouse`, `building-beach-bar`, `prop-net-heap` |
| Boats | `prop-fishing-boat`, `prop-fishing-boat-2`, `prop-fishing-boat-upturned` |
| Landmark | `building-lighthouse` |

They all wear the shared picture `fishing-village`: see [A shared picture](#a-shared-picture). Each has a light
copy, `<model>-simple`, which wears the same picture and stands on the same place.

### The scrapyards

Wrecks, engines and cheap parts, as in the scrapyards of Douala and Yaoundé. The front of a building looks
towards `-y`. A car looks towards `-x`, as the bike does. A yard is not one model: place the gate, the
fences and the things apart, so that a rider can go in and through.

| Group | Models |
|---|---|
| Wrecks | `prop-wreck-car`, `prop-wreck-hatchback`, `prop-wreck-minibus`, `building-wreck-stack` |
| For sale | `prop-engine-row`, `prop-panel-rack`, `prop-scrap-heap` |
| Buildings | `building-parts-shop`, `building-mechanic-shed` |
| Around the yard | `building-scrap-fence`, 6.3 m long |
| Landmark | `building-scrap-gate`. The way through it is 5.4 m wide and 3.6 m high, below its sign |

The front of `building-mechanic-shed` is open over 8 m, so a bike can go in below its roof.

They all wear the shared picture `scrapyard`: see [A shared picture](#a-shared-picture). Each has a light
copy, `<model>-simple`, which wears the same picture and stands on the same place.

### New goods, trees and statues

Meshy made these from text, with 30,000 triangles each. A script moved their colours to light models. Each
model wears one of three shared pictures: see [A shared picture](#a-shared-picture). Each has a light copy
that ends with `-simple`.

| Picture | Models |
|---|---|
| `market-goods` | `prop-goods-*`: `ndole`, `medicine`, `palm-nuts`, `sugar-cane`, `cocoa`, `okra`, `papaya-soursop`, `safou`, `crayfish`, `smoked-meat`, `smoked-fish`, `ginger`, `herbs`, `coffee`, `cassava-sticks`, `kola`. Also `prop-tea-basket` |
| `great-trees` | `prop-tree-old-baobab`, `prop-tree-kapok-foot`, `prop-tree-cocoa`, `prop-plant-banana` |
| `statues` | The four statues of the next table |

`prop-tree-kapok-foot` is the lowest 9 m of the tree. Its flat top needs a crown.

| Statue | Town | Height |
|---|---|---|
| `building-statue-fisherman` | Big Wata | 6 m |
| `building-statue-railway` | Vieux Kwat | 4.6 m |
| `building-statue-market-mother` | Grand Tchop | 5.2 m |
| `building-statue-runner` | Black Ground | 5 m |

The statues show no real person, and nothing is written on them.

### The landmarks

Each neighbourhood has one landmark that a player sees from far.

| Neighbourhood | Model | Height |
|---|---|---|
| Market | `building-market-hall` | 17.7 m |
| Housing estate | `building-water-tower` | 25.2 m |
| Bus station | `building-station-gate`: vehicles pass through the gate, 8 m wide and 5 m high | 18.4 m |
| Crossroads | `building-monument` | 14.6 m |
| Lowland | `prop-kapok-tree` | 22.5 m |
| Fishing village | `building-lighthouse` | 15 m |
| Scrapyards | `building-scrap-gate` | 6 m |

### The bridges

A bridge lies along x, with its middle at the origin. The level of the road is at height 0, and the
piles go under the bed of the river.

| Bridge | Long model | Short model | Road |
|---|---|---|---|
| Wood, 3.8 m wide | `building-bridge-wood`, 18.4 m | `building-bridge-wood-short`, 10.4 m | Its own planks |
| Wood for a path, 1.6 m wide | `building-bridge-path-long`, 26 m | `building-bridge-path`, 18.4 m | Its own planks |
| Stone | `building-bridge-stone`, 18.4 m | `building-bridge-stone-short`, 10.4 m | The game draws paving stones on it |
| Concrete | `building-bridge-tar`, 18.4 m | `building-bridge-tar-short`, 10.4 m | The game draws tar on it |

### The quarry

They all wear the shared picture `quarry`: see [A shared picture](#a-shared-picture). Each has a light
copy, `...-simple`, made by the same script.

| Model | What it is |
|---|---|
| `building-quarry-face` | A straight piece of the wall, 32 m long. Its ends slope, so two pieces can overlap |
| `building-quarry-corner` | The end of the pit. The wall goes around it |
| `building-quarry-crusher` | The ramp, the hopper, the jaws and the belt that lifts the stones |
| `building-quarry-screen` | The tower that sorts the stones, two belts and two heaps |
| `building-quarry-conveyor` | A belt on wheels and its heap |
| `building-quarry-weighbridge` | The scales for trucks, a hut, a barrier and the board of the quarry |
| `building-quarry-breakers` | The place where families break stones by hand |
| `prop-quarry-gravel`, `prop-quarry-sand`, `prop-quarry-boulders` | Heaps |
| `prop-digger`, `prop-wheel-loader` | The machines. They look towards `-x`, as the vehicles do |

The screen stands at `x` = 15.10, `y` = -11.96 from the crusher, in Blender, with the same turn. There the belt of the
crusher ends over it. A sand truck is the dump truck in its coat `sand`.

## The people and animals who cross the street

Each figure of the `crossing-*` images is a model of its own, except the man with the handcart: the
approved `handcart` and `handcart-pusher` replace him. The hands are empty, and what a figure holds
is a separate model. The baby of `crossing-mother` is part of her mesh.

In the run, a foot passes through the skirt of `crossing-mother` and `crossing-old-woman`. Let them
walk.

Each of them waits in the clip `stand`. In `stand_carry`, the hand holds the thing as in `walk_carry`, with
the same place and turn. `crossing-schoolgirl` leads the line of pupils: in `stand_arm_up` and
`walk_arm_up`, she raises her right arm.

## The officers and the bandits

| Clip | Who | What they do |
|---|---|---|
| `stand` | All | Waits and looks around. A loop of 4 seconds |
| `stop_order` | The three officers | Holds a hand up for 3 seconds, then lowers it. 4 seconds, once |
| `sit`, `sit_order` | `uniform-corrupt` | Sits on a chair 0.43 m high. In `sit_order`, he holds a hand up without getting up |
| `wave`, `ride` | The bandits | The same as [the passengers](#the-passengers-on-the-bike), since they pose as clients |

## The people of the street

| Model | Who | Clips besides `walk`, `run` and `stand` |
|---|---|---|
| `rider-football`, `rider-rival`, `rider-woman`, `rider-elder` | Other moto-taxi riders | `steer`, `steer_bent` |
| `mechanic` | Repairs bikes beside the road | `repair_kneel`, `repair`: the same as [the driver](#the-driver-off-the-bike) |
| `stall-owner` | Her stall breaks when the player hits it | `anger` |
| `night-guard` | Watches a rich house | `sit`, on a chair 0.43 m high |
| `bike-owner`, `grill-cook` | Collects the daily fee, grills fish at night | None |
| `street-porter`, `street-refuse-collector` | Carries loads at the market, collects the rubbish | None |

The clips `steer` and `steer_bent` of a rider follow the handlebar as those of
[the driver](#the-driver-on-the-bike). They fit the model `bike`. The origin of a rider is the origin of
the bike, not 0.17 m behind it.

## More passengers

Twenty-one more passengers have the clips of [the passengers](#the-passengers-on-the-bike) `ride`, `wave`,
`run_tired` and `catch_breath`, and also `stand`. Their hands are empty.

| Model | Who | On the bike |
|---|---|---|
| `passenger-nurse` | A nurse after the night shift | Astride |
| `passenger-teacher` | A strict teacher | Sideways |
| `passenger-pastor` | A pastor in a black suit | Astride |
| `passenger-kaba-woman` | A large woman in a wide dress | Sideways |
| `passenger-supporter` | A football supporter on match day | Astride |
| `passenger-notable` | A notable of a chiefdom in the west | Astride |
| `passenger-wholesaler` | A rich wholesaler in a long robe | Sideways, since the robe is too narrow |
| `passenger-pregnant-woman` | A pregnant woman | Sideways |
| `passenger-hairdresser` | A young hairdresser | Astride |
| `passenger-mason` | A mason covered with cement dust | Astride |
| `passenger-milk-seller` | A woman who sells milk | Sideways |
| `passenger-pensioner` | A retired civil servant | Astride |
| `passenger-tea-picker` | A woman who picks tea on the mountain | Sideways |
| `passenger-docker` | A docker of the port | Astride |
| `passenger-quarry-worker` | A man who breaks stones | Astride |
| `passenger-fisherman` | A sea fisherman | Astride |
| `passenger-tailor` | A tailor with his measuring tape | Astride |
| `passenger-student-woman` | A student of the university | Astride |
| `passenger-cocoa-farmer` | A cocoa farmer | Astride |
| `passenger-welder` | A welder | Astride |
| `passenger-fishmonger` | A large woman who sells fish | Sideways |

## The old bike

`bike-old` is a slow moped, 1.9 m long. It has the parts `frame`, `handlebar`, `wheel_front` and
`wheel_rear`, which turn as those of [the bike](#the-parts-of-the-bike). No clip fits it yet: its
handlebar and seat are in other places.

## The parts of the bike

The bike looks towards `-x`. Left and right are those of its driver. The axes below are those that
the game reads in the GLB file, where `y` is up. In Blender, `z` is up: its `z` is the `y` of the
file, and its `y` is the `-z` of the file.

| Part | Turns around | Moves with it |
|---|---|---|
| `handlebar`, with the fork and the dials | Its `y`, the line of the fork | `wheel_front`, `mudguard_front`, `headlamp`, `mirror_left`, `mirror_right` |
| `wheel_front`, `wheel_rear`: rim, spokes and hub | Its `z`, the axle | `tyre_front`, `tyre_rear` |
| `stand` | Its `z`, the top of its legs | Nothing |
| `headlamp`, `mirror_left`, `mirror_right` | Their fixing point | `headlamp_glass`, with the headlamp |
| `frame`, `tank`, `seat`, `side_cover_left`, `side_cover_right`, `rack`, `guard_front`, `guard_left`, `guard_right` | Nothing | Nothing |

## The bike of the player

`player-bike` and `player-bike-light` have no recipe and no service made them: `scripts/build_bike.py` builds
both from the shapes in `scripts/bike/`. Change a shape there, then run `just meshes`. The light copy
is for the slowest phones and browsers. Both files have the same parts, in the same places.

The bike has the place, the axes and the parts of [`bike`](#the-parts-of-the-bike), so the driver, the loads and
the variants of `bike` fit it. It has these parts too:

| Part | Turns around | Moves with it |
|---|---|---|
| `fork_lower`, `brake_front`: they slide with the front wheel | Nothing | Nothing |
| `dials`, `cables`, `indicator_front_left`, `indicator_front_right`: they turn with `handlebar` | Nothing | Nothing |
| `swingarm` | Its `z`, where the frame holds it | `chain`, `brake_rear` |
| `shock_left`, `shock_right` | Their top. Their `y` is the line of the spring | Nothing |
| `kick_starter` | Its `z` | Nothing |
| `engine`, `exhaust`, `battery`, `mudguard_rear`, `plate`, `tail_lamp`, `indicator_rear_left`, `indicator_rear_right` | Nothing | Nothing |

Its texture is one square for each shade. A second one says how each colour shines. The shade of
hidden corners is in the first, because these parts are always near each other.

## The trail bike of the player

`player-trail` and `player-trail-light` come from the same script. Their shapes are in `scripts/trail/`, and
`scripts/build_bike.py --only player-trail` builds only them. The trail bike has the parts of `player-bike`, with
the same names and holders, so it breaks and moves in the same way. The seat, the grips and the
footrests are in the same places too, so the driver and his clients need no other clip.

These things differ:

| What | `player-bike` | `player-trail` |
|---|---|---|
| The ground, seen from the origin of the file | At 0 | 8 cm lower, because the whole bike stands higher |
| Radius of the front and rear wheel | 0.310 m, 0.310 m | 0.335 m, 0.315 m |
| How far the front and rear wheel can go up | 0.09 m, 0.07 m | 0.15 m, 0.12 m |
| `mudguard_front` | Slides with the wheel | Stays on the fork, high above the wheel |

`tests/blender/test_build_trail.py` moves each wheel up that far and checks that it touches nothing.

## The city scooter of the player

`player-scooter` and `player-scooter-light` come from the same script, after the image `bike-scooter`. Their
shapes are in `scripts/scooter/`, and `scripts/build_bike.py --only player-scooter` builds only them. The
scooter has the parts of `player-bike`, with the same names and holders. The seat and the grips are in the
same places too. The driver's feet stand at the same height, on a flat floor.

Some names stand for another thing on a scooter:

| Part | On the scooter |
|---|---|
| `tank` | The leg shield, with its box for gloves |
| `frame` | The floor and the smooth tail below the seat |
| `chain` | The case of the belt, on the left |
| `guard_front` | A bent bar on each side of the leg shield |

These measures differ:

| What | `player-bike` | `player-scooter` |
|---|---|---|
| Radius of both wheels | 0.310 m | 0.240 m |
| How far the front and rear wheel can go up | 0.09 m, 0.07 m | 0.08 m, 0.058 m |

`tests/blender/test_build_scooter.py` moves each wheel up that far, turns the handlebar, and checks that
nothing touches.

## The giant bike of the player

`player-giant` and `player-giant-light` come from the same script, after the image `bike-giant`. Their
shapes are in `scripts/giant/`, and `scripts/build_bike.py --only player-giant` builds only them. The bike
is 3.2 m long and carries six clients. It has the parts of `player-bike`, with the same names and holders.

The driver, the engine and all that is in front of them stay where they are on `player-bike`. All that is
behind the clients is 1.2 m further back. That goes for the holders of these parts too: the rear wheel, the
swingarm, the springs and the tail lamp.

Some names stand for another thing on the giant:

| Part | On the giant |
|---|---|
| `frame` | The long tubes with their braces, and the long case of the first chain |
| `chain` | The second chain, from the end of the frame to the wheel |
| `guard_left`, `guard_right` | The boards for the feet of the clients |

These measures differ:

| What | `player-bike` | `player-giant` |
|---|---|---|
| Between the axles | 1.26 m | 2.46 m |
| How far the front and rear wheel can go up | 0.09 m, 0.07 m | 0.08 m, 0.05 m |
| Where the clients sit | On the rear half of the seat | From 0.50 m to 1.88 m behind the origin, 0.276 m apart |

`tests/blender/test_build_giant.py` moves each wheel up that far and checks that nothing touches, except the
mudguard of the front wheel, which moves with it.

## The tricycle of the player

`player-keke` and `player-keke-light` come from the same script, after `prop-keke` of the streets. Their shapes
are in `scripts/keke/`, and `scripts/build_bike.py --only player-keke` builds only them. The tricycle is 2.75 m
long, 1.33 m wide and 1.75 m high. It carries three clients side by side under its roof. It has the parts of
`player-bike`, with the same names, but no `stand`.

The driver finds the grips and the seat where he knows them, but 15 cm lower. His feet stand on a floor 0.36 m
high, ahead of his seat.

Some names stand for another thing on the tricycle:

| Part | On the tricycle |
|---|---|
| `frame` | The yellow bodywork, the roof with its posts, the floor and the wall behind the driver |
| `seat` | The seat of the driver, and the bench of the clients |
| `tank` | The two boxes for gloves |
| `wheel_rear`, `tyre_rear`, `brake_rear` | Those of both rear wheels |
| `swingarm`, `chain` | The arms of both rear wheels, and the shafts that drive them |
| `tail_lamp` | Both red lamps |
| `rack` | The bar behind |
| `guard_left`, `guard_right` | The steps at the doors |
| `side_cover_left`, `side_cover_right` | The panels with slots behind the driver |
| `kick_starter` | The lever on the floor that starts the engine |

The headlamp, the front indicators and the mirrors are on the bodywork, so they do not turn with the handlebar.

These measures differ:

| What | `player-bike` | `player-keke` |
|---|---|---|
| Radius of the wheels | 0.310 m | 0.205 m |
| Between the axles | 1.26 m | 2.13 m |
| How far the front and rear wheels can go up | 0.09 m, 0.07 m | 0.06 m, 0.045 m |
| Where the clients sit | On the rear half of the seat | 1.29 m behind the origin, 0.36 m apart, 0.715 m high |

`tests/blender/test_build_keke.py` moves each wheel up that far, turns the handlebar, and checks that
nothing touches the bodywork.

## The player's tricycle for goods

`player-cargo` and `player-cargo-light` come from the same script, after `prop-tricycle` of the streets. Their
shapes are in `scripts/cargo/`, and `scripts/build_bike.py --only player-cargo` builds only them. The tricycle is
3.30 m long, 1.36 m wide and 1.44 m high. Its front half is `player-bike` in blue, so the driver sits as he does
there. It has the parts of `player-bike`, with the same names, but no `stand`.

One client sits on a bench in the steel box. The load goes behind the bench, from 1.30 m behind the origin to the
end of the box. That room is 0.90 m long and 1.18 m wide. Its floor is 0.71 m high.

Some names stand for another thing on the tricycle:

| Part | On the tricycle |
|---|---|
| `frame` | The tubes under the driver, the box, its beams, the cases beside the seat and the board of the bench |
| `seat` | The seat of the driver, and the cushion of the client |
| `rack` | The rail around the box, and the back rest of the driver |
| `wheel_rear`, `tyre_rear`, `brake_rear` | Those of both rear wheels |
| `swingarm`, `chain` | The rear axle with its arms, and the shaft that drives it |
| `tail_lamp` | Both red lamps |
| `guard_left`, `guard_right` | The steps under the box |

These measures differ:

| What | `player-bike` | `player-cargo` |
|---|---|---|
| Radius of the rear wheels | 0.310 m | 0.286 m |
| Between the axles | 1.26 m | 2.18 m |
| How far the rear wheels can go up | 0.07 m | 0.045 m |
| Where the client sits | On the rear half of the seat | 1.08 m behind the origin, 1.06 m high |

`tests/blender/test_build_cargo.py` moves the rear axle up that far, turns the handlebar, and checks that
nothing touches the box.

## The driver on the bike

In the clip `steer` of the model `driver`, he sits on the bike. The handlebar goes from 0.5 radians to
the right in the first pose to 0.5 to the left in the last, 1 second later. His hands stay on it, so
the game picks the time of the clip that fits the angle. `steer_bent` is the same with his back bent 20
degrees more, for the brakes. The game can mix the two.

His fingers close around the grips. He and the four other riders have bones for that:
`mixamorig:LeftFingers1` to `3` and `mixamorig:LeftThumb`, and the same on the right. In their other
clips, they stay straight.

He looks towards `+z`. When he looks the same way as the bike, his origin is 0.17 m behind the origin
of the bike, on the ground.

## The driver off the bike

| Clip of `driver` | What he does |
|---|---|
| `wait` | He stands with loose arms and breathes. A loop of 3 seconds |
| `anger` | He kicks the air, then throws his arms open twice. 4.3 seconds, once |
| `repair_kneel` | He goes down on one knee. 1.7 seconds, once. Backwards, he stands up again |
| `repair` | On his knee, he works on a wheel with both hands. A loop of 2 seconds |
| `pay` | He takes money from his pocket, counts it and hands it over with his right hand. 5.2 seconds, once |

`repair` starts in the last pose of `repair_kneel`. The wheel that he repairs is 0.42 m in front of his
origin. The front wheel of the bike fits when the bike stands across his way. His right hand passes the
money at about 3.5 to 4.2 seconds. No clip holds a tool or notes: the hands are empty.

## The passengers on the bike

In the clip `ride` of the six `passenger-*` models, the passenger sits behind the driver. The first
pose is upright. In the last one, a third of a second later, the brakes throw the passenger forward by
18 degrees. The game picks the time of the clip that fits the brakes. The men sit astride. The market
trader and the businesswoman wear a skirt, so they sit sideways with both legs on the left.

The origin of a passenger is on the ground, 0.60 m behind the origin of the bike.

`scripts/mesh_tools/seat.py` moves each passenger 9 to 13 cm closer to the driver than the old clips did. It
puts the soles flat on the step beside the rear wheel of `player-bike`, and the knees point ahead. Someone
who sits sideways has both feet on the left step.

## The feet on the ground

In the old clips of a walk or a run, the heel stayed 3 to 8 cm above the ground. `scripts/mesh_tools/ground.py`
repairs it in each clip where a person stands, walks or runs:

1. It finds the foot that carries. That foot goes backwards, because the clip stays in place.
2. It turns each foot by the same amount in every pose, so that the sole lies flat while the foot carries.
3. It lowers the hips evenly, and bends or stretches the legs for the rest.

So one sole is on the ground at each moment of a walk. In a run, both feet can still be in the air.

In the clip `wave`, the passenger stands at the side of the road and calls a moto with the right hand.

## The vehicles built from shapes

`scripts/build_vehicles.py` builds these vehicles from the shapes in `scripts/vehicles/`. No service made
them, so they cost no credits:

`prop-car`, `prop-taxi`, `prop-police-car`, `prop-hatchback`, `prop-station-wagon`, `prop-suv`, `prop-pickup`,
`prop-minibus`, `prop-bus`, `prop-truck`, `prop-dump-truck`, `prop-tanker`, `prop-tricycle`, `prop-tricycle-sand`, `prop-tricycle-goods`,
`prop-keke`, `handcart`.

| File | Holds | Most triangles |
|---|---|---|
| `<model>-fine.glb` | Every small part, for who stands beside it | 32,000 for a car, 45,000 for a bus or a truck, 48,000 for a loaded tricycle, 36,000 for the handcart |
| `<model>.glb` | The plain model, with a picture of 512 pixels and one that says how each place shines | 8,000 for a car, 10,500 for a bus or a truck, 5,500 for the tricycle, 9,000 for a loaded one and for the handcart |
| `<model>-light.glb` | The light copy, for the slowest phones and from far | 900 for a car, 1,000 for a bus or a truck, 1,150 for `prop-keke`, 1,200 for a loaded tricycle, 1,600 for the handcart |
| `<model>.png`, `<model>-<coat>.png` | The whole pictures, with 2048 pixels | |
| `<model>-<coat>-small.png` | The same coat with 512 pixels | |

All files of a vehicle share the layout of their picture, so each coat fits all three. The picture comes from
the fine model: the plain one shows the gaps of its doors, its handles and its lamps without triangles.

The plain model leaves out each triangle whose absence moves its skin by less than 3 mm (`fewer` in
`scripts/vehicles/model.py`). A phone draws two or three of these models at once in a busy street.

| Part | Is |
|---|---|
| `body` | All but the parts below |
| `headlamp_glass` | The glass of both headlamps, in front of the body. The game can light it. The handcart has no lamps |
| `tail_lamp` | The red glass of both tail lamps |
| `wheel_front_left`, `wheel_front_right`, `wheel_rear_left`, `wheel_rear_right` | A wheel with its tyre. The tricycles have one `wheel_front`, and the handcart has `wheel_left` and `wheel_right` |

The origin is on the ground, and the wheels stand on it. Nothing lies below, and no wheel goes through
the body.

`models/` keeps the whole pictures of the coats that the game shows, because the game brings them from
there. After a change, copy them from `models/clean/`.

To change a vehicle:

| Change | File |
|---|---|
| The measures of a small car | `cars.py`, on the shape of `body.py` |
| A minibus, a bus or the pickup | `vans.py` |
| A truck | `trucks.py` |
| The handcart and its load | `handcart.py` |
| The tricycle for goods, and its loads | `tricycle.py`, with the front of the player's bike |
| The yellow tricycle for passengers | `keke.py` |
| A colour, a slogan, or how much rust and dust | `looks.py` |
| The coats that exist, and the most triangles | `fleet.py` |

## The buildings built from shapes

`scripts/build_buildings.py` builds detailed buildings from the shapes in `scripts/buildings/`. No service
made them, so they cost no credits. Only strong computers show them. All others keep the plain
model `models/<name>.glb`.

The script writes three files to the folder after `--out`. `--plain` gives colours without wear in seconds, to
judge the shapes. `--light` only makes the light copies again, from the finished files in `models/`.
`--halfway` and `--afar` make the copies for farther away from the same files, in about 30 seconds each. `--apart` takes the large pictures
out of models that were built before they had files of their own.

| File | Holds | Most triangles |
|---|---|---|
| `<name>-fine.glb` | Every small part, and a picture 1024 pixels wide that shows until the large one is there | 75,000, and 100,000 with a yard or when longer or higher than 20 metres |
| `<name>-fine.jpg` | The picture 4096 pixels wide. The game loads a few of them at a time | |
| `<name>-fine-light.glb` | What shows from 45 metres away. It has no picture: the game gives it the one of the whole model | 20,000 |
| `<name>-fine-halfway.glb` | What shows from 110 to 220 metres away, with a picture of its own, 512 to 2048 pixels wide. Only a `building-...` has one | 17,500, and about 5,700 on average |
| `<name>-fine-afar.glb` | What shows from 220 metres away, with a picture of its own, 256 to 1024 pixels wide. Only a `building-...` has one | 11,000, and about 3,000 on average |

The picture holds the rust, the rain lines, the peeled paint and the earth.

Make both copies again after each change of a building: `scripts/buildings/afar.py`. Planks, slats or sheets that
lie side by side become one board. What is thinner than a fifth of a pixel goes. Then the script joins faces while the
copy stays near the building: within 5 cm halfway, and 10 cm afar. It paints on the copy what the building looks like.
Halfway, posts, panes and boards stay straight boxes, or light would show in the windows. What stands out less than
10 cm from such a box, such as a letter or a frame, is only in the picture. `scripts/buildings/parts.py` finds them.
Before you merge, look at each copy and the light copy side by side from 110 and 220 metres away.

A detailed building fills the same place as the plain one, within 20 cm. Its floors, its doors and its free
ways are at the same places. The game makes its walls and its ways from the plain one.

These eight have a name of their own, because each takes the place of several plain models or of a stretched one:

| Model | What it holds |
|---|---|
| `building-villa-yard` | The villa, the wall of its yard and the gate |
| `building-villa-guarded` | The villa behind razor wire, with the booth of a guard |
| `building-brick-villa`, `building-brick-villa-2` | The two brick houses with a veranda, their walls and their gates |
| `building-terrace`, `building-terrace-2` | Two tables of a bar with their chairs, a parasol, and crates or a grill |
| `building-stadium` | The stand of the stadium and its roof |
| `building-yard-wall` | Two metres of wall. Use `--size 2048`, because it is small |

The three `building-hill-house` models start 90 cm below the ground, at the foot of their foundation. The game
puts them that much lower, so that their stones show where the hill falls away.

The things on the terrace of a bar are models of their own. A hit sends them flying one by one. They are
`prop-plastic-table`, `prop-chair-red`, `prop-chair-blue`, `prop-chair-white`, `prop-parasol-red`,
`prop-parasol-green`, `prop-bottle-crates` and `prop-grill`. Use `--size 1024`. Each has at most 12,000 triangles,
and about 1,000 in its light copy. While the terrace stands, the game shows `building-terrace` or `building-terrace-2`, which
hold the same things together in one picture. Use `--size 2048`.

The 18 models `beside-...` hold what people keep beside their houses, such as `beside-sand` or
`beside-sofas`. Each holds a whole group in one picture, where the plain looks have several models. Use
`--size 2048`. The light copy has 4,000 triangles.

Eighteen models stand along the street. Eight are signs: `prop-sign-...`. The others are `prop-power-pole`,
`prop-billboard`, `prop-washing-line`, `prop-road-sign`, `prop-traffic-cone`, `prop-road-divider`,
`prop-barrier`, `prop-drum` and `prop-branch`. `prop-cooking` holds the fire with its pot. Use `--size 2048`.
Each has at most 12,000 triangles. The light copy of a sign, the billboard or the branch has 2,000, because
letters and leaves tear with fewer. The wires of the game hang from the insulators of the pole, so keep their
places.

Thirteen models stand in the port, from `building-quay-crane` to `building-beach-terrace`. The game shows
many of them at once, so some light copies have fewer triangles. A stack of containers has 12,000 and the quay wall
8,000. `building-open-container`, `building-log-pile` and `building-port-goods` have 5,000. The ship has 30,000,
because its letters tear with fewer. Use `--size 2048` for the quay wall and the three things of 5,000. The two
ends of the quay wall are flat, so that the next piece joins it.

The grain comes from the colour pictures of two photos of ambientCG, under CC0:
[Concrete031](https://ambientcg.com/view?id=Concrete031) and
[PaintedPlaster017](https://ambientcg.com/view?id=PaintedPlaster017). Download each as 1K JPG and unpack it into
`output/photos/<its name>/`, which git ignores.

| Change | File |
|---|---|
| A building | Its own file, such as `veranda.py`, named in `__init__.py` |
| Windows, doors, shutters and bars | `openings.py` |
| Corrugated sheets, hipped roofs, timber and gutters | `roofs.py` |
| Walls of boards, upright planks or earth bricks, and doors of planks | `courses.py` |
| Walls of natural stones, stairs of concrete and rails of pipes | `masonry.py` |
| Small things, such as a lamp, a meter or a plant | `things.py` |
| Chairs, blocks, bricks and firewood | `furniture.py` |
| What a shop sells | `goods.py` |
| Pots, plates and food | `cooking.py` |
| Walls of blocks, posts, slabs, bare steel and what builders leave behind | `masses.py` |
| A tap, cans for water, stools, a line of washing, and the doors and windows of rooms to rent | `yard.py` |
| The things on the terrace of a bar | `terrace.py` |
| Heaps, stones, blocks, steel, a mixer and a scaffold beside a house | `site.py` |
| Doors, beds, sofas, a gate, sewing and pots for sale | `crafts.py` |
| Rubbish, bins, an old fridge, ashes, a fence, flowers and a place to wash | `leftovers.py` |
| Painted signs, and the figures on them | `boards.py` |
| Coats of paint, boards, posts, nails and bolts | `painter.py` |
| A road sign, a cone, barriers, a drum and a milestone | `roadside.py` |
| The power pole, the billboard and the washing | `lines.py` |
| A fire, its pot and a fallen branch | `hearth.py` |
| Walls around a yard, gates and the booth of a guard | `walls.py` |
| Walls and openings of a large building, which cost few triangles | `civic.py` |
| Tanks, coolers, rails and flat roofs of a large building | `fittings.py` |
| Posts and rails of round wood, ropes, straw and troughs | `poles.py` |
| Halls of sheet steel, pipes, ladders with a cage, drums and vents | `works.py` |
| A sign and its words | `signs.py` |
| Rounded slabs, arches, clocks, hedges, flags and loudspeakers of a public building | `grand.py` |
| The hospital, its wards and emergency entrance, its gate and the pharmacy | `hospital.py`, `wards.py`, `hospital_gate.py`, `pharmacy.py` |
| The lycée, its old classrooms and its gate | `school.py`, `school_gate.py` |
| Curved fins, fronts of glass, masts, fences and booths of an office | `office_parts.py` |
| The ministries | `ministry_tower.py`, `ministry_slabs.py`, `ministry_offices.py` |
| Pointed arches, domes and screens, and the mosques | `mosque_parts.py`, `mosque.py`, `mosque_small.py` |
| Containers, steel beams, steps and wheels of the port | `port_parts.py` |
| The cranes, stacks, goods, quay and ship of the port | `port_cranes.py`, `port_stacks.py`, `port_goods.py`, `port_quay.py`, `port_ship.py` |
| The gate of the port, its customs house and its two bars | `port_gate.py`, `customs.py`, `port_bars.py` |
| The colours | `looks.py` |
| Rust, dirt, cracks and peeled paint, and the bricks of a large wall | `wear.py` |
| What the light copy leaves out | `light.py` |
