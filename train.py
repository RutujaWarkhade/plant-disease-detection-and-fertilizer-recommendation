"""Train MobileNetV2 (transfer learning) on the small dataset. ~5-10 min on a normal laptop CPU."""
import json
import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

IMG, BATCH, EPOCHS = (224, 224), 16, 8

train_ds = tf.keras.utils.image_dataset_from_directory(
    "dataset", validation_split=0.2, subset="training", seed=42, image_size=IMG, batch_size=BATCH)
val_ds = tf.keras.utils.image_dataset_from_directory(
    "dataset", validation_split=0.2, subset="validation", seed=42, image_size=IMG, batch_size=BATCH)

class_names = train_ds.class_names
print(f"{len(class_names)} classes:", class_names)
train_ds = train_ds.prefetch(tf.data.AUTOTUNE)
val_ds = val_ds.prefetch(tf.data.AUTOTUNE)

augment = tf.keras.Sequential([layers.RandomFlip("horizontal"),
                               layers.RandomRotation(0.1),
                               layers.RandomZoom(0.1)])
base = MobileNetV2(input_shape=IMG + (3,), include_top=False, weights="imagenet")
base.trainable = False

inputs = layers.Input(shape=IMG + (3,))
x = augment(inputs)
x = layers.Lambda(preprocess_input)(x)     # preprocessing is inside the model
x = base(x, training=False)
x = layers.GlobalAveragePooling2D()(x)
x = layers.Dropout(0.2)(x)
outputs = layers.Dense(len(class_names), activation="softmax")(x)
model = models.Model(inputs, outputs)

model.compile(optimizer=tf.keras.optimizers.Adam(1e-3),
              loss="sparse_categorical_crossentropy", metrics=["accuracy"])
hist = model.fit(train_ds, validation_data=val_ds, epochs=EPOCHS)

loss, acc = model.evaluate(val_ds)
print(f"\nValidation accuracy: {acc*100:.2f}%")

model.save("model.keras")
json.dump(class_names, open("class_names.json", "w"))
json.dump({"val_accuracy": float(acc), "classes": len(class_names)}, open("metrics.json", "w"))

plt.figure(figsize=(9, 3.5))
plt.subplot(1, 2, 1); plt.plot(hist.history["accuracy"], label="train"); plt.plot(hist.history["val_accuracy"], label="val")
plt.title("Accuracy"); plt.legend()
plt.subplot(1, 2, 2); plt.plot(hist.history["loss"], label="train"); plt.plot(hist.history["val_loss"], label="val")
plt.title("Loss"); plt.legend()
plt.tight_layout(); plt.savefig("training_curves.png", dpi=120)
print("Saved model.keras, class_names.json, training_curves.png")
