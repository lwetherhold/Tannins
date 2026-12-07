export const species = [
  {
    slug: "betta",
    commonName: "Betta",
    scientificName: "Betta splendens",
    group: "fish",
    art: "betta",
    hasPhoto: true,
    status: "partner-photos",
    minGal: "5+",
    temp: "76–80°F",
    summary:
      "A warm-water labyrinth fish from vegetated, often tannin-stained waters of mainland Southeast Asia. The cup on the pet-store counter is a shipping container, not a home.",
    ethics:
      "Never a bowl, vase, or unheated cup. One male per tank. Five gallons is the floor. Heated, filtered, covered, with real or silk plants and somewhere to rest near the surface.",
    wild: {
      range: "Thailand, Cambodia, Vietnam — slow, shallow, heavily planted waters.",
      water: "Warm, often soft and stained by leaves and wood.",
      notes:
        "Wild fish use dense plants and quiet water. They gulp air with a labyrinth organ, so they need access to the surface.",
    },
    tank: {
      volume: "5 gallons minimum, 10 is kinder",
      temp: "76–80°F (24–27°C)",
      params: "pH roughly 6.0–7.5 · gentle flow",
      scape: "Plants, botanicals, hides. Soft substrate. Lid — they jump.",
      extras: "Sponge filter or baffled outflow. No plastic plants with sharp edges.",
    },
    diet: "Varied protein: quality pellets, frozen or live brine, daphnia, bloodworms as a treat. Not flakes-only, not leftover betta pearls from a blister pack forever.",
    behavior:
      "Males are territorial with other males and with long-finned fish they may mistake for rivals. They rest, flare, and patrol. Long fins tire in strong current.",
    compatibility:
      "Often best as a species tank. If a community is attempted, it needs careful, slow tank mates and plenty of cover — never assumed.",
    visual:
      "Long flowing fins on males, compact body, wide color morphs. Easy to confuse with gouramis in a bad photo.",
    sources: [
      { name: "Seriously Fish", kind: "species profile", note: "wild habitat and husbandry, not a shop blurb" },
      { name: "r/BettaFish", kind: "community", note: "lived experience, bowl myths get pushed back hard" },
      { name: "IUCN Red List", kind: "conservation", note: "wild status, not tank size" },
    ],
  },
  {
    slug: "goldfish",
    commonName: "Goldfish",
    scientificName: "Carassius auratus",
    group: "fish",
    art: "goldfish",
    hasPhoto: true,
    status: "planned",
    minGal: "20+ fancy",
    temp: "65–74°F",
    summary:
      "Domesticated carp. They grow, they eat, and they produce a blizzard of waste. The bowl is a century-old myth that still shows up next to the register.",
    ethics:
      "Fancy goldfish need tens of gallons and real filtration. Single-tailed commons and comets belong in ponds, not a 10-gallon starter kit. They are not a warm tropical community fish.",
    wild: {
      range: "Domesticated from Prussian carp lineages in East Asia.",
      water: "Cool, oxygen-rich, with room to swim.",
      notes: "Treat them as carp, not as ornaments. Growth is not optional.",
    },
    tank: {
      volume: "20+ gal for the first fancy, more for each extra · commons: pond",
      temp: "65–74°F (18–23°C) typical",
      params: "High oxygen · heavy filtration · frequent water changes",
      scape: "Rounded décor, no sharp gravel, plants they will graze",
      extras: "Plan for waste. A sponge and a hang-on-back is not a goldfish filter.",
    },
    diet: "Sinking goldfish food, gel food, blanched veg. Air-gulping flake-only diets lead to buoyancy trouble in fancies.",
    behavior: "Foragers. They root, graze, and stay hungry. They will rearrange a scape.",
    compatibility:
      "Other goldfish of similar body type. Not with tropicals that need 78°F. Not with tiny shrimp as tank mates you hope to keep.",
    visual:
      "Deep body on fancies, metallic or matte scales, paired fins. Easy for a model to mix up with koi or other carp in a wide shot.",
    sources: [
      { name: "Seriously Fish", kind: "species profile" },
      { name: "r/Goldfish", kind: "community" },
      { name: "FishBase", kind: "biology" },
    ],
  },
  {
    slug: "neon-tetra",
    commonName: "Neon tetra",
    scientificName: "Paracheirodon innesi",
    group: "fish",
    art: "tetra",
    hasPhoto: true,
    status: "partner-photos",
    minGal: "10+ school",
    temp: "72–76°F",
    summary:
      "A small schooling characin from blackwater tributaries of the Amazon basin. They look like decorations in a bag. They are not.",
    ethics:
      "Keep them in a group of six or more, in planted, dimmer water. A pair in a bright 3-gallon is a stress experiment, not a setup.",
    wild: {
      range: "Blackwater streams of the upper Amazon.",
      water: "Soft, acidic, stained by leaf litter and wood.",
      notes: "Wild water is the opposite of a lit gravel box with plastic plants.",
    },
    tank: {
      volume: "10 gallons for a small school, longer is better than tall",
      temp: "72–76°F (22–24°C)",
      params: "Soft, slightly acidic if you can · low to moderate light",
      scape: "Plants, wood, leaf litter. Open swimming lane in the middle.",
      extras: "They color up when they feel covered, not when a light is blasting.",
    },
    diet: "Small frozen and prepared foods. They pick at the midwater. Micro-pellets, baby brine, crushed flakes.",
    behavior: "Shoaling. A lonely neon is a frightened neon. They occupy the middle of the tank.",
    compatibility:
      "Other peaceful small fish. Not with anything that sees a neon as a snack. Corydoras and small tetras are the usual conversation.",
    visual:
      "Blue-green iridescent stripe, red on the rear body. Cardinals look similar with more red — a likely confusion class.",
    sources: [
      { name: "Seriously Fish", kind: "species profile" },
      { name: "FishBase", kind: "biology" },
      { name: "r/PlantedTank", kind: "community" },
    ],
  },
  {
    slug: "panda-cory",
    commonName: "Panda cory",
    scientificName: "Corydoras panda",
    group: "fish",
    art: "cory",
    hasPhoto: true,
    status: "planned",
    minGal: "20+ group",
    temp: "72–78°F",
    summary:
      "A small armored catfish from Peruvian blackwater streams. They hunt with barbels in the sand. Gravel is not a substrate preference. It is a face injury.",
    ethics:
      "Groups of six or more. Sand, not sharp gravel. They are not a lone 'cleanup crew' you add to a dirty tank.",
    wild: {
      range: "Río Ucayali drainage, Peru.",
      water: "Soft, cool-leaning blackwater over sand and leaf litter.",
      notes: "They rummage as a group. Solitary corys in bright, coarse tanks look wrong because they are.",
    },
    tank: {
      volume: "20 gallons for a group, more is better",
      temp: "72–78°F (22–26°C)",
      params: "Soft to moderate · well-oxygenated",
      scape: "Fine sand, wood, leaves. Smooth décor only.",
      extras: "Keep some food actually on the sand. They should not live on leftovers.",
    },
    diet: "Sinking wafers, frozen bloodworm, daphnia, crushed foods at the bottom. Feed them on purpose.",
    behavior: "Social bottom foragers. They glass-surf when lonely or when parameters slip.",
    compatibility:
      "Peaceful midwater fish. Not with anything that nips barbels. Fine with shrimp if everyone is fed.",
    visual:
      "Pale body, black blotch on the eye, dorsal, and tail peduncle. Other corys are the confusion set.",
    sources: [
      { name: "PlanetCatfish", kind: "species profile" },
      { name: "Seriously Fish", kind: "species profile" },
      { name: "r/Corydoras", kind: "community" },
    ],
  },
  {
    slug: "chili-rasbora",
    commonName: "Chili rasbora",
    scientificName: "Boraras brigittae",
    group: "fish",
    art: "chili",
    hasPhoto: true,
    status: "planned",
    minGal: "10+ school",
    temp: "72–80°F",
    summary:
      "A tiny red rasbora from peat wetlands of Borneo. Blackwater is not an aesthetic for them. It is the neighborhood.",
    ethics:
      "A school in a planted, botanically stained tank. They are too small for chaotic communities and too wild-typed for hard alkaline water.",
    wild: {
      range: "Borneo peat swamps and blackwater streams.",
      water: "Very soft, acidic, tea-stained, dense with plants and leaves.",
      notes: "This is one of the species that makes the Tannins visual language feel honest.",
    },
    tank: {
      volume: "10 gallons for a school of 8–12",
      temp: "72–80°F (22–27°C)",
      params: "Soft, acidic · low KH",
      scape: "Moss, fine plants, leaves, dim light, gentle flow",
      extras: "A lid. Tiny fish jump. Stable, mature water beats daily tinkering.",
    },
    diet: "Micro foods: baby brine, crushed flakes, powdered prepared foods, infusoria-scale bits.",
    behavior: "Tight little school, mid to lower water. They vanish into plants when startled.",
    compatibility: "Other tiny, peaceful blackwater fish and shrimp. Not with anything mouthy.",
    visual:
      "Adults around 2 cm, deep red with a dark horizontal stripe. Easy to miss in a wide tank photo — a detection problem, not just classification.",
    sources: [
      { name: "Seriously Fish", kind: "species profile" },
      { name: "Tannin Aquatics / blackwater habitat notes", kind: "habitat" },
      { name: "r/Boraras", kind: "community" },
    ],
  },
  {
    slug: "bristlenose",
    commonName: "Bristlenose pleco",
    scientificName: "Ancistrus sp.",
    group: "fish",
    art: "pleco",
    hasPhoto: false,
    status: "planned",
    minGal: "20+",
    temp: "72–80°F",
    summary:
      "A small loricariid that actually stays reasonably small. Still not an algae eraser you drop into a 10-gallon to 'handle' a dirty tank.",
    ethics:
      "They need wood to rasp, hiding caves, and a tank that is already cycled. 'Algae eater' is a job description shops print. It is not a care guide.",
    wild: {
      range: "South American river drainages, depending on the Ancistrus form.",
      water: "Flowing, oxygen-rich water with wood and rock.",
      notes: "They are nocturnal-leaning scrapers, not glass-cleaning tools.",
    },
    tank: {
      volume: "20 gallons as a realistic starting point",
      temp: "72–80°F (22–27°C)",
      params: "Good flow and oxygen",
      scape: "Driftwood (not optional), caves, some plants they may nibble",
      extras: "Feed them. A tank with no biofilm still needs veggie tabs and wood.",
    },
    diet: "Wood, biofilm, algae wafers, blanched zucchini. They will starve in a spotless new tank.",
    behavior: "Mostly on wood and glass at night. Males grow the 'bristles.'",
    compatibility: "Peaceful with most community fish. Territorial with other cave-plecos.",
    visual:
      "Armored, flattened, suckermouth. Juveniles get sold as 'mini plecos' next to common plecos that become two feet long — a class the model should never collapse together.",
    sources: [
      { name: "PlanetCatfish", kind: "species profile" },
      { name: "r/Pleco", kind: "community" },
    ],
  },
  {
    slug: "danio",
    commonName: "Zebra danio",
    scientificName: "Danio rerio",
    group: "fish",
    art: "danio",
    hasPhoto: true,
    status: "partner-photos",
    minGal: "10+ shoal",
    temp: "64–77°F",
    summary:
      "Gray / wild-type zebra danios — active midwater shoaling fish. Hardy, but they still need a group, swimming room, and a lid — they jump.",
    ethics:
      "Not a 'beginner fish' excuse for a tiny unfiltered bowl. Keep them in a shoal with a long tank so they can sprint.",
    wild: {
      range: "South Asia — streams and floodplains.",
      water: "Cooler to temperate tropical; they tolerate a range but hate sudden swings.",
      notes: "Partner data targets gray zebra (wild-type) danios, not every Danio species or long-fin fancy.",
    },
    tank: {
      volume: "10 gallons minimum for a small group; longer is better than tall",
      temp: "64–77°F (18–25°C)",
      params: "Gentle to moderate flow · well oxygenated",
      scape: "Open swimming lanes, plants at the ends, tight lid",
      extras: "They are escape artists. Cover gaps.",
    },
    diet: "Quality micro pellets or flakes plus frozen/live daphnia and brine. They are opportunistic feeders, not trash cans.",
    behavior: "Constant motion. A lone danio is stressed. They may nip slow long-finned fish in a too-small tank.",
    compatibility:
      "Other active community fish of similar size. Risky with bettas or tiny shrimp you want to keep.",
    visual:
      "Horizontal stripes on zebra types, slim torpedo body, forked tail. Easy to confuse with other small barbs in a blurry phone photo.",
    sources: [
      { name: "Seriously Fish", kind: "species profile" },
      { name: "FishBase", kind: "biology" },
      { name: "Partner photos", kind: "images", note: "gray zebra danio only; not in the classifier yet" },
    ],
  },
  {
    slug: "molly",
    commonName: "Molly",
    scientificName: "Poecilia sphenops / P. latipinna and hybrids",
    group: "fish",
    art: "molly",
    hasPhoto: false,
    status: "partner-photos",
    minGal: "20+",
    temp: "72–82°F",
    summary:
      "Orange-and-black mollies for this project’s partner set. Livebearers need stable, mineral-rich water and room — they are not nano fish.",
    ethics:
      "Do not keep them in cups, vases, or 'desktop' tanks. They produce fry constantly, so plan for population or separate sexes.",
    wild: {
      range: "Coastal and inland fresh to brackish waters of the Americas, depending on species.",
      water: "Hard, alkaline water suits most aquarium strains. Some wild forms use brackish.",
      notes: "Partner photos: orange and black only. Platy is a separate class.",
    },
    tank: {
      volume: "20 gallons and up for a small group",
      temp: "72–82°F (22–28°C)",
      params: "Hard water · stable · never soft and acidic long-term",
      scape: "Open swimming space, plants, gentle current",
      extras: "Watch for shimmies in soft water. Salt is not a cure-all.",
    },
    diet: "Omnivore: quality flakes/pellets, blanched veg, occasional frozen. They graze algae but still need real food.",
    behavior: "Males may chase. Livebearers drop fry into community tanks unless you plan for it.",
    compatibility:
      "Other peaceful livebearers and community fish that share hard water. Not with tiny shrimp you hope to keep.",
    visual:
      "Tall body, rounded fins, many color morphs and sailfin types. Black mollies and dalmatians look different but share the same husbandry.",
    sources: [
      { name: "Seriously Fish", kind: "species profile" },
      { name: "r/Aquariums", kind: "community" },
      { name: "Partner photos", kind: "images", note: "orange and black only; not in the classifier yet" },
    ],
  },
  {
    slug: "platy",
    commonName: "Platy",
    scientificName: "Xiphophorus maculatus / X. variatus",
    group: "fish",
    art: "molly",
    hasPhoto: true,
    status: "partner-photos",
    minGal: "10+",
    temp: "70–82°F",
    summary:
      "Orange-and-black platies for this project’s partner set. Peaceful livebearers that still need a real, cycled tank — not a cup.",
    ethics:
      "Same livebearer reality as mollies and guppies: fry, stable water, and no dumping into local waterways.",
    wild: {
      range: "Mexico and Central America; aquarium strains are highly domesticated.",
      water: "Warm, hard, alkaline water suits most shop strains.",
      notes: "Partner photos: orange and black only. Separate class from molly.",
    },
    tank: {
      volume: "10 gallons and up for a small group",
      temp: "70–82°F (21–28°C)",
      params: "Hard water · stable · well filtered",
      scape: "Plants for cover, open swimming space",
      extras: "They hybridize with swordtails; keep that in mind for breeding projects.",
    },
    diet: "Omnivore flakes/pellets plus veg and occasional frozen. Varied diet keeps color.",
    behavior: "Peaceful midwater livebearers. Males may chase; females drop fry often.",
    compatibility:
      "Other peaceful community fish that share hard water. Adult shrimp may coexist; shrimplets usually will not.",
    visual:
      "Compact livebearer body, often rounder than a guppy. Orange-and-black patterns are the partner target; easy to confuse with mollies in a blurry phone crop.",
    sources: [
      { name: "Seriously Fish", kind: "species profile" },
      { name: "r/Aquariums", kind: "community" },
      { name: "Partner photos", kind: "images", note: "orange and black only; not in the classifier yet" },
    ],
  },
  {
    slug: "guppy",
    commonName: "Guppy",
    scientificName: "Poecilia reticulata",
    group: "fish",
    art: "guppy",
    hasPhoto: true,
    status: "partner-photos",
    minGal: "10+",
    temp: "72–82°F",
    summary:
      "The classic livebearer. Fancy tails are bred for looks, not for tiny bowls. They still need filtration, heat, and a plan for fry.",
    ethics:
      "Not a prize for a child in an unheated cup. Keep stable water, avoid overcrowding, and do not dump surplus fry into local waterways.",
    wild: {
      range: "Northern South America and nearby islands; feral populations worldwide.",
      water: "Warm, often hard. Fancy strains are less tough than wild types.",
      notes: "Fancy guppies can be disease-prone if water is ignored.",
    },
    tank: {
      volume: "10 gallons and up",
      temp: "72–82°F (22–28°C)",
      params: "Stable · not ammonia spikes · moderate hardness helps",
      scape: "Plants for cover (especially for fry), gentle flow",
      extras: "Lid optional but helpful. Males flash fins constantly.",
    },
    diet: "Small pellets/flakes plus frozen/live microfoods. Varied diet keeps color and condition.",
    behavior: "Males court continuously. Females drop fry often. Endlers and guppies hybridize.",
    compatibility:
      "Peaceful community fish that will not shred fins. Adult shrimp may coexist; shrimplets usually will not.",
    visual:
      "Males: bright tails and gonopodium. Females: larger, plainer. Easy to confuse with Endlers in a phone crop.",
    sources: [
      { name: "Seriously Fish", kind: "species profile" },
      { name: "r/guppies", kind: "community" },
      { name: "Partner photos (Adelina)", kind: "images", note: "male/female/dumbo crops; dumbo merges to male_guppy for training" },
    ],
  },

  {
    slug: "endler-guppy",
    commonName: "Endler guppy",
    scientificName: "Poecilia wingei",
    group: "fish",
    art: "guppy",
    hasPhoto: true,
    status: "partner-photos",
    minGal: "10+",
    temp: "72–82°F",
    summary:
      "Small livebearers related to guppies. Males are colorful and kept as their own class because they look different from common guppy males.",
    ethics:
      "Same livebearer care basics as guppies: stable water, no cups, plan for fry if both sexes are present.",
    wild: {
      range: "Campoma region, Venezuela.",
      water: "Warm, often hard.",
      notes: "Not merged with common guppies in the Tannins taxonomy.",
    },
    tank: {
      volume: "10 gallons and up",
      temp: "72–82°F (22–28°C)",
      params: "Stable · moderate hardness helps",
      scape: "Plants for cover, gentle flow",
      extras: "They can hybridize with guppies.",
    },
    diet: "Small pellets/flakes plus micro frozen/live foods.",
    behavior: "Active midwater; males display constantly.",
    compatibility: "Peaceful community fish of similar size.",
    visual: "Often smaller/more intense than fancy guppy males; separate label in fish-detect.",
    sources: [
      { name: "Seriously Fish", kind: "species profile" },
      { name: "Partner photos (Adelina)", kind: "images", note: "endler_guppy crops" },
    ],
  },
  {
    slug: "golden-tetra",
    commonName: "Golden tetra",
    scientificName: "Hemigrammus / related golden tetra forms",
    group: "fish",
    art: "tetra",
    hasPhoto: true,
    status: "partner-photos",
    minGal: "15+ shoal",
    temp: "74–82°F",
    summary: "Small shoaling tetra with a golden body. Needs a group and calm tank mates.",
    ethics: "Not a lone fish in a tiny bowl. Keep a shoal with swimming room.",
    wild: {
      range: "South American rivers (exact species varies in the trade).",
      water: "Warm, often soft to moderate.",
      notes: "Partner-labeled crops from fish-detect.",
    },
    tank: {
      volume: "15 gallons and up for a shoal",
      temp: "74–82°F (23–28°C)",
      params: "Stable · gentle flow",
      scape: "Plants, open midwater",
      extras: "Tight lid optional but helpful.",
    },
    diet: "Micro pellets/flakes plus frozen/live daphnia and brine.",
    behavior: "Shoaling midwater fish.",
    compatibility: "Other peaceful small community fish.",
    visual: "Compact tetra shape with warm gold tone.",
    sources: [
      { name: "Seriously Fish", kind: "species profile" },
      { name: "Partner photos (Adelina)", kind: "images" },
    ],
  },
  {
    slug: "kuhli-loach",
    commonName: "Kuhli loach",
    scientificName: "Pangio kuhlii and related Pangio",
    group: "fish",
    art: "kuhli",
    hasPhoto: false,
    status: "partner-photos",
    minGal: "20+ group",
    temp: "75–86°F",
    summary:
      "Eel-like bottom loaches that hide by day and noodle around at night. They want soft substrate, a group, and no sharp gravel.",
    ethics:
      "Do not keep one alone in a bright bare tank. They are social, shy, and easy to crush under décor or suck into uncovered filter intakes.",
    wild: {
      range: "Southeast Asia — leaf litter and soft substrates in quiet waters.",
      water: "Warm, often soft and tannin-stained.",
      notes: "Several Pangio species are sold as 'kuhlis.' Care is similar: cover, soft bottom, group.",
    },
    tank: {
      volume: "20 gallons and up for a group of 6+",
      temp: "75–86°F (24–30°C)",
      params: "Soft to moderate · clean · low stress",
      scape: "Sand or very fine substrate, leaf litter, caves, dim light",
      extras: "Sponge prefilter on intakes. Tight-fitting lid optional; secure décor.",
    },
    diet: "Sinking wafers, frozen bloodworms, brine, micro pellets after lights out. They often miss food if midwater fish vacuum first.",
    behavior: "Nocturnal and cryptic. They may disappear for days. A group makes them bolder.",
    compatibility:
      "Peaceful community fish that leave the bottom alone. Fine with shrimp if everyone is fed. Not with aggressive diggers.",
    visual:
      "Banded or solid brown eel shape, tiny eyes, underslung mouth. Easy to miss in a photo, or to confuse with other loaches.",
    sources: [
      { name: "Seriously Fish", kind: "species profile" },
      { name: "Loach world / keeper communities", kind: "husbandry" },
      { name: "Partner photos", kind: "images", note: "team member has photos; not in the classifier yet" },
    ],
  },
  {
    slug: "neocaridina",
    commonName: "Neocaridina shrimp",
    scientificName: "Neocaridina davidi",
    group: "shrimp",
    art: "shrimp",
    hasPhoto: true,
    status: "have-dataset",
    minGal: "5+",
    temp: "68–78°F",
    summary:
      "Dwarf shrimp sold as cherry, blue, yellow, skittles — same species, different paint jobs. They graze biofilm. Copper and ammonia do not care what color they are.",
    ethics:
      "A cycled tank, plants or moss, leaf litter, and no 'just add shrimp' into a brand-new bowl. They are livestock, not gravel garnish.",
    wild: {
      range: "East Asia; the aquarium strains are fully domesticated.",
      water: "Stable, mature, planted. They are less fussy than Caridina, not invincible.",
      notes: "Color morphs do not change care. Skittles are still N. davidi.",
    },
    tank: {
      volume: "5 gallons and up, mature",
      temp: "68–78°F (20–26°C)",
      params: "Stable GH/KH · no copper · cycled",
      scape: "Moss, botanicals, biofilm surfaces, gentle sponge filtration",
      extras: "Lids. They hitchhike on nets. They also jump.",
    },
    diet: "Biofilm first. Supplement with shrimp powders, blanched veg, biofilm wafers. Overfeeding wrecks water.",
    behavior: "Grazing, grazing, grazing. Berried females carry eggs. They molt — white bodies after a molt are not always death.",
    compatibility:
      "Best with tiny peaceful fish or in a species tank. Most 'community fish' will eat shrimplets. ADFs may eat them.",
    visual:
      "Curved abdomen, fan tail, visible antennae. Color morphs are a classification trap — the prototype treats them as one species class.",
    sources: [
      { name: "The Shrimp Spot / shrimp-keeping communities", kind: "husbandry" },
      { name: "r/shrimptank", kind: "community" },
      { name: "Personal neo skittles dataset", kind: "images", note: "already collected for a prior assignment" },
    ],
  },
  {
    slug: "african-dwarf-frog",
    commonName: "African dwarf frog",
    scientificName: "Hymenochirus boettgeri",
    group: "frogs",
    art: "frog",
    hasPhoto: true,
    status: "have-dataset",
    minGal: "5+ pair",
    temp: "72–78°F",
    summary:
      "A fully aquatic frog, not a clawed frog, not a tree frog. They hunt by smell and clumsy lunges. They will stuff gravel in their mouths if that is what you gave them.",
    ethics:
      "Sand or very fine substrate. A lid. Slow tank mates. They need to reach air. They are not a 'funny extra' for a betta bowl.",
    wild: {
      range: "Central African forest waters.",
      water: "Warm, still to slow, with cover.",
      notes: "They are aquatic for life. Land platforms are not the point — surface access is.",
    },
    tank: {
      volume: "5 gallons for a pair is the floor, 10 is calmer",
      temp: "72–78°F (22–26°C)",
      params: "Gentle filtration · they are poor swimmers in current",
      scape: "Sand, plants, hides, shallow-ish areas to gulp air",
      extras: "No coarse gravel. No sharp décor. Tight lid.",
    },
    diet: "Frozen bloodworms, brine, daphnia, sinking frog pellets. They are not reliable algae eaters. They often miss slow-sinking food if fish get there first.",
    behavior: "Bottom wanderers. They 'dance,' float, and sometimes play dead. They will eat small shrimp.",
    compatibility:
      "Best with other ADFs. Risky with fish that eat or outcompete them. Not with African clawed frogs — those get huge and eat everything.",
    visual:
      "Webbed hind feet, pointed snout, no claws on the hind toes (that is Xenopus). A common shop mix-up the model should be tested on.",
    sources: [
      { name: "ADFpedia / ADF keepers", kind: "husbandry" },
      { name: "r/AfricanDwarfFrogs", kind: "community" },
      { name: "Personal ADF dataset", kind: "images", note: "already collected for a prior assignment" },
    ],
  },
];

