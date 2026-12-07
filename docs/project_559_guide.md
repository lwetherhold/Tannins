# Visual Perception and Learning: Final Project Guide

Plain-text extract of `Project_559.pptx` (instructor how-to deck, 17 slides).  
**Not** the team’s own presentation — course guidance from Xiaobai Liu.

---

## Slide 1 — Title

Visual Perception and Learning: Final Project Guide  
Graduate Course — How-To  
Instructor: Xiaobai Liu

## Slide 2 — Outline

1. Image Pre-processing and Feature Extraction  
2. Plan Your Project  
3. Algorithm Selection: From Classical to Deep Models  
4. Coding and Implementation  
5. Experiments: Diagnose and Compare Your Algorithms  
6. Writing Up Your Report: Make Solid Statements  
7. Remark Future Works

## Slide 3 — Image Pre-processing and Feature Extraction

How to prepare your visual data

- Image loading and normalization: resize to a consistent spatial resolution; normalize pixel values to [0, 1] or zero-mean unit-variance  
- Color space conversion: RGB → Grayscale, RGB → HSV, RGB → LAB for illumination-invariant processing  
- Data augmentation: random crop, flip, rotation, color jitter — critical for deep learning pipelines  

Classical hand-crafted features

- Pixel-wise intensity and color histograms  
- Histogram of Oriented Gradients (HOG)  
- Scale-Invariant Feature Transform (SIFT) / SURF / ORB keypoints  
- Local Binary Patterns (LBP) for texture  

## Slide 4 — Image Pre-processing (Cont.)

Implementation Tools & Libraries

- `cv2.imread()`, `cv2.cvtColor()`, `cv2.resize()`  
- `torchvision.transforms` pipeline (Resize, Normalize)  
- `PIL.Image`, `skimage` for scientific processing  
- No limitations on libraries — use what fits best  

Three Major Feature Pre-processes

1. **Scaling** — Normalize each individual dimension to a fixed range, typically [0, 1] or [-1, 1]. Ensures consistent data ranges.  
2. **Whitening / Normalization** — Normalize feature vectors to be unit norm (L2-norm or L1-norm). Essential for distance-based algorithms.  
3. **Dimensionality Reduction** — Reduce high-dimensional visual descriptors using PCA, Kernel PCA, t-SNE, or UMAP to remove redundancy.

## Slide 5 — Plan Your Project

What visual perception problem are you solving?

- **Low-level:** Filtering, Edge detection, Super-resolution  
- **Mid-level:** Segmentation, Optical flow, Depth estimation  
- **High-level:** Classification, Detection, Recognition, Generation  

Is it a learning problem? If so: Supervised / Self-supervised / Unsupervised?

- e.g., image classification is a supervised multi-class problem  
- e.g., image clustering is an unsupervised problem  

Expected output? Define the target for an image or video frame: a class label, a bounding box, a pixel-wise mask, a feature embedding, or a reconstructed image?

## Slide 6 — Plan Your Project (Cont.)

Classical CV

- Gaussian / Bilateral / Median filtering  
- Canny / Sobel / Laplacian edge detection  
- Hough Transform for line/circle detection  
- Watershed / GrabCut / Mean-Shift segmentation  
- SIFT + SVM / HOG + SVM for recognition  

Deep Learning

- CNN: AlexNet, VGG, ResNet, EfficientNet  
- Segmentation: FCN, U-Net  
- Detection: Faster R-CNN, YOLO, SSD  
- Recognition: Vision Transformer (ViT), Swin  
- Generative: GAN, VAE, Diffusion Models  

## Slide 7 — Plan Your Project (Cont.)

Key Hyperparameters

- Filtering: kernel size, sigma (Gaussian), threshold (Canny)  
- CNN: learning rate, batch size, depth, width, dropout rate  
- Transformer: number of heads, patch size, embedding dimension  
- Segmentation: number of clusters (K-Means), IoU threshold  

Comparative Strategy

- If more than one model fits your problem: compare performance across different settings — this is the most important part of the project.  
- Ablation studies: vary one hyperparameter at a time and measure the effect.  
- Report both quantitative metrics and qualitative visual comparisons.

## Slide 8 — Algorithm Selection: Classical vs. Deep Models

| Category | Classical Algorithms | Deep Learning Models |
| --- | --- | --- |
| Filtering | Gaussian, Bilateral, Median | Learned denoising (DnCNN, FFDNet) |
| Edge Detection | Canny, Sobel, Laplacian of Gaussian | HED, DEXTR, BDCN |
| Segmentation | Watershed, GrabCut, SLIC | FCN, U-Net, Mask R-CNN, SAM |
| Detection | Sliding window + HOG/SVM | YOLO, Faster R-CNN, DETR |
| Recognition | SVM + SIFT/HOG | CNN (ResNet), ViT, Swin Transformer |
| Tracking | KLT, Kalman Filter | SORT, DeepSORT, TransTrack |

**Recommendation:** Implement at least one classical baseline and one deep learning model, then compare them systematically.

## Slide 9 — Coding and Implementation

You are not required to implement algorithms from scratch — but you are strongly encouraged to do so for core components.

Recommended Resources

- Course homework source code  
- PyTorch / TensorFlow / Keras official tutorials  
- OpenCV Python documentation  
- Hugging Face `transformers` for vision models  
- `torchvision`, `timm` for pretrained models  
- Papers with Code: paperswithcode.com  

Submission Requirements

