"""
Train the leaf-disease classifier (MobileNetV2 transfer learning).
Usage (Colab GPU recommended):
  python training/train_disease.py                             # all classes
  python training/train_disease.py --only tomato potato corn   # only classes containing these words
"""
import argparse, os
import tensorflow as tf
from tensorflow.keras import layers, models

p = argparse.ArgumentParser()
p.add_argument("--train", default="data/train")
p.add_argument("--valid", default="data/valid")
p.add_argument("--only", nargs="*", default=None, help="keep classes whose folder name contains any of these words")
p.add_argument("--epochs", type=int, default=8)
p.add_argument("--finetune-epochs", type=int, default=5)
a = p.parse_args()

IMG = (224, 224)
names = sorted(os.listdir(a.train))
if a.only:
    names = [n for n in names if any(w.lower() in n.lower() for w in a.only)]
print(f"{len(names)} classes")
os.makedirs("models", exist_ok=True)
open("models/classes.txt", "w").write("\n".join(names))

kw = dict(image_size=IMG, batch_size=32, class_names=names, label_mode="int")
train = tf.keras.utils.image_dataset_from_directory(a.train, **kw).prefetch(tf.data.AUTOTUNE)
val = tf.keras.utils.image_dataset_from_directory(a.valid, **kw).prefetch(tf.data.AUTOTUNE)

aug = models.Sequential([layers.RandomFlip("horizontal_and_vertical"), layers.RandomRotation(0.15),
                         layers.RandomZoom(0.2), layers.RandomContrast(0.2), layers.RandomBrightness(0.2)])
base = tf.keras.applications.MobileNetV2(input_shape=IMG + (3,), include_top=False, weights="imagenet")
base.trainable = False

inp = layers.Input(IMG + (3,))                      # raw 0-255 RGB
x = aug(inp)
x = layers.Rescaling(1 / 127.5, offset=-1)(x)       # MobileNetV2 preprocessing
x = base(x, training=False)
x = layers.GlobalAveragePooling2D(name="gap")(x)
x = layers.Dropout(0.3)(x)
out = layers.Dense(len(names), activation="softmax", name="head")(x)
model = models.Model(inp, out)

model.compile("adam", "sparse_categorical_crossentropy", metrics=["accuracy"])
model.fit(train, validation_data=val, epochs=a.epochs)

base.trainable = True
for l in base.layers[:-30]:
    l.trainable = False
model.compile(tf.keras.optimizers.Adam(1e-5), "sparse_categorical_crossentropy", metrics=["accuracy"])
model.fit(train, validation_data=val, epochs=a.finetune_epochs)
model.save("models/disease_model.keras")

conv = tf.lite.TFLiteConverter.from_keras_model(model)
conv.optimizations = [tf.lite.Optimize.DEFAULT]
open("models/disease.tflite", "wb").write(conv.convert())
print("Saved models/disease_model.keras and models/disease.tflite")