export const groups = [
  { id: "all", label: "All animals" },
  { id: "fish", label: "Fish" },
  { id: "shrimp", label: "Dwarf shrimp" },
  { id: "frogs", label: "Frogs" },
];

export const microfauna = [
  {
    slug: "scuds",
    name: "Scuds",
    latin: "Amphipoda",
    role: "Microfauna / sometimes pest",
    blurb: "Tiny shrimp-like crustaceans. Culture food for some fish. Population bombs in planted tanks.",
    dataset: "none yet",
  },
  {
    slug: "ramshorn",
    name: "Ramshorn snails",
    latin: "Planorbidae",
    role: "Pest / cleanup",
    blurb: "The little ones that appear uninvited. Useful film eaters until they cover every leaf.",
    dataset: "none yet",
  },
  {
    slug: "copepods",
    name: "Copepods",
    latin: "Copepoda",
    role: "Microfauna",
    blurb: "Specks that hop in the water column. A sign of a living tank more than a problem.",
    dataset: "none yet",
  },
  {
    slug: "limpets",
    name: "Limpets",
    latin: "Ancylidae",
    role: "Microfauna",
    blurb: "Tiny conical snails stuck to glass. Easy to miss, hard to photograph well.",
    dataset: "none yet",
  },
  {
    slug: "detritus-worms",
    name: "Detritus worms",
    latin: "Naididae and friends",
    role: "Microfauna",
    blurb: "Threadlike worms in the substrate. Usually a feeding / organics story, not a crisis.",
    dataset: "none yet",
  },
  {
    slug: "blackworms",
    name: "California blackworms",
    latin: "Lumbriculus variegatus",
    role: "Food",
    blurb: "Live food, not a display animal. Would be a fun scanner class if a public set exists.",
    dataset: "none yet",
  },
  {
    slug: "ostracods",
    name: "Seed shrimp",
    latin: "Ostracoda",
    role: "Microfauna",
    blurb: "Little beans that scull along the glass. Cute. Probably too small to keep as a class.",
    dataset: "none yet",
  },
  {
    slug: "bladder-snails",
    name: "Bladder snails",
    latin: "Physidae",
    role: "Pest / cleanup",
    blurb: "Left-opening shells, hitchhikers on plants. Same dataset problem as ramshorns.",
    dataset: "none yet",
  },
];