- Self-contained: Code must run successfully when copied to a new folder  
- Include a `README.md` with setup instructions and how to reproduce results  
- Clearly separate training, evaluation, and visualization scripts  

## Slide 10 — Experiments: Diagnose and Compare Your Algorithms

Experimental Protocol

- Use a proper train / validation / test split (or k-fold cross-validation).  
- Deep Models: Report training loss and validation loss curves.  
- Classical Models: Report performance vs. key hyperparameters (e.g., sigma, K).  

Evaluation Metrics by Task

- Classification: Accuracy, Top-5 Accuracy, F1-score, Confusion Matrix  
- Detection: mAP (mean Average Precision), IoU (Intersection over Union)  
- Segmentation: Pixel Accuracy, mean IoU (mIoU), Dice coefficient  
- Low-level Vision: PSNR, SSIM, LPIPS  

## Slide 11 — Experiments (Cont.)

Four types of results to report:

1. **Convergence Curves** — Plot training and validation loss/accuracy vs. epochs or iterations. Essential for diagnosing overfitting or underfitting.  
2. **Hyperparameter Sensitivity** — Analyze how validation metrics change with key parameters (e.g., learning rate, kernel size, patch size).  
3. **Quantitative Comparison** — A table summarizing the performance of all compared algorithms under their best hyperparameters.  
4. **Qualitative Visuals** — Show example images where each algorithm succeeds or fails. This is especially important in vision tasks.  

A complete project will include a comprehensive experimental design using all four types of results above.

## Slide 12 — Experiments (Cont.)

Ablation Study (essential for deep learning projects)

- Remove or replace one component at a time (e.g., remove attention module, replace transformer with CNN backbone).  
- Demonstrate that each design choice contributes positively to performance.  
- Present ablation results in a dedicated table.  

Failure Case Analysis (demonstrates scientific rigor)

- Identify and visualize cases where your method fails.  
- Provide hypotheses for why the failure occurs (e.g., occlusion, low contrast, domain shift).  
- Critical analysis distinguishes a research project from a simple implementation.  

## Slide 13 — Writing Up Your Report: Make Solid Statements

Format

- Up to 8 pages excluding references (graduate-level standard).  
- Template provided in both LaTeX (preferred) and Word.  
- No minimum page requirement; quality over quantity.  

Required Content Structure

1. Title / Author information  
2. Abstract — 150–300 words summarizing problem, method, and key findings  
3. Introduction — Motivation, problem statement, contributions  
4. Related Work — Situate your work (cite at least 5 relevant papers)  
5. Method — Describe pipeline, algorithms, and design choices  
6. Experiments — Dataset, metrics, major results, analysis  
7. Conclusion — Summary and future work  
8. References — Properly formatted citations  

## Slide 14 — Remark Future Works

- **Challenges Overcome** — Reflect on hurdles like limited labeled data, computational constraints, or domain gaps. To what extent were they solved?  
- **Long-term Impact** — How does your research encourage study in visual perception?  
- **Major Promising Directions** — Scaling to larger datasets or more complex scenes; replacing classical components with learned counterparts; multi-modal inputs; self-supervised or few-shot learning to reduce annotation costs.  

## Slide 15 — Recommended Project Topics

Low-level Vision

- Image filtering and noise removal (classical vs. deep denoising)  
- Edge detection: Canny vs. HED vs. transformer-based methods  
- Image super-resolution (SRCNN, ESRGAN, Diffusion SR)  

Mid-level Vision

- Image / video segmentation (semantic, instance, panoptic)  
- Optical flow estimation (RAFT, FlowFormer)  
- Depth estimation (monocular, stereo)  

High-level Vision

- Image classification (CNN vs. ViT comparison)  
- Object detection (YOLO, Faster R-CNN, DETR)  
- Face recognition / person re-identification  
- Human pose estimation (HRNet, ViTPose)  
- Visual tracking (single-object, multi-object)  
- Event / activity recognition in video  

Generative Vision

- Image style transfer (neural style, AdaIN)  
- Image generation and editing (GAN, Diffusion Models)  
- Vision-language models (CLIP, BLIP)  

## Slide 16 — Recommended Project Topics (Cont.)

3D Vision

- Camera calibration and stereo reconstruction  
- Structure from Motion (SfM) and SLAM  
- 3D object detection (PointNet, VoxelNet)  
- Neural Radiance Fields (NeRF) for novel view synthesis  

Emerging Topics (encouraged for graduate-level depth)

- Vision Transformers: ViT, Swin, DeiT, BEiT  
- Masked Image Modeling: MAE, SimMIM  
- Multimodal perception: CLIP, Flamingo, LLaVA  
- Efficient inference: pruning, quantization, distillation  
- Robustness and adversarial examples  

## Slide 17 — Important Resources

Research Papers & Code

- Papers with Code — paperswithcode.com/area/computer-vision  
- arXiv Computer Vision — arxiv.org/list/cs.CV/recent  
- Semantic Scholar / Google Scholar — literature search  

Benchmark Datasets

- ImageNet, CIFAR, MS-COCO (Classification/Detection)  
- Cityscapes, ADE20K (Segmentation)  
- KITTI, nuScenes (Autonomous Driving)  
- LFW, CelebA (Face Recognition)  
- Kaggle.com (Diverse datasets)  

Deep Learning Frameworks

- PyTorch (Recommended) — pytorch.org  
- TensorFlow / Keras — tensorflow.org  
- Hugging Face — pretrained vision transformers  
- timm (PyTorch Image Models) — collection of SOTA models  
