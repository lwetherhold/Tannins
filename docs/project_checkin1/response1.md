# Project-Checkin-1

Items in [brackets] are still blank and need your input before submission.

## 1. Project Title

Tannins: Aquarium Animal Recognition with Ethical Care Guides

## 2. Team Information

- Team Name: [fill in]
- Team Members: [your full name], Adelina [last name]

## 3. Abstract (100–300 words)

Tannins is a computer vision system that takes a photo of a home aquarium, identifies the animal in it (fish, dwarf shrimp, or African dwarf frog), and shows a care guide for that species. The problem is that new keepers often get wrong or missing care information at the point of sale. Bettas kept in bowls, goldfish in small tanks, and mismatched tank mates are common results, and the animal pays for them. Accurate identification matters because the right care guide depends on knowing what the animal is.

Our technical approach compares two classifiers on the same images and the same train, validation, and test splits. The first is a classical HOG + SVM baseline. The second is a ResNet-18 convolutional network pretrained on ImageNet and fine-tuned on our images. We report accuracy, macro-F1, and confusion matrices, along with hyperparameter sweeps for both models.

What makes the project interesting is that the vision comparison is paired with a care-guide layer built from reputable keeper and conservation sources, rather than retailer care cards. The interface also states the supported species and shows model confidence, so the user can see when the model is unsure. The dataset is small and partly our own, so the report will state its limitations directly.

## 4. Problem Definition

- Input: One RGB photo of an aquarium or a cropped image of one animal. The first phase uses single-animal images.
- Output: A species label from the supported set, a confidence score, and the matching care guide.
- Task type:
  - [x] Classification (primary)
  - [ ] Detection (optional extension, using hand-drawn bounding boxes from our own labeling tool, if time allows)
  - [ ] Low-level vision
  - [ ] 3D vision
  - [ ] Others

The candidate species list on the site is Betta, goldfish, neon tetra, panda cory, chili rasbora, bristlenose pleco, zebra danio, molly, platy, guppy, kuhli loach, Neocaridina shrimp, and African dwarf frog. A teammate is collecting gray zebra danio, orange-and-black molly, orange-and-black platy, guppy, kuhli loach, and frogs. Only species with enough labeled photos will stay in the final classifier. Right now that is Neocaridina shrimp and African dwarf frog.

## 5. Dataset to Use