export const sampleScans = [
  {
    id: "skittles",
    title: "Neo skittles on moss",
    caption: "Sample tank photo",
    art: "shrimp",
    note: "Uses the kind of photo the personal shrimp set is built from.",
    detections: {
      cnn: [
        { slug: "neocaridina", conf: 0.93, box: [18, 46, 22, 24] },
        { slug: "neocaridina", conf: 0.88, box: [52, 58, 18, 20] },
        { slug: "neocaridina", conf: 0.81, box: [70, 40, 16, 18] },
      ],
      hog: [
        { slug: "neocaridina", conf: 0.71, box: [20, 48, 24, 26] },
        { slug: "neocaridina", conf: 0.62, box: [54, 60, 20, 22] },
      ],
      yolo: [
        { slug: "neocaridina", conf: 0.91, box: [17, 45, 23, 25] },
        { slug: "neocaridina", conf: 0.86, box: [51, 57, 19, 21] },
        { slug: "neocaridina", conf: 0.79, box: [69, 39, 17, 19] },
        { slug: "ramshorn", conf: 0.54, box: [78, 74, 10, 12], limited: true },
      ],
    },
  },
  {
    id: "frogs",
    title: "ADF in the leaf litter",
    caption: "Sample tank photo",
    art: "frog",
    note: "Personal frog photos are the other dataset already in hand.",
    detections: {
      cnn: [{ slug: "african-dwarf-frog", conf: 0.9, box: [34, 50, 32, 30] }],
      hog: [{ slug: "african-dwarf-frog", conf: 0.66, box: [30, 48, 38, 34] }],
      yolo: [
        { slug: "african-dwarf-frog", conf: 0.89, box: [33, 49, 33, 31] },
        { slug: "neocaridina", conf: 0.41, box: [12, 70, 14, 14], falsePositive: true },
      ],
    },
  },
  {
    id: "community",
    title: "Blackwater community",
    caption: "Sample tank photo",
    art: "community",
    note: "A harder image: mixed animals, wood, stain. This is the long-term detection case.",
    detections: {
      cnn: [
        { slug: "chili-rasbora", conf: 0.77, box: [22, 30, 14, 10] },
        { slug: "chili-rasbora", conf: 0.74, box: [40, 36, 12, 9] },
        { slug: "neocaridina", conf: 0.69, box: [60, 62, 16, 16] },
      ],
      hog: [{ slug: "chili-rasbora", conf: 0.58, box: [20, 28, 18, 14] }],
      yolo: [
        { slug: "chili-rasbora", conf: 0.82, box: [21, 29, 15, 11] },
        { slug: "chili-rasbora", conf: 0.8, box: [39, 35, 13, 10] },
        { slug: "chili-rasbora", conf: 0.73, box: [55, 28, 11, 9] },
        { slug: "neocaridina", conf: 0.7, box: [59, 61, 17, 17] },
        { slug: "panda-cory", conf: 0.64, box: [30, 68, 22, 16] },
      ],
    },
  },
  {
    id: "betta-tank",
    title: "Betta in botanicals",
    caption: "Sample tank photo",
    art: "betta",
    note: "Single-subject photo — closer to the classification-first experiment.",
    detections: {
      cnn: [{ slug: "betta", conf: 0.94, box: [28, 32, 44, 40] }],
      hog: [{ slug: "betta", conf: 0.73, box: [24, 30, 50, 44] }],
      yolo: [{ slug: "betta", conf: 0.92, box: [27, 31, 45, 41] }],
    },
  },
];

