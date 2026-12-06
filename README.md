# 🌿 Plant Disease Detection & Fertilizer Recommendation

10 plants • 34 classes • MobileNetV2 • Streamlit

## Run in 4 steps
```bash
pip install -r requirements.txt

# 1. Download PlantVillage from Kaggle (free):
#    https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset   (use the "color" folder)
#    unzip it somewhere, e.g.  ./PlantVillage

# 2. Make the small dataset (60 images/class + 3 demo images/class)
python prepare_dataset.py --src ./PlantVillage --per_class 60

# 3. Train (about 5-10 minutes on CPU)
python train.py

# 4. Launch the web app
streamlit run app.py
```
For the demo upload any image from `sample_images/` (never seen in training).

## Files
| File | Purpose |
|---|---|
| prepare_dataset.py | picks 10 plants, builds small dataset |
| train.py | trains MobileNetV2, saves model + curves |
| knowledge.py | disease treatment + fertilizer rules |
| app.py | Streamlit frontend |

## Questions your mentor may ask
- **Why MobileNetV2?** Light and fast; transfer learning works with small data.
- **Why small dataset still works?** Pretrained ImageNet features + augmentation.
- **How is the fertilizer decided?** Rule-based knowledge base keyed by detected plant + disease, refined by optional soil N-P-K input.
- **Limitations / future work:** field-condition images, more crops, real soil sensor data, mobile app, multilingual support.
