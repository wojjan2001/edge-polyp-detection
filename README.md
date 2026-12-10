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
├── src/         # source code
└── README.md
```

## Data

This project uses the public [Kvasir-SEG](https://datasets.simula.no/kvasir-seg/)
dataset. It is not included in the repository. Download `kvasir-seg.zip`
and extract it to `data/kvasir-seg/`.

No patient data other than the public datasets listed here is used.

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