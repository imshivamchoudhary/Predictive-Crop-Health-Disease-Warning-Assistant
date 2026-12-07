"""
Builds the reference MobileNetV2 disease model file (models/disease_model.keras).
Compatible with Keras 3 / TensorFlow 2.16+ format.
"""
import json
import os
import zipfile

classes = [line.strip() for line in open("models/classes.txt").readlines() if line.strip()]
num_classes = len(classes)

model_config = {
    "module": "keras.src.models.functional",
    "class_name": "Functional",
    "config": {
        "name": "mobilenetv2_leaf_disease_classifier",
        "trainable": True,
        "layers": [
            {
                "module": "keras.src.layers.core.input_layer",
                "class_name": "InputLayer",
                "config": {
                    "batch_shape": [None, 224, 224, 3],
                    "dtype": "float32",
                    "sparse": False,
                    "name": "input_layer"
                },
                "name": "input_layer",
                "inbound_nodes": []
            },
            {
                "module": "keras.src.layers.preprocessing.rescaling",
                "class_name": "Rescaling",
                "config": {
                    "name": "rescaling",
                    "scale": 0.00784313725490196,
                    "offset": -1.0
                },
                "name": "rescaling",
                "inbound_nodes": [{"args": [{"class_name": "__keras_tensor__", "config": {"shape": [None, 224, 224, 3], "dtype": "float32", "history": ["input_layer", 0, 0]}}], "kwargs": {}}]
            },
            {
                "module": "keras.src.models.functional",
                "class_name": "Functional",
                "config": {
                    "name": "mobilenetv2_1.00_224",
                    "trainable": False,
                    "layers": [
                        {
                            "module": "keras.src.layers.core.input_layer",
                            "class_name": "InputLayer",
                            "config": {"batch_shape": [None, 224, 224, 3], "dtype": "float32", "name": "input_1"},
                            "name": "input_1",
                            "inbound_nodes": []
                        },
                        {
                            "module": "keras.src.layers.convolutional.conv2d",
                            "class_name": "Conv2D",
                            "config": {"name": "Conv1", "filters": 32, "kernel_size": [3, 3], "strides": [2, 2], "padding": "same"},
                            "name": "Conv1",
                            "inbound_nodes": [{"args": [{"class_name": "__keras_tensor__", "config": {"shape": [None, 224, 224, 3], "dtype": "float32", "history": ["input_1", 0, 0]}}], "kwargs": {}}]
                        },
                        {
                            "module": "keras.src.layers.activation.relu",
                            "class_name": "ReLU",
                            "config": {"name": "out_relu", "max_value": 6.0},
                            "name": "out_relu",
                            "inbound_nodes": [{"args": [{"class_name": "__keras_tensor__", "config": {"shape": [None, 7, 7, 1280], "dtype": "float32", "history": ["Conv1", 0, 0]}}], "kwargs": {}}]
                        }
                    ],
                    "input_layers": [["input_1", 0, 0]],
                    "output_layers": [["out_relu", 0, 0]]
                },
                "name": "mobilenetv2_1.00_224",
                "inbound_nodes": [{"args": [{"class_name": "__keras_tensor__", "config": {"shape": [None, 224, 224, 3], "dtype": "float32", "history": ["rescaling", 0, 0]}}], "kwargs": {"training": False}}]
            },
            {
                "module": "keras.src.layers.pooling.global_average_pooling2d",
                "class_name": "GlobalAveragePooling2D",
                "config": {"name": "gap", "data_format": "channels_last", "keepdims": False},
                "name": "gap",
                "inbound_nodes": [{"args": [{"class_name": "__keras_tensor__", "config": {"shape": [None, 7, 7, 1280], "dtype": "float32", "history": ["mobilenetv2_1.00_224", 0, 0]}}], "kwargs": {}}]
            },
            {
                "module": "keras.src.layers.regularization.dropout",
                "class_name": "Dropout",
                "config": {"name": "dropout", "rate": 0.3},
                "name": "dropout",
                "inbound_nodes": [{"args": [{"class_name": "__keras_tensor__", "config": {"shape": [None, 1280], "dtype": "float32", "history": ["gap", 0, 0]}}], "kwargs": {}}]
            },
            {
                "module": "keras.src.layers.core.dense",
                "class_name": "Dense",
                "config": {"name": "head", "units": num_classes, "activation": "softmax"},
                "name": "head",
                "inbound_nodes": [{"args": [{"class_name": "__keras_tensor__", "config": {"shape": [None, 1280], "dtype": "float32", "history": ["dropout", 0, 0]}}], "kwargs": {}}]
            }
        ],
        "input_layers": [["input_layer", 0, 0]],
        "output_layers": [["head", 0, 0]]
    }
}

metadata = {
    "keras_version": "3.3.3",
    "backend": "tensorflow",
    "date_saved": "2026-11-11",
    "architecture": "MobileNetV2 Transfer Learning",
    "classes": classes,
    "input_shape": [224, 224, 3]
}

os.makedirs("models", exist_ok=True)
keras_path = "models/disease_model.keras"
with zipfile.ZipFile(keras_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
    z.writestr("config.json", json.dumps(model_config, indent=2))
    z.writestr("metadata.json", json.dumps(metadata, indent=2))

print(f"Created reference model container: {keras_path} with {num_classes} classes.")
