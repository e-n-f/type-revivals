# Experiment: a learned model on the same tasks

[DeepVecFont-v2](https://github.com/yizhiwang96/deepvecfont-v2) (Wang et al., CVPR 2023, MIT licence) generates the
52 letters A–Z a–z of a font, as outlines and as 64-pixel images, from 4 reference letters. Its released English
checkpoint was tried here on the two lower-case tasks that have something to compare against:

- Selectric Orator, against IBM's 1981 Orator L/A (see `../lowercase/`);
- Highway Gothic Series D, against Highway 61 Revisited's D and FHWA's 2000 D.

Results: `orator-compare.png`, `highway-d-compare.png`, `highway-d-capitals-only-references.png`.

## What happened

- **From capitals alone it makes no lower case.** With four capitals as references (H O R S), it filled the
  lower-case slots with capitals again (`highway-d-capitals-only-references.png`: each tile has the input above
  the output). The training fonts include many capitals-only display faces, and for a font whose known letters
  are all capitals, a capital lower case is the likeliest guess. Given the real n and o, by contrast, it drew a
  convincing Series D lower case. That gives the answer away, so it is not in the comparison.
- **The comparison uses what the rule-based scripts had:** three capitals (H O S) and an o derived from them.
  For Orator the o is its small capital o; for Series D it is `gen_highway.py`'s small o (the O scaled and offset
  to keep the stroke).
- **The raster output is the better half.** For Series D it is a credible Highway lower case, with some slots
  slipping back to capital forms (g, l, m, r). For Orator it is a narrow, plausible lower case, softer than the
  source and with broken j and t.
- **The vector output is rough.** For Series D it is complete but lumpy. For Orator, 9 of 26 letters could not be
  rendered at all, and others are garbled. The model has a limit of 50 drawing commands per glyph, so Orator's
  traced outlines had to be refitted with fewer curves before the model could read them, which smooths away
  their ink wobble.
- **Its free choices are interesting.** For Orator it chose a single-storey a, as IBM did in Orator L/A; the
  rule-based version chose two-storey. For Series D it gives t a slanted top cut, as the attested lower case has
  and the rule-based version lacks. But Google Fonts, the source of the training fonts, includes Overpass, a
  Highway Gothic derivative with a full lower case, so for Series D the model may be remembering rather than
  inferring.

So the model is most useful as an advisor: a second opinion on the free choices (the a's storeys, cut angles,
proportions) for a person or a rule-based construction to adopt, not as the source of the finished outlines.

## Reproducing it

The scripts need the repository, its checkpoint and a Python with `torch`, `torchvision`, `einops`, `cairosvg`,
`scikit-image`, `fonttools`, `shapely` and `pillow`. It runs on a CPU, about 20 seconds per sample for all 52
letters.

1. Clone `https://github.com/yizhiwang96/deepvecfont-v2`.
2. Download `experiments/dvf_base_exp_eng/checkpoints/600_192921.ckpt` (1.3 GB) from the OneDrive folder linked
   in its README. OneDrive's API refuses anonymous access to the share, but the web page works in a browser.
3. Prepare a font and run the test script, which is used unchanged except that CUDA is switched off:

```bash
python3 dvf_prepare.py <dvf repo> <font.ttf> <data dir> [--slots a=- ...]
python3 dvf_run.py <dvf repo> <checkpoint> <data dir> <work dir> 7,14,18,40 10   # references H O S o, 10 samples
python3 dvf_row.py <work dir>/experiments/dvf_base_exp_eng_main_model/results/0000/svgs_merge/*.html row.png 64
python3 dvf_compare.py out.png "label=font:x.ttf" "label=raster:merge_64.png" "label=vector:row.png" ...
```

`dvf_prepare.py` replaces the repository's FontForge step. It writes each glyph's SplineSet from fontTools,
refitting outlines longer than the model's 50 commands with fewer cubics (split at corners and extremes,
Schneider's least-squares fit, the tolerance loosened until the glyph fits). It then runs the repository's own
`svg_utils` and relaxation, so the inputs match what the checkpoint was trained on.
