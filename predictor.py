import tensorflow as tf
import numpy as np
import time
from pathlib import Path


# Model path
MODEL_PATH = (
    Path(__file__).resolve().parent
    / "model"
    / "alzheimer_resnet50_final2.keras"
)


# Load trained model
print("Loading Cerevia AI Model...")

model = tf.keras.models.load_model(
    MODEL_PATH,
    compile=False
)

print("Model loaded successfully!")


# Original training class order
CLASS_NAMES = [
    "Mild Demented",
    "Moderate Demented",
    "Non Demented",
    "Very Mild Demented"
]


# Image preprocessing
def prepare_image(image_bytes):

    image = tf.io.decode_image(
        image_bytes,
        channels=3,
        expand_animations=False
    )

    image.set_shape([None, None, 3])

    image = tf.image.resize_with_pad(
        image,
        224,
        224
    )

    image = tf.cast(image, tf.float32)

    image = tf.expand_dims(image, axis=0)

    return image


# MRI classification
def predict_image(image_bytes):

    start_time = time.perf_counter()

    image = prepare_image(image_bytes)

    predictions = model.predict(
        image,
        verbose=0
    )[0]

    predicted_index = int(np.argmax(predictions))

    probabilities = [
        {
            "class_name": name,
            "probability": round(float(value) * 100, 2)
        }
        for name, value in zip(CLASS_NAMES, predictions)
    ]

    elapsed_time = round(
        time.perf_counter() - start_time,
        2
    )

    return {
        "prediction": CLASS_NAMES[predicted_index],
        "confidence": round(
            float(predictions[predicted_index]) * 100,
            2
        ),
        "probabilities": probabilities,
        "analysis_time": elapsed_time
    }