import tensorflow as tf

MODEL_PATH = "model/alzheimer_resnet50_final2.keras"

print("Loading model...")

model = tf.keras.models.load_model(
    MODEL_PATH,
    compile=False
)

print("Model loaded successfully!")
print("Input shape:", model.input_shape)
print("Output shape:", model.output_shape)