export const models = [
  {
    id: "cnn",
    name: "CNN",
    kind: "Deep learning",
    blurb:
      "ResNet-18 ONNX in the browser. Upload a photo for a live frog-vs-shrimp prediction. Sample tanks without an upload stay staged.",
  },
  {
    id: "hog",
    name: "HOG + SVM",
    kind: "Classical",
    blurb:
      "Classical baseline used in the Lab comparison. Scan results for this toggle are still staged; real scores are on the Lab page.",
  },
  {
    id: "yolo",
    name: "YOLO",
    kind: "Detection",
    blurb:
      "Optional detection extension. Not part of the graded HOG vs ResNet comparison; Scan results stay staged.",
  },
];

export const labMetrics = {
  disclaimer: "Staged numbers so the lab layout can be clicked. Nothing has been trained in this prototype.",
  rows: [
    { model: "HOG + SVM", task: "Classification", acc: "—", f1: "—", map: "n/a" },
    { model: "CNN", task: "Classification", acc: "—", f1: "—", map: "n/a" },
    { model: "YOLO", task: "Detection", acc: "n/a", f1: "n/a", map: "—" },
  ],
  classes: [
    { name: "ADF", images: "personal set", boxes: "from prior YOLO work" },
    { name: "Neocaridina", images: "personal set", boxes: "from prior YOLO work" },
    { name: "Betta", images: "need public set", boxes: "not yet" },
    { name: "Goldfish", images: "need public set", boxes: "not yet" },
    { name: "Neon tetra", images: "need public set", boxes: "not yet" },
    { name: "Panda cory", images: "need public set", boxes: "not yet" },
    { name: "Chili rasbora", images: "need public set", boxes: "not yet" },
    { name: "Bristlenose", images: "need public set", boxes: "not yet" },
  ],
};

