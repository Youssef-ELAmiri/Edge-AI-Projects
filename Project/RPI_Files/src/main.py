from Acquisition_Detection import Inferencer
from Tracking import Tracker
from Analyse_Extraction import Extracter
import sys
import time
sys.path.insert(1, "C://Users//Yoamiri//Desktop/Traffic Smart Edge//Project//export")
from Results_Export_CSV import Exporter
from MQTT_Publisher import MQTTPublisher

model_path = "E:/Embedded_Projects_IA_Files/Testing_Models/Models/UA-DETRAC/best_ncnn_model"
video_path = "E:/Embedded_Projects_IA_Files/Testing_Models/Traffic_Video_3_$.mp4"
start_time = time.time()
inferencer = Inferencer(model_path,video_path)

tracker = Tracker(act_th=0.5,lost_buf=40,min_match=0.3)

capture = inferencer.Acquire()
cap_info = inferencer.get_video_info()

first_line = ((0.929,0.32),(0.409,0.355))
second_line = ((0.092,0.464),(0.292,0.737))
real_distances = [16,36]
FPS = 10
frame_index = 0
global_fps = 0
analyzer = Extracter(first_line,second_line,real_distances,cap_info,FPS)

exporter = Exporter("C://Users//Yoamiri//Desktop/Traffic Smart Edge//Project//results//results_1.csv")

# broker_ip="localhost" car le broker tourne sur cette même machine (PC pour les tests,
# puis Raspberry Pi 5 en déploiement final). publish_interval=1.0 -> 1 mise à jour/seconde vers le dashboard.
mqtt_publisher = MQTTPublisher(broker_ip="localhost", port=1883,
                                topic="trafic/carrefour1/stats", publish_interval=1.0)

while capture.isOpened():
    ret, frame = capture.read()
    if not ret:
        print("\nStream ended.")
        break
    start_t = time.time()
    inferencer.detecte(frame,model_engine="ncnn")
    result = inferencer.result

    tracker.track(result)
    end_t = time.time()
    FPS = int(1 / (end_t - start_t))
    global_fps += FPS
    frame_index += 1
    analyzer.fps = cap_info[2]
    
    analyzer.counting(tracker.detections)
    vehicule_number = analyzer.objects_in_zone
    density = analyzer.density
    analyzer.speed_calc(tracker.detections,frame_index)
    speeds = analyzer.speeds

    exporter.exporting_csv(frame_index,vehicule_number,density,speeds)
    mqtt_publisher.publish_stats(frame_index,vehicule_number,density,speeds)
    # print(f"frame {frame_index}",end=" , ")

exporter.close()
mqtt_publisher.close()
end_time = time.time()
print(f"Stream Rate : {global_fps/frame_index:.1f} FPS")
print(f"Temps d'execution : {end_time-start_time} s")
print("Execution terminée !")
