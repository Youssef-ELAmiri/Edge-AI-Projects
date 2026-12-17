#!/usr/bin/env python3
from Acquisition_Detection import Inferencer
from Tracking import Tracker
from Analyse_Extraction import Extracter
import time
from collections import deque
from MQTT_Publisher import MQTTPublisher

model_path = "/home/yoamiri/Traffic_Smart_Edge_Project/Project/models/UA-DETRAC/best_ncnn_model"
video_path = "/home/yoamiri/Traffic_Smart_Edge_Project/Testing_Models/Traffic_Video_1.mp4"
start_time = time.time()
inferencer = Inferencer(model_path, video_path)

tracker = Tracker(act_th=0.6, lost_buf=25, min_match=0.4)

capture = inferencer.Acquire()
cap_info = inferencer.get_video_info()

#Traffic_video_1
first_line = ((0.498,0.281),(0.736,0.479))
second_line = ((0.228,0.562),(0.456,0.875))
real_distances = [18,18]

#Traffic_video_3
#first_line = ((0.929,0.32),(0.409,0.355))
#second_line = ((0.092,0.464),(0.292,0.737))
#real_distances = [7,12]

fps_history = deque(maxlen=300)
frame_index = 0
analyzer = Extracter(first_line, second_line, real_distances, cap_info,FPS=cap_info[2], max_lost_frames=35)

mqtt_publisher = MQTTPublisher(broker_ip="192.168.1.115", port=1883,topic="trafic/carrefour1/stats", publish_interval=0.3)

try:
    while capture.isOpened():
        ret, frame = capture.read()
        if not ret:
            print("\nStream ended.")
            break
        start_t = time.time()
        inferencer.detecte(frame, model_engine="ncnn", conf_thresh=0.7)
        result = inferencer.result

        tracker.track(result)
        end_t = time.time()

        elapsed = end_t - start_t
        if elapsed > 0:
            fps_history.append(1 / elapsed)

        frame_index += 1

        analyzer.counting(tracker.detections)
        vehicule_number = analyzer.objects_in_zone
        density = analyzer.density
        analyzer.speed_calc(tracker.detections, frame_index)
        speeds = analyzer.speeds

        mqtt_publisher.publish_stats(frame_index, vehicule_number, density, speeds)

finally:
    capture.release()
    mqtt_publisher.close()

end_time = time.time()
if fps_history:
    print(f"Stream Rate : {sum(fps_history)/len(fps_history):.1f} FPS")
    print(f"Max rate : {max(fps_history):.1f} FPS")
print(f"Temps d'execution : {end_time - start_time} s")
print("Execution terminee !")
