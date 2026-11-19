# Detecting KKS Tags on Power Plant P&ID Drawings with YOLO

## What the project is

P&ID drawings show every valve and instrument in a plant. Each one has a small tag frame with its KKS code. Today these tags are often read and listed by hand, which is slow and easy to get wrong.

The main idea was simple: train an object detection model to find every KKS tag frame on a drawing and to say if it belongs to a **control valve** or to an **instrument (DCS)**. Later, the found tags can be read with OCR and turned into a tag list.

I worked with 50 real gas turbine P&ID drawings with 2,575 labelled tags. The drawings are very different in size (from about 3,500 px up to 19,000 px wide) and in drawing style.

## What I did

- **Understood the data first.** I checked image sizes, tag sizes and label quality. I found related pages and near-copies of drawings, so I grouped them before doing anything else.
- **Prepared the data.** The drawings are too big for the model, so I rescaled them and cut them into overlapping 1024 px tiles. A tag cut by a tile edge is kept only if most of it is visible.
- **Split by drawing, not by tile.** Related drawings always stay in the same set (train, validation or test). This avoids data leakage, where the test looks easier than it really is.
- **Trained YOLO11s** on a rented cloud GPU (A100). One training run took about 13 minutes and cost less than one dollar.
- **Used the model to check the labels.** The model disagreed with some labels. When I checked them, 23 labels (about 0.9%) had the wrong class. I fixed them and trained again. For the test drawings I checked the labels by hand, without the model, to keep the test fair.
- **Chose the confidence threshold** on the validation set only. Missing a tag is worse than an extra box for this use, so I chose a low threshold with a safe margin.
- **Built whole-drawing prediction:** cut the drawing into tiles, predict each tile, move the boxes back to the drawing and remove the duplicates from overlapping tiles.
- **Tested once at the end** on 7 drawings the model had never seen.

## Results

| | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---|---|---|
| Validation (8 drawings, 402 tags) | 0.995 | 1.000 | 1.000 | 0.991 |
| **Final test (7 drawings, 406 tags)** | **0.862** | **0.892** | **0.881** | **0.723** |

The test result is lower, and the reasons are clear:

- On **5 of the 7 test drawings**, all 264 tags were found with the right class.
- On one drawing, all tags were found, but the labels cover only part of the tag frame while the model draws the whole frame, so many boxes did not count as a match.
- On one drawing with very small tags (about 45 px), all tags were found, but about one third got the wrong class. The text is simply too small to read reliably.

So the model is good at **finding** tags. The weak part is the **class** when the text is very small.

## What I learned

For me, this project was a good chance to go through a full machine learning project step by step, not only the training part.

What I found interesting was how much the data matters. The model was not the problem most of the time. The labels and the way I split the data had a bigger effect on the results than any training setting.

I also learned to be honest with the test set. I used it only once, at the end, and I kept the result even though it was lower than I hoped. It showed me a weakness that the validation set could not show, because the validation set had no drawing with very small tags.

I am still learning, but this helped me understand overfitting, data leakage, confidence thresholds, and metrics like precision, recall and mAP in a practical way.

## What I would improve next

- Read the tag text with OCR and decide the class from the KKS code, instead of only from the image.
- Keep drawings with very small tags at a higher resolution.
- Agree on one clear rule for how a tag box is drawn, and check all labels against it.
- Test on new drawings from a different system to see how well the model really generalises.

I do not see this as a final expert-level project, but as a step in my learning journey. I believe this kind of work can help engineers save time on repetitive drawing work, and I want to keep improving it.

**Tools:** Python, Ultralytics YOLO11, PyTorch, Label Studio, NumPy, Pillow, RunPod (cloud GPU), Git.