- Dataset name: Tannins aquarium animal set (working name)
- Source (URL if public): Mostly our own photos from the earlier frog and shrimp assignment, plus a few public images: iNaturalist observations and the Roboflow Universe "Dwarf-Shrimp Detection Dataset" (https://universe.roboflow.com/dee-dee-b9kev/dwarf-shrimp-detection-dataset). Licenses for the public images still need to be checked before we redistribute them. Public sources for fish are still being identified.
- Size (# samples): 302 images in total. Neocaridina shrimp: 199 (147 our own, 27 iNaturalist, 25 Roboflow). African dwarf frog: 103 (85 our own, 18 iNaturalist). Other species: 0 so far.
- Modality:
  - [x] Image
  - [ ] Text
  - [ ] Audio
  - [ ] Video
  - [ ] Multimodal
- Preprocessing (implemented):
  - Phone photos are rotated by their EXIF tag and resized copies (longest side 384 px) are stored in the repository.
  - HOG + SVM uses grayscale images resized to 128 x 128, with pixel values scaled to [0, 1].
  - The CNN uses 224 x 224 images with ImageNet mean and standard deviation normalization.
  - Near-duplicate photos (identical files or close average hashes) are grouped and kept in the same split, so copies of one photo do not appear in both train and test.
  - Stratified split into train, validation, and test (about 70/15/15), done on those groups with a fixed seed.
  - Augmentation for the CNN: random resized crop, horizontal flip, and color jitter. Class weights in the loss handle the 2-to-1 imbalance between shrimp and frogs.
- Preprocessing (not done yet): cropping to bounding boxes, and an HSV or LAB color variant.

If collecting your own dataset:

- Collection method: Phone photos of our own tanks and animals, taken in normal lighting and at normal distances. Additional public photos will be added only if their license allows it.
- Annotation plan: Each photo has one image-level label (frog or shrimp), taken from how we sorted our own photos and from the public source. We confirmed these are African dwarf frogs and Neocaridina skittles, but we did not re-check every photo one by one. No bounding boxes exist yet. We built a small local labeling page to draw them by hand, and we will use it for a cropping experiment and a possible detection extension.
- Ethical considerations: Photos are of animals we already keep, taken without handling them beyond normal care. Incidental people or faces are cropped out or blurred. Public sources are credited and used only under their license. Care guide text cites its sources and is not invented by the model.

## 6. Models to Use

- Baseline model(s): HOG + SVM, implemented with scikit-image and scikit-learn. Sliding-window detection is out of scope for this baseline, since it classifies cropped animals.
- Pretrained backbone?: Yes. ResNet-18 pretrained on ImageNet, from torchvision.
- Fine-tuning strategy?:
  1. Replace the final layer with a 2-class layer and fine-tune the whole network at a low learning rate (AdamW with cosine decay, 10 epochs), choosing the learning rate and the best epoch on the validation split.
  2. Use augmentation and class-weighted cross-entropy throughout.
  3. Treat freezing the backbone, random initialization, removing augmentation, and a smaller input as ablations rather than as the main schedule.

These models are appropriate because the course expects a classical baseline and a deep model compared on the same data. HOG + SVM is a standard, interpretable classical method for object shape and appearance. ResNet-18 is lightweight enough to train on a student laptop, and transfer learning from ImageNet is a reasonable choice when labeled images are limited.

## 7. Target Customers / Users

Who benefits:
- End users: Hobbyist aquarium keepers, especially new keepers who are unsure what they bought.
- Researchers: Students and instructors comparing classical and deep methods on a small, real-world dataset.
- Businesses: Retail staff and aquarium educators who want a reference for species care, not a sales tool.

Explain:
- Real-world impact: Animals kept in the wrong conditions suffer. A reliable identification step lets the keeper reach a care guide that matches the species, including its natural water, substrate, and tank mates.
- Market need: Care information at pet stores is often inconsistent, and online guides are scattered. A single tool that connects an identification to a vetted care guide addresses that gap.
- Practical deployment scenario: A keeper uploads a photo of an animal in their tank, the model names the species with a confidence score, and the site shows a care guide. If confidence is low, the site says so and lists the supported species.

## 8. Technical Plan

Training pipeline:
1. Inventory existing images and labels. Remove duplicates and check labels.
2. Preprocess: resize and normalize (cropping to boxes is planned, not done). Create a fixed stratified split.
3. Train the HOG + SVM baseline. Sweep the SVM regularization parameter C and the kernel.
4. Fine-tune ResNet-18 with a learning-rate sweep and augmentation on and off.
5. Evaluate both models on the same held-out test set. Generate confusion matrices and failure examples.
6. Show the results on the website (done for the lab page, using precomputed results hosted as static files), then connect the best model to the scan page, which still shows staged detections.

Evaluation metrics:
- Accuracy, macro-F1, and a confusion matrix for the classifier.
- Top-5 accuracy only if the final class count makes it meaningful.
- Convergence curves for the CNN (training and validation loss and accuracy).
- Hyperparameter sensitivity for SVM C and the CNN learning rate.
- An ablation table for the CNN (augmentation, color jitter, frozen versus fine-tuned backbone, pretrained versus random initialization).
- Qualitative examples of success and failure cases.

Hardware needed:
- Personal laptop for preprocessing, the HOG + SVM baseline, and the website.
- No GPU is available on our laptop, so ResNet-18 trains on the CPU. At this dataset size that is roughly 30 to 40 seconds per epoch, so one 10-epoch run takes 5 to 7 minutes.

Timeline (week by week, proposed):
- Week 1: Inventory and clean the dataset. Identify public fish sources and check licenses.
- Week 2: Preprocessing and fixed splits. HOG + SVM baseline with its sweep.
- Week 3: ResNet-18 fine-tuning and learning-rate sweep.
- Week 4: Ablation, failure analysis, and website integration.
- Week 5: Final figures, tables, and report.

## 9. Progress So Far

- Dataset downloaded? Yes, for phase 1 (frog vs shrimp): 302 photos, 103 frogs and 199 shrimp, stored as resized copies in the repository. No public fish datasets have been downloaded yet, so fish species are still out of scope.
- Preprocessing done? Yes: EXIF rotation, resizing, normalization, near-duplicate grouping, and a fixed stratified train/validation/test split (211 / 46 / 45 photos).
- Baseline implemented? Yes. HOG + SVM, with sweeps over the kernel, C, feature standardization, class weights, HOG cell size, and orientation bins. The ResNet-18 model is also implemented, with a learning-rate sweep and an ablation.
- Initial results? On the same 45 held-out test photos (all settings chosen on the validation split):

  | Model | Val macro-F1 | Test accuracy (95% CI) | Test macro-F1 |
  | --- | --- | --- | --- |
  | HOG + SVM (linear, C = 0.01) | 0.659 | 68.9% (55.6–82.2%) | 0.602 |
  | ResNet-18, fine-tuned (learning rate 3e-4, best epoch 8 of 10) | 0.952 | 91.1% (82.2–97.8%) | 0.900 |

  Caveat: the test set is only 45 photos and each model was trained once with one random seed, so the intervals are wide and the exact gap is uncertain. Photo by photo, the CNN got 12 photos right that HOG got wrong, and 2 wrong that HOG got right.
- Ablation (ResNet-18, change one thing at a time, test macro-F1 against the full model's 0.900): freezing the backbone 0.513, random initialization 0.720, no augmentation 0.838, no class weights 0.896, smaller 112 px input 0.928, no color jitter 0.948. Only pretraining and fine-tuning show a clear effect on both validation and test. The other differences are small and within noise at this data size.
- Any failure cases? HOG + SVM called 10 of 15 test frogs shrimp, against 2 of 15 for the CNN. For shrimp called frogs, it was 4 of 30 for HOG and 2 of 30 for the CNN. HOG got 5 of 11 public iNaturalist test photos wrong, and the CNN got none wrong. We tested one hypothesis: class-balanced weights raised HOG's best validation macro-F1 only slightly (0.641 to 0.659), so class imbalance alone does not explain the frog errors. We have not yet tested whether busy tank backgrounds mislead the models.

Included artifacts:
- Screenshots: The Tannins website is a React app with a scan page, care guide pages, and a lab page. The lab page now shows the real results above: comparison table, confusion matrices, curves, ablation table, and example test photos. The scan page still shows staged placeholder detections.
- Training curves: Yes. ResNet-18 training and validation loss and accuracy per epoch, the learning-rate sweep, the HOG + SVM learning curve, and the HOG sensitivity sweeps. They are on the lab page and saved as figures in `ml/figures/`.
- Example outputs: Yes. A gallery of test photos where each model succeeds or fails is on the lab page (our own photos only), and a larger gallery is in `ml/figures/failures_comparison.png`.
- Repository setup: `ml/` holds separate preparation, training, evaluation, and visualization scripts with a README, `data/` holds the resized photos and their sources, `docs/` holds the check-in drafts and the AI tool log, and the website source is in `src/`.

## 10. Challenges Encountered

- Data imbalance: The data has about twice as many shrimp as frogs (199 vs 103), and public fish photos are likely to be uneven across species. We used class-weighted loss and stratified splits. For HOG + SVM, class weights helped only a little.
- Overfitting: HOG + SVM fits its training set perfectly but scores much lower on new photos. The CNN also fits training data better than validation data. We use augmentation and pick the best epoch on validation.
- Compute: No GPU is available. ResNet-18 trains on the CPU at roughly 30 to 40 seconds per epoch, and the full set of nine 10-epoch runs took about 55 minutes. This limits how many experiments and seeds we can run.
- Small evaluation sets: Validation has 46 photos and test has 45, so scores move by about two points per photo and the confidence intervals are wide. We ran each setting once with one seed.
- Label and data quality: Labels are image-level and come from folders and filenames. We did not re-check every photo. Our own photos and public photos differ in framing, and our own photos may come from the same tank sessions, so near-duplicate grouping may not catch every leak.
- Model instability: A learning rate of 1e-3 made validation loss spike during the first epochs of fine-tuning (about 16 at epoch 1 and 14 at epoch 2, before settling near 0.4), and it scored worse on validation than 3e-4. We track validation curves and pick the learning rate on validation.
- Visual similarity: Some species look alike at small size, for example neon tetra and cardinal tetra, or African dwarf frog and clawed frogs. This is not tested yet, because we only have two classes.
- Licensing: iNaturalist photos carry per-photo licenses, and the Roboflow dataset license is not verified. We cannot redistribute those images until we check.

Plan to address them:
- Keep only species with enough labeled photos, and add public fish photos with a checked license so top-5 accuracy becomes meaningful.
- Test the background-clutter hypothesis by cropping to hand-drawn boxes from our labeling tool, and compare against the full images.
- Repeat key runs with several seeds, or use k-fold cross-validation, to tighten the intervals if time allows.
- Report confusion matrices so visually similar classes are visible rather than hidden in accuracy.
- Keep the care-guide output tied to a curated database, so the model never invents guide text.

## AI Use Disclosure

The Tannins website, the training and evaluation code in `ml/`, the check-in drafts, and this file were written with an AI coding assistant in Cursor. The team reviews and edits all written content. The image labels were not hand-checked photo by photo. The AI tool log is in `docs/ai_tool_log.md`.
