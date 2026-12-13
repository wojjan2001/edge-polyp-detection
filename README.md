# Edge Polyp Detection

Real-time polyp detection in colonoscopy video, running on an edge device
(Raspberry Pi 5 + Hailo AI HAT+).

> **Disclaimer:** This is an educational project, not a medical device.
> It has not been clinically validated and must not be used for diagnosis.

## Highlights

- **YOLOv8n baseline:** precision 0.909, recall 0.867, mAP50 0.931 on the
  validation set (150 images, 158 polyps).
- **Data-driven cleaning:** degenerate annotations and a device overlay were
  found during exploration and handled before training.
- **Reproducible pipeline:** a committed, stratified split and a single
  command that rebuilds the YOLO dataset from the original download.
- **Edge target:** the model is meant to run on a Hailo NPU, where speed and
  sensitivity after INT8 quantization matter more than a top mAP score.

## Goal

Build an end-to-end system that receives a colonoscopy video stream,
detects polyps on-device in real time and logs detections through a
FastAPI backend. The focus is on deployment constraints: latency,
throughput (FPS) and detection sensitivity after INT8 quantization.

## Roadmap

- [x] Dataset exploration and cleaning
- [x] Reproducible train/val/test split
- [x] YOLO dataset export
- [x] YOLOv8n baseline
- [ ] Error analysis (small and sessile polyps)
- [ ] Longer training and a larger model (YOLOv8s)
- [ ] Confidence threshold chosen for high sensitivity
- [ ] ONNX export and laptop benchmark
- [ ] Hailo compilation (INT8) and Raspberry Pi benchmark
- [ ] Temporal smoothing of detections on video
- [ ] FastAPI backend with examination report
- [ ] Final evaluation on the test set

## Data

This project uses the public [Kvasir-SEG](https://datasets.simula.no/kvasir-seg/)
dataset. It is not included in the repository. Download and extract:

- `kvasir-seg.zip` → `data/kvasir-seg/`
- `kvasir-sessile.zip` → `data/sessile-main-Kvasir-SEG/`

Kvasir-Sessile is a subset of Kvasir-SEG (196 images of sessile polyps).
It is used for stratified splitting and a separate sensitivity analysis,
not as an independent test set.

No patient data other than the public datasets listed here is used.

### Splits

The dataset is split 70/15/15 (700/150/150 images), stratified by sessile
polyp type, with a fixed random seed. Split files are stored in `splits/`
and committed to the repository, so every experiment uses the same split.

## Data preparation

Exploration (`notebooks/01_explore_kvasir_seg.ipynb`) led to the following
decisions:

| Finding | Decision |
| --- | --- |
| Image width varies from 570 to 1348 px | Letterbox to 640 px during training, no manual resizing. On the device, letterboxing and box rescaling are done in the inference code. |
| 7 of 1071 boxes are degenerate (a side below 5 px), most likely annotation errors | Removed. Every affected image keeps a valid box, so no images are dropped (1000 images, 1064 boxes). |
| 13 images show the ScopeGuide overlay, while other images have this area masked in black | The overlay rectangle is masked in black during export. No polyp box overlaps the masked area. |
| 171 boxes (16%) cover less than 5% of the image | Sensitivity for small polyps will be reported separately. |
| Image sizes in the annotation file match the actual files | Sizes from the annotation file are used for label normalization. |
| One image contains 10 annotated lesions | Kept; marked for clinical verification. |

## Results

Validation set (150 images, 158 polyps). Test set results will be reported
once, for the final model only.

| Model | Precision | Recall | mAP50 | mAP50-95 | Inference (T4 GPU) |
| --- | --- | --- | --- | --- | --- |
| YOLOv8n baseline | 0.909 | 0.867 | 0.931 | 0.774 | 2.8 ms |

Training: COCO-pretrained weights, 640 px input, 100 epochs (early stopping
with patience 20 was not triggered), vertical flip augmentation, because
endoscopy images have no canonical orientation.

![Training curves](docs/images/results.png)

Validation losses decrease until the last epoch with no sign of overfitting,
and mAP50-95 is still slowly rising, so the model is not saturated. The sharp
drop in training loss around epoch 90 comes from disabling mosaic augmentation
for the last 10 epochs (`close_mosaic=10`).

![Precision-recall curve](docs/images/BoxPR_curve.png)

## Reproducing the results

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Download the datasets as described in the Data section, then:
python -m scripts.prepare_dataset
```

This writes the YOLO dataset and `data/yolo/dataset.yaml`. Training runs in
Google Colab with `notebooks/03_train_colab.ipynb`; the notebook expects the
dataset archive at `MyDrive/datasets/kvasir-seg.zip`.

## Repository structure

```
edge-polyp-detection/
├── data/        # datasets and generated YOLO data (not tracked)
├── docs/        # images used in this README
├── notebooks/   # 01 exploration, 02 dataset preparation, 03 training in Colab
├── scripts/     # command-line entry points (prepare_dataset)
├── splits/      # committed train/val/test split (image ids)
├── src/         # data loading, preprocessing, splitting, YOLO export
└── README.md
```

## Limitations

- Kvasir-SEG does not include patient identifiers. Images from the same
  examination may appear in different splits, which can inflate results.
- The validation set is small (150 images): metrics vary by a few points
  between epochs, so small differences between models are not significant.
- The best checkpoint is selected on the validation set, so validation
  results are slightly optimistic.
- All images come from a single public dataset; performance on other
  hospitals' equipment is unknown.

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

@article{jha2021comprehensive,
  title={A Comprehensive Study on Colorectal Polyp Segmentation with ResUNet++, Conditional Random Field and Test-Time Augmentation},
  author={Jha, Debesh and Smedsrud, Pia H and Johansen, Dag and de Lange, Thomas and Johansen, H{\aa}vard D and Halvorsen, P{\aa}l and Riegler, Michael A},
  journal={IEEE Journal of Biomedical and Health Informatics},
  volume={25},
  number={6},
  pages={2029--2040},
  year={2021}
}
```

## License

The code in this repository is released under the MIT License (see
`LICENSE`). The Kvasir datasets are not covered by this license: they are
available for research and educational use only, under the terms set by
their authors.