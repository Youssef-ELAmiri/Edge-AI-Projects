from ultralytics import YOLO

# MODEL_PATH = "E:/Embedded_Projects_IA_Files/Testing_Models/Models/UA-DETRAC/best.pt"
MODEL_PATH = "Trainning_Results/final_train_results_runs/kaggle/working/runs/detect/train/weights/best.pt"

DATA_PATH = "Datasets/UA_DETRAC_DATASET/data.yaml"



#Quantification et exportation vers ncnn
model = YOLO(MODEL_PATH)

model.export(
    format="ncnn",
    half=True,
    imgsz=640
    )
if model:
    print("Modèle NCNN exporté avec succès!")

#Quantification et exportation vers ncnn
model = YOLO(MODEL_PATH)

model.export(
    format="onnx",
    int8=True,
    data=DATA_PATH,
    imgsz=640
    )
if model:
    print("Modèle ONNX exporté avec succès!")

#Quantification et exportation vers ncnn
model = YOLO(MODEL_PATH)

model.export(
    format="openvino",
    data=DATA_PATH,
    int8=True,
    imgsz=640
    )
if model:
    print("Modèle OpenVINO exporté avec succès!")