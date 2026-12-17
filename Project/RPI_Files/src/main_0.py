#!/usr/bin/env python3
from Acquisition_Detection import Inferencer
from Tracking import Tracker
from Analyse_Extraction import Extracter
import sys
import time
import numpy as np
sys.path.insert(1, "/home/yoamiri/Traffic_Smart_Edge_Project/Project/export")
from Results_Export_CSV import Exporter

model_path = "/home/yoamiri/Traffic_Smart_Edge_Project/Project/models/UA-DETRAC/best_int8.onnx"
video_path = "/home/yoamiri/Traffic_Smart_Edge_Project/Testing_Models/Traffic_Video_3_@.mp4"
start_time = time.time()
inferencer = Inferencer(model_path,video_path)

tracker = Tracker(act_th=0.5,lost_buf=40,min_match=0.3)

capture = inferencer.Acquire()
cap_info = inferencer.get_video_info()

first_line = ((0.929,0.32),(0.409,0.355))
second_line = ((0.092,0.464),(0.292,0.737))
real_distances = [16,36]
FPS = np.array([])
frame_index = 0
global_fps = 0
analyzer = Extracter(first_line,second_line,real_distances,cap_info,FPS)

exporter = Exporter("/home/yoamiri/Traffic_Smart_Edge_Project/Project/results/results_1.csv")

while capture.isOpened():
    ret, frame = capture.read()
    if not ret:
        print("\nStream ended.")
        break
    start_t = time.time()
    inferencer.detecte(frame,model_engine="onnx")
    result = inferencer.result

    tracker.track(result)
    end_t = time.time()
    np.append(FPS,int(1 / (end_t - start_t)))
    max_fps = np.max(FPS)
    frame_index += 1
    analyzer.fps = cap_info[2]

    analyzer.counting(tracker.detections)
    vehicule_number = analyzer.objects_in_zone
    density = analyzer.density
    analyzer.speed_calc(tracker.detections,frame_index)
    speeds = analyzer.speeds

    exporter.exporting_csv(frame_index,vehicule_number,density,speeds)

global_fps = np.sum(FPS)
exporter.close()
end_time = time.time()
print(f"Stream Rate : {global_fps/frame_index:.1f} FPS")
print(f"Max rate : {max_fps}")
print(f"Temps d'execution : {end_time-start_time} s")
print("Execution terminee !")