const guidePhotos = {
  betta: {
    source: "partner",
    hero: {
      src: "guides/betta/betta-hero.jpg",
      alt: "Dark betta facing a pale frog ornament in a planted tank",
      caption: "partner photo · betta",
    },
    crops: [
      {
        src: "guides/betta/betta-crop-a.jpg",
        alt: "Side view of a dark betta swimming past a pineapple ornament",
        caption: "partner crop · betta",
      },
      {
        src: "guides/betta/betta-crop-b.jpg",
        alt: "Betta resting beside a terracotta dish on dark gravel",
        caption: "partner crop · betta by a dish",
      },
    ],
  },
  "neon-tetra": {
    source: "partner",
    hero: {
      src: "guides/neon-tetra/neon-hero.jpg",
      alt: "Neon tetra with a blue stripe and red rear body",
      caption: "partner photo · neon tetra",
    },
    crops: [
      {
        src: "guides/neon-tetra/neon-crop-a.jpg",
        alt: "Neon tetra swimming above a tan ornament",
        caption: "partner crop · neon tetra",
      },
      {
        src: "guides/neon-tetra/neon-crop-b.jpg",
        alt: "Softer neon tetra showing the red lower body among plants",
        caption: "partner crop · neon tetra in plants",
      },
    ],
  },
  danio: {
    source: "partner",
    hero: {
      src: "guides/danio/danio-hero.jpg",
      alt: "Gray zebra danio with horizontal stripes and a forked tail",
      caption: "partner photo · zebra danio",
    },
    crops: [
      {
        src: "guides/danio/danio-crop-a.jpg",
        alt: "Striped zebra danio swimming in front of a green plant leaf",
        caption: "partner crop · zebra danio",
      },
      {
        src: "guides/danio/danio-crop-b.jpg",
        alt: "Softer zebra danio with visible horizontal stripes",
        caption: "partner crop · striped danio",
      },
    ],
  },
  guppy: {
    source: "partner",
    hero: {
      src: "guides/guppy/guppy-hero.jpg",
      alt: "Female guppy beside a patterned male guppy among plastic plants",
      caption: "partner photo · female and male guppy",
    },
    crops: [
      {
        src: "guides/guppy/guppy-male.jpg",
        alt: "Male guppy with a yellow-orange body and dark tail",
        caption: "partner crop · male guppy",
      },
      {
        src: "guides/guppy/guppy-female.jpg",
        alt: "Female guppy under a patterned male guppy near a pineapple ornament",
        caption: "partner crop · female guppy, with a neighboring male",
      },
    ],
  },
  "endler-guppy": {
    source: "partner",
    hero: {
      src: "guides/endler-guppy/endler-hero.jpg",
      alt: "Small colorful livebearer labeled as an Endler, next to a neon tetra",
      caption: "partner photo · Endler, partner label",
    },
    crops: [
      {
        src: "guides/endler-guppy/endler-crop-a.jpg",
        alt: "Small dark livebearer with an orange tail, partner-labeled as an Endler",
        caption: "partner crop · Endler, partner label",
      },
      {
        src: "guides/endler-guppy/endler-crop-b.jpg",
        alt: "Small elongated livebearer with an orange tail, partner-labeled as an Endler",
        caption: "partner crop · Endler, partner label",
      },
    ],
  },
  "kuhli-loach": {
    source: "partner",
    hero: {
      src: "guides/kuhli-loach/kuhli-hero.jpg",
      alt: "Banded kuhli loach curved along dark gravel",
      caption: "partner photo · kuhli loach",
    },
    crops: [
      {
        src: "guides/kuhli-loach/kuhli-crop-a.jpg",
        alt: "Banded kuhli loach resting on the tank floor",
        caption: "partner crop · kuhli loach",
      },
      {
        src: "guides/kuhli-loach/kuhli-crop-b.jpg",
        alt: "Kuhli loach arched over gravel with bold dark bands",
        caption: "partner crop · banded kuhli",
      },
    ],
  },
  neocaridina: {
    source: "own",
    hero: {
      src: "guides/neocaridina/neo-hero.jpg",
      alt: "Mixed-color Neocaridina shrimp in a plastic bag",
      caption: "own photo · Neocaridina shrimp",
    },
    crops: [
      {
        src: "guides/neocaridina/neo-crop-a.jpg",
        alt: "Several Neocaridina shrimp clustered in a clear bag",
        caption: "own crop · neo group",
      },
      {
        src: "guides/neocaridina/neo-crop-b.jpg",
        alt: "Yellow and dark Neocaridina shrimp on aquarium glass and plants",
        caption: "own crop · neo on glass",
      },
    ],
  },
  "african-dwarf-frog": {
    source: "partner",
    hero: {
      src: "guides/african-dwarf-frog/adf-hero.jpg",
      alt: "African dwarf frog clinging to the aquarium glass, seen from above",
      caption: "partner photo · African dwarf frog",
    },
    crops: [
      {
        src: "guides/african-dwarf-frog/adf-crop-a.jpg",
        alt: "Pale African dwarf frog resting across a broad plant leaf",
        caption: "partner crop · frog on a leaf",
      },
      {
        src: "guides/african-dwarf-frog/adf-crop-b.jpg",
        alt: "African dwarf frog pressed to the waterline at the tank rim",
        caption: "partner crop · frog at the waterline",
      },
    ],
  },
};

