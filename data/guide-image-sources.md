# Care-guide image sources

Site-ready JPEGs live in `public/guides/`. This branch publishes only our own photos and partner tank photos.
iNaturalist and Roboflow files were not used. No external stock photos were added, so there are no third-party licenses to record.

Partner originals are the full-resolution frames in the sibling [fish-detect](https://github.com/Adelina805/fish-detect) repo (`data/raw/`). Owner originals for shrimp are the resized copies in `data/images/own_shrimp_*` because the full-size HA1 set is not in this checkout.

Crops use the fish-detect annotation box, then extra context so the animal still reads in the card frame. Identity notes below match what the photos can support.

## Replaced

| Site file | Source | Crop notes | Identity |
| --- | --- | --- | --- |
| `guides/african-dwarf-frog/adf-hero.jpg` | partner `IMG_6189 2.jpeg` | box around the frog on the glass | African dwarf frog |
| `guides/african-dwarf-frog/adf-crop-a.jpg` | partner `IMG_6203 2.jpeg` | frog on a leaf | African dwarf frog |
| `guides/african-dwarf-frog/adf-crop-b.jpg` | partner `IMG_6220 2.jpeg` | frog at the waterline | African dwarf frog |
| `guides/neocaridina/neo-hero.jpg` | own `own_shrimp_013.jpg` | landscape card crop from the 384 px project copy | Neocaridina, mixed colors |
| `guides/neocaridina/neo-crop-a.jpg` | own `own_shrimp_021.jpg` | bag of shrimp | Neocaridina, mixed colors |
| `guides/neocaridina/neo-crop-b.jpg` | own `own_shrimp_004.jpg` | shrimp on glass and plants | Neocaridina, mixed colors |
| `guides/betta/betta-hero.jpg` | partner `IMG_6228 2.jpeg` | dark betta by the frog ornament | betta |
| `guides/betta/betta-crop-a.jpg` | partner `IMG_6194 2.jpeg` | side view | betta |
| `guides/betta/betta-crop-b.jpg` | partner `IMG_6306.jpeg` | betta by a dish; animal is small in frame | betta |
| `guides/neon-tetra/neon-hero.jpg` | partner `IMG_6184 2.jpeg` | sharp neon with blue stripe | neon tetra |
| `guides/neon-tetra/neon-crop-a.jpg` | partner `IMG_6183 2.jpeg` | similar pose, slightly softer | neon tetra |
| `guides/neon-tetra/neon-crop-b.jpg` | partner `IMG_6198 2.jpeg` | dimmer, red still visible | neon tetra |
| `guides/danio/danio-hero.jpg` | partner `IMG_6245 2.jpeg` | striped zebra danio; right-edge fish not used | zebra danio |
| `guides/danio/danio-crop-a.jpg` | partner `IMG_6257 2.jpeg` | danio box only; mixed tank otherwise unused | zebra danio |
| `guides/danio/danio-crop-b.jpg` | partner `IMG_6187 2.jpeg` | upper danio, stripes still readable | zebra danio |
| `guides/guppy/guppy-hero.jpg` | partner `IMG_6173 2.jpeg` | female plus neighboring dumbo/male | guppy |
| `guides/guppy/guppy-male.jpg` | partner `IMG_6181 2.jpeg` | upper male; dumbo below is the same guppy line for training | male guppy |
| `guides/guppy/guppy-female.jpg` | partner `IMG_6177 2.jpeg` | female box, neighboring male still in frame | female guppy |
| `guides/endler-guppy/endler-hero.jpg` | partner `IMG_6269 2.jpeg` | small colorful livebearer next to a neon | partner-labeled Endler |
| `guides/endler-guppy/endler-crop-a.jpg` | partner `IMG_6268 2.jpeg` | lower small livebearer | partner-labeled Endler |
| `guides/endler-guppy/endler-crop-b.jpg` | partner `IMG_6315.jpeg` | left small livebearer | partner-labeled Endler |
| `guides/kuhli-loach/kuhli-hero.jpg` | partner `IMG_6171 2.jpeg` | banded loach on gravel | kuhli loach |
| `guides/kuhli-loach/kuhli-crop-a.jpg` | partner `IMG_6169 2.jpeg` | full-body floor shot | kuhli loach |
| `guides/kuhli-loach/kuhli-crop-b.jpg` | partner `IMG_6172 2.jpeg` | arched banded loach | kuhli loach |
| `guides/home/community-hero.jpg` | partner `IMG_6243 2.jpeg` | wide tank crop with ADF, guppies, plants | mixed tank, not a species ID |

Home, Guides, and detail cards reuse each animal’s hero. Detail pages keep two distinct crops.

## Not replaced

| Guide | Why the frames stay empty |
| --- | --- |
| Molly | Orange-and-black livebearer photos are not a confirmed molly ID |
| Platy | Same livebearer photos are not a confirmed platy ID |
| Golden tetra | Partner `golden_tetra` frames include plain silver characins |
| Goldfish | No own goldfish photos |
| Panda cory | No own panda cory photos |
| Chili rasbora | No own chili rasbora photos |
| Bristlenose | No own bristlenose photos |

`IMG_6180 2.jpeg` was labeled `endler_guppy` in fish-detect, but the cropped fish matches the fancy male guppies in the same tank. It was not used on the Endler page.

Owner frog photos such as `own_frog_049.jpg` are real ADFs, but the partner raws are sharper, so the frog guide uses those.
