# Image sources

CS559 HA1 test set: African dwarf frogs (*Hymenochirus*) + Neocaridina shrimp.

- Total images: **302**
- Frog-tagged (public): **18**
- Personal frog photos: **85**
- Personal shrimp photos: **147**
- Neocaridina public (iNat/Wiki): **27**
- Neocaridina (Roboflow): **25**

## Datasets / sources used

| Source | What we took | Notes |
|--------|--------------|-------|
| **Personal photos** (Google Drive) | `232` images (`own_frog_*`, `own_shrimp_*`) | Student-captured aquarium livestock; HEIC converted to JPG |
| **Roboflow Universe** ([Dwarf-Shrimp Detection Dataset](https://universe.roboflow.com/dee-dee-b9kev/dwarf-shrimp-detection-dataset)) | `25` images (`rf_neo_*.jpg`) | Neo-Caridina class subset |
| **iNaturalist** | frog + neo photos (`frog_inat*`, `neo_inat*`) | Research-grade / CC-licensed observations |
| **Wikimedia Commons** | frog + neo photos (`frog_wiki*`, `neo_wiki*`) | Public Commons files |

No dedicated African dwarf frog object-detection dataset was found; frogs come from public photo sources + personal photos.

Collector / ingest scripts: `collect_test_images.py`, `fetch_roboflow_neos.py`, `ingest_drive_images.py`,
`ml/fetch_ikan_hias.py`, `ml/ingest_ikan_hias.py`

## Per-file list

| File | Class hint | Origin |
|------|------------|--------|
| `frog_inat_005.jpg` | frog | iNaturalist |
| `frog_inat_008.jpg` | frog | iNaturalist |
| `frog_inat_009.jpg` | frog | iNaturalist |
| `frog_inat_010.jpg` | frog | iNaturalist |
| `frog_inat_011.jpeg` | frog | iNaturalist |
| `frog_inat_012.jpeg` | frog | iNaturalist |
| `frog_inat_012.jpg` | frog | iNaturalist |
| `frog_inat_013.jpeg` | frog | iNaturalist |
| `frog_inat_013.jpg` | frog | iNaturalist |
| `frog_inat_014.jpeg` | frog | iNaturalist |
| `frog_inat_014.jpg` | frog | iNaturalist |
| `frog_inat_015.jpg` | frog | iNaturalist |
| `frog_inatg_001.jpeg` | frog | iNaturalist |
| `frog_inatg_002.jpeg` | frog | iNaturalist |
| `frog_inatg_003.jpg` | frog | iNaturalist |
| `frog_inatg_004.jpeg` | frog | iNaturalist |
| `frog_inatg_005.jpg` | frog | iNaturalist |
| `frog_inatg_006.jpg` | frog | iNaturalist |
| `neo_inat_012.jpg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inat_013.jpg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inat_014.jpg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inat_015.jpeg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inat_015.jpg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inat_016.jpeg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inat_016.jpg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inat_017.jpeg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inat_017.jpg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inat_018.jpeg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inat_019.jpeg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inat_023.jpeg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inat_024.jpg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inat_025.jpg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inatg_001.jpeg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inatg_002.jpeg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inatg_003.jpeg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inatg_004.jpeg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inatg_005.jpeg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inatg_006.jpeg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inatg_007.jpg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inatg_008.jpg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inatg_009.jpg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inatg_010.jpg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inatg_011.jpg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inatg_012.jpeg` | shrimp (Neocaridina) | iNaturalist |
| `neo_inatg_013.jpeg` | shrimp (Neocaridina) | iNaturalist |
| `own_frog_001.jpg` | frog | Personal (Google Drive) |
| `own_frog_002.jpg` | frog | Personal (Google Drive) |
| `own_frog_003.jpg` | frog | Personal (Google Drive) |
| `own_frog_004.jpg` | frog | Personal (Google Drive) |
| `own_frog_005.jpg` | frog | Personal (Google Drive) |
| `own_frog_006.jpg` | frog | Personal (Google Drive) |
| `own_frog_007.jpg` | frog | Personal (Google Drive) |
| `own_frog_008.jpg` | frog | Personal (Google Drive) |
| `own_frog_009.jpg` | frog | Personal (Google Drive) |
| `own_frog_010.jpg` | frog | Personal (Google Drive) |
| `own_frog_011.jpg` | frog | Personal (Google Drive) |
| `own_frog_012.jpg` | frog | Personal (Google Drive) |
| `own_frog_013.jpg` | frog | Personal (Google Drive) |
| `own_frog_014.jpg` | frog | Personal (Google Drive) |
| `own_frog_015.jpg` | frog | Personal (Google Drive) |
| `own_frog_016.jpg` | frog | Personal (Google Drive) |
| `own_frog_017.jpg` | frog | Personal (Google Drive) |
| `own_frog_018.jpg` | frog | Personal (Google Drive) |
| `own_frog_019.jpg` | frog | Personal (Google Drive) |
| `own_frog_020.jpg` | frog | Personal (Google Drive) |
| `own_frog_021.jpg` | frog | Personal (Google Drive) |
| `own_frog_022.jpg` | frog | Personal (Google Drive) |
| `own_frog_023.jpg` | frog | Personal (Google Drive) |
| `own_frog_024.jpg` | frog | Personal (Google Drive) |
| `own_frog_025.jpg` | frog | Personal (Google Drive) |
| `own_frog_026.jpg` | frog | Personal (Google Drive) |
| `own_frog_027.jpg` | frog | Personal (Google Drive) |
| `own_frog_028.jpg` | frog | Personal (Google Drive) |
| `own_frog_029.jpg` | frog | Personal (Google Drive) |
| `own_frog_030.jpg` | frog | Personal (Google Drive) |
| `own_frog_031.jpg` | frog | Personal (Google Drive) |
| `own_frog_032.jpg` | frog | Personal (Google Drive) |
| `own_frog_033.jpg` | frog | Personal (Google Drive) |
| `own_frog_034.jpg` | frog | Personal (Google Drive) |
| `own_frog_035.jpg` | frog | Personal (Google Drive) |
| `own_frog_036.jpg` | frog | Personal (Google Drive) |
| `own_frog_037.jpg` | frog | Personal (Google Drive) |
| `own_frog_038.jpg` | frog | Personal (Google Drive) |
| `own_frog_039.jpg` | frog | Personal (Google Drive) |
| `own_frog_040.jpg` | frog | Personal (Google Drive) |
| `own_frog_041.jpg` | frog | Personal (Google Drive) |
| `own_frog_042.jpg` | frog | Personal (Google Drive) |
| `own_frog_043.jpg` | frog | Personal (Google Drive) |
| `own_frog_044.jpg` | frog | Personal (Google Drive) |
| `own_frog_045.jpg` | frog | Personal (Google Drive) |
| `own_frog_046.jpg` | frog | Personal (Google Drive) |
| `own_frog_047.jpg` | frog | Personal (Google Drive) |
| `own_frog_048.jpg` | frog | Personal (Google Drive) |
| `own_frog_049.jpg` | frog | Personal (Google Drive) |
| `own_frog_050.jpg` | frog | Personal (Google Drive) |
| `own_frog_051.jpg` | frog | Personal (Google Drive) |
| `own_frog_052.jpg` | frog | Personal (Google Drive) |
| `own_frog_053.jpg` | frog | Personal (Google Drive) |
| `own_frog_054.jpg` | frog | Personal (Google Drive) |
| `own_frog_055.jpg` | frog | Personal (Google Drive) |
| `own_frog_056.jpg` | frog | Personal (Google Drive) |
| `own_frog_057.jpg` | frog | Personal (Google Drive) |
| `own_frog_058.jpg` | frog | Personal (Google Drive) |
| `own_frog_059.jpg` | frog | Personal (Google Drive) |
| `own_frog_060.jpg` | frog | Personal (Google Drive) |
| `own_frog_061.jpg` | frog | Personal (Google Drive) |
| `own_frog_062.jpg` | frog | Personal (Google Drive) |
| `own_frog_063.jpg` | frog | Personal (Google Drive) |
| `own_frog_064.jpg` | frog | Personal (Google Drive) |
| `own_frog_065.jpg` | frog | Personal (Google Drive) |
| `own_frog_066.jpg` | frog | Personal (Google Drive) |
| `own_frog_067.jpg` | frog | Personal (Google Drive) |
| `own_frog_068.jpg` | frog | Personal (Google Drive) |
| `own_frog_069.jpg` | frog | Personal (Google Drive) |
| `own_frog_070.jpg` | frog | Personal (Google Drive) |
| `own_frog_071.jpg` | frog | Personal (Google Drive) |
| `own_frog_072.jpg` | frog | Personal (Google Drive) |
| `own_frog_073.jpg` | frog | Personal (Google Drive) |
| `own_frog_074.jpg` | frog | Personal (Google Drive) |
| `own_frog_075.jpg` | frog | Personal (Google Drive) |
| `own_frog_076.jpg` | frog | Personal (Google Drive) |
| `own_frog_077.jpg` | frog | Personal (Google Drive) |
| `own_frog_078.jpg` | frog | Personal (Google Drive) |
| `own_frog_079.jpg` | frog | Personal (Google Drive) |
| `own_frog_080.jpg` | frog | Personal (Google Drive) |
| `own_frog_081.jpg` | frog | Personal (Google Drive) |
| `own_frog_082.jpg` | frog | Personal (Google Drive) |
| `own_frog_083.jpg` | frog | Personal (Google Drive) |
| `own_frog_084.jpg` | frog | Personal (Google Drive) |
| `own_frog_085.jpg` | frog | Personal (Google Drive) |
| `own_shrimp_001.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_002.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_003.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_004.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_005.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_006.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_007.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_008.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_009.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_010.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_011.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_012.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_013.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_014.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_015.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_016.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_017.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_018.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_019.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_020.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_021.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_022.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_023.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_024.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_025.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_026.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_027.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_028.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_029.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_030.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_031.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_032.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_033.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_034.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_035.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_036.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_037.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_038.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_039.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_040.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_041.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_042.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_043.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_044.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_045.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_046.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_047.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_048.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_049.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_050.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_051.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_052.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_053.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_054.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_055.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_056.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_057.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_058.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_059.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_060.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_061.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_062.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_063.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_064.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_065.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_066.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_067.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_068.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_069.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_070.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_071.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_072.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_073.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_074.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_075.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_076.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_077.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_078.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_079.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_080.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_081.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_082.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_083.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_084.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_085.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_086.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_087.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_088.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_089.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_090.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_091.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_092.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_093.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_094.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_095.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_096.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_097.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_098.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_099.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_100.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_101.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_102.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_103.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_104.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_105.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_106.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_107.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_108.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_109.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_110.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_111.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_112.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_113.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_114.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_115.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_116.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_117.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_118.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_119.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_120.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_121.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_122.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_123.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_124.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_125.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_126.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_127.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_128.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_129.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_130.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_131.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_132.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_133.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_134.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_135.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_136.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_137.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_138.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_139.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_140.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_141.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_142.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_143.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_144.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_145.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_146.jpg` | shrimp | Personal (Google Drive) |
| `own_shrimp_147.jpg` | shrimp | Personal (Google Drive) |
| `rf_neo_001.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_002.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_003.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_004.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_005.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_006.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_007.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_008.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_009.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_010.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_011.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_012.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_013.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_014.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_015.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_016.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_017.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_018.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_019.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_020.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_021.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_022.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_023.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_024.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |
| `rf_neo_025.jpg` | shrimp (Neocaridina) | Roboflow Universe (Neo-Caridina) |


## Partner crops (Adelina805/fish-detect)

Ingested by `ml/ingest_partner.py`. Filenames: `adelina_<class>_<crop>.jpg`.
Original annotations: `ml/labels/partner_annotations.json`.
Taxonomy kept as labeled (guppy subtypes separate; Endlers separate).

## Ikan Hias (Roboflow Universe)

- Dataset: [Ikan Hias](https://universe.roboflow.com/aquarium-ikan-hias/ikan-hias) **v2** (COCO; 1046 images; 732/209/105; no augs; **CC BY 4.0**)
- Kept: Ikan Guppi → `guppy` (218 images / 280 crops), Neon Tatra → `neon_tetra` (600 / 1103), Platy → `platy` (386 / 651)
- Excluded boxes: Ikan Angelfish 1853, Ikan 39, junk `-`/`w` 4
- Raw: `data/external/ikan-hias/` (gitignored); provenance: `ml/labels/ikan_hias_SOURCE.md`
- Annotations: `ml/labels/ikan_hias_annotations.json`; inventory crops: `data/images/rf_ikan_*`
- Reproduce: `python ml/fetch_ikan_hias.py && python ml/ingest_ikan_hias.py && python ml/prepare_detection_dataset.py`


## AquariumAI (Roboflow Universe)

- Dataset: [AquariumAI](https://universe.roboflow.com/aquariumai/aquariumai) **v2** (COCO)
- Download files: 249; distinct originals: 83
- Kept: african dwarf frog → `african_dwarf_frog`, betta → `betta`, guppy → `guppy`
- Excluded: plants, snails, objects, Xenopus/clawed frogs, other non-map classes
- Raw: `data/external/aquariumai/` (gitignored); annotations: `ml/labels/aquariumai_annotations.json`
- Inventory crops: `data/images/rf_aquariumai_*`
- Frames with usable boxes: **201**; groups: **67**; crops: {'african_dwarf_frog': 75, 'betta': 75, 'guppy': 441}


## AquaAI Fresh Water (Roboflow Universe)

- Dataset: [AquaAI_fresh_water](https://universe.roboflow.com/aqua-phjzv/aquaai_fresh_water-sapes) **v1** (COCO; prefer unaugmented v1)
- Selective extract files: 1078; distinct originals: 1063
- Inventory map: Betta splendens, guppy (reticulata), Endler, neon tetra, platy (maculatus), zebra danio, kuhli, CPD, Neocaridina davidi*; ADF Hymenochirus crops kept on disk for review
- Detect manifest: **excludes all AquaAI ADF** (source class Xenopus-contaminated on spot-check) + 1 betta group near-dup vs reserved pilot; Xenopus class never mapped
- Unresolved: golden tetra (no clear class)
- Raw: `data/external/aquaai-fresh-water/` (gitignored); annotations: `ml/labels/aquaai_fresh_water_annotations.json`
- Inventory crops: `data/images/rf_aquaai_*` (1535); detect after excludes: **1398** FW crops in manifest
- Ingest frames/groups/crops: **1078** / **1063** / **1535**