const photoGaps = {
  goldfish: "photo still needed · no own goldfish set yet",
  "panda-cory": "photo still needed · no own panda cory set yet",
  "chili-rasbora": "photo still needed · no own chili rasbora set yet",
  bristlenose: "photo still needed · no own bristlenose set yet",
  molly: "photo withheld · livebearer identity unconfirmed",
  platy: "photo withheld · livebearer identity unconfirmed",
  "golden-tetra": "photo withheld · labeled fish are not a confirmed golden tetra",
};

for (const animal of species) {
  const photos = guidePhotos[animal.slug];
  animal.hasPhoto = Boolean(photos?.hero);
  animal.photos = photos || null;
  animal.photoGap = photoGaps[animal.slug] || (photos ? "" : "photo still needed");
}

export const homePhotos = {
  community: {
    src: "guides/home/community-hero.jpg",
    alt: "Mixed community tank with an African dwarf frog, guppies, and plants",
    caption: "partner photo · mixed tank",
  },
  shrimp: guidePhotos.neocaridina.hero,
  frog: guidePhotos["african-dwarf-frog"].hero,
  betta: guidePhotos.betta.hero,
};

export function photoStatusLabel(animal) {
  if (animal.photos?.source === "own") return "own photos";
  if (animal.photos?.source === "partner") return "partner photos";
  return animal.photoGap || "photo still needed";
}

export function getSpecies(slug) {
  return species.find((s) => s.slug === slug);
}

export function ramshornAsLimited() {
  return {
    slug: "ramshorn",
    commonName: "Ramshorn snail",
    scientificName: "Planorbidae",
    group: "microfauna",
  };
}

export function resolveDetection(det) {
  const animal = getSpecies(det.slug);
  if (animal) return { ...det, animal };
  if (det.slug === "ramshorn") {
    return {
      ...det,
      animal: {
        slug: "ramshorn",
        commonName: "Ramshorn snail",
        scientificName: "tiny pest ramshorn",
        group: "microfauna",
      },
    };
  }
  return { ...det, animal: { slug: det.slug, commonName: det.slug, scientificName: "", group: "unknown" } };
}
