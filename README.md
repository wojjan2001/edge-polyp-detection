# Edge Polyp Detection

Real-time polyp detection in colonoscopy video, running on an edge device
(Raspberry Pi 5 + Hailo AI HAT+).

> **Disclaimer:** This is an educational project, not a medical device.
> It has not been clinically validated and must not be used for diagnosis.

## Goal

Build an end-to-end system that receives a colonoscopy video stream,
detects polyps on-device in real time and logs detections through a
FastAPI backend. The focus is on deployment constraints: latency,
throughput (FPS) and detection sensitivity after INT8 quantization.

## Status

Work in progress. Week 1: repository setup and dataset exploration.

## Repository structure

```
edge-polyp-detection/
├── data/        # datasets (not tracked, see below)
├── notebooks/   # exploration and experiments
├── splits/      # train,test,val txt files
├── src/         # source code
└── README.md
```

## Data

This project uses the public [Kvasir-SEG](https://datasets.simula.no/kvasir-seg/)
dataset. It is not included in the repository. Download and extract:

- `kvasir-seg.zip` → `data/kvasir-seg/`
- `kvasir-sessile.zip` → `data/kvasir-sessile/`

Kvasir-Sessile is a subset of Kvasir-SEG (196 images of sessile polyps).
It is used for stratified splitting and a separate sensitivity analysis,
not as an independent test set.

No patient data other than the public datasets listed here is used

### Splits

The dataset is split 70/15/15 (700/150/150 images), stratified by sessile
polyp type, with a fixed random seed. Split files are stored in `splits/`
and committed to the repository, so every experiment uses the same split.

## Limitations

- Kvasir-SEG does not include patient identifiers. Images from the same
  examination may appear in different splits, which can inflate test results.
  
## Results

Validation set (150 images, 158 polyps). Test set results will be reported
once, for the final model only.

| Model | Precision | Recall | mAP50 | mAP50-95 | Inference (T4 GPU) |
| --- | --- | --- | --- | --- | --- |
| YOLOv8n baseline | 0.909 | 0.867 | 0.931 | 0.774 | 2.8 ms |

Training: COCO-pretrained weights, 640 px input, up to 100 epochs with early
stopping (patience 20), vertical flip augmentation (endoscopy has no
canonical orientation).

## Citation

If you use Kvasir-SEG, please cite the original authors:

```bibtex
@inproceedings{jha2020kvasir,
  title={Kvasir-seg: A segmented polyp dataset},
  author={Jha, Debesh and Smedsrud, Pia H and Riegler, Michael A and Halvorsen, P{\aa}l and de Lange, Thomas and Johansen, Dag and Johansen, H{\aa}vard D},
  booktitle={International Conference on Multimedia Modeling},
  pages={451--462},
  year={2020},
  organization={Springer}
}
```